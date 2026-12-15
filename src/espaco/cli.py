import argparse
import json
import sys
from pathlib import Path

from . import __version__, core
from .server import servir

AJUDA = """ARA 918 Espaço — o céu da sua noite, calculado na sua máquina.

Uso: ara918 <comando> [opções]

Comandos:
  demo                          noite fixa de exemplo (offline, determinística)
  lua [--data AAAA-MM-DD] [--hora HH:MM]
                                fase aproximada da Lua (data/hora em UTC)
  sol [--data ...] [--hora ...] [--lat G] [--lon G]
                                posição solar aproximada (+ altura/azimute)
  visiveis [--lat G] [--lon G] [--data ...] [--hora ...] [--csv ARQUIVO]
                                objetos do catálogo acima do horizonte
  catalogo [--csv ARQUIVO]      lista o catálogo local (embutido ou CSV)
  objeto TERMO                  busca no catálogo (nome ou constelação)
  missoes                       missões históricas registradas
  grafico [ARQUIVO]             gera assets/grafico.svg (ou o caminho dado)
  serve [--porta N]             observatório web em 127.0.0.1:9180
  --version / --help            versão / esta ajuda

Datas e horas são UTC (demo: 2026-12-15 22:00 em São Paulo = 01:00 UTC do
dia 16). Tudo é aproximação clássica rotulada: sem dados ao vivo, sem rede.
"""


def _quando(p, resto, data_padrao="2026-12-15", hora_padrao="12:00"):
    p.add_argument("--data", default=data_padrao)
    p.add_argument("--hora", default=hora_padrao)
    a = p.parse_args(resto)
    return a, core.analisar_data(a.data, a.hora)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("help", "-h", "--help"):
        print(AJUDA)
        return 0
    if argv[0] in ("--version", "version"):
        print(f"ARA 918 Espaço {__version__}")
        return 0
    comando, resto = argv[0], argv[1:]
    p = argparse.ArgumentParser(prog=f"ara918 {comando}")
    try:
        if comando == "demo":
            print(json.dumps(core.demo(), ensure_ascii=False, indent=2))
        elif comando == "lua":
            _, dt = _quando(p, resto)
            print(json.dumps(core.fase_lua(dt), ensure_ascii=False, indent=2))
        elif comando == "sol":
            p.add_argument("--lat", type=float, default=-23.55)
            p.add_argument("--lon", type=float, default=-46.63)
            a, dt = _quando(p, resto, hora_padrao="15:00")
            sol = core.posicao_sol(dt)
            alt, az = core.altura_azimute(sol["ra_horas"], sol["dec_graus"],
                                          a.lat, a.lon, dt)
            print(json.dumps({**sol, "latitude": a.lat, "longitude": a.lon,
                              "altura_graus": alt, "azimute_graus": az},
                             ensure_ascii=False, indent=2))
        elif comando == "visiveis":
            p.add_argument("--lat", type=float, default=-23.55)
            p.add_argument("--lon", type=float, default=-46.63)
            p.add_argument("--csv")
            a, dt = _quando(p, resto, data_padrao="2026-12-16",
                            hora_padrao="01:00")
            objetos = (core.ler_catalogo_csv(
                Path(a.csv).read_text(encoding="utf-8")) if a.csv else None)
            vis = core.visiveis(a.lat, a.lon, dt, objetos)
            print(f"{len(vis)} objeto(s) acima do horizonte em "
                  f"{dt:%Y-%m-%d %H:%M} UTC, lat {a.lat}, lon {a.lon} "
                  f"(hora sideral local {core.hora_sideral(dt, a.lon)}h; "
                  f"aproximação, sem refração)")
            for o in vis:
                print(f"  {o['nome']:<32} {o['constelacao']:<18} "
                      f"mag {o['magnitude']:>5}  altura {o['altura_graus']:>5}°"
                      f"  azimute {o['azimute_graus']:>6}°")
        elif comando == "catalogo":
            p.add_argument("--csv")
            a = p.parse_args(resto)
            objetos = (core.ler_catalogo_csv(
                Path(a.csv).read_text(encoding="utf-8"))
                if a.csv else core.catalogo())
            for o in sorted(objetos, key=lambda x: x["magnitude"]):
                print(f"{o['nome']:<32} {o['tipo']:<10} {o['constelacao']:<18} "
                      f"RA {o['ra_horas']:>6}h  Dec {o['dec_graus']:>7}°  "
                      f"mag {o['magnitude']}")
            print(f"Total: {len(objetos)} objetos")
        elif comando == "objeto":
            p.add_argument("termo")
            a = p.parse_args(resto)
            for o in core.buscar_objeto(a.termo):
                print(json.dumps(o, ensure_ascii=False))
        elif comando == "missoes":
            for nome, ano, nota in core.MISSOES:
                print(f"{ano}  {nome} — {nota}")
        elif comando == "grafico":
            p.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
            a = p.parse_args(resto)
            Path(a.arquivo).parent.mkdir(parents=True, exist_ok=True)
            Path(a.arquivo).write_text(core.grafico_svg(), encoding="utf-8")
            print(f"Gráfico gerado em {a.arquivo}")
        elif comando == "serve":
            p.add_argument("--porta", type=int, default=9180)
            a = p.parse_args(resto)
            servir(a.porta)
        else:
            print(f"Comando desconhecido: {comando}\n\n{AJUDA}", file=sys.stderr)
            return 2
    except (core.ErroEspaco, OSError) as e:
        print(f"Erro: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
