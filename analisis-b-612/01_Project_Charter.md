# Project Charter

**Proyecto:** Talent Passport Analytics
**Versión:** 1.1
**Estado:** Aprobado para Desarrollo
**Metodología:** CRISP-DM + Data Engineering Lifecycle
**Autor:** Mateo Rico
**Fecha:** Junio 2026

---

# Historial de Versiones

| Versión | Fecha      | Autor      | Descripción                                                                                                                                                       |
| ------- | ---------- | ---------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1.0     | Junio 2026 | Mateo Rico | Versión inicial del Project Charter.                                                                                                                              |
| 1.1     | Junio 2026 | Mateo Rico | Actualización del modelo de empleabilidad, reemplazando la dimensión de Liderazgo por Continuous Improvement y refinando los objetivos estratégicos del proyecto. |

---

# 1. Resumen Ejecutivo

Talent Passport Analytics es una plataforma analítica diseñada para transformar los datos operacionales generados durante el proceso de formación de estudiantes en información estratégica para la toma de decisiones académicas y de empleabilidad.

La solución implementará una arquitectura moderna de datos basada en procesos **ETL**, un **Data Warehouse**, **Data Marts** especializados y dashboards interactivos desarrollados en Power BI.

El principal resultado del proyecto será la construcción de un **Pasaporte Profesional** para cada estudiante, sustentado en evidencia objetiva de su desempeño y resumido mediante un **Employment Score**, un indicador compuesto que representa el nivel de preparación profesional del estudiante.

---

# 2. Antecedentes

Durante el proceso formativo se generan grandes volúmenes de información relacionados con:

* Evaluaciones técnicas.
* Desarrollo de proyectos.
* Historias de usuario.
* Participación en equipos.
* Cumplimiento de sprints.
* Reconocimientos.
* Cohortes y clases.

Aunque estos datos contienen información de alto valor, actualmente permanecen distribuidos en un sistema transaccional (OLTP), dificultando su análisis y la generación de indicadores estratégicos.

La ausencia de una plataforma analítica limita la capacidad de realizar seguimiento integral al desempeño estudiantil y de identificar objetivamente a los candidatos con mayor potencial para procesos de empleabilidad.

---

# 3. Problema de Negocio

La organización no dispone de una solución que consolide y transforme los datos operacionales en información analítica que permita evaluar de manera objetiva la evolución y preparación profesional de los estudiantes.

Como consecuencia:

* Los indicadores deben calcularse manualmente.
* No existe una visión unificada del desempeño.
* La información se encuentra fragmentada entre múltiples tablas.
* Los procesos de empleabilidad dependen en gran medida de evaluaciones subjetivas.
* No es posible medir de forma consistente la evolución del estudiante durante su formación.

---

# 4. Objetivo General

Diseñar e implementar una plataforma analítica que consolide la información generada durante el proceso de formación y construya un Pasaporte Profesional para cada estudiante, permitiendo medir objetivamente su nivel de preparación mediante un Employment Score basado en evidencia.

---

# 5. Objetivos Específicos

* Diseñar un proceso ETL para integrar información proveniente del sistema operacional.
* Construir un Data Warehouse con modelo dimensional orientado al análisis histórico.
* Definir y documentar un catálogo oficial de KPIs.
* Desarrollar un Employment Score compuesto por dimensiones objetivas y medibles.
* Implementar Data Marts especializados para diferentes dominios analíticos.
* Diseñar dashboards ejecutivos e individuales en Power BI.
* Garantizar trazabilidad entre las fuentes operacionales y los indicadores finales.

---

# 6. Alcance

## Incluye

* Análisis del modelo operacional.
* Diseño del modelo dimensional.
* Desarrollo del proceso ETL.
* Construcción del Data Warehouse.
* Creación de Data Marts.
* Definición y cálculo de KPIs.
* Construcción del Employment Score.
* Desarrollo de dashboards en Power BI.
* Documentación técnica y funcional.

## No Incluye

* Modificaciones al sistema operacional.
* Desarrollo de nuevas funcionalidades en la aplicación fuente.
* Procesos de Machine Learning en esta primera versión.
* Integraciones con sistemas externos de recursos humanos.

---

# 7. Justificación

El proyecto permitirá transformar datos dispersos en información de alto valor para apoyar la toma de decisiones académicas y los procesos de empleabilidad.

La construcción de una arquitectura analítica desacoplada del sistema operacional reducirá la complejidad de los reportes, mejorará la calidad de los datos y facilitará la evolución futura de la solución.

Además, este proyecto servirá como base para iniciativas de People Analytics y modelos predictivos en versiones posteriores.

---

# 8. Propuesta de Valor

Talent Passport Analytics proporcionará:

* Un perfil profesional sustentado en evidencia objetiva.
* Indicadores estandarizados para todos los estudiantes.
* Seguimiento histórico del desempeño.
* Identificación temprana de fortalezas y oportunidades de mejora.
* Información confiable para procesos de selección y empleabilidad.

---

# 9. Dimensiones del Employment Score

