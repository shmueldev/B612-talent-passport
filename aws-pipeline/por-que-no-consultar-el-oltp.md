# Por qué no calcular los KPIs directamente desde la BD operacional

**Proyecto:** Talent Passport Analytics — B612  
**Audiencia:** Equipo de datos, TLs, dirección académica

---

## El problema en una frase

Calcular los 24 KPIs directamente sobre el PostgreSQL de B612 desde una máquina externa es técnicamente posible, pero es la forma más rápida de tumbar la aplicación y perder datos en producción.

---

## OLTP vs OLAP: dos sistemas diseñados para cosas opuestas

El motor PostgreSQL de B612 es un sistema **OLTP** (Online Transaction Processing). Fue diseñado para una sola cosa: ejecutar operaciones pequeñas y rápidas muchas veces por segundo — guardar una historia de usuario, registrar una evaluación, asignar un coder a una célula.

Los KPIs son **OLAP** (Online Analytical Processing): preguntas grandes que cruzan muchas tablas, agregan millones de filas y calculan promedios, desviaciones estándar y regresiones sobre todo el historial. Son fundamentalmente incompatibles con el mismo motor que está sirviendo la aplicación en tiempo real.

| Característica        | OLTP (PostgreSQL B612)              | OLAP (Glue + S3 Parquet)             |
|-----------------------|-------------------------------------|--------------------------------------|
| Propósito             | Operaciones del día a día           | Análisis histórico y KPIs            |
| Tamaño de consulta    | Pocas filas, índices específicos    | Miles/millones de filas, full scan   |
| Frecuencia de acceso  | Miles de requests/segundo           | Una ejecución diaria                 |
| Optimizado para       | Escritura concurrente               | Lectura analítica                    |
| Riesgo de caída       | Alto si hay queries pesadas         | Ninguno — está desacoplado           |
| Historial             | Solo estado actual                  | Particionado por fecha, acumulado    |
| Usuarios concurrentes | Toda la aplicación B612             | Pipeline ETL + equipo de datos       |

---

## Qué pasa si se calcula desde el OLTP

### 1. Lock contention — la aplicación se congela

PostgreSQL usa bloqueos (locks) para garantizar consistencia. Cuando una consulta analítica hace un `SELECT` con múltiples `JOINs` sobre tablas grandes, adquiere locks de lectura compartidos sobre esas tablas durante todo el tiempo que tarda la consulta — que puede ser minutos.

Mientras eso ocurre, las operaciones de escritura de la aplicación (un coder guardando una historia de usuario, un TL registrando una evaluación) esperan en cola. Si la consulta analítica tarda 3 minutos y hay 50 usuarios activos, todos perciben la app congelada o lenta durante ese tiempo.

```
Consulta KPI en OLTP          Aplicación B612
      │                              │
      │── SELECT AVG(score)          │
      │   FROM evaluation_scores     │
      │   JOIN evaluations ...       │
      │   (tarda 3 minutos)          │
      │                              │
      │                    Usuario: CRUD
      │                    → esperando lock ←
      │                    → timeout ←
      │                    → error 500 ←
```

### 2. Saturación de conexiones

PostgreSQL tiene un límite de conexiones simultáneas (típicamente 100 en una VPS estándar). La aplicación B612 ya usa un pool de conexiones para sus operaciones normales. Si el pipeline de KPIs abre conexiones adicionales para ejecutar queries analíticas largas, puede agotar ese pool. El resultado es que la aplicación empieza a rechazar usuarios con error de "too many connections".

### 3. Consumo de CPU y memoria

Un `JOIN` entre `evaluation_scores`, `evaluations`, `user_stories`, `cell_assignments` y `sprints` sobre todos los datos históricos puede requerir varios GB de memoria para los hash joins y sort operations de PostgreSQL. En una VPS con recursos compartidos, eso desplaza la memoria que necesita la aplicación para responder requests normales, causando swapping a disco y latencias altas en toda la plataforma.

### 4. No hay historial confiable

El sistema OLTP almacena el **estado actual** de los datos. Si se recalculan los KPIs el día de hoy, se obtiene el resultado de hoy. Pero si alguien modifica o borra un registro (corrección de una evaluación, reasignación de un coder), el KPI del mes pasado cambia retroactivamente. No existe una "foto" del estado histórico.

En el pipeline ETL con S3, cada partición `exec_date=YYYY-MM-DD/` es inmutable. El KPI del 15 de junio siempre refleja los datos del 15 de junio, independientemente de lo que cambie después en el OLTP.

