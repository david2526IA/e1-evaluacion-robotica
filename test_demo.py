"""Prueba la interfaz HTTP con los datos distribuidos, sin arrancar G14."""

import unittest
from importlib.util import find_spec
from threading import Thread
from urllib.error import HTTPError
from urllib.request import urlopen


@unittest.skipUnless(
    find_spec("markdown"), "Instala requirements-demo.txt para probar el visor"
)
class Visor(unittest.TestCase):
    def test_interfaz(self):
        from demo import Demo, HTTPServer

        with HTTPServer(("127.0.0.1", 0), Demo) as server:
            hilo = Thread(target=server.serve_forever, daemon=True)
            hilo.start()
            try:
                url = f"http://127.0.0.1:{server.server_port}/"
                for query, esperado in [("", "249 pares"), ("?m=15&c=30", "112 pares")]:
                    with urlopen(url + query, timeout=10) as r:
                        html = r.read().decode()
                        self.assertEqual(html.count("data:image/jpeg;base64,"), 2)
                        self.assertIn("78/108", html)
                        self.assertIn(esperado, html)
                with self.assertRaises(HTTPError) as error:
                    urlopen(url + "?m=40&c=30", timeout=10)
                self.assertEqual(error.exception.code, 400)
            finally:
                server.shutdown()
                hilo.join()
