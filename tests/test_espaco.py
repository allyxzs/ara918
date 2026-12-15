import io
import json
import os
import sys
import threading
import unittest
import urllib.request
from contextlib import redirect_stdout
from datetime import datetime
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from espaco import cli, core
from espaco.server import fazer_handler

RAIZ = Path(__file__).resolve().parents[1]


class TestLuaESol(unittest.TestCase):
    def test_lua_nova_referencia(self):
        lua = core.fase_lua(datetime(2000, 1, 6, 18, 14))
        self.assertLess(lua["idade_dias"], 0.1)
        self.assertLess(lua["iluminacao_pct"], 1)
        self.assertEqual(lua["fase"], "nova")

    def test_lua_cheia_meio_ciclo(self):
        lua = core.fase_lua(datetime(2000, 1, 21, 12, 0))  # ~14,7 dias depois
        self.assertGreater(lua["iluminacao_pct"], 95)
        self.assertEqual(lua["fase"], "cheia")

    def test_solsticio_dezembro_declina_sul(self):
        sol = core.posicao_sol(datetime(2026, 12, 21, 12, 0))
        self.assertAlmostEqual(sol["dec_graus"], -23.44, delta=0.5)

    def test_solsticio_junho_declina_norte(self):
        sol = core.posicao_sol(datetime(2026, 6, 21, 12, 0))
        self.assertAlmostEqual(sol["dec_graus"], 23.44, delta=0.5)

    def test_equinoxio_declina_perto_zero(self):
        sol = core.posicao_sol(datetime(2026, 3, 20, 12, 0))
        self.assertAlmostEqual(sol["dec_graus"], 0, delta=1.5)


class TestVisibilidade(unittest.TestCase):
    def test_polaris_invisivel_do_sul(self):
        # Polaris (Dec +89°) nunca sobe em São Paulo (lat −23,55)
        alt, _ = core.altura_azimute(2.53, 89.26, -23.55, -46.63,
                                     datetime(2026, 12, 16, 1, 0))
        self.assertLess(alt, 0)

    def test_objeto_no_zenite(self):
        # objeto com Dec = latitude, no meridiano local -> altura ~90°
        dt = datetime(2026, 12, 16, 1, 0)
        lst = core.hora_sideral(dt, -46.63)
        alt, _ = core.altura_azimute(lst, -23.55, -23.55, -46.63, dt)
        self.assertAlmostEqual(alt, 90, delta=0.2)

    def test_visiveis_ordenados_e_acima_do_horizonte(self):
        vis = core.visiveis(-23.55, -46.63, datetime(2026, 12, 16, 1, 0))
        self.assertTrue(vis)
        self.assertTrue(all(o["altura_graus"] > 0 for o in vis))
        alturas = [o["altura_graus"] for o in vis]
        self.assertEqual(alturas, sorted(alturas, reverse=True))
        self.assertNotIn("Polaris", [o["nome"] for o in vis])

    def test_latitude_invalida(self):
        with self.assertRaises(core.ErroEspaco):
            core.altura_azimute(1, 0, 123, 0, datetime(2026, 1, 1))


class TestCatalogo(unittest.TestCase):
    def test_catalogo_embutido(self):
        objetos = core.catalogo()
        self.assertGreaterEqual(len(objetos), 30)
        sirius = core.buscar_objeto("sírius")[0]
        self.assertEqual(sirius["magnitude"], -1.46)

    def test_csv_exemplo(self):
        texto = (RAIZ / "exemplo" / "catalogo.csv").read_text(encoding="utf-8")
        objetos = core.ler_catalogo_csv(texto)
        self.assertEqual(len(objetos), 5)
        self.assertIn("Plêiades (M45)", [o["nome"] for o in objetos])

    def test_csv_invalido(self):
        with self.assertRaises(core.ErroEspaco):
            core.ler_catalogo_csv("a,b\n1,2\n")
        with self.assertRaises(core.ErroEspaco):
            core.ler_catalogo_csv(
                "nome,tipo,constelacao,ra_horas,dec_graus,magnitude\n"
                "X,estrela,Y,99,0,1\n")


class TestDemoECli(unittest.TestCase):
    def test_demo_deterministica(self):
        self.assertEqual(core.demo(), core.demo())
        d = core.demo()
        self.assertEqual(d["catalogo_total"],
                         d["catalogo_embutido"] + d["catalogo_exemplo_csv"])
        self.assertGreater(d["visiveis_total"], 0)
        self.assertEqual(len(d["visiveis_top5"]), 5)

    def test_cli_demo_e_versao(self):
        saida = io.StringIO()
        with redirect_stdout(saida):
            self.assertEqual(cli.main(["demo"]), 0)
        self.assertEqual(json.loads(saida.getvalue())["agente"], "ARA 918 Espaço")
        saida = io.StringIO()
        with redirect_stdout(saida):
            self.assertEqual(cli.main(["--version"]), 0)
        self.assertIn("1.0.0", saida.getvalue())

    def test_cli_lua_e_desconhecido(self):
        saida = io.StringIO()
        with redirect_stdout(saida):
            self.assertEqual(cli.main(["lua", "--data", "2026-12-15"]), 0)
        self.assertIn("iluminacao_pct", json.loads(saida.getvalue()))
        self.assertEqual(cli.main(["nada"]), 2)

    def test_grafico_deterministico(self):
        self.assertEqual(core.grafico_svg(), core.grafico_svg())
        self.assertIn("<svg", core.grafico_svg())


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), fazer_handler())
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{caminho}", timeout=5) as r:
            return r.status, r.read().decode("utf-8")

    def test_health_e_ui(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(corpo)["ok"])
        status, corpo = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("ARA 918", corpo)
        self.assertIn("Aproximações", corpo)

    def test_rota_visiveis(self):
        status, corpo = self._get(
            "/api/visiveis?lat=-23.55&lon=-46.63&data=2026-12-16&hora=01:00")
        dados = json.loads(corpo)
        self.assertEqual(status, 200)
        self.assertGreater(dados["total"], 0)
        self.assertIn("lua", dados)


if __name__ == "__main__":
    unittest.main()
