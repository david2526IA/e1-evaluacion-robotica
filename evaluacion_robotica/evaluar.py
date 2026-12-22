import argparse
import csv
import math
import re

from evaluacion_robotica.proporciones import mcnemar_exacto, wilson

CAMPOS = [
    "sesion",
    "par",
    "politica",
    "orden",
    "config",
    "checkpoint_sha256",
    "exito",
    "segundos",
    "fallo",
    "clip",
]


def informe(archivo):
    filas = csv.DictReader(archivo)
    if filas.fieldnames != CAMPOS:
        raise ValueError("Cabecera esperada " + ",".join(CAMPOS))
    sesiones, configs, fallos = {}, {}, []
    for i, fila in enumerate(filas, 2):
        if None in fila or None in fila.values():
            raise ValueError(f"Fila {i} incompleta o con columnas extra")
        s, par, pol, orden, cfg, sha, ok, tiempo, fallo, clip = (
            fila[k].strip() for k in CAMPOS
        )
        if (
            not all((s, par, pol, cfg))
            or orden not in ("1", "2")
            or ok not in ("0", "1")
        ):
            raise ValueError(f"Identificador, orden o resultado inválido en fila {i}")
        if (
            not math.isfinite(float(tiempo))
            or float(tiempo) < 0
            or bool(fallo) != (ok == "0")
        ):
            raise ValueError(f"Duración o causa de fallo inválida en fila {i}")
        if sha and not re.fullmatch("[a-fA-F0-9]{64}", sha):
            raise ValueError(f"Huella inválida en fila {i}")
        if configs.setdefault(pol, (cfg, sha)) != (cfg, sha):
            raise ValueError(f"Cambio de configuración en {pol}")
        intentos = sesiones.setdefault(s, {})
        if pol in intentos or any(
            p != par or o == orden for p, o, _ in intentos.values()
        ):
            raise ValueError(f"Par distinto, política u orden repetido en {s}")
        intentos[pol] = par, orden, int(ok)
        if fallo:
            fallos.append(f"- {s}/{par} · {pol} · {fallo} · {clip or 'sin clip'}")
    if len(configs) != 2 or any(d.keys() != configs.keys() for d in sesiones.values()):
        raise ValueError("Se requieren dos políticas y un par completo por sesión")
    a, b = sorted(configs)
    n = len(sesiones)
    pares = [(d[a][2], d[b][2]) for d in sesiones.values()]
    x, y = pares.count((1, 0)), pares.count((0, 1))
    lineas = [f"## {n} sesiones emparejadas", ""]
    for j, pol in enumerate((a, b)):
        k = sum(p[j] for p in pares)
        lo, hi = wilson(k, n)
        lineas.append(
            f"- {pol} · {k}/{n} éxitos ({k / n:.1%}), IC 95 % de Wilson [{lo:.1%}, {hi:.1%}]"
        )
    lineas.extend(
        [
            "",
            f"Diferencia {b} − {a} de {100 * (y - x) / n:+.1f} puntos porcentuales.",
            f"Solo {a} gana en {x} pares y solo {b} en {y}. McNemar bilateral exacto p = {mcnemar_exacto(x, y):.5g}.",
            "",
            "## Fallos",
            "",
            *(fallos or ["Sin fallos."]),
        ]
    )
    return "\n".join(lineas)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(
        description="Dos políticas, un par por sesión independiente"
    )
    cli.add_argument("csv")
    args = cli.parse_args()
    try:
        with open(args.csv, encoding="utf-8-sig", newline="") as f:
            resultado = informe(f)
    except (OSError, ValueError, csv.Error) as error:
        cli.error(str(error))
    print("# E1 ·", args.csv, "\n")
    print(resultado)
