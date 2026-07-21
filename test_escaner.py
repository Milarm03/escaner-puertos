import socket
import threading
import unittest

from escaner import escanear, probar_puerto, rango, resolver


def servidor_temporal():
    """Levanta un socket en un puerto libre y devuelve (socket, puerto)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("127.0.0.1", 0))
    s.listen(1)
    return s, s.getsockname()[1]


class TestRango(unittest.TestCase):

    def test_uno_solo(self):
        self.assertEqual(rango("80"), [80])

    def test_intervalo(self):
        self.assertEqual(rango("80-83"), [80, 81, 82, 83])

    def test_lista(self):
        self.assertEqual(rango("22,80,443"), [22, 80, 443])

    def test_mezcla_y_ordena(self):
        self.assertEqual(rango("443,80-82,22"), [22, 80, 81, 82, 443])

    def test_sin_duplicados(self):
        self.assertEqual(rango("80,80,80"), [80])

    def test_descarta_fuera_de_rango(self):
        self.assertEqual(rango("0,80,99999"), [80])


class TestResolver(unittest.TestCase):

    def test_localhost(self):
        self.assertEqual(resolver("localhost"), "127.0.0.1")

    def test_ip_directa(self):
        self.assertEqual(resolver("127.0.0.1"), "127.0.0.1")

    def test_dominio_inventado(self):
        self.assertIsNone(resolver("esto-no-existe-12345.invalid"))


class TestProbarPuerto(unittest.TestCase):

    def test_puerto_abierto(self):
        srv, puerto = servidor_temporal()
        try:
            self.assertTrue(probar_puerto("127.0.0.1", puerto))
        finally:
            srv.close()

    def test_puerto_cerrado(self):
        # cerramos justo antes de probar, asi seguro que no escucha nadie
        srv, puerto = servidor_temporal()
        srv.close()
        self.assertFalse(probar_puerto("127.0.0.1", puerto, timeout=0.5))


class TestEscanear(unittest.TestCase):

    def test_encuentra_el_puerto_abierto(self):
        srv, puerto = servidor_temporal()

        # alguien tiene que aceptar la conexion o el banner se queda colgado
        hilo = threading.Thread(target=lambda: srv.accept(), daemon=True)
        hilo.start()

        try:
            ip, res = escanear("127.0.0.1", puertos=[puerto], con_banner=False)
            self.assertEqual(ip, "127.0.0.1")
            self.assertEqual(len(res), 1)
            self.assertEqual(res[0]["puerto"], puerto)
        finally:
            srv.close()

    def test_host_que_no_resuelve(self):
        ip, res = escanear("esto-no-existe-12345.invalid")
        self.assertIsNone(ip)
        self.assertEqual(res, [])


if __name__ == "__main__":
    unittest.main()
