# PROMETEO · FACTORY R2

Una sola aplicación: preparar USB antes de instalar; seleccionar escritorios después de instalar. Sin cuentas ni tokens. **Candidato de laboratorio, no instalador definitivo.** No reinstalar discos físicos hasta validar arranque e instalación integral en VM y respaldo.

```bash
d=$(mktemp -d) && wget --https-only -O "$d/Prometeo.py" https://raw.githubusercontent.com/JuanManuelPM/prometeo/a4553285a2ec1b79d49fe5cfabdaf0b9cada01c3/linux/factory/r2/Prometeo.py && printf '%s  %s\n' 997da983850673bdce42578dff0b31760adde8ec67fb219dcb525e7536b056cb "$d/Prometeo.py" | sha256sum -c - && python3 "$d/Prometeo.py"
```

[Carpeta y alcance de Factory R2](https://github.com/JuanManuelPM/prometeo/tree/b87aa84c6fd65d67a3dfce94565684dfe01ac008/linux/factory/r2)

La versión y el SHA-256 están fijados. GitHub sólo distribuye código. El programa no se autoactualiza todavía. El USB de respaldo debe permanecer desconectado al fabricar el instalador. No ejecutar comandos históricos R4/R5/R1.
