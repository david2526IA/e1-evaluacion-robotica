"""Potencia de McNemar bilateral exacto para pares independientes."""

from itertools import accumulate


def paso(fila, p):
    """Distribución del número de éxitos tras añadir un ensayo Bernoulli."""
    return [
        x * (1 - p) + y * p for x, y in zip(fila + [0.0], [0.0] + fila, strict=True)
    ]


def curva(mejora, discordancia, limite):
    """Integra la probabilidad de rechazo sobre el número aleatorio de discordancias."""
    if not 0 < mejora <= discordancia <= 1 or not 1 <= limite <= 3000:
        raise ValueError(
            "Se requiere 0 < mejora ≤ discordancia ≤ 1 y entre 1 y 3000 pares"
        )
    # Entre pares discordantes, la mejora determina la probabilidad de que gane B.
    p = (1 + mejora / discordancia) / 2
    nula = alternativa = conteos = [1.0]
    rechazo = [0.0]
    for n in range(1, limite + 1):
        # Si hay n discordancias, bajo la hipótesis nula cada dirección es equiprobable.
        nula = paso(nula, 0.5)
        alternativa = paso(alternativa, p)
        k = sum(x <= 0.025 for x in accumulate(nula))
        rechazo.append(sum(alternativa[:k]) + sum(alternativa[n + 1 - k :]))
        # Si hay n pares en total, puede haber de 0 a n discordancias.
        conteos = paso(conteos, discordancia)
        yield n, sum(x * y for x, y in zip(conteos, rechazo, strict=True))


def planificar(mejora, discordancia, objetivo=0.8, limite=1000):
    if not 0 < objetivo < 1:
        raise ValueError("La potencia objetivo debe estar entre cero y uno")
    lineas = [
        "# Plan de comparación emparejada",
        "",
        f"Mejora mínima de {mejora * 100:g} puntos porcentuales y {discordancia:.1%} de pares discordantes. McNemar bilateral exacto con nivel del 5 %.",
        "",
        "| Pares independientes | Intentos | Potencia |",
        "|---:|---:|---:|",
    ]
    for n, p in curva(mejora, discordancia, limite):
        if n in (10, 20, 50, 100, 200, 500, limite) or p >= objetivo:
            lineas.append(f"| {n} | {2 * n} | {p:.2%} |")
        if p >= objetivo:
            lineas += [
                "",
                f"Primer tamaño que alcanza el {objetivo:.1%} de potencia bajo estos supuestos: **{n} pares ({2 * n} intentos)**.",
            ]
            break
    else:
        lineas += [
            "",
            f"No se alcanza el objetivo del {objetivo:.1%} en el intervalo explorado.",
        ]
    return "\n".join(
        lineas
        + [
            "",
            "Ejemplo de planificación, sin datos observados. Cada par requiere dos intentos en la misma condición. No aplicar a medidas repetidas dentro de una sesión.",
        ]
    )
