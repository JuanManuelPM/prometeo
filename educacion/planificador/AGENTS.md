# ALUMNOS · Instrucciones locales para IA y colaboradores

Extiende las reglas de `/AGENTS.md` de este repositorio y la constitución de PROMETEO. No las sustituye.

## Lectura obligatoria ANTES de editar Educación
1. `educacion/planificador/BLUEPRINT_V2.md` (especificación evolutiva vigente, estado PLAN).
2. `educacion/planificador/README.md` (sistema publicado actual, limitaciones localStorage, propiedad y rutas).
3. `educacion/planificador/index.html` + `config.json`.
4. `shared/education/planner/v1/planner.css`, `planner.js`, `store.js`, `schema.json`.
5. Para reutilización académica: `JuanManuelPM/prometeo-education` privado y `JuanManuelPM/jose-study` para evidencia histórica; jamás usar datos viejos como actualidad.
6. Si toca credenciales o cobros: auditar Supabase real, permisos, RLS y Storage antes de escribir.

## Reglas no negociables
- Cambiar una sola interfaz compartida. Nunca crear un HTML por alumno ni duplicar CSS/JS por curso.
- Mantener la página existente `/educacion/planificador/`; nueva URL universal puede convivir con ella.
- Datos, textos, estudiantes, equipos, jugadores, materias y ejercicios van en contratos/archivos de datos, no hardcodeados en renderizadores.
- Separar identidad de alumno, matrícula, plan, tareas, biblioteca maestra, deporte y facturación docente.
- Datos personales, cobros, claves, fotos privadas, respuestas reservadas y documentos de alumnos NO en repositorio público ni en `localStorage` compartido como si eso fuese seguridad.
- HTML estático no autentica ni autoriza: zona privada requiere backend Auth+RLS probado.
- Escudos oficiales o de fuente con permisos y fichas de procedencia; Estudiantes de **La Plata** es preferencia actual del alumno, no River.
- Datos deportivos siempre con torneo, fecha, fuente, último refresco y estado de confiabilidad. No inventar partidos ni fechas.
- Conservar `prometeo.educacion.planificador.v1` y export/import; migración reversible y test de compatibilidad.
- Mismo diseño editorial mínimo: sin topbar/bottombar/sidebar permanente; contraste y controles táctiles adecuados.
- La imagen futura del docente/alumno exige permiso adecuado antes de hacerla pública; no se sube automáticamente a GitHub.
- Guardar contratos, migraciones, tests, README y fuentes con cada capacidad nueva. Distinguir plan/candidato/verificado/servido.

## Hecho no implementado
`BLUEPRINT_V2.md` se ejecutó parcialmente tras recibir `.` + selfie. Portal real `educacion/index.html` publicado, módulo Estudiantes público y panel docente **solo local cifrado**. No hay autenticación cloud, RLS, sincronización ni cuentas entre dispositivos. Consultar `../manifest.json` para estado probado. No anunciar login multi-dispositivo hasta implementar y probar backend seguro.
