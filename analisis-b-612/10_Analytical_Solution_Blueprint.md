# Analytical Solution Blueprint

**Proyecto:** Talent Passport Analytics
**Documento:** Analytical Solution Blueprint
**Versión:** 1.0
**Estado:** Aprobado para Desarrollo
**Metodología:** CRISP-DM + Data Engineering Lifecycle
**Autor:** Mateo Rico
**Fecha:** Junio 2026

---

# Historial de Versiones

| Versión | Fecha      | Autor      | Descripción                                                     |
| ------- | ---------- | ---------- | --------------------------------------------------------------- |
| 1.0     | Junio 2026 | Mateo Rico | Versión inicial del diseño conceptual de la solución analítica. |

---

# 1. Propósito

Este documento presenta la arquitectura conceptual de **Talent Passport Analytics**, describiendo cómo los datos fluirán desde el sistema operacional hasta los productos analíticos finales.

Su objetivo es establecer una visión integral de la solución, alineando las necesidades del negocio con la arquitectura de datos, los procesos ETL, el Data Warehouse, los Data Marts y la capa de visualización.

---

# 2. Objetivos de la Solución

La solución deberá permitir:

* Consolidar información dispersa en una única plataforma analítica.
* Automatizar la generación de indicadores.
* Construir un Pasaporte Profesional para cada estudiante.
* Calcular el Employment Score mediante reglas estandarizadas.
* Proveer dashboards especializados para distintos perfiles de usuario.
* Garantizar trazabilidad, calidad y escalabilidad de los datos.

---

# 3. Arquitectura Conceptual

```text
                  ┌───────────────────────────┐
                  │ Sistema Operacional (OLTP)│
                  │ PostgreSQL                │
                  └─────────────┬─────────────┘
                                │
                                ▼
                    ┌─────────────────────┐
                    │ Extract (Python)    │
                    └─────────┬───────────┘
                              │
                              ▼
                ┌──────────────────────────┐
                │ Data Quality Validation  │
                │ Business Rules           │
                │ Data Cleansing           │
                └─────────┬────────────────┘
                          │
                          ▼
                  ┌──────────────────────┐
                  │ Transform (ETL)      │
                  └─────────┬────────────┘
                            │
                            ▼
               ┌──────────────────────────┐
               │ Enterprise Data Warehouse│
               └─────────┬────────────────┘
                         │
         ┌───────────────┼──────────────────┐
         ▼               ▼                  ▼
 Employability Mart  Productivity Mart  Technical Mart
         │               │                  │
         └───────────────┼──────────────────┘
                         ▼
               Semantic Model (Power BI)
                         │
                         ▼
            Dashboards y Talent Passport
```

---

# 4. Componentes de la Solución

## 4.1 Sistema Fuente

La fuente principal será una base de datos PostgreSQL utilizada por el sistema académico.

Contendrá información sobre:

* Estudiantes.
* Cohortes.
* Proyectos.
* Historias de usuario.
* Sprints.
* Evaluaciones.
* Equipos.
* Reconocimientos.

---

## 4.2 Proceso ETL

El pipeline ETL será responsable de:

* Extraer datos del OLTP.
* Validar calidad de datos.
* Aplicar reglas de negocio.
* Normalizar información.
* Calcular KPIs.
* Generar claves sustitutas.
* Cargar dimensiones y tablas de hechos.

---

## 4.3 Enterprise Data Warehouse

El Data Warehouse actuará como la **Single Source of Truth**.

Características:

* Modelo dimensional (Star Schema).
* Históricos completos.
* Integridad referencial.
* Optimización para consultas analíticas.
* Soporte para crecimiento del volumen de datos.

---

## 4.4 Data Marts

Se crearán Data Marts especializados por dominio de negocio.

| Data Mart                  | Objetivo                                             |
| -------------------------- | ---------------------------------------------------- |
| Employability Mart         | Pasaporte Profesional y Employment Score.            |
| Technical Performance Mart | Evaluaciones y competencias técnicas.                |
| Productivity Mart          | Historias de usuario, sprints y productividad.       |
| Collaboration Mart         | Participación en equipos y evaluaciones entre pares. |
| Recognition Mart           | Premios, insignias y reconocimientos.                |

---

## 4.5 Modelo Semántico

El modelo semántico expondrá:

* Medidas DAX.
* Dimensiones de análisis.
* Jerarquías.
* Relaciones optimizadas.
* KPIs certificados.

Será consumido por Power BI.

---

## 4.6 Dashboards

La solución incluirá dashboards especializados para cada stakeholder.

| Dashboard                       | Usuario Principal   |
| ------------------------------- | ------------------- |
| Executive Dashboard             | Dirección Académica |
| Talent Passport Dashboard       | Estudiantes         |
| Employability Dashboard         | Talent Team         |
| Technical Performance Dashboard | Coaches             |
| Productivity Dashboard          | Coaches y Dirección |
| Data Quality Dashboard          | Equipo de Datos     |

---

