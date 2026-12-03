# PROMETEO · entrada permanente

**Factory R3: fabricación parcial; NO CERTIFICADO para instalar Debian ni borrar discos.** El lanzador V2 es un candidato local comprobado; no se requiere ninguna intervención tuya ahora.

## Candidato de lanzador, no instalador de sistema

Una única descarga inicial, sin sudo. Este bloque queda preparado para cuando se autorice la prueba local. **No ejecutarlo todavía como paso obligatorio. No conectar ningún USB ni respaldo.**

```bash
d=$(mktemp -d) && wget --https-only -O "$d/prometeo.py" https://raw.githubusercontent.com/JuanManuelPM/prometeo/8cf6640fcc68c5b4ed5200d1da67840f77d33847/linux/launcher/r2-candidate/prometeo.py && printf '%s  %s\n' 1547a820a025ad51d2ff5bce1bea150996e45d7060a3d4f70c13476f658efb58 "$d/prometeo.py" | sha256sum -c - && python3 "$d/prometeo.py" --install && export PATH="$HOME/.local/bin:$PATH" && hash -r && "$HOME/.local/bin/prometeo"
```

Después se usa `prometeo`. Menú local con animación ASCII, actualización/pendientes, diagnóstico, escritorios/inventario, preparación de ISO candidata y respaldo/recuperación. No exige red para abrirse. Conserva versión previa y rescate independiente `prometeo-rescate`. La creación de ISO puede requerir dependencias administrativas con autorización explícita; la escritura USB está bloqueada. No usar copias privadas reales hasta validar el sistema integral.

El hash del bootstrap está fijado al commit probado; esto verifica integridad y no sustituye una firma de producción independiente. Actualizar consulta datos públicos, no ejecuta texto de GitHub como comandos; el código remoto exige firma, versión superior, consentimiento y verificación local. Clave definitiva de producción no provisionada.

- [Estado R3 y resultados comprobados](../linux/factory/r3/STATUS-20261203.md)
- [Estado por puerta, legible por máquinas](../linux/factory/r3/STATUS-20261203.json)
- [Candidato V2 y fuentes reproducibles](../linux/launcher/r2-candidate/)
- [Pendientes públicos](../linux/launcher/status.json)
- [Plan V2: 200 metas y 1000 controles](../linux/factory/plan-v2/)
- [Cruce histórico de 80 criterios](../linux/factory/plan-v2/CROSSWALK.json)
- [Instalación completa en laboratorio](https://github.com/JuanManuelPM/prometeo/actions/runs/47143542932) (estado de GitHub Actions; no certificación implícita)
- [Lanzador V1 histórico](https://github.com/JuanManuelPM/prometeo/tree/c6db0d6cfaf60be5cbc9e9411d1e890c537ea0e0/bm)

**No reinstalar la ThinkPad. No borrar el respaldo.** El instalador definitivo todavía no está autorizado.