### 5. Las consultas analíticas no tienen índices óptimos

Los índices del OLTP están diseñados para los patrones de acceso de la aplicación: buscar una historia por `id`, filtrar evaluaciones por `user_id`, etc. Las queries analíticas acceden a los datos por dimensiones completamente distintas — todos los coders de un clan en un rango de fechas, todos los scores por criterio en todos los sprints — que no tienen índices y fuerzan sequential scans sobre tablas completas.

---

## Cómo lo resuelve la arquitectura ETL + S3

### Desacoplamiento total

El pipeline ETL corre en AWS (Lambda + Glue), completamente separado del servidor de la aplicación. La carga de trabajo analítica nunca compite con la aplicación por CPU, memoria, conexiones ni locks.

```
VPS de B612
├── Aplicación B612 (ASP.NET)   ← nunca afectada
└── PostgreSQL                  ← solo un SELECT rápido al día (Lambda)
         │
         │  1 conexión, 17 SELECTs simples, ~30 segundos total
         ▼
    Lambda (extracción)
         │
         ▼
    S3 raw/ (CSV)
         │
         ▼
    Glue Job (Spark)            ← cómputo analítico pesado en AWS, no en la VPS
         │
         ▼
    S3 curated/ (Parquet KPIs)  ← resultados pre-calculados, inmutables
```

La extracción que hace Lambda es la parte más ligera posible: 17 `SELECT` simples sobre las tablas, sin joins, sin agregaciones, sin cálculos. Tarda aproximadamente 30 segundos y usa una sola conexión. Todo el cómputo pesado (JOINs, AVGs, STDDEVs, regresiones) ocurre en Glue con Spark en la nube de AWS, sin tocar la VPS.

### Los KPIs están pre-calculados

Cuando el equipo de datos o la máquina de empleabilidad consulta los KPIs, no ejecuta ninguna query sobre el OLTP. Lee directamente archivos Parquet de S3, que están optimizados para lectura columnar y pueden servir millones de filas en segundos sin afectar a nadie.

### El historial es inmutable y acumulable

Cada ejecución diaria genera una nueva partición `exec_date=YYYY-MM-DD/` que nunca se sobreescribe por ejecuciones futuras. Con el tiempo se acumula un historial completo que permite calcular tendencias, comparar cohortes entre fechas distintas y detectar evolución del Employment Score a lo largo del programa de formación.

### Escalabilidad independiente

Si B612 crece de 200 a 2000 estudiantes, el OLTP puede escalar la VPS sin afectar el pipeline. De la misma forma, si el pipeline necesita más potencia de cómputo (más KPIs, más datos históricos), se aumentan los workers de Glue sin tocar la aplicación.

---

## Comparación directa: consultar OLTP vs pipeline ETL

| Criterio                    | Consultar OLTP directo          | Pipeline ETL + S3                  |
|-----------------------------|---------------------------------|------------------------------------|
| Riesgo de caída de la app   | **Alto** — locks y saturación   | **Ninguno** — desacoplado          |
| Tiempo de respuesta de KPIs | Minutos por consulta            | Milisegundos (Parquet pre-calculado)|
| Historial                   | No confiable (datos mutables)   | Inmutable por partición de fecha   |
| Concurrencia                | Compite con usuarios de la app  | Independiente                      |
| Escalabilidad               | Limitada por la VPS             | Elástica (Glue workers ajustables) |
| Reproducibilidad            | No garantizada                  | Garantizada (idempotencia)         |
| Costo de infraestructura    | Requiere VPS sobredimensionada  | ~$1.86/mes en AWS                  |
| Gobernanza de KPIs          | Sin control, cualquiera consulta | Catálogo de linaje centralizado    |
| Detección de errores        | Difícil (query falla en caliente)| Logs en CloudWatch + Spark UI      |

---

## Resumen

La regla en ingeniería de datos es simple: **nunca ejecutes cargas analíticas sobre el sistema transaccional de producción**. No porque sea imposible técnicamente, sino porque el riesgo operativo es alto y las alternativas modernas (ETL + almacenamiento columnar) son más baratas, más rápidas y más seguras.

El pipeline que implementamos aquí aplica exactamente ese principio: extraer lo mínimo necesario del OLTP con el menor impacto posible, y mover toda la carga analítica a un sistema diseñado para eso.

El resultado es que B612 sigue funcionando sin interrupciones, y el equipo de datos tiene KPIs confiables, históricos y reutilizables disponibles cada día a las 12:00 UTC.

---

*Talent Passport Analytics · Equipo de Datos B612 · Junio 2026*
