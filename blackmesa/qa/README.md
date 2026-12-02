# Black Mesa QA 1

Módulo separado de la ISO y de V10. 12 pruebas unitarias superadas y pipeline real en Chromium con fixture sintético: 3 capturas y 5 hallazgos intencionales. Fuente fijada a un commit y verificada mediante SHA-256. Cola declarativa de 2 etapas. Evidencias locales, metadatos, hashes, retención mediante acuse explícito. El retorno opcional al issue privado sólo envía resúmenes y requiere autorización local separada; no publica capturas ni sesiones. No se probó el instalador en la ThinkPad, el transporte remoto, la IA visual ni el acceso a páginas reales. El timer queda desactivado. No se modifica la ISO, la validación en curso ni el pendrive.

Instalación futura: usar [install.sh fijado](https://github.com/JuanManuelPM/prometeo/blob/513ac6b5a9e3add547a05bb89bf54cd0f4c496cd/blackmesa/qa/install.sh) únicamente después de la validación V10. No solicitar al usuario una intervención separada durante esa validación. Integrar en la próxima actualización acumulativa.
