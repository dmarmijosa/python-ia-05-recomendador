import json
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from recomendar import CATALOGO_DEMO, cargar_catalogo, normalizar, recomendar


RAIZ = Path(__file__).resolve().parents[1]


class RecomendadorTest(unittest.TestCase):
    def setUp(self):
        self.catalogo = cargar_catalogo(CATALOGO_DEMO)

    def test_normaliza_mayusculas_acentos_y_espacios(self):
        self.assertEqual(normalizar("  VISUALIZACIÓN   DE Datos "), "visualizacion de datos")

    def test_calcula_jaccard_exacto_y_ordena_empates_por_id(self):
        resultados = recomendar(self.catalogo, ["datos", "VISUALIZACIÓN", "datos"])
        self.assertEqual([resultado.recurso.identificador for resultado in resultados], ["c02", "l02"])
        self.assertEqual(resultados[0].coincidencias, ("datos", "visualizacion"))
        self.assertEqual(resultados[0].puntuacion, Fraction(2, 3))

    def test_filtra_tipo_y_aplica_limite(self):
        resultados = recomendar(self.catalogo, ["robots"], tipo="película", limite=1)
        self.assertEqual([resultado.recurso.identificador for resultado in resultados], ["p01"])

    def test_arranque_en_frio_reparte_tipos_sin_puntuacion(self):
        resultados = recomendar(reversed(self.catalogo), [], limite=4)
        self.assertEqual(
            [resultado.recurso.identificador for resultado in resultados],
            ["c01", "l01", "p01", "c02"],
        )
        self.assertTrue(all(resultado.puntuacion is None for resultado in resultados))

    def test_interes_desconocido_no_finge_personalizacion(self):
        self.assertEqual(recomendar(self.catalogo, ["desconocido"]), [])

    def test_rechaza_ids_duplicados(self):
        entrada = {"id": "duplicado", "titulo": "Ejemplo", "tipo": "libro", "etiquetas": ["datos"]}
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "catalogo.json"
            ruta.write_text(json.dumps([entrada, entrada]), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicado"):
                cargar_catalogo(ruta)

    def test_cli_muestra_motivo_y_puntuacion(self):
        proceso = subprocess.run(
            [sys.executable, str(RAIZ / "recomendar.py"), "--interes", "visualización", "--limite", "1"],
            capture_output=True, text=True, check=True,
        )
        self.assertIn("Exploración de datos [curso]", proceso.stdout)
        self.assertIn("0.33; coincide en: visualizacion", proceso.stdout)

    def test_cli_limite_invalido_no_muestra_traceback(self):
        proceso = subprocess.run(
            [sys.executable, str(RAIZ / "recomendar.py"), "--limite", "0"],
            capture_output=True, text=True,
        )
        self.assertEqual(proceso.returncode, 2)
        self.assertIn("El límite debe ser mayor que cero", proceso.stderr)
        self.assertNotIn("Traceback", proceso.stderr)


if __name__ == "__main__":
    unittest.main()
