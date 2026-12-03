# R3 · candidato de fabricación

No certificado. ops.py: parser JSON estricto, transacción de actualización con journal y reversión independiente, construcción de argumentos Restic con repositorio local y restauración únicamente a directorio nuevo y vacío dentro de HOME. Tests 20/20 en fixtures locales; no se probó Restic real en este entorno. No integra aún el lanzador vigente ni modifica la instalación. No ejecutar como root. No usar con datos reales hasta pruebas de integración. Las comprobaciones de rutas no constituyen sandbox frente a un atacante que controla el mismo UID. 

[Plan V2](../plan-v2/README.md) · [Evidencia](evidence/ops-local.txt)
