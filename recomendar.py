"""Recomendador explicable por contenido para un catálogo local."""

import argparse
import json
import sys
import unicodedata
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Iterable, Sequence


TIPOS = ("curso", "libro", "película")
CATALOGO_DEMO = Path(__file__).with_name("datos") / "catalogo.json"


def normalizar(texto: str) -> str:
    """Ignora mayúsculas, diacríticos y diferencias de espacios."""
    descompuesto = unicodedata.normalize("NFD", texto.casefold())
    sin_diacriticos = "".join(
        caracter for caracter in descompuesto if not unicodedata.combining(caracter)
    )
    return " ".join(sin_diacriticos.split())


@dataclass(frozen=True)
class Recurso:
    identificador: str
    titulo: str
    tipo: str
    etiquetas: frozenset[str]


@dataclass(frozen=True)
class Recomendacion:
    recurso: Recurso
    coincidencias: tuple[str, ...]
    puntuacion: Fraction | None


def cargar_catalogo(ruta: Path) -> list[Recurso]:
    entradas = json.loads(ruta.read_text(encoding="utf-8"))
    if not isinstance(entradas, list):
        raise ValueError("El catálogo debe ser una lista JSON.")
    catalogo = []
    identificadores = set()
    for fila, entrada in enumerate(entradas, start=1):
        if not isinstance(entrada, dict):
            raise ValueError(f"Entrada {fila}: se esperaba un objeto.")
        identificador = entrada.get("id")
        titulo = entrada.get("titulo")
        tipo = entrada.get("tipo")
        etiquetas = entrada.get("etiquetas")
        if not isinstance(identificador, str) or not identificador.strip():
            raise ValueError(f"Entrada {fila}: id inválido.")
        identificador = identificador.strip()
        if identificador in identificadores:
            raise ValueError(f"Entrada {fila}: id duplicado ({identificador}).")
        if not isinstance(titulo, str) or not titulo.strip() or tipo not in TIPOS:
            raise ValueError(f"Entrada {fila}: título o tipo inválido.")
        if not isinstance(etiquetas, list) or not etiquetas or not all(
            isinstance(etiqueta, str) and normalizar(etiqueta)
            for etiqueta in etiquetas
        ):
            raise ValueError(f"Entrada {fila}: etiquetas inválidas.")
        identificadores.add(identificador)
        catalogo.append(
            Recurso(
                identificador, titulo.strip(), tipo,
                frozenset(normalizar(etiqueta) for etiqueta in etiquetas),
            )
        )
    return catalogo


def recomendar(
    catalogo: Iterable[Recurso], intereses: Iterable[str],
    tipo: str | None = None, limite: int = 5,
) -> list[Recomendacion]:
    if limite < 1:
        raise ValueError("El límite debe ser mayor que cero.")
    etiquetas_buscadas = frozenset(filter(None, map(normalizar, intereses)))
    candidatos = [recurso for recurso in catalogo if tipo is None or recurso.tipo == tipo]
    if not etiquetas_buscadas:
        # Orden reproducible y alternancia de categorías, sin fingir personalización.
        grupos: dict[str, list[Recurso]] = {categoria: [] for categoria in TIPOS}
        for recurso in sorted(candidatos, key=lambda recurso: recurso.identificador):
            grupos[recurso.tipo].append(recurso)
        muestra = []
        for posicion in range(max(map(len, grupos.values()), default=0)):
            for grupo in grupos.values():
                if posicion < len(grupo):
                    muestra.append(Recomendacion(grupo[posicion], (), None))
                    if len(muestra) == limite:
                        return muestra
        return muestra

    resultados = []
    for recurso in candidatos:
        coincidencias = etiquetas_buscadas & recurso.etiquetas
        if coincidencias:
            puntuacion = Fraction(len(coincidencias), len(etiquetas_buscadas | recurso.etiquetas))
            resultados.append(Recomendacion(recurso, tuple(sorted(coincidencias)), puntuacion))
    resultados.sort(
        key=lambda resultado: (
            -resultado.puntuacion, -len(resultado.coincidencias),
            resultado.recurso.identificador,
        )
    )
    return resultados[:limite]


def main(argumentos: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalogo", type=Path, default=CATALOGO_DEMO)
    parser.add_argument("--interes", action="append", default=[], help="Repetible")
    parser.add_argument("--tipo", choices=TIPOS)
    parser.add_argument("--limite", type=int, default=5)
    opciones = parser.parse_args(argumentos)
    try:
        catalogo = cargar_catalogo(opciones.catalogo)
        resultados = recomendar(catalogo, opciones.interes, opciones.tipo, opciones.limite)
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    if not resultados:
        print("Sin recomendaciones. Prueba otras etiquetas o tipos.")
    for resultado in resultados:
        recurso = resultado.recurso
        detalle = (
            "exploración (sin intereses)"
            if resultado.puntuacion is None
            else f"{float(resultado.puntuacion):.2f}; coincide en: {', '.join(resultado.coincidencias)}"
        )
        print(f"{recurso.titulo} [{recurso.tipo}] — {detalle}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
