# Diseño Técnico — B612

**Audiencia:** Equipo de desarrollo.
**Estado:** Borrador para revisión.
**Versión del documento:** (12-05-206) 1.0 (Doc inicial)

---

## 1. Stack

| Capa          | Tecnología               | Justificación                                                                                          |
| ------------- | ------------------------ | ------------------------------------------------------------------------------------------------------ |
| Backend       | ASP.NET Core 8 (Web API) | Default del equipo, alineado con crecimiento profesional. Buen soporte para DDD y arquitectura limpia. |
| ORM           | EF Core 8                | Migraciones versionadas, integración nativa con Postgres, LINQ tipado.                                 |
| Validación    | FluentValidation         | Validación expresiva en límites de aplicación.                                                         |
| Frontend      | React 18 + Vite          | Decisión explícita del usuario. Vite por velocidad de build en dev.                                    |
| UI            | Tailwind CSS + shadcn/ui | Componentes accesibles, theming consistente con metáfora El Principito.                                |
| Base de datos | PostgreSQL               |
| Auth          | JWT (access + refresh)   | Estándar para SPA + API.                                                                               |
| Hosting       | VPS                      |
| CI/CD         | GitHub Actions           |

## 2. Persistencia

El modelo de datos (diagrama Entidad-Relación, entidades, relaciones e invariantes) vive en
[`data-model.md`](./data-model.md). El detalle columna a columna está en
[`data-dictionary.md`](./data-dictionary.md).

## 3. Autenticación (JWT access + refresh)

- **Access token:** JWT corto (ej. 15 min), **stateless** — se valida por **firma**, no se persiste ni
  se consulta en DB en cada request. Lleva los claims (`user_id`, `role`, `campus_id`).
- **Refresh token:** largo (ej. 7–30 días). Su **hash** se guarda en `refresh_tokens` (1:N con el
  usuario → varias sesiones/dispositivos). Nunca se guarda en texto plano.

**Flujo:**
1. **Login** → valida credenciales, emite access + refresh, guarda el hash del refresh.
2. **Request normal** → access en `Authorization: Bearer`; el servidor lo valida por firma.
3. **Access expira (401)** → el cliente llama `POST /auth/refresh` con el refresh.
4. **Refresh** → el servidor verifica el refresh contra `refresh_tokens` (existe, no revocado, no
   expirado) y emite un access nuevo. Sin re-login.
5. **Logout / revocación** → marca `revoked_at`.

**Buenas prácticas:**
- Refresh en cookie **`httpOnly` + `Secure` + `SameSite`**; access en memoria. Evitar `localStorage`.
- **Rotación:** en cada `/refresh` se emite un refresh nuevo y se encadena el anterior con
  `replaced_by`; reutilizar uno ya rotado se trata como robo → revocar la cadena.
