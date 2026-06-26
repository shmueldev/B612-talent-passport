# Modelo de datos — B612

**Audiencia:** Equipo de desarrollo.
**Estado:** Borrador para iterar. **Los campos son indicativos y van a cambiar durante la semana**; lo
estable de este documento son las **entidades y sus relaciones**, no los atributos finales.
**Convención:** nombres de tablas y columnas **en inglés**; el doc se redacta en español.

> Propósito de fondo del sistema: **generar data de empleabilidad** sobre cada coder. Por eso la
> granularidad y calidad de las tablas de evaluación es un requisito core, no un adorno.

---

## Diagrama Entidad-Relación

![ERD de B612](./data-model.png)

> Fuente editable en [`data-model.mmd`](./data-model.mmd). Regenerar imagen:
> `npx -y @mermaid-js/mermaid-cli -i docs/data-model.mmd -o docs/data-model.png -b white -s 2`

```mermaid
erDiagram
    USERS ||--o| CODERS : "is a (1:1)"
    USERS ||--o{ CLAN_TL : "is TL in"
    CLANS ||--o{ CLAN_TL : "has TLs"

    CAMPUSES ||--o{ USERS : has
    CAMPUSES ||--o{ COHORTS : hosts
    COHORTS  ||--o{ CLANS : groups
    CLANS    ||--o{ CELLS : contains
    COHORTS  ||--o{ CODERS : enrolls
    CLANS    ||--o{ CODERS : organizes

    CLANS    ||--o{ SPRINTS : schedules
    SPRINTS  ||--o{ CELL_ASSIGNMENTS : rotates
    CELLS    ||--o{ CELL_ASSIGNMENTS : receives
    CODERS   ||--o{ CELL_ASSIGNMENTS : "assigned to"

    SPRINTS  ||--o{ PROJECTS : contains
    CELLS    ||--o{ PROJECTS : develops
    PROJECTS ||--|| BACKLOGS : has
    PROJECTS ||--|| BOARDS : has
    BACKLOGS ||--o{ USER_STORIES : contains
    BOARDS   ||--o{ USER_STORIES : displays
    CODERS   ||--o{ USER_STORIES : "responsible for"

    PROJECTS ||--o{ CEREMONIES : has
    PROJECTS ||--o{ GITHUB_LINKS : links

    PROJECTS ||--o{ EVALUATIONS : "evaluated (review)"
    USERS    ||--o{ EVALUATIONS : evaluator
    USERS    ||--o{ EVALUATIONS : "evaluated (retro)"
    EVALUATIONS ||--o{ EVALUATION_SCORES : details
    EVALUATION_CRITERIA ||--o{ EVALUATION_SCORES : measures

    SPRINTS ||--o{ ROSES : awards
    CELLS   ||--o{ ROSES : "wins (1 per sprint)"
    ROSES   ||--o{ CODER_ROSES : "distributed to"
    CODERS  ||--o{ CODER_ROSES : accumulates
    CODERS  ||--o{ PRIZE_REDEMPTIONS : makes
    PRIZES  ||--o{ PRIZE_REDEMPTIONS : "redeemed as (future)"

    USERS   ||--o{ NOTIFICATIONS : receives
    USERS   ||--o{ REFRESH_TOKENS : has
```

---

## Patrones de diseño (glosario)

Vocabulario que se usa en el resto del documento. Si entiendes esto, entiendes por qué el modelo
tiene la forma que tiene.

### STI — Single Table Inheritance (herencia en una sola tabla)
Varios "tipos" de entidad viven en **una sola tabla**, y una **columna discriminadora** indica el tipo
de cada fila. Aquí: **`users`** con la columna **`role`** (`admin | tl | coder`). Login, autenticación
y "lista de personas" son triviales (una tabla). El riesgo (columnas vacías por tipo) se evita porque
los datos específicos se sacan a extensiones — ver CTI.

### CTI — Class Table Inheritance (herencia con tabla por clase)
Cada subtipo tiene **su propia tabla 1:1** con la fila base, solo con sus campos propios. Aquí:
**`coders`**, cuya PK `user_id` es a la vez FK a `users.id` → garantiza el 1:1. Un coder = una fila de
`users` con `role='coder'` extendida con datos de estudiante (cohorte, clan, rosas…).

### El híbrido STI + CTI ("extensión solo donde aporta")
B612 **no** crea una tabla por cada rol; aplica CTI **solo donde agrega valor**:
- **coder** → tiene extensión (`coders`) porque acumula data propia.
- **tl** → **sin tabla propia**: es `users.role='tl'`; lo suyo (tipo y clanes) es **M:N** y vive en
  `clan_tl`, no en una tabla `tls`.
- **admin** → sin datos propios, se queda en `users`.

Resultado: la simplicidad de STI para identidad/login + la limpieza de CTI donde de verdad hay
atributos extra, sin tablas vacías.

