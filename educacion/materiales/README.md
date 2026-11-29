# Materiales reutilizables · Registro público v1

`catalogo.json` es un índice de recursos **públicamente compartibles** con ID estable, versión, materia, contenidos y enlace, consumido por el portal único. No es un depósito de entregas individuales.

El material académico canónico ya existente vive en el repositorio privado `JuanManuelPM/prometeo-education` (`content/subjects/`, `teacher-private/`, `schemas/`) y en los repositorios fuente del producto, como `jose-study`. No duplicar todo ni copiar PDF privados aquí.

Para añadir otro conjunto de ejercicios:
1. Recuperar la fuente real y verificar permisos, temario, clave de corrección y versión.
2. Crear/actualizar el artefacto maestro en el repositorio propietario.
3. Registrar solo su referencia pública permitida, metadatos y versión en `catalogo.json`.
4. La UI común carga el catálogo al abrirse, sin alterar el HTML del alumno.
5. Las asignaciones, entregas y soluciones particulares quedan en almacenamiento privado autenticado. Ese backend no existe todavía en V2.

El catálogo inicial incluye un material IGCSE de álgebra ya publicado y verificado. Otros PDFs anteriores permanecen como recursos históricos hasta revisar su archivo y canal adecuado.
