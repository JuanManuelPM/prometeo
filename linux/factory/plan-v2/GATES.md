# Puertas integrales de aceptación V2

15 puertas, todas NOT_RUN en este plan. G15 requiere consentimiento y hardware físico; las demás se preparan y ejecutan antes de pedir intervención en la medida que el entorno permita. No hay excepción silenciosa para fallos críticos.

## G01 · Inventario recuperado y entorno válido

Metas mínimas: M145,M146,M147,M161,M163,M164,M165,M185. Evidencia: Commit/hash de componentes, GAP y preflight. Regla de rechazo: No iniciar una operación crítica sin herramienta o sustituto real probado. Estado: NOT_RUN.

## G02 · Lanzador permanente

Metas mínimas: M001,M007,M008,M013,M181,M182,M183,M189. Evidencia: Instalación limpia, reinicio/login, PTY, no red, rollback. Regla de rechazo: No declarar completo si solo funciona en shell inicial. Estado: NOT_RUN.

## G03 · Actualizaciones autenticadas

Metas mínimas: M014,M018,M019,M021,M136,M173,M174,M175,M176. Evidencia: Release V1→V2 de laboratorio, firma falsa, corte, rollback, clave producción independiente para promoción. Regla de rechazo: Datos públicos no ejecutables; sin clave real no hay update de producción. Estado: NOT_RUN.

## G04 · Fabricación ISO segura

Metas mínimas: M025,M027,M028,M029,M031,M033,M034,M035,M036,M170,M192. Evidencia: ISO real, firma oficial, xorriso, hashes y canarios virtuales. Regla de rechazo: Cero cambios en otros discos. Estado: NOT_RUN.

## G05 · Arranque por firmware

Metas mínimas: M041,M042,M043,M193. Evidencia: Arrancar ISO real en BIOS, UEFI y Secure Boot; capturas y logs. Regla de rechazo: No usar kernel/initrd directo como sustituto de boot ISO. Estado: NOT_RUN.

## G06 · Debian cifrado instalado

Metas mínimas: M047,M049,M050,M051,M053,M054,M056,M057,M058,M060,M186. Evidencia: Tres instalaciones VM por modalidad crítica, retirar ISO, desbloquear y login real. Regla de rechazo: Timeout V10 reproducido o causa no resuelta declarada; no ocultar prompt. Estado: NOT_RUN.

## G07 · Instalación offline

Metas mínimas: M022,M056,M059,M142. Evidencia: NIC ausente y bundle completo, primer arranque desde disco. Regla de rechazo: No prometer offline si requiere mirror. Estado: NOT_RUN.

## G08 · Seis escritorios y aislamiento

Metas mínimas: M061,M062,M063,M064,M065,M066,M067,M078,M079,M139. Evidencia: Seis sesiones reales, capturas, permisos de invitado, volver a BASE. Regla de rechazo: No sustituir screenshots por renders. Estado: NOT_RUN.

## G09 · Inventario y administración

Metas mínimas: M080,M084,M090,M091,M092,M093,M094,M095,M177. Evidencia: Instalación/remoción fixture y comparación con gestores reales. Regla de rechazo: Cero purga de esenciales o dependencias compartidas. Estado: NOT_RUN.

## G10 · Identidad y recuperación privada

Metas mínimas: M096,M097,M100,M101,M106,M109,M120,M122,M123,M128,M131,M198. Evidencia: Copia cifrada, invitado denegado, restauración offline y hashes. Regla de rechazo: No subir vault ni datos reales a GitHub. Estado: NOT_RUN.

## G11 · Cápsulas aisladas

Metas mínimas: M110,M111,M112,M113,M114,M115,M116,M117,M118,M119. Evidencia: Aislamiento fixture y persistencia compatible; reauth oficial. Regla de rechazo: No prometer cookies/passkeys revocadas o no exportables. Estado: NOT_RUN.

## G12 · Interrupciones y recuperación

Metas mínimas: M037,M127,M130,M144,M169,M178,M188. Evidencia: Cortes controlados en VM, backup restaurado y disco de reemplazo arrancado. Regla de rechazo: Ningún estado parcial se presenta como sano. Estado: NOT_RUN.

## G13 · Independencia y seguridad transversal

Metas mínimas: M133,M134,M135,M137,M138,M141,M142,M143,M171,M179,M180,M190. Evidencia: Red auditada, permisos, secretos, inyecciones y licencias. Regla de rechazo: Cero privilegios inesperados y publicación de secretos. Estado: NOT_RUN.

## G14 · Entrega reproducible

Metas mínimas: M149,M150,M151,M152,M153,M155,M156,M157,M158,M159,M160,M166,M167,M191,M194,M195,M196,M199,M200. Evidencia: Candidato congelado y trazabilidad de pruebas aplicables, regresiones, guion de usuario. Regla de rechazo: Sin PASS inventados ni huérfanos críticos. Estado: NOT_RUN.

## G15 · Aceptación física final

Metas mínimas: M035,M036,M045,M046,M160,M193,M194. Evidencia: Prueba no destructiva en equipos autorizados, USB descartable inequívoco; decisión humana final. Regla de rechazo: No reinstalar ThinkPad; hardware no disponible queda BLOCKED. Estado: NOT_RUN.
