# PROMETEO LOCAL R5

**Único procedimiento vigente.** No ejecutar los pasos históricos de GitHub CLI ni autorizar claves. Este piloto funciona en local.

```bash
d=$(mktemp -d) && wget --https-only -O "$d/Prometeo.b64" https://raw.githubusercontent.com/JuanManuelPM/prometeo/e8a0e2665df5e453c328d860fd31253eba8f5a29/linux/local/r5/Prometeo.pyz.b64 && base64 -d "$d/Prometeo.b64" > "$d/Prometeo.pyz" && printf '%s  %s\n' d9eeeff375ee85665132d9996c9c29d61e969b58a8172d43383bb6fef7088c36 "$d/Prometeo.pyz" | sha256sum -c - && python3 "$d/Prometeo.pyz" --install --retire-old
```

Al abrirse el panel, pulsá **Aprobar lote** si aceptás el diagnóstico técnico acotado. No requiere sudo, cuentas ni tokens. No modifica el pendrive ni reinstala Debian. [Alcance y evidencia de R5](https://github.com/JuanManuelPM/prometeo/blob/5cf870539936607c363a66b825a24b19e7edf260/linux/local/r5/README.md).

---

## Histórico — no ejecutar

# PROMETEO LOCAL · R5 — diseño antes de fabricación

**No ejecutar las instrucciones históricas de R4/R4a. No crear repositorios, autorizar claves ni iniciar sesión en GitHub CLI.** El nuevo núcleo será local y GitHub se usará sólo para distribuir opcionalmente el paquete público. No hay instalador R5 aprobado aún. Conservar Debian, datos, claves y pendrive existentes.

- [PLAN-400 completo](https://github.com/JuanManuelPM/prometeo/blob/f371b007360f51be2de0de7fdddb989a9d504c0a/linux/plan/LOCAL_400.md)
- [400 requisitos JSON](https://github.com/JuanManuelPM/prometeo/blob/b738b4884966bafa58d727636f0ff3c2481e1478/linux/plan/LOCAL_400.json)
- [2000 controles de diseño](https://github.com/JuanManuelPM/prometeo/blob/4eeccc09b13309edcb223ffdde1eb3a90c011840/linux/plan/local-test-design/INDEX.json)

Estado: planificación verificada, fabricación y aceptación R5 pendientes. No ejecutar un nuevo comando hasta publicar candidato probado.

---

## Archivo histórico — NO EJECUTAR

# PROMETEO R4a — Continuar después del panel de los dos QR

**Si ya ejecutaste el piloto R4, no lo repitas.** No registrar aplicaciones, no crear tokens ni copiar QR. Este procedimiento intenta reutilizar la sesión GitHub CLI que ya exista en la ThinkPad; no abre una sesión nueva ni amplía permisos.

Ejecutar como usuario normal, no sudo:

```bash
wget --https-only -O ~/prometeo-enroll.py https://raw.githubusercontent.com/JuanManuelPM/prometeo/7e6450d9114e15baf0650261c3c05cc032b08e1e/linux/independent/r4a/enroll.py && printf '%s  %s\n' fc39241c66a6579461428a1c15623abb49304df3dd557ac1c86e8891302141a3 "$HOME/prometeo-enroll.py" | sha256sum -c - && python3 ~/prometeo-enroll.py
```

INBOX privado ya existe y su queue.json fue verificado. Si RESULTS no existe, el procedimiento lo crea privado; si existe, comprueba que esté dedicado. Autoriza las dos claves públicas R4 existentes con permisos separados, comprueba lectura con SSH y publica una primera respuesta vacía exclusivamente si RESULTS todavía no tiene rama main. No modifica otros repositorios, no toca discos ni habilita servicios. No envía claves privadas, no conserva credenciales administrativas nuevas ni usa la sesión de gh para el futuro agente. Si no existe gh o perdió la sesión al reinstalar Debian, se detiene: no solicita credenciales más amplias automáticamente. No repetir instrucciones de los QR hasta conocer el resultado.

## Evidencia y límites

10 pruebas locales aprobadas (API simulada, conservación de cola, creación faltante, repetibilidad, rechazo de cuenta incorrecta, repositorio público, claves ajenas o permisos incorrectos, error de autorización, archivos no exclusivos y validación de pares Ed25519 reales). Además, prueba con Git real y dos repositorios bare locales: inicialización de RESULTS y segunda ejecución sin cambios. No se pudo verificar SSH real ni sesión gh actual en ThinkPad. La autorización real y el puente persistente siguen pendientes. Si falla tras alguna escritura, las autorizaciones ya realizadas permanecen; reintentar es idempotente. No se declara conexión operativa hasta recibir una prueba real.

---

## Archivo histórico: no ejecutar si ya hiciste el piloto

# PROMETEO INDEPENDENT R4 · Piloto

**Este es el único comando nuevo.** Ejecutar en ThinkPad como usuario normal. No reinstala Debian, no toca discos físicos ni inicia servicios. No registrar GitHub App, no crear tokens personales. Sólo prepara la vinculación y prueba local. Si faltan librerías, pedirá autorización.

```bash
wget --https-only -O ~/prometeo-r4.sh https://raw.githubusercontent.com/JuanManuelPM/prometeo/35b27ba583151c4423256397c88713a869d39185/linux/independent/r4/pilot.sh && printf '%s  %s\n' 1ec9f64aae43e79705fdac75d126673540115ca3d17dffeab575f28e8c5db5f5 "$HOME/prometeo-r4.sh" | sha256sum -c - && bash -n ~/prometeo-r4.sh && bash ~/prometeo-r4.sh
```

[Alcance, pruebas y autorización desde el teléfono](https://github.com/JuanManuelPM/prometeo/blob/8e94e28d07c8ac03419c1f3453b5fcc549cab4ab/linux/independent/r4/README.md). La conexión real aún requiere autorización de dos claves públicas en repositorios privados dedicados. No ejecutar instrucciones históricas.

---

## Archivo histórico (no ejecutar)

# PROMETEO · R3 — Activación pendiente

**No ejecutar Link R2 ni generar tokens manuales.** El candidato R3 usa Device Flow y un repositorio privado exclusivo. No ejecutar el instalador hasta preparar y verificar la app y el canal.

[Configuración inicial desde el teléfono y estado de R3](https://github.com/JuanManuelPM/prometeo/blob/b403f7de165b0c69dbd0fb3cadf7b9fa39377971/linux/plan250/r3/README.md).

---

## Archivo histórico — instrucciones anteriores, no ejecutar

# PROMETEO LINK R2 · Activación única

**Copiar únicamente este primer comando y pegarlo en la terminal.** No es necesario instalar R1 ni repetir la VM antes de activar Link.

```bash
wget -O ~/prometeo-link.sh https://raw.githubusercontent.com/JuanManuelPM/prometeo/37d0527d87411d287a1c60852e2532d3f05b5f47/linux/link-r2/install.sh && bash -n ~/prometeo-link.sh && bash ~/prometeo-link.sh
```

Aceptá la autorización local. Si ya autorizaste el estado privado V10, reutiliza su token; si no, Firefox abre GitHub para crear un token fine-grained: seleccionar únicamente el repositorio privado `pruebas`, permiso **Issues: Read and write**. Pegarlo exclusivamente en el diálogo local; nunca en ChatGPT. El token puede revocarse en GitHub. El puente comprueba el repositorio privado, acepta sólo órdenes del propietario dirigidas a la ThinkPad, procesa una por consulta, cada 60 segundos durante la sesión, y devuelve un resultado estructurado privado. Primera orden `lab-diagnose-001` ya publicada. Diagnóstico limitado a categorías técnicas de la VM sintética, sin subir logs completos. Shell aislado sin red, home ni sudo; no ejecuta órdenes arbitrarias sobre el sistema principal. `~/.local/bin/prometeo-link pause` desactiva la autorización y el temporizador. Pruebas locales: 11/11; transporte real y sandbox de esta versión aún por verificar. No modifica discos ni firmware. No iniciar otra prueba de instalación todavía.

[Canal privado](https://github.com/JuanManuelPM/pruebas/issues/33)

---

## Archivo de versiones anteriores

# PROMETEO R1 · Actualización acumulativa

**ThinkPad con Black Mesa V10: copiar este único bloque y pegarlo en la terminal con Ctrl+Shift+V.** Si la validación del instalador sigue en curso, no iniciar aún: este instalador se detiene antes de modificar nada.

```bash
wget --https-only -O ~/prometeo-r1.sh https://raw.githubusercontent.com/JuanManuelPM/prometeo/3cd2b583f643c5a5fc245d22f66fd5754056d466/linux/r1/install.sh && printf '%s  %s\n' e446119b4ebcddbbc620060fb23b8884a9af1dd4781b4d155297271a9b23803c "$HOME/prometeo-r1.sh" | sha256sum -c - && bash -n ~/prometeo-r1.sh && bash ~/prometeo-r1.sh
```

Unifica el panel Prometeo, QA, OCR, informe de validación, acceso al respaldo y laboratorio. Mantiene `bm` y Super+Espacio. No formatea discos, no cambia firmware ni envía información automáticamente. El QA y el retorno privado requieren autorización local separada desde el panel. Conserva las configuraciones anteriores del lanzador y Waybar cuando las modifica. No reinstalar Debian: la ISO y el primer arranque aún requieren validación.

[Estado de los 15 módulos y límites](https://github.com/JuanManuelPM/prometeo/tree/main/linux/r1)

---

## Versiones anteriores (archivo; no ejecutar si ya tenés V10)

# BLACK MESA · VALIDACIÓN V10

**Si V10 ya está instalado:** conectar el Verbatim de instalación anterior (NO el respaldo) y el cargador. Copiar únicamente este bloque. Pegar en terminal con Ctrl+Shift+V y Enter. No hay que configurar el instalador virtual manualmente.

```bash
(set -o pipefail; wget -O ~/bm-lab.b64 https://raw.githubusercontent.com/JuanManuelPM/prometeo/cde34f112ed648377a3a8dfab39293b5f6bfa55a/blackmesa/v10/validar.sh.gz.b64 && base64 -d ~/bm-lab.b64 | gzip -d > ~/bm-lab.sh && printf '%s  %s\n' e921eca0d590af500f28f89168a68bea6a4a1088eb35cd08647da8523bb2c5f0 "$HOME/bm-lab.sh" | sha256sum -c - && bash -n ~/bm-lab.sh && bash ~/bm-lab.sh)
```

Construye ISO autenticada, verifica V5/V10, prueba Restic con datos ficticios, toma capturas de arranque BIOS/UEFI y ensaya una instalación Debian cifrada desatendida con datos sintéticos en un disco virtual nuevo. Las confirmaciones automáticas de borrado existen exclusivamente dentro del initrd de la VM, nunca en la ISO de producción. No graba pendrives, no formatea discos reales, no envía registros ni accede a credenciales de Firefox. Puede necesitar contraseña sudo para instalar dependencias. Requiere 15 GiB libres y KVM. Guarda los resultados en `~/Laboratorio/blackmesa-v10/prueba-*`. La prueba se detiene ante error o límite, sin declarar PASS por una captura. Todavía no se ha ejecutado esta validación en una ThinkPad; primer arranque del sistema virtual, verificación visual de los menús y respaldo externo real quedan pendientes. No reinstalar el disco físico.

---

# BLACK MESA · V10

**ThinkPad con V9 instalado: un único comando.** Copiar el bloque desde GitHub, pegar en la terminal con Ctrl+Shift+V y Enter.

```bash
wget -O ~/bm10.sh https://raw.githubusercontent.com/JuanManuelPM/prometeo/bb870c0e261b072a7afa0d868da51d26c4e91446/blackmesa/v10/install.sh && bash -n ~/bm10.sh && bash ~/bm10.sh
```

Instala el centro de control V10 comprobando SHA-256 del código exacto. No formatea ni modifica el BIOS, no transmite datos por defecto. Conserva V9, GNOME y los archivos personales. `bm` abre el panel. Super+Espacio funciona cuando se valida la configuración del compositor.

## Estado de validación

28 pruebas locales de código superadas (9 heredadas y 19 nuevas). El perfil Firefox se probó con datos sintéticos y el canal privado con simulaciones; la vista web se inspeccionó en Chromium. No se ha verificado la instalación de V10 en la ThinkPad, no se construyó una ISO real y no se probó arranque de Debian en QEMU. No reinstalar ni borrar el disco. El respaldo requiere un disco externo y una contraseña propia. El canal privado está desactivado hasta autorización local. No hay ejecución remota de shell ni sincronización de credenciales por GitHub. El instalador completo candidato se entrega como ZIP separado.

[Instalador fijado a un commit](https://github.com/JuanManuelPM/prometeo/blob/bb870c0e261b072a7afa0d868da51d26c4e91446/blackmesa/v10/install.sh)

---

# BLACK MESA · V9

**ThinkPad con V8: copiar únicamente este bloque y pegarlo en la terminal con Ctrl+Shift+V.**

```bash
wget -O ~/bm9.sh https://raw.githubusercontent.com/JuanManuelPM/prometeo/557ba0bc35121db446a644d7d6c8db960e7e00dd/blackmesa/core/v9.sh && bash -n ~/bm9.sh && bash ~/bm9.sh
```

Una vez terminado, `bm` abre el centro de control. Detiene el agente anterior de comandos de shell; consulta automáticamente un perfil declarativo limitado a aplicaciones conocidas y colores. Configura respaldo Restic cifrado en un disco externo elegido por vos. No borra archivos, no mueve credenciales, no cambia BIOS. Firefox se respalda solamente cuando está cerrado. Restauración a una carpeta nueva, no sobre los archivos existentes. Conserva GNOME. Para la prueba de respaldo se requiere un disco externo y una clave que no se comparte. El código todavía no se ha ejecutado en la ThinkPad. No existe un canal de retorno remoto autorizado ni una ISO final validada.

[Código V9 exacto](https://github.com/JuanManuelPM/prometeo/blob/557ba0bc35121db446a644d7d6c8db960e7e00dd/blackmesa/core/v9.sh)
