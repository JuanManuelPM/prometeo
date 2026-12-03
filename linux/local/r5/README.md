# PROMETEO LOCAL R5 · piloto funcional

**En la ThinkPad, como usuario normal, copiá únicamente este comando.** No sudo, no GitHub CLI, no cuenta, QR, token ni repositorio privado. GitHub sólo sirve para descargar el paquete público fijado a una versión. La descarga se verifica antes de ejecutarla.

```bash
d=$(mktemp -d) && wget --https-only -O "$d/Prometeo.b64" https://raw.githubusercontent.com/JuanManuelPM/prometeo/e8a0e2665df5e453c328d860fd31253eba8f5a29/linux/local/r5/Prometeo.pyz.b64 && base64 -d "$d/Prometeo.b64" > "$d/Prometeo.pyz" && printf '%s  %s\n' d9eeeff375ee85665132d9996c9c29d61e969b58a8172d43383bb6fef7088c36 "$d/Prometeo.pyz" | sha256sum -c - && python3 "$d/Prometeo.pyz" --install --retire-old
```

Cuando se abra Prometeo Local, revisá el lote de diagnóstico inicial y pulsá **Aprobar lote**. Después podrás copiar el informe o guardar un archivo JSON. El diagnóstico sólo devuelve categorías técnicas de V10 e inventario mínimo, no logs crudos. Si falla la apertura automática, la terminal muestra la dirección local de acceso de un solo uso: no compartir esa dirección. Mantener la terminal abierta mientras se usa el panel. Para volver a abrirlo, buscar Prometeo Local en el menú de aplicaciones.

El instalador conserva los archivos anteriores y el respaldo. Intenta deshabilitar sólo los temporizadores/servicios conocidos de enlace externo, perfil remoto, estado y QA antiguo, después de comprobar su unidad y ejecutable. Conserva los no reconocidos y registra los casos no verificables. No borra claves, repositorios, perfiles ni documentos, no escribe discos físicos, no cambia firmware, no instala servicios persistentes. El panel sólo escucha en 127.0.0.1. No abre puertos LAN. Para usar el paquete sin descargarlo, copiar el mismo Prometeo.pyz desde USB y ejecutar python3 Prometeo.pyz --install --retire-old tras verificar SHA-256 d9eeeff375ee85665132d9996c9c29d61e969b58a8172d43383bb6fef7088c36.

## Evidencia y alcance

57 pruebas automatizadas nuevas (núcleo, flota e instalación) aprobadas; 10 controles de mutación detectados; 20 tareas digest en dos procesos worker mediante TLS mutuo, con detención y recuperación de coordinador y una sola cola SQLite. Paquete exacto instalado dos veces como usuario sin privilegios, y probado en proceso real mediante HTTP local: autorización, ejecución y retorno. Cinco controles visuales de fixture Chromium; la navegación real de Chromium a localhost fue bloqueada por política del laboratorio, no certificada. No se pudo crear un namespace de red aislado ni utilizar QEMU/KVM. No afirmar prueba física sin Internet. El núcleo no consulta GitHub ni usa paquetes Python adicionales; el módulo opcional de flota requiere cryptography. La migración systemd real está pendiente (servicios simulados en tests; bus no disponible en laboratorio).

El lote acepta digest, inventory y lab_diagnose (sólo digest remoto por ahora), no comandos arbitrarios. El coordinador y workers TLS de laboratorio comparten la cola; incorporación LAN mediante herramientas CLI queda como piloto, no como flujo gráfico aprobado. El panel móvil por LAN, transferencia móvil real, QA productivo, USB live, V10 reparado, restauración de datos, actualización firmada, auditoría de licencias y soak de 24 h siguen pendientes. No reinstalar. Los 400 requisitos de aceptación no están certificados por estas pruebas parciales. Los 2000 controles especificados son diseño de pruebas, no 2000 tests ejecutados. 

- [PLAN-400](https://github.com/JuanManuelPM/prometeo/blob/b738b4884966bafa58d727636f0ff3c2481e1478/linux/plan/LOCAL_400.json)
- [Diseño de 2000 controles](https://github.com/JuanManuelPM/prometeo/blob/4eeccc09b13309edcb223ffdde1eb3a90c011840/linux/plan/local-test-design/INDEX.json)
- [Paquete fuente reproducible como ZIP Python](https://github.com/JuanManuelPM/prometeo/blob/e8a0e2665df5e453c328d860fd31253eba8f5a29/linux/local/r5/Prometeo.pyz.b64)

SHA-256 de registros locales: tests feaf5cf6b55dc4efda5b0b89e9ae757bb14852da7aca095a8891dc0f8b078bd6; mutaciones 45f412a4acbcbe4b239232c5f42d605c0d1a50d4e2aa01d7cd4f92a7e501b10d; paquete cd30025336481d198b7b3a039909d88761996131685a09604e0be1dabc1359a7; fixture visual fdc13805e4bb59ec85dfbae5aff0cb43301c1dbd50ad81ecf560a02a159e66a1.
