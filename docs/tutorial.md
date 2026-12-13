# Del catálogo a una recomendación

## 1. Representar recursos

Cada recurso tiene un identificador de texto único, un título, un tipo (`curso`, `libro` o `película`) y al menos una etiqueta. El catálogo es un array JSON UTF-8. Ejemplo:

```json
[
  {"id":"ejemplo-1","titulo":"Aprender con datos","tipo":"libro","etiquetas":["datos","principiante"]}
]
```

Guárdalo como `catalogo-local.json` y ejecuta `python recomendar.py --catalogo catalogo-local.json --interes datos`.

## 2. Comparar conjuntos

La consulta acepta una etiqueta por opción `--interes`; puedes repetirla. Las etiquetas se normalizan para ignorar mayúsculas, diferencias de espacios y diacríticos. Se calcula la similitud de **Jaccard**: número de etiquetas compartidas dividido por el número de etiquetas distintas presentes en la unión de los dos conjuntos. Si la consulta tiene `datos` y `visualización`, y el libro contiene ambas más `principiante`, la puntuación es 2/3. No es una probabilidad.

Solo se devuelven recursos con etiquetas compartidas. Los empates se ordenan primero por número de coincidencias y después por identificador. El filtro de tipo se aplica antes del ranking. La CLI muestra la puntuación redondeada, pero el orden se calcula con fracciones exactas.

## 3. Resolver el arranque en frío

Sin intereses no hay base para personalizar. El programa alterna curso, libro y película por identificador dentro de cada categoría. Si se pidió un único tipo, muestra solo ese tipo. Una consulta con intereses desconocidos no se sustituye por esa muestra: se avisa de que no hubo coincidencias.

## Límites, privacidad y ejercicio

Los contenidos son inventados y no se guardan búsquedas, perfiles ni historial. No uses catálogos privados en el repositorio. La coincidencia exacta no comprende sinónimos; eliminar diacríticos también puede confundir palabras distintas. Las etiquetas representan el criterio de quien creó el catálogo, no la calidad real del recurso; las categorías infrarrepresentadas tendrán menos exposición y el desempate no compensa ese sesgo.

**Ejercicio:** crea diez consultas de prueba, anota a mano qué recursos considerarías relevantes y compara la proporción relevante entre los tres primeros resultados antes y después de introducir un diccionario de sinónimos. No ajustes y evalúes con las mismas consultas: reserva algunas para comprobar que la mejora se mantiene.