### FK excluyentes ("exclusive arc")
Una fila puede apuntar a **uno de varios destinos posibles**, pero solo a uno. Aquí: **`evaluations`**
tiene `project_id` y `user_id`, ambos *nullable*; **exactamente uno** va lleno según `ceremony_type`
(review→project, retrospective→coder). Reemplaza al viejo par polimórfico `subject_type`/`subject_id`
con **FK reales** + un CHECK de exclusión. La integridad la garantizan el CHECK y la capa de aplicación.

### Tabla de unión M:N
Relaciones muchos-a-muchos materializadas en su propia tabla: **`clan_tl`** (TLs ↔ clanes),
**`coder_roses`** (coders ↔ rosas), **`prize_redemptions`** (coders ↔ premios).

### Catálogo configurable (data, no columnas)
Conjuntos de valores que cambian sin tocar el esquema viven como **filas**, no como columnas:
**`evaluation_criteria`** (criterios por `scope`) y **`prizes`**. Así se agregan/quitan criterios sin
migraciones.

### Enums como `string` (en vez de tablas de lookup)
Conjuntos pequeños y estables (`role`, `tl_type`, `kanban_status`, `ceremony_type`, `role_in_cell`,
`status`…) se modelan como **enum/string**, no como tablas. Fue la reducción que llevó de 29 → menos
tablas. Los valores válidos se documentan en cada columna.

### Auth: JWT stateless + refresh persistido
El **access token no se guarda en DB**: es stateless, se valida por **firma**. Solo el **refresh** vive
en **`refresh_tokens`** (siempre **hasheado**, 1:N con el usuario) para poder **revocar** (`revoked_at`)
y **rotar** (`replaced_by`). Detalle del flujo en [`tech-design.md`](./tech-design.md).

---

## Entidades por contexto (24)

### Personas e identidad (3)
Modelo híbrido **STI + CTI**: una identidad común con discriminador, más extensión solo donde aporta.
- **users** — identidad/login de todos (coder, TL, admin), con `role` enum (`admin|tl|coder`) como
  discriminador. **Atado a un `campus`** (`campus_id`): es la **única fuente de verdad del campus** de
  la persona, válida para los tres roles (admin/TL no están dentro de una cohorte).
- **coders** — extensión 1:1 de `users` para estudiantes; pertenece a una **cohorte** (`cohort_id`,
  matrícula) y a un **clan** (`clan_id`, *nullable* hasta que se organiza en clan). **No** lleva
  `campus_id`: su campus se deriva de `users.campus_id`. Existe porque el coder acumula data propia
  (perfil de empleabilidad, rosas).
- **clan_tl** — asignación M:N de TLs a clanes, con `tl_type` enum (`technical|english|life_skills`).
  Un TL **no tiene tabla propia**: es `users.role = tl`; su tipo y alcance viven aquí. `life_skills` no
  evalúa, es consumidor de data agregada.

### Autenticación (1)
- **refresh_tokens** — sesiones del usuario (1:N: un user puede tener varias activas). Guarda el
  **hash** del refresh (nunca en texto plano), su `expires_at`, `revoked_at` (logout/revocación) y
  `replaced_by` para la **rotación**. El **access token es stateless y NO se persiste**: se valida por
  firma. Solo el refresh vive en DB, para poder revocarlo.

### Organización (jerarquía `campus → cohort → clan → cell`) (4)
- **campuses** (*Sede*) — Medellín, Barranquilla. Raíz (se descartó `academia`). Agrupa directamente
  a los `users` (`CAMPUSES ||--o{ USERS`) además de a las cohortes.
- **cohorts**, **clans**, **cells** — cada cell trabaja con 4 coders (1 leader + 3 rotators),
  materializados por sprint en `cell_assignments`.

### Sprint y rotación (2)
- **sprints** — **anclados al `clan`** (cada clan corre su propio calendario).
- **cell_assignments** — **la rotación**. Asigna cada coder a una cell por sprint con `role_in_cell`
  enum (leader|rotator) y `status` (suggested|confirmed). Resuelve rotación de los 3 y cambio
  excepcional de leader entre sprints, con historia.

### Trabajo (Scrum) (4)
- **projects** — normalmente 1 por (cell, sprint), raramente más. Es la instancia de trabajo de una cell
  en un sprint (de aquí cuelgan board, backlog y ceremonias).
- **backlogs** — 1:1 con project; lista las historias.
- **boards** — 1:1 con project; tablero Kanban donde se muestran las historias por columna.
- **user_stories** — `as_a / i_want / so_that`; `kanban_status` (`todo|in_progress|review|done`).
  Mínimo obligatorio; `estimate` y `priority` opcionales.

### Ceremonias (1)
- **ceremonies** — **una sola tabla** por project con `ceremony_type` enum (`planning|review|
  retrospective`); las tres comparten estructura. La review es el marco de la evaluación de project;
  la retro, el de las evaluaciones entre coders. `evaluations.ceremony_type` (review|retrospective)
  sigue referenciando el tipo por enum, no por FK.

