# Current System Analysis (OLTP Assessment)

**Proyecto:** Talent Passport Analytics
**Versión:** 1.1
**Estado:** Aprobado para Desarrollo
**Metodología:** CRISP-DM + Data Engineering Lifecycle
**Autor:** Mateo Rico
**Fecha:** Junio 2026

---

# Historial de Versiones

| Versión | Fecha      | Autor      | Descripción                                                                                                                                  |
| ------- | ---------- | ---------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| 1.0     | Junio 2026 | Mateo Rico | Versión inicial del análisis del sistema operacional.                                                                                        |
| 1.1     | Junio 2026 | Mateo Rico | Actualización del análisis para alinearlo con la arquitectura ETL, el modelo dimensional y el Employment Score basado en evidencia objetiva. |

---

# 1. Propósito

Este documento analiza el estado actual del sistema operacional (OLTP), identificando su estructura, fortalezas, limitaciones y oportunidades desde una perspectiva analítica.

El objetivo es comprender cómo se generan los datos que posteriormente serán extraídos, transformados y cargados en el Data Warehouse para soportar Talent Passport Analytics.

---

# 2. Descripción General del Sistema

El sistema actual es una aplicación transaccional cuya finalidad es administrar el proceso de formación de estudiantes.

Su arquitectura está optimizada para operaciones diarias como:

* Gestión de estudiantes.
* Administración de cohortes.
* Gestión de proyectos.
* Registro de historias de usuario.
* Evaluaciones técnicas.
* Seguimiento de sprints.
* Asignación de equipos.
* Registro de reconocimientos.

El modelo de datos está altamente normalizado para garantizar integridad y consistencia durante las operaciones transaccionales.

---

# 3. Objetivos del Sistema Operacional

El sistema fue diseñado para:

* Registrar información académica.
* Gestionar el ciclo de vida de los estudiantes.
* Controlar proyectos y sprints.
* Registrar evaluaciones.
* Administrar la participación en equipos.
* Mantener la integridad de los datos.

No fue diseñado para realizar análisis históricos ni soportar procesos de Business Intelligence.

---

# 4. Arquitectura Actual

```text
                  Usuarios
                      │
                      ▼
          Aplicación Web / API
                      │
                      ▼
           Base de Datos PostgreSQL
                      │
          Modelo Relacional (OLTP)
                      │
        Consultas Operacionales
```

La arquitectura actual responde eficientemente a operaciones CRUD, pero no está orientada a cargas analíticas complejas.

---

# 5. Características del Modelo OLTP

| Característica                     | Estado |
| ---------------------------------- | ------ |
| Modelo altamente normalizado       | Sí     |
| Integridad referencial             | Sí     |
| Optimizado para escritura          | Sí     |
| Optimizado para análisis histórico | No     |
| Modelo dimensional                 | No     |
| KPIs precalculados                 | No     |
| Agregaciones históricas            | No     |

---

# 6. Dominios Funcionales

La base de datos se organiza alrededor de varios dominios funcionales.

## Gestión Académica

Incluye la información principal de estudiantes, cohortes, clases y procesos formativos.

---

## Gestión de Proyectos

Registra proyectos, historias de usuario, sprints y entregables.

---

## Evaluaciones

Almacena resultados de evaluaciones técnicas y criterios de desempeño.

---

## Colaboración

Registra equipos de trabajo, participación y evaluaciones entre pares.

---

## Reconocimientos

Contiene premios, insignias y logros obtenidos durante el proceso de formación.

---

# 7. Limitaciones del Modelo Actual

Aunque el sistema cumple adecuadamente su función operacional, presenta limitaciones importantes para el análisis.

## Información Fragmentada

Los datos necesarios para construir un perfil profesional se encuentran distribuidos entre múltiples tablas relacionadas.

---

## Consultas Complejas

Responder preguntas de negocio requiere múltiples JOINs y consultas de alto costo computacional.

---

## Ausencia de Históricos Analíticos

El sistema almacena eventos operacionales, pero no mantiene estructuras optimizadas para análisis temporal.

---

## KPIs no Persistidos

Indicadores como:

* Lead Time.
* Throughput.
* Employment Score.
* Continuous Improvement.

deben calcularse cada vez que se requieren.

---

## Dependencia del Sistema Transaccional

Ejecutar consultas analíticas directamente sobre el OLTP puede afectar el rendimiento de las operaciones diarias.

---

# 8. Oportunidades de Mejora

La implementación de una plataforma analítica permitirá:

* Centralizar la información.
* Automatizar el cálculo de indicadores.
* Mantener históricos.
* Reducir tiempos de consulta.
* Construir perfiles profesionales basados en evidencia.

