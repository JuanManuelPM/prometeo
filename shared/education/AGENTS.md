# Shared Education UI · Code ownership

`portal/v1/` and `planner/v1/` are the shared cross-student UI owners. Change them in place only for compatible fixes, preserving every consuming view. For breaking changes create `v2` with explicit migrators and a tested rollout.

Data is outside view code:
- `educacion/portal-config.json`: public portal capabilities.
- `educacion/planificador/config.json`: Spanish text and initial unconfirmed academic plan.
- `educacion/materiales/catalogo.json`: reusable public study material identifiers, source, version and links.
- `shared/education/sports/v1/teams.json`: football logos and sources, not scraped inside UI.
- `shared/education/sports/v1/estudiantes-2026.json`: dated static factual snapshot; never label "live" without a verified adapter.

No PII, photos, school logins, passwords, money balances or private answers may enter this public repo. No duplicated per-student HTML, per-team CSS or hardcoded specific player names in shared components.

Auth-local uses PBKDF2 + AES-GCM and an encrypted local vault per profile. It is NOT an online identity provider. Do not add cross-account teacher authorization without a backend with RLS.

Preserve the current planificador at `/educacion/planificador/` and respect `prometeo.educacion.planificador.v1` localStorage snapshots. Use compare-and-swap SHA GitHub writes, source readback and real served checks.
