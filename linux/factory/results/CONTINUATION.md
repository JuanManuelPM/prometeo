# PROMETEO Linux · continuación Factory R4

Estado al 3 de diciembre de 2026: **candidato, no certificado ni autorizado para escribir hardware físico**.

## Ensayos y evidencia

- Candidato de producto: `3d3b6714187c6443612ec393a948bebee9c72c7b`; [5 regresiones](https://github.com/JuanManuelPM/prometeo/actions/runs/47187131566) aprobadas. Lanzador SHA256 `62d705faf78b5af0afb4ef09a09567248901b382cf02c819089ae60fc8b607f7`.
- Ensayo BIOS histórico [47187744917](https://github.com/JuanManuelPM/prometeo/actions/runs/47187744917), fuente `eee90c44504c84758d92970f682c091f856df883`. [Registro](runs/47187744917.json); [captura](runs/47187744917.png). Escritura ISO/USB y arranque PASS puntual. Instalación y persistencia NOT_RUN. Artefacto original [15767520494](https://github.com/JuanManuelPM/prometeo/actions/runs/47187744917/artifacts/15767520494) descargado y revisado: selected.png prueba selección, latest.png prueba kernel 4.26 s aproximadamente, no diálogo. No es un fallo probado de Debian.
- Medición local en entorno descartable, Tesseract un hilo, segundos: menú a escala 1 spa 0.238, eng 0.250, spa+eng 0.387; kernel escala 1 0.982, 0.883, 1.762; kernel escala 2 1.267, 1.320, 2.441. No extrapolar al runner.
- Corrección de laboratorio `a3788aae47113033d4b1dae5c13cd847555474e0`: captura separada, fallo OCR recuperable y evidencia individual, límite de fallos consecutivos, preflight sobre captura real, selección de color + OCR + captura estable antes de Enter, distinción error Debian/lector/pregunta. Detector BIOS replicado localmente sobre las dos imágenes reales: reconoce la fila PROMETEO y no reconoce una selección en el kernel; excepción simulada permite nueva lectura. Detector Newt aún no calibrado con capturas reales. No cambiar producto/ISO por este ajuste.
- Nuevo ensayo [47195617398](https://github.com/JuanManuelPM/prometeo/actions/runs/47195617398), fuente `a3788aae47113033d4b1dae5c13cd847555474e0`: EN CURSO al registrar este punto, último paso observado instalación de herramientas del runner; no instalación Debian observada. No repetir mientras activo.

## Reanudar sin perder trabajo

1. Consultar primero [último resultado terminal](latest-walkthrough.json), luego la ejecución específica anterior. El ledger automático archiva el JSON y la captura cuando termine. Si el ledger no aparece, descargar el artefacto de esa ejecución y reparar el registrador, no declarar PASS.
2. Revisar `ocr-preflight.json`, `observations.jsonl`, `selections.jsonl`, captura latest/blocked/error y result.json. Comparar hashes con el ensayo anterior. Si falla un diálogo, ajustar el detector usando esa captura y un replay, antes de reconstruir ISO. Si es falta de herramientas, corregir el runner.
3. El controlador ahora falla cerrado aun si observa escritorio y documento genérico: esa evidencia **no** satisface G06. Antes de certificar, agregar pruebas observadas desde el sistema instalado de LUKS2 + árbol de raíz, locale, teclado y zona; abrir manualmente prometeo; token único por ejecución con SHA256 esperado fuera del huésped y hash leído de su archivo tras reinicio, dos boot IDs distintos, ausencia de segunda bienvenida. Evitar eco de comando como oráculo. No inyectar claves ni respuestas a la ISO. Usar credenciales y documentos sintéticos.
4. Después de un BIOS completo, repetir UEFI/Secure Boot verificado desde sistema, offline con NIC ausente y paquetes locales, restauración en segunda VM, seis perfiles, limpieza, cápsulas, actualización firmada de laboratorio y rollback. [15 puertas de aceptación](../plan-v2/GATES.md). G15 y clave real bloqueadas por autorización aparte. No tocar ThinkPad, USB real o respaldo privado.

Entrada permanente: https://juanmanuelpm.github.io/prometeo/bm/ . El lanzador de producción no debe promoverse hasta superar las puertas aplicables. El candidato V2 histórico no es R4.