---

# 9. Justificación del Data Warehouse

El Data Warehouse resolverá las limitaciones del sistema actual mediante:

* Integración de múltiples dominios.
* Modelo dimensional orientado al análisis.
* Persistencia de métricas históricas.
* Optimización para consultas analíticas.
* Separación entre procesamiento operacional y analítico.

---

# 10. Justificación del ETL

El proceso ETL será responsable de transformar los datos operacionales en información analítica.

Sus principales funciones serán:

* Extraer información del OLTP.
* Validar calidad de datos.
* Aplicar reglas de negocio.
* Calcular indicadores.
* Generar claves sustitutas.
* Cargar dimensiones y tablas de hechos.

---

# 11. Información Requerida para el Análisis

El proyecto utilizará información proveniente de diferentes dominios.

| Dominio              | Uso Analítico                        |
| -------------------- | ------------------------------------ |
| Estudiantes          | Construcción del perfil profesional. |
| Evaluaciones         | Technical Excellence.                |
| Historias de usuario | Delivery Performance.                |
| Sprints              | Productividad y evolución.           |
| Equipos              | Team Collaboration.                  |
| Reconocimientos      | Achievements & Recognition.          |

---

# 12. Información Derivada

Además de los datos originales, el ETL generará información derivada.

Ejemplos:

* Employment Score.
* Continuous Improvement Score.
* Throughput por sprint.
* Lead Time.
* Cycle Time.
* Consistencia del desempeño.
* Nivel de empleabilidad.
* Ranking institucional.

Estas métricas no existen en el sistema operacional y serán calculadas durante la transformación.

---

# 13. Requerimientos para el Modelo Analítico

La solución deberá permitir:

* Consultas históricas.
* Comparaciones entre cohortes.
* Comparaciones entre estudiantes.
* Seguimiento temporal.
* Agregaciones por proyecto.
* Agregaciones por sprint.
* Agregaciones por competencia.

---

# 14. Principales Riesgos

| Riesgo                          | Impacto | Mitigación                                                 |
| ------------------------------- | ------- | ---------------------------------------------------------- |
| Cambios en el modelo OLTP       | Alto    | Versionar el Source-to-Target Mapping y desacoplar el ETL. |
| Datos incompletos               | Alto    | Implementar controles de calidad y reglas de validación.   |
| Registros duplicados            | Medio   | Procesos de deduplicación durante el ETL.                  |
| Incremento del volumen de datos | Medio   | Modelo dimensional optimizado y particionamiento futuro.   |

---

# 15. Arquitectura Objetivo

```text
                Sistema Operacional (OLTP)
                         │
                         ▼
                 Extract (Python)
                         │
                         ▼
        Data Quality & Business Rules
                         │
                         ▼
                 Transform (ETL)
                         │
                         ▼
                Data Warehouse
                         │
         ┌───────────────┼───────────────┐
         ▼               ▼               ▼
 Employability Mart  Productivity Mart  Technical Mart
                         │
                         ▼
               Semantic Model (Power BI)
                         │
                         ▼
          Executive & Talent Dashboards
```

---

# 16. Beneficios Esperados

Con la arquitectura propuesta se espera:

* Desacoplar el procesamiento analítico del sistema operacional.
* Reducir tiempos de respuesta para consultas ejecutivas.
* Centralizar las reglas de negocio.
* Garantizar una única fuente de verdad (*Single Source of Truth*).
* Facilitar la incorporación de nuevos indicadores sin afectar el OLTP.
* Proporcionar información histórica para el seguimiento del desempeño estudiantil.

---

# 17. Relación con las Siguientes Fases

Las conclusiones obtenidas en este análisis serán utilizadas para:

* Elaborar el **Data Source Catalog**.
* Construir el **Data Dictionary**.
* Diseñar el **Source-to-Target Mapping (STM)**.
* Definir el modelo dimensional.
* Desarrollar el proceso ETL.
* Construir el Data Warehouse y los Data Marts.

---

# 18. Conclusiones

El análisis del sistema operacional confirma que la plataforma actual cumple eficientemente las necesidades transaccionales del proceso formativo, pero no dispone de una arquitectura orientada al análisis histórico ni al soporte de decisiones.

La implementación de **Talent Passport Analytics** permitirá transformar el sistema actual en una plataforma de analítica moderna mediante procesos ETL, un Data Warehouse, Data Marts especializados y dashboards interactivos.

Este documento constituye el punto de transición entre el entendimiento del negocio y el análisis detallado de las fuentes de datos, marcando el inicio de la siguiente fase del proyecto: **Data Understanding**.
