# ALUMNOS · Entry point for every future AI working on Education
*Owner:* Education. *Manifest:* `educacion/manifest.json`.

## Mandatory reading
1. `/AGENTS.md` and Prometeo Global Agent Constitution.
2. `educacion/manifest.json` (served vs unknown capabilities) and `educacion/ACCESOS.md` (preconfigured credential and local-security limitations).
3. `educacion/planificador/BLUEPRINT_V2.md` and `educacion/planificador/README.md`.
4. `shared/education/AGENTS.md`, then exact module being edited.
5. For academic content, inspect private `JuanManuelPM/prometeo-education` before duplicating exercises or leaking student data.
6. Read publication EPOCH, ownership and exact blob before a write; maintain append-only evidence/receipts.

## Invariants
- One public URL for all users: `/educacion/`. Existing `/educacion/planificador/` stays operational.
- Shared UI only: `shared/education/portal/v1/`. Students are data, NOT duplicated pages.
- Sport teams, results, school subjects and exercises are data JSON, with provenance, stable IDs and snapshot dates. Club currently: Estudiantes de La Plata, NOT River or Estudiantes de Río Cuarto.
- Public static HTML cannot securely authenticate for cross-device usage. Currently local encrypted profiles only; do not claim a server login, RLS, shared access or cloud backups.
- Never publish teacher finances, raw school materials, personal photos, password credentials or private student documents. The selfie supplied in chat is not on the public repo.
- Preserve legacy localStorage planner data. Do not move it into a new store without an opt-in reversible migration.
- Keep teacher financial amounts as integer cents and separate lessons, payments and adjustments.
- Never silently rewrite, flatten or delete legacy `jose-study` and `prometeo-education` content.
- Before claiming QA, test a real public browser, account encryption, profile isolation, import/export, 360px+ desktop, finance math and served bytes.

## Next safe migration
Audit real Auth backend and RLS before allowing private multi-device teacher/student synchronization. A connected Supabase project existed but DB schema reads timed out on 2026-11-29; no new auth database was created. Public login must remain explicitly local until secure storage and account ownership are verified.

## Photo
A selfie was supplied in the chat but has NOT been published; photo upload in the student's browser asks for authorization and encrypts the reduced image locally. Public sharing requires consent appropriate to everyone pictured.
