# PROMETEO · plan maestro V2

Documento de planificación previo a fabricación. Conserva los 160 objetivos del diálogo anterior en el mismo orden (M001–M160) y añade 40 metas de ingeniería (M161–M200). Cada una tiene cinco controles explícitos: diseño previo, camino positivo, fallo, recuperación y evidencia independiente. Son 1.000 controles de diseño/aceptación nuevos, NO ejecutados. Se conservan 400 casos + 2.000 controles + 100 adversariales históricos; existen solapamientos y no se afirma que sean 3.500 pruebas únicas. 15 puertas integrales separadas. No cambia código ejecutable ni promueve una release.

- [Orden, dependencias, presupuestos y reglas de evidencia](FABRICACION.md)
- [15 puertas de aceptación](GATES.md)
- [Índice machine-readable](INDEX.json)

- [M001–M012 · Terminal e identidad visual](01-terminal.md)
- [M013–M024 · Actualizaciones permanentes](02-updates.md)
- [M025–M040 · Fabricación segura USB](03-usb.md)
- [M041–M060 · Instalación Debian](04-debian.md)
- [M061–M079 · Escritorios](05-desktops.md)
- [M080–M095 · Inventario](06-inventory.md)
- [M096–M109 · Identidad privada](07-identity.md)
- [M110–M119 · Cápsulas](08-capsules.md)
- [M120–M132 · Respaldo y recuperación](09-recovery.md)
- [M133–M144 · Seguridad](10-security.md)
- [M145–M160 · Fabricación acumulativa](11-factory.md)
- [M161–M200 · Metas adicionales de ingeniería](12-expanded.md)

## Estado y límites
El documento previo de 80 criterios se conserva. La evidencia unitaria histórica de QA, perfiles y launcher no se convierte en PASS de las nuevas metas. El diseño todavía requiere scripts específicos y ejecución real, cruce exhaustivo de IDs históricos, fijación de umbrales por hardware y entorno de virtualización. No hay firma definitiva de producción ni validación integral. La intervención humana se reserva para los consentimientos imprescindibles y hardware autorizado; no se requiere ejecutar este catálogo a mano. Sin servicios de agentes, QR ni workers. No tocar instalación cifrada actual de ThinkPad ni respaldo privado.

