"""Wilson y McNemar exacto, extraídos de M5 (91a72dc)."""

import math  # Raíces y coeficientes binomiales.
from statistics import NormalDist  # Cuantiles de la normal.

Z95 = NormalDist().inv_cdf(0.975)  # 1,959964: bilateral al 95 %.


def _comprobar(exitos: int, n: int) -> None:
    """Rechaza conteos imposibles."""
    if n < 1 or not 0 <= exitos <= n:  # Al menos un intento y éxitos dentro del rango.
        raise ValueError(
            f"conteo imposible: {exitos} de {n}"
        )  # Mensaje con los valores.


def wilson(exitos: int, n: int, z: float = Z95) -> tuple[float, float]:
    """Intervalo de Wilson de una proporción.

    Se prefiere a p ± z·√(p(1−p)/n), que con n pequeño o p cerca de 0 o 1 da intervalos absurdos.
    """
    _comprobar(exitos, n)  # Validar.
    p = exitos / n  # Proporción observada.
    denominador = 1 + z * z / n  # Término común.
    centro = (p + z * z / (2 * n)) / denominador  # Centro desplazado hacia 0,5.
    margen = (
        z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominador
    )  # Semiancho.
    bajo = (
        0.0 if exitos == 0 else max(0.0, centro - margen)
    )  # Exacto en el extremo (sin residuo flotante).
    alto = 1.0 if exitos == n else min(1.0, centro + margen)  # Igual arriba.
    return bajo, alto  # Dentro de [0, 1].


def mcnemar_exacto(solo_a: int, solo_b: int) -> float:
    """Valor p bilateral exacto para datos EMPAREJADOS.

    solo_a: condiciones donde acertó A y falló B; solo_b: al revés. Los empates no informan.
    """
    if solo_a < 0 or solo_b < 0:  # Conteos negativos no existen.
        raise ValueError("los conteos no pueden ser negativos")  # Aviso.
    n = solo_a + solo_b  # Pares discordantes.
    if n == 0:  # Sin discordancias no hay evidencia en ningún sentido.
        return 1.0  # Valor p máximo.
    cola = (
        sum(math.comb(n, k) for k in range(min(solo_a, solo_b) + 1)) / 2**n
    )  # Binomial(n, 1/2).
    return min(1.0, 2 * cola)  # Bilateral.
