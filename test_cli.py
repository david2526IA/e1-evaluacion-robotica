"""Verificación de entregables por la misma interfaz que utiliza el usuario."""

import subprocess
import sys
import unittest
from pathlib import Path


class Entrega(unittest.TestCase):
    def test_informes(self):
        raiz = Path(__file__).parent
        for nombre, orden in {
            "G14.md": "g14 datos/ciclos.csv datos/banco.toml",
            "informe.md": "pares sintetico.csv",
            "POTENCIA.md": "potencia --mejora .1 --discordancia .3",
            "LEROBOT.md": "lerobot datos/lerobot_a.json datos/lerobot_b.json",
        }.items():
            with self.subTest(nombre=nombre):
                salida = subprocess.check_output(
                    [sys.executable, "e1.py", *orden.split()], cwd=raiz, text=True
                )
                self.assertEqual(salida, (raiz / nombre).read_text(encoding="utf-8"))
