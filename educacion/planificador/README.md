# ALUMNOS · Planificador académico v1

> **Portal V2 publicado (29-11-2026):** [ALUMNOS · Acceso universal](https://juanmanuelpm.github.io/prometeo/educacion/) y [manifest de estado](../manifest.json). El portal ya tiene perfiles cifrados **locales**, panel alumno/Estudiantes y panel docente local. **No tiene login ni sincronización entre dispositivos, ni backend privado de cobros.** La selfie suministrada no fue subida a GitHub. Leer [BLUEPRINT_V2.md](BLUEPRINT_V2.md) y [AGENTS.md](AGENTS.md) para evolucionar sin rehacer ni perder esta página.

## Publicación y propiedad
- **URL:** https://juanmanuelpm.github.io/prometeo/educacion/planificador/
- **Área:** Educación, en PROMETEO. Producto autónomo, compatible con las bibliotecas de estudio.
- **Fuente pública de interfaz (única):** `shared/education/planner/v1/planner.css`, `planner.js`.
- **Motor local de datos:** `shared/education/planner/v1/store.js`, contrato `schema.json`.
- **Entrada pública:** `educacion/planificador/index.html`.
- **Textos y ejemplo académico editables sin reconstruir la UI:** `educacion/planificador/config.json`.

## Separación y reutilización
Un alumno no tiene HTML ni CSS propio. La misma página renderiza todos los alumnos que se creen desde el selector. Un cambio de UI se realiza una sola vez en `shared/education/planner/v1/`.

El programa público contiene únicamente una **propuesta académica genérica**, sin información privada: siete materias y actividades sugeridas, pendientes de verificación por los profesores. `config.json` es una plantilla inicial; cambiarla no sobrescribe planes que alguien ya editó en su navegador.

Para ampliar el material de un alumno existente, editar el plan en la página o importarlo desde un JSON previamente exportado. Las fichas de temas incluyen estado de verificación y enlace HTTPS al material.

## Privacidad y alcance real
- La página se sirve públicamente mediante GitHub Pages.
- Las agendas y los nombres introducidos por personas que usan la página se almacenan en **localStorage del navegador**, no en GitHub.
- La página no tiene sistema de cuentas, servidor de alumnos ni sincronización entre dispositivos. **No** debe presentarse como un portal privado multiusuario.
- Se permite exportar/importar un JSON de respaldo. Ese JSON contiene datos académicos individuales: conservarlo de forma privada, no subirlo al repositorio público.
- Para una futura sincronización segura, incorporar un adaptador autenticado y permisos en un backend, conservando `schema.json` y la misma UI.
- La integración de ManageBac no está implementada; enlaces a material se introducen manualmente.

## Relación con el proyecto educativo privado
`JuanManuelPM/prometeo-education` continúa siendo propietario de sus contenidos académicos y fichas privadas. No se copió ni publicó `students/*`. Su `schemas/schedule.schema.json` corresponde a horarios; el planificador usa deliberadamente el contrato independiente `prometeo-study-planner/v1` para sesiones de estudio.

## Primer uso
La plantilla crea una instancia local «Alumno 1» con siete materias y 14 sesiones **propuestas**, fechadas para la semana actual o la próxima si es domingo. No son evaluaciones confirmadas. Al agregar otro alumno se crea un registro vacío. La vista permite:
- navegar por semanas y días;
- crear, editar, marcar o eliminar actividades;
- crear y editar materias y temas;
- indicar si cada tema fue confirmado y asociarle un enlace;
- agregar, cambiar o eliminar alumnos;
- exportar/importar el conjunto de planes en JSON.

## Evolución
Si las modificaciones son compatibles, actualizar `v1` y verificar navegadores. Para cambios incompatibles, introducir `v2` y migrar intencionalmente consumidores; nunca modificar sin control los documentos locales.
Publicación GitHub Pages: rama `gh-pages`, carpeta `educacion/planificador/`.
