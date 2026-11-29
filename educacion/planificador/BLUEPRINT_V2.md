# ALUMNOS · Arquitectura de evolución v2 (candidato autorizado para la próxima implementación)

**Fecha de especificación:** 2026-11-29
**Estado:** IMPLEMENTACIÓN PARCIAL · portal y paneles locales publicados el 29-11-2026. Auth en nube y sincronización siguen BLOQUEADOS por inspección DB fallida; consultar `educacion/manifest.json` para distinguir SERVED de FUTURO.
**Propietario:** área Educación de PROMETEO.
**Frontend servido actual:** `https://juanmanuelpm.github.io/prometeo/educacion/planificador/`
**Repositorio de publicación:** `JuanManuelPM/prometeo`, rama `gh-pages`.
**Código compartido servido:** `shared/education/planner/v1/` (preservar).
**Datos académicos privados previos:** `JuanManuelPM/prometeo-education` (no publicar).
**Próxima activación humana:** instrucción explícita de implementar; puede ser un mensaje "." más foto adjunta en el mismo chat.

## 0. Principios de continuidad obligatorios

Esta es una ampliación del planificador existente, no una página de reemplazo. Conservar funcionando:
- calendario semana/día, navegación, materias y temas desplegables;
- edición de sesiones, duración, estado completado;
- múltiples alumnos, documentos locales y JSON export/import;
- `localStorage` legado `prometeo.educacion.planificador.v1` sin pérdida, con importación reversible/migración validada;
- app sin barras de navegación superior/inferior, sin paneles innecesarios, tipografía grande, fondo cálido;
- fuente única de UI para TODOS los alumnos, NO duplicar CSS/JS por nombre;
- datos, textos, clubes, partidos y consignas fuera del código de presentación;
- biblioteca educativa privada `prometeo-education` como fuente, sin mover/copiar sin prueba.

Antes de tocar archivos: leer `AGENTS.md` raíz, Constitución global, `educacion/planificador/AGENTS.md`, este blueprint, `README.md`, rutas actuales en `gh-pages`, estado EPOCH/owner, verificar colisiones. Aplicar cambios con versión y QA. Un documento de diseño no es despliegue.

## 1. Pantallas y jerarquía editorial

### 1.1 Entrada pública única
URL que el docente comparte con todos: `/educacion/`, con entrada visual de dos campos ("Usuario" y "Contraseña"), sin barras y sin menús. Cabecera visual ALUMNOS muy discreta. El nombre visible de alumno puede repetirse; la cuenta debe tener un identificador privado único. Si se ofrece alias de acceso repetido, la pareja de credenciales debe resolver inequívocamente en servidor, nunca en JS público. Propuesta de alias humanos: `jose` y `profe`, sujetos a disponibilidad real.

**No confundir pantalla de login con seguridad.** El HTML estático es público. Nunca poner contraseñas, hashes, correos, claves secretas, tokens privilegiados, balances, listados de estudiantes ni rutas protegidas en el repositorio público o bundles JS.

### 1.2 Inicio del alumno
Prioridad 1: trabajo académico de hoy y siguiente examen. Prioridad 2: estado de materias pendientes y material para estudiar. Prioridad 3: agenda semana y clases futuras. Prioridad 4: módulo deportivo Estudiantes (sin competir visualmente con la tarea escolar). Foto docente-alumno solo como detalle discreto si ambos autorizaron su publicación; nunca como portada gigante.

Composición responsive: margen generoso; nada de barra superior/inferior/sidebar; título editorial con nombre corto; actividad principal; lista de materias colapsables; pequeño bloque de Estudiantes con partido próximo verificado; información adicional solo al desplegar. Los accesos de edición para docente no aparecen al alumno.

### 1.3 Estudiantes de La Plata
Club canónico = **Club Estudiantes de La Plata**, nunca River Plate ni Estudiantes de Río Cuarto.
- Escudo auténtico en el módulo deportivo, de recurso con licencia/autoría verificada.
- Partido más próximo confirmado: rival + escudos local/visitante, fecha/hora local, torneo, estadio si conocido.
- Acción desplegable `Próximos partidos` (lista 3-5), `Últimos resultados` (3-5), `Posiciones` (zona y torneo correctos), `Historial frente al rival` si fuente cubre; también puede incluir equipo y plantel en segundo nivel, NO en el inicio.
- Logos rivales por `teamId` estable, `teams.json` como catálogo, URL/licencia/fuente, no archivos hardcodeados por rival ni escudos inventados; fallback monograma si no existe asset autorizado.
- No confundir tabla zonal, tabla anual, promedios ni torneos diferentes. Presentar su denominación y temporada exacta.
- Estudiantes en blanco/rojo como único acento localizado, no convertir toda la app en banner futbolero.
- Reacción divertida pequeña/contextual solo al revelar resultado, nunca bloquea la agenda.
- Sin fixtures, posiciones o planteles de ejemplo haciéndose pasar por datos reales.

