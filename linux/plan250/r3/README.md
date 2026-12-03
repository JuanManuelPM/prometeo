# Prometeo R3 · PLAN-250

**Candidato de laboratorio. No ejecutar todavía en la laptop.** Sustituye la propuesta Link R2 con token manual. No requiere reinstalar Debian ni generar un PAT.

## Entrega comprobada

Fuente y pruebas: [archivo base64 fijado](https://github.com/JuanManuelPM/prometeo/blob/0058c8c8dd5fa257cf148703aee65ac3546f06ac/linux/plan250/r3/source.tar.gz.b64). Una vez decodificado, SHA-256 del tar.gz: `5ff69b90fc98596d7e850c7ed9cae129d87dd5a5ed07f169289d92013f92e47d`.

97 pruebas nuevas, 61 heredadas, 12 mutaciones detectadas, 6 pruebas de páginas sintéticas en Chromium y 2 lecturas QR. No equivalen a aprobar 178 requisitos de aceptación. [Ledger PLAN-250](https://github.com/JuanManuelPM/prometeo/blob/688b7a551b1a2fcdffc876d1f510d1bdaf2e647c/linux/plan250/r3/ACCEPTANCE_LEDGER.json): 0 certificados, 42 bloqueados, 208 no ejecutados íntegramente, 49 con evidencia parcial relacionada.

## Única configuración administrativa previa (desde el teléfono)

1. En https://github.com/new crear el repositorio **prometeo-link**, privado, en tu cuenta, inicializado con README. Mantener Issues activado.
2. En https://github.com/settings/apps/new crear una GitHub App privada (nombre único, p. ej. Prometeo Link JuanManuelPM). Homepage: https://github.com/JuanManuelPM/prometeo. Activar Enable Device Flow y Expire user authorization tokens. Desactivar webhook. Sin callback ni secretos distribuidos. Permisos de repositorio: Contents Read-only, Issues Read and write; Metadata Read-only implícito. Sin permisos adicionales de cuenta u organización. Instalable únicamente en tu cuenta.
3. Instalar la app seleccionando **sólo prometeo-link**, nunca All repositories.
4. Comunicar únicamente el Client ID público de la página de configuración. No compartir client secret, clave privada, código de dispositivo, token, ni contraseña. Si el conector de ChatGPT no ve el repositorio nuevo, autorizarlo sólo para ese repositorio adicional.

El controlador creará la cola inicial `{"schema":"prometeo.queue/3","enabled":[],"jobs":[]}` y el issue #1 abierto. No instalar hasta que el canal sea comprobado. El instalador acepta el Client ID público, verifica fuentes y abre QR + código corto oficial. Activación del timer tras validación de permisos y cuenta. No ejecutar Link R2 ni introducir token manual.

## Límites

Operaciones predefinidas: status, lab_diagnose, qa_fixture. Sin shell remoto arbitrario. El worker puede leer la cola privada y escribir resultados acotados en el issue #1; no puede modificar queue.json. No hay autorización de comandos sensibles por comentarios. El usuario puede pausar o desvincular. El mecanismo de firmas de perfiles se probó con claves temporales; falta raíz de confianza de producción. El transporte de capturas privadas no está integrado. No hay prueba real de OAuth ni de instalación del agente con systemd. No hay VM en el entorno de fabricación; falta recuperar el diagnóstico V10 y corregir/repetir su instalación. Respaldos reales, identidad, hardware, observatorio remoto y producción distribuida siguen pendientes. GitHub tiene límites y no garantiza gratuidad indefinida.

La aprobación definitiva requiere PLAN-250, incluida evidencia negativa y de recuperación. No autorizar ningún borrado físico mientras las pruebas de restauración y arranque sigan pendientes.
