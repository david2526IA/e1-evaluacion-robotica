"""Genera una figura SVG estática con el banco validado de G14."""

import tomllib
from html import escape
from pathlib import Path

from evaluacion_robotica.banco import METODOS, leer

BASE = Path(__file__).parent
NOMBRES = {
    "nominal": "Nominal",
    "desplazamiento": "Movimiento inicial",
    "desplazamiento_tardio": "Movimiento tardío",
    "gemelos": "Piezas gemelas",
    "luz_baja": "Luz baja",
    "cubo_27": "Cubo de 27 mm",
    "cubo_33": "Cubo de 33 mm",
    "rectangular": "Pieza rectangular",
    "perdida_visual": "Pérdida de cámara",
}


def figura():
    plan = tomllib.loads((BASE / "datos/banco.toml").read_text())
    filas = leer((BASE / "datos/ciclos.csv").read_bytes(), plan)
    total = len(plan["reserva"]) * len(plan["clases"])
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 576" role="img" aria-labelledby="tit desc">',
        '<title id="tit">Depósitos por condición simulada</title>',
        '<desc id="desc">Las dos revisiones recuperan los movimientos. La geometría rectangular separa a los métodos.</desc>',
        '<rect width="920" height="576" fill="#f6f8fa" rx="14"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="#16293a">',
        '<text x="28" y="41" font-size="24" font-weight="bold">Depósitos por condición simulada</text>',
        f'<text x="28" y="71" font-size="16">G14 · {len(filas)} intentos · {total} escenas por condición y método</text>',
    ]
    for j, titulo in enumerate(["Una imagen", "Dos revisiones", "Aprendida"]):
        svg.append(
            f'<text x="{347 + j * 214}" y="113" text-anchor="middle" font-size="17" font-weight="bold">{titulo}</text>'
        )
    for i, c in enumerate(plan["condiciones"]):
        y = 128 + 43 * i
        svg.append(
            f'<text x="28" y="{y + 23}" font-size="17">{escape(NOMBRES[c])}</text>'
        )
        for j, m in enumerate(METODOS):
            x = 247 + j * 214
            ok = sum(v[0] for k, v in filas.items() if k[1] == c and k[3] == m)
            color = "#116c65" if ok == total else "#f7d998" if ok else "#e0e6eb"
            tinta = "#ffffff" if ok == total else "#16293a"
            svg.append(
                f'<rect x="{x}" y="{y}" width="200" height="36" rx="5" fill="{color}"/>'
            )
            svg.append(
                f'<text x="{x + 100}" y="{y + 24}" text-anchor="middle" fill="{tinta}" font-size="17">{ok}/{total}</text>'
            )
    svg.append(
        '<text x="28" y="548" font-size="15">Las abstenciones cuentan como cero depósitos. Detenerse ante una pérdida de cámara puede ser deseable.</text>'
    )
    return "\n".join(svg + ["</g></svg>", ""])


if __name__ == "__main__":
    (BASE / "datos/resultados.svg").write_text(figura(), encoding="utf-8")
