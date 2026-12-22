import unittest
from io import StringIO
from pathlib import Path

from evaluacion_robotica.evaluar import informe

datos = Path(__file__).with_name("sintetico.csv").read_text()


class Pruebas(unittest.TestCase):
    def test_piloto(self):
        salida = informe(StringIO(datos))
        for valor in ("1/4", "3/4", "+50.0", "p = 0.5", "agarre vacío"):
            self.assertIn(valor, salida)

    def test_mejora(self):
        filas = datos.splitlines()
        caso = [filas[0]]
        for i in range(6):
            caso.extend(f.replace("s1,", f"s{i},") for f in filas[1:3])
        self.assertIn("p = 0.03125", informe(StringIO("\n".join(caso))))

    def test_invalidos(self):
        for caso in (
            datos + datos.splitlines()[1],
            datos.rsplit("\n", 2)[0],
            datos.replace("B,2,", "B,1,"),
            datos.replace("5,deslizamiento", "nan,deslizamiento"),
            datos.replace("agarre vacío", ""),
            datos.replace("s1,p1,B", "s1,p2,B"),
        ):
            with self.subTest(caso=caso), self.assertRaises(ValueError):
                informe(StringIO(caso))
