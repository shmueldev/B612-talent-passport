# Business Understanding

**Proyecto:** Talent Passport Analytics
**Versión:** 1.1
**Estado:** Aprobado para Desarrollo
**Metodología:** CRISP-DM + Data Engineering Lifecycle
**Autor:** Mateo Rico
**Fecha:** Junio 2026

---

# Historial de Versiones

| Versión | Fecha      | Autor      | Descripción                                                                                                               |
| ------- | ---------- | ---------- | ------------------------------------------------------------------------------------------------------------------------- |
| 1.0     | Junio 2026 | Mateo Rico | Versión inicial del documento.                                                                                            |
| 1.1     | Junio 2026 | Mateo Rico | Actualización del modelo analítico incorporando la dimensión Continuous Improvement y refinando los objetivos de negocio. |

---

# 1. Propósito

El presente documento tiene como finalidad comprender el contexto del negocio, identificar los problemas que motivan el proyecto y definir los objetivos estratégicos que deberán satisfacerse mediante una solución de Data Engineering y Business Intelligence.

Esta fase constituye el primer paso de la metodología **CRISP-DM** y proporciona el contexto necesario para diseñar la arquitectura analítica, los procesos ETL y el modelo dimensional que soportarán Talent Passport Analytics.

---

# 2. Contexto del Negocio

Durante el proceso de formación académica se generan miles de eventos relacionados con el desempeño de los estudiantes.

Estos eventos incluyen:

* Evaluaciones técnicas.
* Desarrollo de proyectos.
* Historias de usuario.
* Cumplimiento de sprints.
* Participación en equipos de trabajo.
* Reconocimientos obtenidos.
* Evolución académica.

Toda esta información es registrada en una base de datos transaccional cuyo objetivo principal es soportar las operaciones diarias del programa de formación.

Aunque los datos existen, actualmente no se encuentran consolidados para responder preguntas estratégicas sobre el desempeño y la empleabilidad de los estudiantes.

---

# 3. Situación Actual

El sistema operacional registra correctamente las actividades realizadas durante la formación, pero presenta limitaciones importantes desde una perspectiva analítica.

Actualmente:

* La información está distribuida entre múltiples tablas normalizadas.
* No existe una vista unificada del estudiante.
* Los indicadores deben calcularse manualmente.
* No se conserva una perspectiva histórica consolidada.
* Las decisiones relacionadas con empleabilidad dependen parcialmente de evaluaciones subjetivas.

Estas limitaciones dificultan la identificación de talento y reducen la capacidad de realizar seguimiento basado en evidencia.

---

# 4. Problema de Negocio

La organización no cuenta con una plataforma analítica que permita transformar los datos operacionales en indicadores confiables para apoyar el seguimiento académico y los procesos de empleabilidad.

Como consecuencia:

* Existe baja trazabilidad sobre la evolución de cada estudiante.
* No es posible comparar objetivamente el desempeño entre cohortes o proyectos.
* El cálculo de indicadores consume tiempo y esfuerzo.
* No existe un criterio unificado para evaluar el nivel de preparación profesional.

---

# 5. Oportunidad de Negocio

La información disponible permite construir una solución analítica que genere valor para múltiples áreas de la organización.

Entre las principales oportunidades se encuentran:

* Automatizar el cálculo de indicadores.
* Construir perfiles profesionales sustentados en evidencia.
* Medir la evolución del estudiante durante toda su formación.
* Facilitar la identificación de fortalezas y oportunidades de mejora.
* Apoyar procesos de empleabilidad mediante información objetiva.

---

# 6. Objetivos Estratégicos

La solución deberá contribuir al cumplimiento de los siguientes objetivos estratégicos:

* Centralizar la información académica y operativa.
* Construir una fuente única de verdad para el análisis.
* Incrementar la calidad y confiabilidad de los indicadores.
* Reducir el tiempo requerido para generar reportes.
* Facilitar la toma de decisiones basada en datos.
* Mejorar los procesos de seguimiento y empleabilidad.

---

# 7. Objetivos Analíticos

Desde una perspectiva analítica, el proyecto deberá permitir:

* Analizar el desempeño histórico de cada estudiante.
* Comparar cohortes, clases y proyectos.
* Medir la evolución técnica y profesional.
* Identificar estudiantes con mayor potencial de empleabilidad.
* Detectar riesgos de bajo desempeño de forma temprana.
* Generar indicadores reutilizables para diferentes áreas de la organización.

---

# 8. Preguntas de Negocio

La solución deberá responder, entre otras, las siguientes preguntas:

## Competencia Técnica

* ¿Cuál es el desempeño técnico promedio de cada estudiante?
* ¿Qué competencias representan sus principales fortalezas y debilidades?
* ¿Cómo ha evolucionado su rendimiento durante la formación?

---

## Productividad

* ¿Cuántas historias completa por sprint?
* ¿Cuál es su Lead Time promedio?
* ¿Cuál es su porcentaje de cumplimiento de objetivos?

