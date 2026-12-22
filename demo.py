"""Visor local de resultados y calculadora de potencia de E1."""

import argparse
import base64
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from markdown import markdown

from evaluacion_robotica.banco import analizar
from evaluacion_robotica.potencia import planificar

raiz = Path(__file__).resolve().parent
d = raiz / "datos/demo"


def md(s):
    return markdown(s, extensions=["tables"])


def pagina(m=10, c=30):
    if not 0 < m <= c <= 100:
        raise ValueError(
            "La mejora debe estar entre 1 y el porcentaje de discordancia."
        )
    h = """<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>E1 · Comparación de políticas robóticas y cálculo de ensayos</title>
<style>body{background:#edf3f5;color:#142d40;font:16px/1.5 system-ui;margin:auto;max-width:1040px;padding:24px}section,article{background:white;border-radius:16px;padding:20px;margin:15px 0}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:15px}img{width:100%;border-radius:8px}a,button{background:#05655d;color:white;padding:10px 15px;border-radius:8px;text-decoration:none;border:0;cursor:pointer}h1,h2{line-height:1.2}nav{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px}table{border-collapse:collapse;width:100%;font-size:15px}td,th{padding:9px;border-bottom:1px solid #dae4e9}th{background:#e2f1ef}input{width:65px;font:inherit;padding:5px}section{overflow:auto}b{color:#05655d}code{overflow-wrap:anywhere}p{margin:9px 0}</style>
<nav><strong>E1 &nbsp; / &nbsp; Evaluación de políticas</strong><a href="http://127.0.0.1:8744/" target="_blank">G14 local · puerto 8744 ↗</a><a href="#banco">324 intentos</a><a href="#plan">Calcular ensayos</a></nav>
<h1>¿Qué pasa si la pieza se mueve?</h1>Dos ejecuciones grabadas de G14 · SO-101 simulado · pieza azul · desplazamiento de 13 mm · semilla 103<main>"""
    for k, t in [("una_imagen", "Una imagen"), ("aprendida", "Política aprendida")]:
        r = json.loads((d / (k + ".json")).read_text())
        img = base64.b64encode((d / (k + ".jpg")).read_bytes()).decode()
        estado = "Depósito verificado" if r["exito"] else "Fallo de elevación"
        h += f"""<article><b>{t} · {estado}</b><p><img alt="{t}" src="data:image/jpeg;base64,{img}"></p>{r["revisiones"]} revisiones · Elevación de {r["elevacion_mm"]} mm<p>Distancia final al destino · {r["error_deposito_mm"]} mm</p></article>"""
    h += (
        '</main>Para controlar el brazo, inicia G14 por separado. Estos dos ejemplos ilustran el efecto de volver a observar. El siguiente análisis usa la reserva guardada, sin añadir estas dos ejecuciones.<section id="banco">'
        + md(analizar(raiz / "datos/ciclos.csv", raiz / "datos/banco.toml"))
        + "</section>"
    )
    h += f"""<section id="plan"><h2>¿Cuántos intentos hacen falta?</h2><p>Un par son dos intentos en la misma escena. Hay discordancia cuando solo un método acierta.</p><form action="#plan">Mejora en puntos <input name="m" required type="number" min="1" max="100" value="{m}"> Discordancia (%) <input name="c" required type="number" min="1" max="100" value="{c}"> <button>Recalcular con E1</button></form>"""
    h += md(planificar(m / 100, c / 100))
    return h + "</section></html>"


class Demo(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path != "/":
            self.send_error(404)
            return
        try:
            q = parse_qs(url.query, max_num_fields=2)
            data = pagina(int(q.get("m", [10])[0]), int(q.get("c", [30])[0])).encode()
            estado = 200
        except (ValueError, OverflowError):
            data = '<meta charset="utf-8"><p>Usa números enteros entre 1 y 100. La mejora no puede superar la discordancia.</p><a href="/#plan">Volver a la calculadora</a>'.encode()
            estado = 400
        self.send_response(estado)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--puerto", type=int, default=8745)
    args = cli.parse_args()
    with HTTPServer(("127.0.0.1", args.puerto), Demo) as server:
        print(
            f"Abre http://127.0.0.1:{server.server_port}/ · Ctrl+C para terminar",
            flush=True,
        )
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
