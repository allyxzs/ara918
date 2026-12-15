import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from . import core
from .web import PAGINA


def _float(q, nome, padrao):
    try:
        return float(q.get(nome, [padrao])[0])
    except ValueError:
        raise core.ErroEspaco(f"parâmetro {nome} não numérico")


def fazer_handler():
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def _json(self, codigo, obj):
            self._enviar(codigo, json.dumps(obj, ensure_ascii=False))

        def do_GET(self):
            u = urlparse(self.path)
            q = parse_qs(u.query)
            try:
                if u.path == "/":
                    self._enviar(200, PAGINA, "text/html; charset=utf-8")
                elif u.path == "/api/health":
                    self._json(200, {"ok": True, "agente": "ARA 918 Espaço"})
                elif u.path == "/api/demo":
                    self._json(200, core.demo())
                elif u.path == "/api/lua":
                    dt = core.analisar_data(q.get("data", ["2026-12-15"])[0],
                                            q.get("hora", ["12:00"])[0])
                    self._json(200, core.fase_lua(dt))
                elif u.path == "/api/sol":
                    dt = core.analisar_data(q.get("data", ["2026-12-15"])[0],
                                            q.get("hora", ["15:00"])[0])
                    lat, lon = _float(q, "lat", -23.55), _float(q, "lon", -46.63)
                    sol = core.posicao_sol(dt)
                    alt, az = core.altura_azimute(
                        sol["ra_horas"], sol["dec_graus"], lat, lon, dt)
                    self._json(200, {**sol, "altura_graus": alt,
                                     "azimute_graus": az})
                elif u.path == "/api/visiveis":
                    dt = core.analisar_data(q.get("data", ["2026-12-16"])[0],
                                            q.get("hora", ["01:00"])[0])
                    lat, lon = _float(q, "lat", -23.55), _float(q, "lon", -46.63)
                    vis = core.visiveis(lat, lon, dt)
                    self._json(200, {
                        "total": len(vis), "objetos": vis,
                        "hora_sideral_local_h": core.hora_sideral(dt, lon),
                        "lua": core.fase_lua(dt),
                        "aviso": "aproximações clássicas, sem dados ao vivo"})
                elif u.path == "/api/catalogo":
                    self._json(200, {"objetos": core.catalogo()})
                else:
                    self._json(404, {"erro": "rota não encontrada"})
            except core.ErroEspaco as e:
                self._json(400, {"erro": str(e)})

        def do_POST(self):
            self._json(405, {"erro": "método não permitido"})

        do_PUT = do_POST
        do_DELETE = do_POST
        do_PATCH = do_POST

    return Handler


def servir(porta=9180):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), fazer_handler())
    print(f"ARA 918 Espaço em http://127.0.0.1:{porta} (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