---

## Colaboración

* ¿En cuántos equipos diferentes ha participado?
* ¿Cómo es evaluado por sus compañeros?
* ¿Cuál es su nivel de colaboración en proyectos?

---

## Profesionalismo

* ¿Qué tan constante ha sido su desempeño?
* ¿Cuál es su nivel de participación continua?
* ¿Cumple de forma consistente con los compromisos asignados?

---

## Reconocimientos

* ¿Qué premios o insignias ha obtenido?
* ¿Qué logros destacan durante su formación?

---

## Mejora Continua

* ¿Ha mejorado su desempeño técnico a lo largo del tiempo?
* ¿Su productividad muestra una tendencia positiva?
* ¿Qué estudiantes presentan el mayor crecimiento durante la formación?

---

# 9. Dimensiones del Employment Score

El Employment Score resumirá el desempeño integral del estudiante mediante seis dimensiones objetivas.

| Dimensión                  | Peso |
| -------------------------- | ---: |
| Technical Excellence       |  30% |
| Delivery Performance       |  20% |
| Team Collaboration         |  15% |
| Professional Behavior      |  10% |
| Achievements & Recognition |  10% |
| Continuous Improvement     |  15% |

Cada dimensión estará respaldada por datos observables y reglas de negocio documentadas.

---

# 10. Beneficios Esperados

## Dirección Académica

* Seguimiento consolidado del desempeño institucional.
* Identificación de cohortes con mayor rendimiento.
* Planeación basada en evidencia.

---

## Talent Team

* Identificación objetiva de candidatos.
* Priorización de procesos de empleabilidad.
* Consulta rápida de perfiles profesionales.

---

## Coaches

* Seguimiento individual de estudiantes.
* Identificación de riesgos.
* Retroalimentación basada en indicadores.

---

## Estudiantes

* Visualización de su progreso.
* Identificación de fortalezas.
* Recomendaciones para mejorar su perfil profesional.

---

# 11. Factores Críticos de Éxito

El proyecto dependerá de:

* Disponibilidad de datos históricos.
* Calidad de la información registrada en el sistema operacional.
* Definición consistente de reglas de negocio.
* Automatización de los procesos ETL.
* Validación continua de los indicadores con los stakeholders.

---

# 12. Supuestos

* El sistema operacional continuará siendo la fuente oficial de información.
* Las estructuras principales de la base de datos permanecerán estables durante el desarrollo.
* Los indicadores definidos serán aceptados por las áreas usuarias.
* El volumen de datos será suficiente para realizar análisis históricos.

---

# 13. Restricciones

* No se realizarán modificaciones sobre el sistema OLTP.
* El proyecto utilizará únicamente información existente en la base de datos operacional.
* La primera versión no incluirá modelos predictivos ni algoritmos de Machine Learning.
* Todos los indicadores deberán construirse a partir de evidencia verificable.

---

# 14. Riesgos

| Riesgo                                | Impacto | Mitigación                                                      |
| ------------------------------------- | ------- | --------------------------------------------------------------- |
| Baja calidad de datos                 | Alto    | Implementar controles de calidad y validaciones durante el ETL. |
| Cambios en el modelo operacional      | Alto    | Mantener un Source-to-Target Mapping versionado.                |
| Nuevos requerimientos de negocio      | Medio   | Gestionar cambios mediante documentación y versionamiento.      |
| Incremento del volumen de información | Medio   | Diseñar una arquitectura escalable.                             |

---

# 15. Indicadores de Éxito del Proyecto

El proyecto alcanzará sus objetivos cuando:

* Todos los estudiantes dispongan de un Pasaporte Profesional.
* El Employment Score sea calculado automáticamente.
* Los dashboards respondan las principales preguntas de negocio.
* Los indicadores sean consistentes y trazables.
* La generación de reportes se encuentre completamente automatizada.

---

# 16. Relación con las Siguientes Fases

Las conclusiones obtenidas durante Business Understanding servirán como base para:

* Identificación de stakeholders.
* Análisis del sistema operacional.
* Definición de requisitos funcionales.
* Diseño del modelo dimensional.
* Construcción del Data Warehouse.
* Desarrollo del proceso ETL.
* Implementación de dashboards.

---

# 17. Conclusiones

El análisis del negocio confirma que la organización dispone de una gran cantidad de información con potencial analítico, pero carece de una plataforma que transforme dichos datos en conocimiento útil para la toma de decisiones.

Talent Passport Analytics responde a esta necesidad mediante una arquitectura moderna de Data Engineering que consolida la información operacional, calcula indicadores estandarizados y construye un Pasaporte Profesional basado en evidencia objetiva.

El resultado será una solución analítica escalable, trazable y orientada a maximizar el valor de los datos durante el proceso de formación y empleabilidad de los estudiantes, estableciendo las bases para futuras iniciativas de People Analytics y analítica avanzada.