El Employment Score estará compuesto por seis dimensiones principales:

| Dimensión                  | Peso |
| -------------------------- | ---: |
| Technical Excellence       |  30% |
| Delivery Performance       |  20% |
| Team Collaboration         |  15% |
| Professional Behavior      |  10% |
| Achievements & Recognition |  10% |
| Continuous Improvement     |  15% |

Cada dimensión se calculará utilizando indicadores derivados del sistema operacional y será normalizada en una escala de 0 a 100 antes de formar parte del indicador compuesto.

---

# 10. Beneficios Esperados

## Académicos

* Seguimiento integral del desempeño.
* Identificación de estudiantes en riesgo.
* Retroalimentación basada en evidencia.

## Operativos

* Automatización del cálculo de indicadores.
* Reducción del tiempo de generación de reportes.
* Centralización de la información.

## Estratégicos

* Apoyo a procesos de empleabilidad.
* Comparación objetiva entre estudiantes.
* Base para iniciativas futuras de analítica avanzada.

---

# 11. Stakeholders Principales

| Stakeholder         | Rol                                          |
| ------------------- | -------------------------------------------- |
| Dirección Académica | Definir estrategias académicas.              |
| Talent Team         | Gestionar procesos de empleabilidad.         |
| Coaches             | Realizar seguimiento y acompañamiento.       |
| Estudiantes         | Consultar su evolución y perfil profesional. |
| Equipo de Datos     | Diseñar y mantener la plataforma analítica.  |

---

# 12. Arquitectura General

```text
Sistema Operacional (PostgreSQL)
            │
            ▼
     Proceso ETL (Python)
            │
            ▼
      Data Warehouse
            │
            ▼
        Data Marts
            │
            ▼
     Modelo Semántico
            │
            ▼
         Power BI
            │
            ▼
   Talent Passport Dashboard
```

---

# 13. Factores Críticos de Éxito

* Calidad de los datos del sistema operacional.
* Documentación completa de reglas de negocio.
* Correcta implementación del proceso ETL.
* Definición única y consistente de los KPIs.
* Validación continua con los stakeholders.

---

# 14. Riesgos Iniciales

| Riesgo                                   | Impacto | Mitigación                                                 |
| ---------------------------------------- | ------- | ---------------------------------------------------------- |
| Cambios en el modelo OLTP                | Alto    | Versionar el Source-to-Target Mapping y desacoplar el ETL. |
| Datos incompletos o inconsistentes       | Alto    | Implementar controles de calidad y reglas de validación.   |
| Cambios en los requerimientos de negocio | Medio   | Gestionar cambios mediante versionamiento documental.      |
| Incremento del volumen de datos          | Medio   | Diseñar un modelo escalable y optimizado.                  |

---

# 15. Supuestos

* El sistema operacional continuará siendo la fuente oficial de información.
* Los datos históricos estarán disponibles para el proceso ETL.
* Los stakeholders validarán las definiciones de los KPIs.
* La infraestructura permitirá la ejecución programada del pipeline.

---

# 16. Entregables

* Documentación funcional y técnica.
* Modelo dimensional.
* Data Warehouse.
* Procesos ETL automatizados.
* Data Marts especializados.
* Catálogo oficial de KPIs.
* Employment Score.
* Dashboards en Power BI.
* Repositorio GitHub con documentación completa.

---

# 17. Criterios de Éxito

El proyecto será considerado exitoso cuando:

* El Data Warehouse consolide correctamente la información del sistema operacional.
* El Employment Score se calcule automáticamente para todos los estudiantes.
* Los dashboards respondan a las principales preguntas de negocio.
* Los procesos ETL sean reproducibles y documentados.
* Toda la solución pueda ser mantenida y escalada sin afectar el sistema operacional.

---

# 18. Próximos Pasos

Con la aprobación del Project Charter, el proyecto avanzará hacia la fase de **Business Understanding**, donde se profundizará en el análisis del negocio, la identificación de stakeholders, la definición de requerimientos y el establecimiento del catálogo oficial de indicadores que guiará el desarrollo de la plataforma analítica.

---

# 19. Aprobación

| Rol             | Responsable | Estado |
| --------------- | ----------- | ------ |
| Project Sponsor | Pendiente   | ⬜      |
| Product Owner   | Pendiente   | ⬜      |
| Data Engineer   | Mateo Rico  | ✅      |
| BI Developer    | Mateo Rico  | ✅      |

---

# 20. Conclusión

El Project Charter establece la visión estratégica de Talent Passport Analytics y define el marco de referencia para todas las fases del proyecto. La solución propuesta permitirá convertir datos operacionales en información accionable mediante una arquitectura moderna de Data Engineering, proporcionando un Pasaporte Profesional basado en evidencia y un Employment Score objetivo que apoye tanto el seguimiento académico como los procesos de empleabilidad.

Este documento constituye el punto de partida oficial del proyecto y servirá como referencia para el diseño del Data Warehouse, los procesos ETL, los Data Marts y los dashboards que se desarrollarán en las siguientes fases.
