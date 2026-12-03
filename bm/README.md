# PROMETEO · FACTORY

**La única entrada vigente.** No ejecutar los instaladores históricos R4/R4a/R5.

En la ThinkPad con Debian 13, abrir la terminal y copiar:

```bash
d=$(mktemp -d) && wget --https-only -O "$d/Prometeo.py" https://raw.githubusercontent.com/JuanManuelPM/prometeo/b890058a710f5a9bf16fc1fd10939d66a9c74c89/linux/factory/r1/Prometeo.py && printf '%s  %s\n' 535de9641ea2f21046bbce2708233d1dd96b29a00a799b822759e2338f5a36b0 "$d/Prometeo.py" | sha256sum -c - && python3 "$d/Prometeo.py"
```

Se abre el menú de Prometeo; no modifica discos al abrirse. **Candidato de fabricación:** elegir 2 para generar primero la ISO sin escribir discos. No reinstalar el sistema físico hasta validar arranque e instalación en VM y recuperación de datos. El programa puede preparar el USB Verbatim con consentimiento explícito; mantener el respaldo PS3 desconectado. No pide cuentas, QR ni tokens.

[Carpeta de Factory R1 y documentación](https://github.com/JuanManuelPM/prometeo/tree/5dbf2837404c81ab33dde9127ddab75ea7971b02/linux/factory/r1) · [Pruebas y límites](https://github.com/JuanManuelPM/prometeo/blob/a111bce2ed044df38faeff7257007d11f0e5afee/linux/factory/r1/TESTS.md)

El historial de etapas anteriores se conserva en Git. GitHub sólo distribuye el archivo público, no interviene en el funcionamiento de Prometeo.