# 5. Flujo de Datos

El flujo de información seguirá el siguiente proceso:

1. Captura de datos en el sistema operacional.
2. Extracción mediante procesos ETL.
3. Validación de calidad y aplicación de reglas de negocio.
4. Transformación y cálculo de KPIs.
5. Carga del Data Warehouse.
6. Publicación de Data Marts.
7. Construcción del modelo semántico.
8. Consumo mediante Power BI.

---

# 6. Productos Analíticos

La solución generará los siguientes productos:

* Pasaporte Profesional por estudiante.
* Employment Score.
* KPIs certificados.
* Dashboards ejecutivos.
* Dashboards operativos.
* Reportes históricos.
* Indicadores comparativos por cohorte, sprint y proyecto.

---

# 7. Principales Indicadores

La arquitectura soportará el cálculo de:

* Technical Score.
* Competency Score.
* Throughput.
* Sprint Completion Rate.
* Lead Time.
* Cycle Time.
* Productivity Index.
* Collaboration Score.
* Team Diversity Index.
* Performance Stability.
* Commitment Score.
* Recognition Index.
* Continuous Improvement Score.
* Employment Score.

---

# 8. Consideraciones de Diseño

La solución se construirá siguiendo los siguientes principios:

* Separación entre OLTP y analítica.
* Modelo dimensional para consultas eficientes.
* Automatización completa del ETL.
* Trazabilidad de extremo a extremo.
* Escalabilidad para nuevas métricas.
* Reutilización de componentes.
* Gobierno de datos mediante catálogos y documentación.

---

# 9. Requerimientos No Funcionales

| Categoría      | Requisito                                                                 |
| -------------- | ------------------------------------------------------------------------- |
| Escalabilidad  | Soportar crecimiento del volumen de datos sin rediseños mayores.          |
| Rendimiento    | Optimizar consultas para tiempos de respuesta adecuados en Power BI.      |
| Disponibilidad | Mantener la plataforma operativa para cargas programadas y consultas.     |
| Seguridad      | Controlar el acceso a los datos según el rol del usuario.                 |
| Mantenibilidad | Diseño modular que facilite la incorporación de nuevos KPIs y Data Marts. |

---

# 10. Riesgos Arquitectónicos

| Riesgo                                 | Impacto | Mitigación                                                          |
| -------------------------------------- | ------- | ------------------------------------------------------------------- |
| Cambios en el esquema OLTP             | Alto    | Desacoplar el ETL mediante un Source-to-Target Mapping versionado.  |
| Baja calidad de datos                  | Alto    | Implementar controles automáticos de calidad en cada ejecución ETL. |
| Crecimiento del volumen de información | Medio   | Modelo dimensional y procesos escalables.                           |
| Cambios en indicadores de negocio      | Medio   | Centralizar reglas de negocio y versionar el KPI Catalog.           |

---

# 11. Trazabilidad

| Documento                             | Relación con el Blueprint                |
| ------------------------------------- | ---------------------------------------- |
| Business Understanding                | Define el contexto del negocio.          |
| Business Requirements Specification   | Establece las necesidades funcionales.   |
| Analytical Requirements Specification | Define los requerimientos analíticos.    |
| KPI Catalog                           | Especifica las métricas oficiales.       |
| Business Rules Catalog                | Proporciona la lógica de transformación. |
| Roadmap del Proyecto                  | Planifica la implementación por fases.   |

---

# 12. Entregables de la Solución

Al finalizar el proyecto se entregarán:

* Enterprise Data Warehouse.
* Data Marts especializados.
* Pipeline ETL automatizado.
* Catálogo de KPIs.
* Diccionario de datos.
* Source-to-Target Mapping.
* Modelo semántico en Power BI.
* Dashboards ejecutivos y operativos.
* Documentación técnica y funcional.
* Repositorio GitHub con código, documentación y guías de despliegue.

---

# 13. Relación con las Siguientes Fases

Este Blueprint constituye el punto de partida para la **Fase 2 – Data Understanding**, donde se realizará:

* Inventario de fuentes de datos.
* Perfilamiento de tablas y columnas.
* Evaluación de calidad de datos.
* Data Dictionary.
* Source-to-Target Mapping.
* Diseño del modelo dimensional.
* Especificación técnica del ETL.

---

# 14. Conclusiones

El **Analytical Solution Blueprint** consolida la visión integral de **Talent Passport Analytics**, conectando las necesidades del negocio con una arquitectura moderna de Data Engineering y Business Intelligence.

La solución propuesta transforma un sistema operacional orientado a transacciones en una plataforma analítica escalable, capaz de generar información confiable para la toma de decisiones mediante un **Enterprise Data Warehouse**, procesos ETL automatizados, Data Marts especializados y dashboards interactivos.

Este documento marca el cierre de la fase de definición funcional y constituye la base arquitectónica para iniciar la **Fase 2 – Data Understanding**, donde se comenzará el análisis detallado de las fuentes de datos y el diseño técnico de la solución.
