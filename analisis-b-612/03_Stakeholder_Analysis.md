# Stakeholder Analysis

**Proyecto:** Talent Passport Analytics
**Versión:** 1.1
**Estado:** Aprobado para Desarrollo
**Metodología:** CRISP-DM + Data Engineering Lifecycle
**Autor:** Mateo Rico
**Fecha:** Junio 2026

---

# Historial de Versiones

| Versión | Fecha      | Autor      | Descripción                                                                                                   |
| ------- | ---------- | ---------- | ------------------------------------------------------------------------------------------------------------- |
| 1.0     | Junio 2026 | Mateo Rico | Versión inicial del análisis de stakeholders.                                                                 |
| 1.1     | Junio 2026 | Mateo Rico | Actualización del modelo analítico y alineación con el Employment Score basado en seis dimensiones objetivas. |

---

# 1. Propósito

El presente documento identifica los actores involucrados en el proyecto **Talent Passport Analytics**, sus responsabilidades, necesidades de información y nivel de influencia sobre la solución.

El objetivo es garantizar que la arquitectura de datos, los procesos ETL, el Data Warehouse y los dashboards respondan a las necesidades reales del negocio.

---

# 2. Objetivos

* Identificar los stakeholders del proyecto.
* Comprender sus necesidades analíticas.
* Definir el nivel de influencia e interés de cada actor.
* Establecer los indicadores que cada stakeholder utilizará.
* Facilitar la priorización de requerimientos durante el desarrollo.

---

# 3. Clasificación de Stakeholders

Los stakeholders se clasifican según su participación en el proyecto.

| Categoría    | Descripción                                                    |
| ------------ | -------------------------------------------------------------- |
| Estratégicos | Definen objetivos, prioridades y criterios de éxito.           |
| Operativos   | Utilizan la información para la gestión diaria.                |
| Técnicos     | Diseñan, desarrollan y mantienen la solución analítica.        |
| Consumidores | Consultan dashboards e indicadores para apoyar sus decisiones. |

---

# 4. Stakeholders Identificados

## Dirección Académica

### Rol

Responsable de la estrategia académica y del seguimiento institucional del desempeño de los estudiantes.

### Objetivos

* Supervisar el rendimiento general.
* Identificar cohortes con mejor desempeño.
* Detectar tendencias académicas.
* Evaluar la efectividad del proceso formativo.

### KPIs de interés

* Employment Score promedio.
* Technical Excellence promedio.
* Distribution by Employability Level.
* Cohort Performance.
* Continuous Improvement Index.

### Frecuencia de consulta

Mensual.

---

## Talent Team (Empleabilidad)

### Rol

Responsable de identificar estudiantes con mayor potencial para procesos de empleabilidad.

### Objetivos

* Priorizar candidatos.
* Construir listas de elegibles.
* Identificar fortalezas individuales.
* Reducir la subjetividad en la selección.

### KPIs de interés

* Employment Score.
* Ranking de estudiantes.
* Technical Excellence.
* Professional Behavior.
* Achievements & Recognition.
* Continuous Improvement.

### Frecuencia de consulta

Semanal.

---

## Coaches / Mentores

### Rol

Realizar seguimiento académico y acompañamiento durante el proceso de formación.

### Objetivos

* Detectar estudiantes en riesgo.
* Identificar oportunidades de mejora.
* Hacer seguimiento al progreso individual.
* Evaluar el impacto de las intervenciones.

### KPIs de interés

* Evolución del desempeño técnico.
* Productividad por sprint.
* Participación en proyectos.
* Team Collaboration.
* Continuous Improvement.

### Frecuencia de consulta

Semanal.

---

## Estudiantes

### Rol

Consumidores del Pasaporte Profesional.

### Objetivos

* Conocer su desempeño.
* Visualizar fortalezas y debilidades.
* Comprender su evolución.
* Prepararse para procesos de empleabilidad.

### KPIs de interés

* Employment Score.
* Technical Excellence.
* Delivery Performance.
* Team Collaboration.
* Professional Behavior.
* Achievements & Recognition.
* Continuous Improvement.

### Frecuencia de consulta

Bajo demanda.

---

## Equipo de Datos

### Rol

Diseñar, implementar y mantener la plataforma analítica.

### Responsabilidades

* Desarrollo del ETL.
* Diseño del Data Warehouse.
* Gestión de la calidad de datos.
* Implementación del modelo semántico.
* Publicación de dashboards.

### Indicadores de interés

* Calidad de datos.
* Tasa de éxito del ETL.
* Tiempo de carga.
* Integridad de datos.
* Disponibilidad de la plataforma.

### Frecuencia de consulta

Diaria.

---

# 5. Matriz Poder–Interés