### Evaluación — unificada (3)
- **evaluation_criteria** — **catálogo configurable** por `scope` (project|person). Criterios aún por
  definir → son data, no columnas.
- **evaluations** — **una sola tabla** para los dos tipos de evaluación, con dos FK de sujeto
  **excluyentes** en vez de columna polimórfica:
  - `ceremony_type` (review|retrospective) + `project_id` (FK nullable, sujeto cuando review) +
    `user_id` (FK nullable, coder evaluado cuando retro). Exactamente uno de los dos va lleno.
  - Evaluación de **project** (review): `weight` por evaluador (TL technical/english pesan).
  - Evaluación **entre coders** (retro): `eval_type` (peer|self), todos-con-todos + autoevaluación.
- **evaluation_scores** — un score por criterio por evaluación (filas, no columnas). El detalle es
  individual pero **solo se expone agregado**; el evaluador nunca se muestra (anónimo incluso para staff).

### Gamificación e integración (5)
- **roses** — La Rosa a la cell ganadora del sprint; **decisión manual del TL**. La Rosa pertenece al
  coder (vía `coder_roses`); **no** se modela el `user` que la otorga (sin relación `users → roses`).
- **coder_roses** — M:N coder↔rose: cada coder **acumula** sus Roses.
- **prizes** — catálogo de premios canjeables. *(Diferible a v2.)*
- **prize_redemptions** — canje de Roses por premio. *(Diferible a v2.)*
- **github_links** — URL de org/repo que el TL pega manualmente, por project.

### Notificaciones (1)
- **notifications** — una fila por notificación y destinatario (`user_id`), con **entrega dual
  in-app + email**: `read_at` rastrea la lectura in-app y `email_sent_at` el envío del correo.
  Columna `url` literal (nullable) para el deep-link en la app. El envío real por Gmail es lógica
  de aplicación (worker/SMTP), no del modelo.

---

## Invariantes (reglas de negocio del modelo)
- **cell_assignments:** un coder en **una sola cell por sprint**; por (sprint, cell) exactamente
  **1 leader + 3 rotators**.
- **Rotación justa:** un rotator no debería repetir cell/leader en sprints consecutivos → responsabilidad
  del **algoritmo de rotación** (riesgo de producto #1), no un constraint de la DB.
- **evaluations:** `project_id` y `user_id` son **FK reales excluyentes** — exactamente uno no-nulo,
  alineado con `ceremony_type` (review→`project_id`, retrospective→`user_id`). La exclusión se fuerza
  con un CHECK + la capa de aplicación.
- **coder_roses:** al otorgar una Rose a una cell, se reparte a cada coder asignado a esa cell en ese
  sprint (vía `cell_assignments`).
- **ceremonies:** UNIQUE (`project_id`, `ceremony_type`) → un project tiene como máximo una ceremonia
  de cada tipo (lo que antes garantizaban las relaciones 1:1 con `plannings`/`reviews`/`retrospectives`).
- **coders / campus:** el campus de un coder **no se duplica** — vive solo en `users.campus_id`.
  `coder.cohort` y `coder.clan` (si está asignado) deben pertenecer al **mismo campus** que
  `users.campus_id`. Validación en la capa de aplicación.
- **coders / clan:** cuando `coders.clan_id` no es null, debe cumplirse `clan.cohort_id ==
  coder.cohort_id` (el clan vive dentro de la cohorte del coder).
- **auth:** el **access token no se persiste** (stateless, se valida por firma). Solo el **refresh**
  vive en `refresh_tokens` y siempre **hasheado**; revocar = `revoked_at`; rotar = emitir uno nuevo y
  encadenar con `replaced_by`.

---

## Reducción aplicada (de 29 → 24 tablas)
- Personas: `roles` + `user_roles` + `tl_types` → **enum** en `users`/`cell_assignments`/`clan_tl` (−3).
- Evaluación: `project_evaluations` + `peer_evaluations` (+ sus scores) → `evaluations` +
  `evaluation_scores` (−2).
- Ceremonias: `plannings` + `reviews` + `retrospectives` → `ceremonies` con enum `ceremony_type` (−2).
- Se **mantienen** `backlogs` y `boards` como entidades (decisión de negocio).
- Se **incorpora** `notifications` al modelo (entrega in-app + email) (+1).
- Se **incorpora** `refresh_tokens` (sesiones JWT, revocación/rotación) (+1).

## Diferible para v1 (diseñar ahora, migrar en v2)
`prizes`, `prize_redemptions` (canje = v2), y `coder_roses`/`github_links` según entre o no el perfil
público en v1. El **diseño** está completo; las tablas físicas se crean por fases con migraciones, no
todas en v1.

## Fuera del alcance modelado
Comentarios/labels de historias, `audit_log`, columnas de board configurables, y métricas de
**inglés** si Riwi lo reactiva.
