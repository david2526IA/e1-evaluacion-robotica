"""Contratos de importación sin dependencias de entrenamiento."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from evaluacion_robotica.importador import comparar


class Importador(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.a, self.b = (Path(tmp.name) / n for n in ("a", "b"))

    def test_orden(self):
        base = Path(__file__).parent / "datos"
        texto = comparar(base / "lerobot_a.json", base / "lerobot_b.json")
        self.assertIn("0 y 1.", texto)
        self.assertIn("2/3", texto)

    def test_resumen(self):
        for ruta in (self.a, self.b):
            ruta.write_text(
                json.dumps(
                    {
                        "per_task": [
                            {
                                "task_group": "mesa",
                                "task_id": 2,
                                "metrics": {"successes": [True, False]},
                            }
                        ]
                    }
                )
            )
        texto = comparar(self.a, self.b)
        self.assertIn("mesa / 2", texto)
        self.assertNotIn("McNemar", texto)

    def test_rechazos(self):
        ep = {"seed": 1, "success": True}
        self.a.write_text(json.dumps({"per_episode": [ep]}))
        for filas in (
            [],
            [ep, ep],
            [dict(ep, seed=2)],
            [dict(ep, success="False")],
            [dict(ep, seed=None)],
        ):
            self.b.write_text(json.dumps({"per_episode": filas}))
            with self.assertRaises(ValueError):
                comparar(self.a, self.b)