**Fuentes preferidas:** LPF/AFA oficiales para resultados, fixtures y tablas; imagen SVG verificable Wikimedia Commons o fuente/permiso oficial para insignias. TheSportsDB puede aportar datos, pero límites del plan gratuito no permiten asumir cobertura de todos los partidos. Registrar fuente y fetchedAt. Preferir adaptador que normalice `teamId`, `competitionId`, `season`, `status`, `homeTeamId`, `awayTeamId`, `kickoffISO`, `score`, `source`, `verifiedAt`. Si datos incompletos/caídos, mostrar "Sin datos confirmados" y "Última verificación", no fabricar resultados. Actualizar un JSON de cache deportiva independiente; no acoplar fetch directamente a componentes UI.

**Hallazgo histórico verificado:** `JuanManuelPM/jose-study/index.html` R13 tenía `river` CSS y un objeto deportivo fijo con resultados, fixture, plantel y tabla; `JuanManuelPM/prometeo-education/students/jose/schedule.json` contiene evento `river-aug30`. Ese legado no debe importarse como interés actual del alumno ni presentarse como actualidad. Conservarlo como evidencia histórica hasta migración validada, quitarlo solo del nuevo perfil.

### 1.4 Espacio docente privado
Tras autenticación y autorización real, la misma interfaz editorial, con vista de:
- próximas clases: fecha, hora, alumno, asignatura, estado (programada, realizada, cancelada, reprogramada);
- número de clases dadas, cobradas, pendientes y canceladas, por rango temporal;
- deuda por familia/responsable y por alumno, en monto y moneda; sesiones no facturadas, pagos parciales, adelantos, descuentos y ajustes registrados por separado;
- "qué falta cobrar" arriba; agenda docente y cobros sin mezclarse con contenidos de José;
- registro de movimientos auditables con identificador, fecha, referencia al alumno/familia y importe entero en centavos; nunca calcular saldos solo con un `paid=true` ni usar floats para dinero;
- enlace a material a preparar para la siguiente clase, tema cubierto, próxima tarea.

Finanzas, información familiar y notas privadas SOLO en backend privado autorizado; nunca en JSON servido por Pages, localStorage compartido del navegador ni mensajes públicos.

## 2. Autenticación real y límites
Usar backend con Auth y permisos por usuario: Supabase Auth + RLS es candidato fuerte y existe una conexión Supabase con proyecto activo de PROMETEO; **NO asumir que su esquema actual está disponible, dedicado o es seguro para nuevos datos**. Antes de reutilizarlo, auditar tablas, políticas, funciones, permisos y costes; no alterar otras funciones. La inspección de tablas previa tuvo un timeout, así que no está verificada. Alternativa: proyecto aislado de educación con secretos solo en entorno seguro.

Roles canónicos: `teacher` y `student`; alumno solo lee lo suyo y material compartido; docente gestiona alumnos y su facturación. Si se habilita `guardian`, requiere controles nuevos explícitos. `displayName` puede repetirse; `authUserId` no. El alias visible no es autoridad: el servidor asocia identidad/rol por sesión válida. Políticas RLS para cada tabla, pruebas de aislamiento entre dos alumnos, acceso denegado a finanzas por alumno, funciones privadas sin `service_role` cliente. Secretos/contraseñas se crean en flujo privado: NO dejar una "clave final" en este documento ni en el chat ni hardcodearla en frontend. Nunca utilizar login ficticio para simular protección de datos sensibles.

Migración `localStorage` v1: visualizar y exportar primero, importar/sincronizar con asignación de usuario docente únicamente cuando sea seguro; no sobreescribir silenciosamente planes en otros dispositivos.

## 3. Biblioteca académica permanente

Mantener fuentes educativas por nivel lógico, sin clonar HTML por alumno:
- materia/currículum/unidad/tema como taxonomía;
- materiales maestros (`materialId`, `version`, `format`, `subjectId`, `topicIds`, `difficulty`, `curriculum`, `source`, `licence`, `visibility`, `createdAt`, `updatedAt`);
- `exercise-set` con consignas, métodos de corrección y clave privada para el docente;
- `assignment` enlaza un material maestro versionado a uno o varios alumnos + entrega y progreso individual;
- PDFs, imágenes, documentos y audios como recursos referenciados, no contenido embebido repetido por alumno;
- reutilizar, por ejemplo, las prácticas Index Laws, Simultaneous Equations, Factorization, Quadratic Equations de José con nueva asignación para otros alumnos, sin perder cambios de versiones pasadas;
- importaciones ManageBac con atribución y alcance de permisos, sólo después de verificar el temario real.

Conservar el motor local `prometeo-education`, sus contratos y componentes compartidos; el nuevo módulo se integra por adaptadores. Material compartible sin información personal puede publicarse cuando derechos lo permiten, pero originales escolares, respuestas privadas y entregas permanecen privados.

