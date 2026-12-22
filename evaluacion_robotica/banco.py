"""Revisión del banco reservado de G14. La unidad de remuestreo es la semilla."""

import csv
import hashlib
import io
import tomllib
from collections import Counter
from itertools import combinations, product
from math import isfinite
from statistics import quantiles

METODOS = ("una_imagen", "dos_revisiones", "aprendida")


def leer(datos, plan):
    """Exige la cuadrícula completa para impedir la selección de resultados favorables."""
    semillas = plan["reserva"]
    if set(semillas) & set(plan["entrenamiento"] + plan["desarrollo"]):
        raise ValueError("Hay semillas de reserva usadas en desarrollo o entrenamiento")
    for campo in ("reserva", "condiciones", "clases"):
        valores = plan[campo]
        if not valores or len(set(valores)) != len(valores):
            raise ValueError(f"Lista vacía o con duplicados en {campo}")
    if len(semillas) != 6:
        raise ValueError("Este protocolo requiere seis semillas de reserva")
    esperados = set(product(semillas, plan["condiciones"], plan["clases"], METODOS))
    registros = {}
    lector = csv.DictReader(io.StringIO(datos.decode("utf-8-sig")))
    if not lector.fieldnames or len(set(lector.fieldnames)) != len(lector.fieldnames):
        raise ValueError("Cabecera vacía o repetida")
    for i, r in enumerate(lector, 2):
        if None in r or None in r.values():
            raise ValueError(f"Fila incompleta o con columnas extra en línea {i}")
        clave = int(r["semilla"]), r["condicion"], r["clase"], r["metodo"]
        if clave not in esperados or clave in registros:
            raise ValueError(f"Caso inesperado o repetido en línea {i}: {clave}")
        if any(r[k] not in ("True", "False") for k in ("exito", "abstencion")):
            raise ValueError(f"Valor no booleano en línea {i}")
        ok, retirada = r["exito"] == "True", r["abstencion"] == "True"
        if ok == bool(r["motivo"].strip()) or (ok and retirada):
            raise ValueError(f"Resultado incoherente en línea {i}")
        t = float(r["duracion_sim_s"])
        if not isfinite(t) or t < 0:
            raise ValueError(f"Duración inválida en línea {i}")
        registros[clave] = (int(ok), int(retirada), r["motivo"])
    if faltan := esperados - registros.keys():
        raise ValueError(f"Faltan {len(faltan)} registros. Primero: {min(faltan)}")
    return registros


def intervalo(diferencias):
    """Bootstrap percentil exhaustivo de seis bloques, con reemplazo."""
    n = len(diferencias)
    muestras = [sum(m) / n for m in product(diferencias, repeat=n)]
    q = quantiles(muestras, n=40, method="inclusive")
    return q[0], q[-1]


def analizar(csv_path, plan_path):
    datos = csv_path.read_bytes()
    config = plan_path.read_bytes()
    plan = tomllib.loads(config.decode())
    registros = leer(datos, plan)
    semillas, condiciones, clases = (
        plan[k] for k in ("reserva", "condiciones", "clases")
    )
    n = len(registros) // 3
    lineas = [
        "# G14 · Evaluación de recogida simulada",
        "",
        f"{len(registros)} intentos · {n} escenas emparejadas · {len(semillas)} semillas. Cada método recibe las mismas escenas.",
        "",
        "| Método | Depósitos | Tasa | Abstenciones | Otros fallos |",
        "|---|---:|---:|---:|---:|",
    ]
    for m in METODOS:
        filas = [v for k, v in registros.items() if k[-1] == m]
        ok, ab = sum(v[0] for v in filas), sum(v[1] for v in filas)
        lineas.append(f"| {m} | {ok}/{n} | {ok / n:.1%} | {ab} | {n - ok - ab} |")
    lineas += [
        "",
        "## Depósitos por condición",
        "",
        "| Condición | Una imagen | Dos revisiones | Aprendida |",
        "|---|---:|---:|---:|",
    ]
    for c in condiciones:
        tasas = [
            sum(registros[s, c, k, m][0] for s, k in product(semillas, clases))
            for m in METODOS
        ]
        lineas.append(
            "| "
            + c
            + " | "
            + " | ".join(f"{x}/{len(semillas) * len(clases)}" for x in tasas)
            + " |"
        )
    lineas += [
        "",
        "## Diferencias de tasa en puntos porcentuales",
        "",
        "| Comparación | Diferencia | Rango bootstrap central del 95 % |",
        "|---|---:|---:|",
    ]
    for a, b in combinations(METODOS, 2):
        deltas = [
            100
            * sum(
                registros[s, c, k, b][0] - registros[s, c, k, a][0]
                for c, k in product(condiciones, clases)
            )
            / (len(condiciones) * len(clases))
            for s in semillas
        ]
        lo, hi = intervalo(deltas)
        lineas.append(
            f"| {b} − {a} | {sum(deltas) / len(deltas):+.2f} | {lo:+.2f} a {hi:+.2f} |"
        )
    lineas += [
        "",
        "Cada remuestra conserva juntos los colores, las condiciones y los métodos de cada semilla. Se enumeran las 46 656 remuestras posibles. Con solo seis semillas, un rango estrecho o de ancho cero puede reflejar que todas repiten el mismo patrón. No mide la incertidumbre ante geometrías nuevas ni ante un robot físico.",
        "",
        "Una abstención cuenta como ausencia de depósito. Ante una pérdida de cámara, detenerse puede ser la conducta deseada. La tasa de depósitos por sí sola no mide seguridad.",
        "",
        "## Motivos registrados",
        "",
    ]
    for m in METODOS:
        causas = Counter(v[2] for k, v in registros.items() if k[-1] == m and not v[0])
        lineas.append(
            f"- **{m}** · "
            + (
                ", ".join(f"{k} ({v})" for k, v in sorted(causas.items()))
                or "sin fallos"
            )
        )
    lineas += [
        "",
        "## Trazabilidad",
        "",
        f"- CSV SHA-256 `{hashlib.sha256(datos).hexdigest()}`",
        f"- Plan SHA-256 `{hashlib.sha256(config).hexdigest()}`",
    ]
    return "\n".join(lineas)
