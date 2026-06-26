# Diccionario de datos — B612

**Audiencia:** Equipo de desarrollo.
**Estado:** Generado desde [`data-model.mmd`](./data-model.mmd) — **los atributos son indicativos y van
a cambiar**; lo estable son las entidades y relaciones (ver [`data-model.md`](./data-model.md)).
**Convención:** nombres de tablas y columnas en inglés.

> 24 tablas. `PK` = primary key, `FK` = foreign key. Las columnas marcadas *nullable* son opcionales.

---

## Personas e identidad

### users
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | id de la entidad |
| first_name | string | | nombre |
| last_name | string | | apellidos |
| email | string | | login / dirección de correo; debería ser UNIQUE |
| document_number | string | | número de identidad (cédula/documento) |
| phone | string | | teléfono |
| gender | string | | género; enum por definir |
| password_hash | string | | |
| status | string | | enum por definir |
| role | string | | `admin \| tl \| coder` (discriminador STI) |
| campus_id | uuid | FK | campus de la persona (única fuente de verdad del campus) |

### coders
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| user_id | uuid | PK | PK compartida con `users` (1:1, CTI) |
| cohort_id | uuid | FK | cohorte de matrícula |
| clan_id | uuid | FK | *nullable* — clan asignado (null hasta que se organiza) |

### clan_tl
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | |
| clan_id | uuid | FK | |
| user_id | uuid | FK | TL (`users.role = tl`) |
| tl_type | string | | `technical \| english \| life_skills` |

### refresh_tokens
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | |
| user_id | uuid | FK | dueño (1:N: un user, varias sesiones) |
| token_hash | string | | hash del refresh (nunca en texto plano) |
| expires_at | timestamp | | expiración del refresh |
| revoked_at | timestamp | | *nullable* — logout / revocación |
| replaced_by | uuid | FK | *nullable* — encadena la rotación |
| user_agent | string | | *nullable* — dispositivo/sesión |
| created_at | timestamp | | |

> El **access token** es stateless (se valida por firma) y **no se persiste** — no tiene tabla.

---

## Organización (campus → cohort → clan → cell)

### campuses
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | |
| name | string | | `Medellin \| Barranquilla` |

### cohorts
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | |
| campus_id | uuid | FK | |
| name | string | | |

### clans
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | |
| cohort_id | uuid | FK | |
| name | string | | |

### cells
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | |
| clan_id | uuid | FK | |
| name | string | | |

---

## Sprint y rotación

### sprints
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | |
| clan_id | uuid | FK | sprint anclado al clan |
| number | int | | |
| start_date | date | | |
| end_date | date | | |
| status | string | | enum por definir |

### cell_assignments
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | |
| sprint_id | uuid | FK | |
| cell_id | uuid | FK | |
| coder_id | uuid | FK | |
| role_in_cell | string | | `leader \| rotator` |
| status | string | | `suggested \| confirmed` |

---

## Trabajo (Scrum)

### projects
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | |
| sprint_id | uuid | FK | |
| cell_id | uuid | FK | |
| name | string | | |

### backlogs
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | |
| project_id | uuid | FK | 1:1 con project |

### boards
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | |
| project_id | uuid | FK | 1:1 con project |

### user_stories
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | |
| backlog_id | uuid | FK | |
| board_id | uuid | FK | derivable del project (redundante con backlog_id) |
| as_a | string | | |
| i_want | string | | |
| so_that | string | | |
| kanban_status | string | | `todo \| in_progress \| review \| done` |
| assignee_coder_id | uuid | FK | responsable |
| estimate | int | | *nullable* |
| priority | int | | *nullable* |

---

## Ceremonias

### ceremonies
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | |
| project_id | uuid | FK | |
| ceremony_type | string | | `planning \| review \| retrospective` |
| date | timestamp | | |
| status | string | | enum por definir |

> Invariante: UNIQUE (`project_id`, `ceremony_type`) — máx. una ceremonia de cada tipo por project.

---

## Evaluación

### evaluation_criteria
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | int | PK | catálogo |
| name | string | | |
| scope | string | | `project \| person` |
| active | bool | | |

### evaluations
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | |
| ceremony_type | string | | `review \| retrospective` |
| evaluator_user_id | uuid | FK | quién evalúa |
| project_id | uuid | FK | *nullable* — project evaluado (review) |
| user_id | uuid | FK | *nullable* — coder evaluado (retro) |
| weight | decimal | | *nullable* — peso del evaluador (review) |
| eval_type | string | | *nullable* — `peer \| self` (retro) |

> Invariante: `project_id` XOR `user_id` (exactamente uno no-nulo, alineado con `ceremony_type`).

### evaluation_scores
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | |
| evaluation_id | uuid | FK | |
| criterion_id | int | FK | |
| score | int | | rango 0-5 (CHECK recomendado) |
| comment | string | | |

---

## Gamificación e integración

### roses
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | |
| sprint_id | uuid | FK | |
| cell_id | uuid | FK | cell ganadora (1 por sprint) |

### coder_roses
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | |
| coder_id | uuid | FK | |
| rose_id | uuid | FK | M:N coder ↔ rose |

### prizes *(diferible a v2)*
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | |
| name | string | | |
| cost_in_roses | int | | |
| active | bool | | |

### prize_redemptions *(diferible a v2)*
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | |
| coder_id | uuid | FK | |
| prize_id | uuid | FK | |
| roses_spent | int | | |
| date | timestamp | | |

### github_links
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | |
| project_id | uuid | FK | |
| url | string | | URL de org/repo pegada por el TL |
| added_by_user_id | uuid | FK | |

---

## Notificaciones

### notifications
| Columna | Tipo | Clave | Notas |
|---|---|---|---|
| id | uuid | PK | |
| user_id | uuid | FK | destinatario |
| type | string | | `rotation_published \| rose_awarded \| evaluation_pending \| ceremony_scheduled \| sprint_status` |
| title | string | | |
| body | string | | |
| url | string | | *nullable* — deep-link en la app |
| read_at | timestamp | | *nullable* — lectura in-app |
| email_sent_at | timestamp | | *nullable* — envío de email |
| created_at | timestamp | | |
