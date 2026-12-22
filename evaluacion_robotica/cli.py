"""Entrada única para evaluar, auditar una reserva y planificar ensayos."""

import argparse
import csv
from pathlib import Path

from evaluacion_robotica.banco import analizar
from evaluacion_robotica.evaluar import informe
from evaluacion_robotica.potencia import planificar

from .importador import comparar


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    comandos = parser.add_subparsers(dest="accion", required=True)
    pares = comandos.add_parser("pares", help="Comparar dos políticas por sesión")
    pares.add_argument("csv", type=Path)
    g14 = comandos.add_parser("g14", help="Auditar las tres políticas en simulación")
    g14.add_argument("csv", type=Path)
    g14.add_argument("plan", type=Path)
    poder = comandos.add_parser(
        "potencia", help="Calcular el número de pares independientes"
    )
    poder.add_argument(
        "--mejora",
        type=float,
        required=True,
        help="Diferencia absoluta, por ejemplo 0.10",
    )
    poder.add_argument(
        "--discordancia",
        type=float,
        required=True,
        help="Fracción de pares donde solo una política acierta",
    )
    poder.add_argument("--objetivo", type=float, default=0.8)
    poder.add_argument("--limite", type=int, default=1000)
    robot = comandos.add_parser("lerobot", help="Comparar dos JSON de LeRobot")
    robot.add_argument("a", type=Path)
    robot.add_argument("b", type=Path)
    args = parser.parse_args()
    try:
        if args.accion == "lerobot":
            print(comparar(args.a, args.b))
        elif args.accion == "g14":
            print(analizar(args.csv, args.plan))
        elif args.accion == "pares":
            with args.csv.open(encoding="utf-8-sig", newline="") as f:
                print(f"# E1 · {args.csv.name}\n\n" + informe(f))
        else:
            print(
                planificar(args.mejora, args.discordancia, args.objetivo, args.limite)
            )
    except (csv.Error, ValueError, OSError, KeyError, TypeError) as error:
        parser.error(f"Datos inválidos o inaccesibles: {error}")


if __name__ == "__main__":
    main()