## 4. Distribución de código prevista (sin crear aún)
```text
prometeo (gh-pages, frontend público)
├─ educacion/
│  ├─ index.html                         # portal de acceso
│  └─ planificador/                     # URL existente, preservar
│     ├─ index.html
│     ├─ config.json
│     ├─ README.md
│     ├─ AGENTS.md
│     └─ BLUEPRINT_V2.md
└─ shared/education/
   ├─ planner/v1/{planner.css,planner.js,store.js,schema.json}
   ├─ shell/v1/{shell.css,shell.js}      # UI común, si realmente sirve a varios módulos
   ├─ auth/v1/{client.js,session.js}    # sin secretos; backend valida
   └─ sports/v1/{sports.js,teams.json,adapter.js,cache.json}

prometeo-education (privado)
├─ content/subjects/                    # biblioteca canónica
├─ schemas/                             # contratos para cursos, tareas
├─ students/<id>/                       # sin trasladar a GitHub público
├─ teacher-private/                     # claves de corrección autorizadas
└─ migrations/                          # nuevas migraciones versionadas, si aplica

Backend autenticado (por definir tras auditar)
├─ profiles, enrollments, sessions, assignments
├─ families, invoice_lines, payments, adjustments
└─ private-storage + RLS + verified migration
```

No son carpetas autorizadas para escritura arbitraria. Crear solo las requeridas por implementación comprobada; versionar y documentar referencias entre ellas.

## 5. Fotografía docente-alumno
Imagen será suministrada en próximo mensaje. No hay archivo todavía. No publicarla automáticamente: confirmar permiso de la persona fotografiada y, si es menor, consentimiento aplicable del responsable. Si no está autorizado para visibilidad pública, mantener en almacenamiento privado accesible solo a cuentas correspondientes; nunca en `gh-pages`. Visual: pequeña imagen 3:2 junto a identidad del alumno o al final del bloque académico, bordes suaves, sin marco decorativo y nunca interferir con ejercicios.

## 6. QA y criterios de aceptación
- Una URL universal; login real con separación teacher/student y bloqueo de rutas/datos, no solo ocultar HTML.
- Alumno José ve Estudiantes de La Plata, no River, sin fixtures inventados ni planteles pasados presentados como actuales.
- Escudos correctos de rivales y ausencia segura de assets faltantes.
- Dispositivos 360 px y desktop 1440 px: sin barras permanentes, sin scroll horizontal, accesible por teclado y gestos táctiles.
- El calendario anterior se conserva y se puede editar; los datos locales anteriores no desaparecen.
- Materiales versionados reutilizables, asignables sin duplicar código ni respuestas privadas.
- Integridad docente: cobro parcial, reversión de pago, cancelación, moneda, totales correctos, imposibilidad de acceso por alumno.
- Dos alumnos nunca pueden leer notas, balances, fotos privadas ni materiales restringidos del otro.
- Probar rutas JS, navegador real, persistencia, import/export, cache deportes, fallbacks, RLS, publicación HTTP 200 + contenido servido.
- Todo cambio compatible en UI compartida se propaga; si incompatibilidad, usar `v2` y migrar a conciencia.
- Si no se puede crear autenticación real, solo publicar contenido público no sensible; la parte docente con dinero queda bloqueada y no se declara implementada.

## 7. Enlaces fuente de investigación (verificar frescura al implementar)
- LPF Clausura 2026: https://www.ligaprofesional.ar/torneo-clausura-mercado-libre-2026
- LPF perfil club: https://www.ligaprofesional.ar/clubes/estudiantes/
- TheSportsDB límites: https://www.thesportsdb.com/API.php
- TheSportsDB docs: https://www.thesportsdb.com/docs/api
- Escudo 2025 Commons: https://commons.wikimedia.org/wiki/File:Estudiantes_de_la_Plata_crest_(2025).svg
- Supabase Auth: https://supabase.com/docs/guides/auth
- Supabase RLS: https://supabase.com/docs/guides/database/postgres/row-level-security

## 8. Solicitud recibida y ejecución
El usuario envió `.` y selfie el 29-11-2026. Se publicó `/educacion/`, con ingreso cifrado LOCAL, vista alumno, Estudiantes, plantilla académica, biblioteca pública y espacio docente local. Foto aportada NO publicada por falta de constancia de autorización de la otra persona. Verificar `educacion/manifest.json` y no repetir el proceso de planificación ya ejecutado.

## 9. Instrucciones históricas del disparador (ya cumplido)
## 8. Próximo mensaje del usuario
Si llega "." más selfie, recuperar este documento y AGENTS y ejecutar implementación en orden de seguridad/preservación. La foto es entrada nueva, no permiso automático para ponerla en repo público. Conectar primero navegación/academia y deporte; datos sensibles solo después de validación backend. Trabajar en esta base sin reconstrucción desde cero. Si sólo llega ".", implementar todo lo posible y reportar límites concretos. Guardar commits, migraciones, prueba y recibo. No pedir el historial otra vez.
