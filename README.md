# Recomendador de contenidos por etiquetas

Un recomendador local que sugiere cursos, libros y películas de un catálogo ficticio. Explica cada sugerencia mostrando las etiquetas compartidas. Es una introducción al filtrado por contenido: no entrena un modelo ni consulta servicios externos.

## Probarlo

Requiere Python 3.11 o posterior. No hay dependencias externas.

```bash
python recomendar.py --interes datos --interes visualización --limite 2
python recomendar.py --tipo libro
python -m unittest discover -s tests -v
```

La primera consulta devuelve «Exploración de datos» y «Cuaderno visual de datos», ambas con puntuación 0,67. Al omitir los intereses se muestra una selección exploratoria en vez de presentar esos resultados como personalizados. Se puede pasar un catálogo propio (archivo JSON local con el mismo formato) mediante `--catalogo archivo.json`.

[Tutorial, formato de entrada y ejercicio](docs/tutorial.md).