| Stakeholder         | Poder | Interés | Estrategia                                              |
| ------------------- | :---: | :-----: | ------------------------------------------------------- |
| Dirección Académica |  Alto |   Alto  | Gestionar de cerca y validar KPIs estratégicos.         |
| Talent Team         |  Alto |   Alto  | Involucrar en el diseño del Employment Score.           |
| Coaches             | Medio |   Alto  | Recoger retroalimentación continua sobre indicadores.   |
| Estudiantes         |  Bajo |   Alto  | Proveer dashboards intuitivos y recomendaciones.        |
| Equipo de Datos     |  Alto |   Alto  | Mantener coordinación técnica durante todo el proyecto. |

---

# 6. Necesidades de Información

## Dirección Académica

Necesita una visión agregada del desempeño institucional con indicadores históricos, comparaciones entre cohortes y tendencias que apoyen decisiones estratégicas.

---

## Talent Team

Requiere perfiles individuales con evidencia objetiva para apoyar procesos de selección y empleabilidad.

---

## Coaches

Necesitan información detallada sobre la evolución de cada estudiante para orientar procesos de acompañamiento y detectar riesgos de manera temprana.

---

## Estudiantes

Requieren una visualización clara de su progreso, fortalezas, áreas de mejora y evolución a lo largo del programa.

---

## Equipo de Datos

Necesita información técnica relacionada con la calidad, trazabilidad y rendimiento de los procesos ETL.

---

# 7. Relación con los Dashboards

Cada stakeholder será atendido mediante vistas especializadas.

| Dashboard                       | Stakeholders                      |
| ------------------------------- | --------------------------------- |
| Executive Dashboard             | Dirección Académica, Talent Team  |
| Talent Passport Dashboard       | Estudiantes, Coaches, Talent Team |
| Productivity Dashboard          | Coaches, Dirección Académica      |
| Technical Performance Dashboard | Coaches, Estudiantes              |
| Data Quality Dashboard          | Equipo de Datos                   |

---

# 8. Necesidades Analíticas por Dimensión

| Dimensión                  | Stakeholders principales                               |
| -------------------------- | ------------------------------------------------------ |
| Technical Excellence       | Dirección Académica, Coaches, Talent Team, Estudiantes |
| Delivery Performance       | Coaches, Talent Team, Estudiantes                      |
| Team Collaboration         | Coaches, Talent Team                                   |
| Professional Behavior      | Talent Team, Coaches                                   |
| Achievements & Recognition | Talent Team, Estudiantes                               |
| Continuous Improvement     | Dirección Académica, Coaches, Talent Team, Estudiantes |

---

# 9. Estrategia de Comunicación

| Stakeholder         | Medio                               | Frecuencia   |
| ------------------- | ----------------------------------- | ------------ |
| Dirección Académica | Dashboard Ejecutivo y reportes      | Mensual      |
| Talent Team         | Dashboard de Empleabilidad          | Semanal      |
| Coaches             | Dashboard Operativo                 | Semanal      |
| Estudiantes         | Pasaporte Profesional               | Bajo demanda |
| Equipo de Datos     | Logs, reportes técnicos y monitoreo | Diaria       |

---

# 10. Riesgos Asociados a Stakeholders

| Riesgo                               | Impacto | Mitigación                                                       |
| ------------------------------------ | ------- | ---------------------------------------------------------------- |
| Cambios en prioridades del negocio   | Alto    | Gestionar requerimientos mediante versionamiento documental.     |
| Interpretación inconsistente de KPIs | Alto    | Mantener un catálogo oficial de indicadores y reglas de negocio. |
| Baja adopción de dashboards          | Medio   | Diseñar interfaces intuitivas y orientadas al usuario.           |
| Solicitudes de nuevos indicadores    | Medio   | Arquitectura modular basada en Data Marts y KPIs reutilizables.  |

---

# 11. Factores Críticos de Éxito

* Los stakeholders validan las definiciones del Employment Score.
* Existe una única versión oficial de cada KPI.
* Los dashboards responden a las preguntas de negocio identificadas.
* La información es accesible, consistente y trazable.
* La plataforma genera confianza para apoyar decisiones de empleabilidad.

---

# 12. Conclusiones

El análisis de stakeholders confirma que Talent Passport Analytics debe atender necesidades de información tanto estratégicas como operativas. Cada grupo de usuarios requiere diferentes niveles de detalle, lo que justifica el diseño de un **Data Warehouse** centralizado, **Data Marts** especializados y dashboards adaptados a cada perfil.

La identificación temprana de estas necesidades permitirá que el modelo de datos, el proceso ETL y la capa semántica de Power BI estén alineados con los objetivos del negocio, garantizando que el **Employment Score** y los demás indicadores aporten valor real al seguimiento académico y a los procesos de empleabilidad.

Este documento servirá como referencia para la definición de requerimientos funcionales, el diseño del modelo dimensional y la construcción de los productos analíticos en las siguientes fases del proyecto.
