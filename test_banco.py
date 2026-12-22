import tomllib
import unittest
from pathlib import Path

from evaluacion_robotica.banco import analizar, intervalo, leer
from evaluacion_robotica.potencia import curva, planificar

base = Path(__file__).parent
csv = base / "datos/ciclos.csv"
plan = base / "datos/banco.toml"


class Banco(unittest.TestCase):
    def setUp(self):
        self.plan = tomllib.loads(plan.read_text())
        self.datos = csv.read_bytes()

    def test_informe_reproducible(self):
        r = analizar(csv, plan)
        for valor in ("66/108", "78/108", "72/108", "rectangular | 6/12 | 6/12 | 0/12"):
            self.assertIn(valor, r)
        self.assertEqual(r + "\n", (base / "G14.md").read_text())

    def test_sin_fugas(self):
        self.plan["entrenamiento"].append(103)
        with self.assertRaisesRegex(ValueError, "reserva"):
            leer(self.datos, self.plan)

    def test_errores_de_registro(self):
        filas = self.datos.splitlines(keepends=True)
        for datos in (
            b"".join(filas[:-1]),
            self.datos + filas[1],
            self.datos.replace(b"True,False", b"True,True", 1),
            self.datos.replace(b"11.1,", b"nan,", 1),
        ):
            with self.assertRaises(ValueError):
                leer(datos, self.plan)

    def test_bloques_constantes(self):
        self.assertEqual(intervalo([5] * 6), (5, 5))


class Potencia(unittest.TestCase):
    def test_seis_discordancias(self):
        # Con seis pares, solo seis victorias en la misma dirección permiten rechazar.
        p = dict(curva(0.1, 0.3, 6))
        self.assertEqual(p[5], 0)
        self.assertAlmostEqual(p[6], 0.2**6 + 0.1**6)

    def test_limite(self):
        self.assertIn("No se alcanza", planificar(0.1, 0.3, limite=10))

    def test_imposible(self):
        with self.assertRaises(ValueError):
            planificar(0.4, 0.1)

    def test_plan_reproducible(self):
        r = planificar(0.1, 0.3)
        self.assertIn("249 pares", r)
        self.assertEqual(r + "\n", (base / "POTENCIA.md").read_text())
