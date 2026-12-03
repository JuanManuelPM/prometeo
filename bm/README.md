# PROMETEO | entrada permanente

**Estado 2026-12-03: candidato de fabricación, NO certificado para instalar o borrar discos.**

La versión histórica de Black Mesa y Factory R1/R2 se conserva en Git. El producto no necesita Firefox, cuentas, tokens ni un servidor propio. El único comando autorizado en esta página actualmente es un diagnóstico de solo lectura, no el instalador definitivo. Ejecutar en la ThinkPad sin sudo y sin conectar el respaldo.

```sh
d=$(mktemp -d) && wget --https-only -O "$d/prometeo-qa.py" https://raw.githubusercontent.com/JuanManuelPM/prometeo/9763becaa9734b4d1803271655ba5f07f3f9f022/linux/factory/acceptance-20261203/prometeo-qa.py && printf '%s  %s\n' 4fa6e1745fb421a5cf3ebf7aebc15df7e3fdd498eee549481728ae1901c1ac99 "$d/prometeo-qa.py" | sha256sum -c - && python3 "$d/prometeo-qa.py"
```

El comando fija un commit y comprueba SHA-256 antes de ejecutar. No es todavía una cadena de autenticidad con firma independiente. No modifica discos ni envía registros. Su salida local permite identificar herramientas disponibles y buscar indicios de la fase del timeout V10; no demuestra que una instalación haya terminado.

- [Estado acumulativo y puertas de aceptación](../linux/factory/acceptance-20261203/README.md)
- [400 pruebas y 2.000 controles](../linux/factory/acceptance-20261203/matrix/INDEX.json)
- [100 escenarios adversariales](../linux/factory/acceptance-20261203/matrix/ADVERSARIAL.json)
- [Perfiles de escritorio](../linux/factory/acceptance-20261203/profiles/)
- [Investigación V10](../linux/factory/acceptance-20261203/V10-INVESTIGATION.md)
- [Factory R1 histórico](../linux/factory/r1/)
- [Entrada histórica anterior](https://github.com/JuanManuelPM/prometeo/tree/bc89de91fbc267bbd172e1a5a895f2098a301e98/bm)

No preparar ni instalar el USB hasta superar las puertas críticas. El instalador y los respaldos privados deben permanecer separados.