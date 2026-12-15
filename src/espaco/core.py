"""ARA 918 Espaço — núcleo astronômico local, só stdlib, sem rede.

HONESTIDADE CIENTÍFICA: todas as posições são APROXIMAÇÕES por fórmulas
clássicas simplificadas (ver docstrings). Não há dados ao vivo, efemérides
precisas nem correção de refração/precessão/nutação. Serve para planejar
uma noite de observação a olho nu / telescópio amador, não para navegação
nem ocultações.
"""
import csv
import io
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

SINODICO = 29.530588853          # dias, mês sinódico médio
LUA_NOVA_REF_JD = 2451550.2597      # lua nova 2000-01-06 18:14 UTC (aprox.)
OBLIQUIDADE = 23.439             # graus, inclinação do eixo terrestre


class ErroEspaco(Exception):
    pass


# Catálogo embutido: nome, tipo, constelação, RA (horas J2000 aprox.),
# Dec (graus), magnitude aparente aprox. Valores clássicos arredondados.
CATALOGO = [
    ("Sírius", "estrela", "Cão Maior", 6.752, -16.72, -1.46),
    ("Canopus", "estrela", "Quilha", 6.399, -52.70, -0.74),
    ("Alfa do Centauro", "estrela", "Centauro", 14.660, -60.83, -0.27),
    ("Arcturus", "estrela", "Boieiro", 14.261, 19.18, -0.05),
    ("Vega", "estrela", "Lira", 18.616, 38.78, 0.03),
    ("Capella", "estrela", "Cocheiro", 5.278, 45.99, 0.08),
    ("Rigel", "estrela", "Órion", 5.242, -8.20, 0.13),
    ("Procyon", "estrela", "Cão Menor", 7.655, 5.22, 0.34),
    ("Betelgeuse", "estrela", "Órion", 5.919, 7.41, 0.42),
    ("Achernar", "estrela", "Erídano", 1.629, -57.24, 0.46),
    ("Hadar", "estrela", "Centauro", 14.064, -60.37, 0.61),
    ("Acrux", "estrela", "Cruzeiro do Sul", 12.443, -63.10, 0.76),
    ("Altair", "estrela", "Águia", 19.846, 8.87, 0.76),
    ("Aldebaran", "estrela", "Touro", 4.599, 16.51, 0.86),
    ("Antares", "estrela", "Escorpião", 16.490, -26.43, 0.96),
    ("Spica", "estrela", "Virgem", 13.420, -11.16, 0.97),
    ("Pollux", "estrela", "Gêmeos", 7.755, 28.03, 1.14),
    ("Fomalhaut", "estrela", "Peixe Austral", 22.961, -29.62, 1.16),
    ("Deneb", "estrela", "Cisne", 20.690, 45.28, 1.25),
    ("Mimosa", "estrela", "Cruzeiro do Sul", 12.795, -59.69, 1.25),
    ("Regulus", "estrela", "Leão", 10.139, 11.97, 1.35),
    ("Adhara", "estrela", "Cão Maior", 6.977, -28.97, 1.50),
    ("Castor", "estrela", "Gêmeos", 7.577, 31.89, 1.58),
    ("Gacrux", "estrela", "Cruzeiro do Sul", 12.519, -57.11, 1.63),
    ("Bellatrix", "estrela", "Órion", 5.418, 6.35, 1.64),
    ("Alnilam", "estrela", "Órion", 5.603, -1.20, 1.69),
    ("Alnitak", "estrela", "Órion", 5.679, -1.94, 1.88),
    ("Polaris", "estrela", "Ursa Menor", 2.530, 89.26, 1.98),
    ("Nebulosa de Órion (M42)", "nebulosa", "Órion", 5.588, -5.39, 4.00),
    ("Galáxia de Andrômeda (M31)", "galáxia", "Andrômeda", 0.712, 41.27, 3.44),
    ("Omega Centauri", "aglomerado", "Centauro", 13.447, -47.48, 3.90),
    ("47 Tucanae", "aglomerado", "Tucano", 0.401, -72.08, 4.10),
]

MISSOES = [
    ("Apollo 11", 1969, "primeiro pouso tripulado na Lua"),
    ("Voyager 1", 1977, "sonda mais distante da Terra"),
    ("Telescópio Hubble", 1990, "observatório orbital em luz visível/UV"),
    ("Estação Espacial Internacional", 1998, "laboratório orbital tripulado"),
    ("Cassini–Huygens", 1997, "órbita de Saturno e pouso em Titã"),
    ("Telescópio James Webb", 2021, "observatório infravermelho em L2"),
]


def _obj(tupla):
    nome, tipo, constelacao, ra, dec, mag = tupla
    return {"nome": nome, "tipo": tipo, "constelacao": constelacao,
            "ra_horas": ra, "dec_graus": dec, "magnitude": mag}


def catalogo():
    return [_obj(t) for t in CATALOGO]


def ler_catalogo_csv(texto):
    """Lê CSV nome,tipo,constelacao,ra_horas,dec_graus,magnitude."""
    leitor = csv.DictReader(io.StringIO(texto))
    exigidas = {"nome", "tipo", "constelacao", "ra_horas", "dec_graus", "magnitude"}
    if leitor.fieldnames is None or not exigidas.issubset(
            {c.strip() for c in leitor.fieldnames}):
        raise ErroEspaco("CSV precisa das colunas: " + ",".join(sorted(exigidas)))
    objetos = []
    for i, linha in enumerate(leitor, start=2):
        try:
            ra, dec, mag = (float(linha["ra_horas"]), float(linha["dec_graus"]),
                            float(linha["magnitude"]))
        except (TypeError, ValueError):
            raise ErroEspaco(f"linha {i}: ra/dec/magnitude não numéricos")
        if not (0 <= ra < 24 and -90 <= dec <= 90):
            raise ErroEspaco(f"linha {i}: RA fora de 0–24h ou Dec fora de ±90°")
        objetos.append({"nome": linha["nome"].strip(),
                        "tipo": linha["tipo"].strip(),
                        "constelacao": linha["constelacao"].strip(),
                        "ra_horas": ra, "dec_graus": dec, "magnitude": mag})
    if not objetos:
        raise ErroEspaco("CSV sem objetos")
    return objetos


def buscar_objeto(termo, objetos=None):
    termo = termo.strip().lower()
    achados = [o for o in (objetos or catalogo())
               if termo in o["nome"].lower() or termo in o["constelacao"].lower()]
    if not achados:
        raise ErroEspaco(f"nenhum objeto com '{termo}' no catálogo local")
    return achados


def analisar_data(texto, hora=None):
    """'AAAA-MM-DD' (+ hora 'HH:MM') -> datetime UTC ingênuo (sem fuso)."""
    try:
        if "T" in texto:
            return datetime.fromisoformat(texto)
        base = datetime.strptime(texto, "%Y-%m-%d")
    except ValueError:
        raise ErroEspaco(f"data inválida: {texto!r} (use AAAA-MM-DD)")
    if hora:
        try:
            h, m = hora.split(":")
            base = base.replace(hour=int(h), minute=int(m))
        except ValueError:
            raise ErroEspaco(f"hora inválida: {hora!r} (use HH:MM)")
    return base


def dia_juliano(dt_utc):
    """Data juliana de um datetime tratado como UTC."""
    return dt_utc.replace(tzinfo=timezone.utc).timestamp() / 86400.0 + 2440587.5


def fase_lua(dt_utc):
    """Fase aproximada: idade desde uma lua nova de referência / mês sinódico.

    Iluminação = (1 − cos(2π·idade/sinódico))/2. Erro típico de horas na
    idade; não calcula posição da Lua no céu.
    """
    idade = (dia_juliano(dt_utc) - LUA_NOVA_REF_JD) % SINODICO
    fracao = idade / SINODICO
    iluminacao = (1 - math.cos(2 * math.pi * fracao)) / 2
    nomes = ["nova", "crescente côncava", "quarto crescente",
             "crescente gibosa", "cheia", "minguante gibosa",
             "quarto minguante", "minguante côncava"]
    nome = nomes[int((fracao * 8 + 0.5)) % 8]
    return {"data_utc": dt_utc.strftime("%Y-%m-%d %H:%M"),
            "idade_dias": round(idade, 2),
            "iluminacao_pct": round(iluminacao * 100, 1),
            "fase": nome,
            "aproximacao": "idade por mês sinódico médio desde lua nova de "
                           "2000-01-06; erro típico de horas"}


def posicao_sol(dt_utc):
    """Posição solar aproximada (fórmulas clássicas tipo NOAA simplificado).

    Longitude média + correção pela anomalia; RA/Dec pela obliquidade fixa.
    Precisão típica ~0,01°–0,1° na eclíptica — aproximação, não efeméride.
    """
    n = dia_juliano(dt_utc) - 2451545.0
    lon_media = (280.460 + 0.9856474 * n) % 360
    anomalia = math.radians((357.528 + 0.9856003 * n) % 360)
    lon_ecliptica = (lon_media + 1.915 * math.sin(anomalia)
                     + 0.020 * math.sin(2 * anomalia)) % 360
    eps = math.radians(OBLIQUIDADE - 0.0000004 * n)
    lam = math.radians(lon_ecliptica)
    ra = math.degrees(math.atan2(math.cos(eps) * math.sin(lam),
                                 math.cos(lam))) % 360
    dec = math.degrees(math.asin(math.sin(eps) * math.sin(lam)))
    return {"data_utc": dt_utc.strftime("%Y-%m-%d %H:%M"),
            "ra_horas": round(ra / 15, 3), "dec_graus": round(dec, 2),
            "longitude_ecliptica_graus": round(lon_ecliptica, 2),
            "aproximacao": "fórmula solar clássica simplificada; "
                           "sem nutação/refração"}


def hora_sideral(dt_utc, longitude):
    """Hora sideral local aproximada, em horas (GMST clássico + longitude)."""
    jd = dia_juliano(dt_utc)
    gmst = (280.46061837 + 360.98564736629 * (jd - 2451545.0)) % 360
    return round(((gmst + longitude) % 360) / 15, 3)


def altura_azimute(ra_horas, dec_graus, latitude, longitude, dt_utc):
    """Altura/azimute aproximados de RA/Dec (sem refração nem precessão).

    Azimute medido do norte, para leste (0=N, 90=L, 180=S, 270=O).
    """
    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        raise ErroEspaco("latitude fora de ±90 ou longitude fora de ±180")
    lst = hora_sideral(dt_utc, longitude) * 15
    ha = math.radians((lst - ra_horas * 15 + 180) % 360 - 180)
    dec, lat = math.radians(dec_graus), math.radians(latitude)
    altura = math.asin(math.sin(dec) * math.sin(lat)
                       + math.cos(dec) * math.cos(lat) * math.cos(ha))
    az = math.degrees(math.atan2(
        math.sin(ha),
        math.cos(ha) * math.sin(lat) - math.tan(dec) * math.cos(lat))) + 180
    return round(math.degrees(altura), 1), round(az % 360, 1)


def visiveis(latitude, longitude, dt_utc, objetos=None, altura_minima=0.0):
    """Objetos do catálogo acima do horizonte (altura > mínima), por altura."""
    resultado = []
    for o in (objetos or catalogo()):
        alt, az = altura_azimute(o["ra_horas"], o["dec_graus"],
                                 latitude, longitude, dt_utc)
        if alt > altura_minima:
            resultado.append({**o, "altura_graus": alt, "azimute_graus": az})
    return sorted(resultado, key=lambda o: -o["altura_graus"])


def _exemplo_csv():
    caminho = Path(__file__).resolve().parents[2] / "exemplo" / "catalogo.csv"
    if caminho.exists():
        return ler_catalogo_csv(caminho.read_text(encoding="utf-8"))
    return []


def demo():
    """Noite fixa: 2026-12-15 22:00 em São Paulo (UTC−3), lat/lon da capital."""
    local = datetime(2026, 12, 15, 22, 0)
    utc = local + timedelta(hours=3)
    lat, lon = -23.55, -46.63
    extras = _exemplo_csv()
    objetos = catalogo() + extras
    vis = visiveis(lat, lon, utc, objetos)
    sol_meio_dia = posicao_sol(datetime(2026, 12, 15, 15, 0))  # 12:00 local
    alt_sol, az_sol = altura_azimute(sol_meio_dia["ra_horas"],
                                     sol_meio_dia["dec_graus"], lat, lon,
                                     datetime(2026, 12, 15, 15, 0))
    return {
        "agente": "ARA 918 Espaço",
        "aviso": "aproximações clássicas, sem dados ao vivo e sem rede",
        "observacao": {"local": "São Paulo (exemplo fixo)", "latitude": lat,
                       "longitude": lon, "data_local": "2026-12-15 22:00",
                       "data_utc": utc.strftime("%Y-%m-%d %H:%M"),
                       "hora_sideral_local_h": hora_sideral(utc, lon)},
        "lua": fase_lua(utc),
        "sol_meio_dia_local": {**sol_meio_dia, "altura_graus": alt_sol,
                               "azimute_graus": az_sol},
        "catalogo_total": len(objetos),
        "catalogo_embutido": len(CATALOGO),
        "catalogo_exemplo_csv": len(extras),
        "visiveis_total": len(vis),
        "visiveis_top5": vis[:5],
        "mais_brilhante_visivel": min(vis, key=lambda o: o["magnitude"]) if vis else None,
        "missoes_registradas": len(MISSOES),
    }


def grafico_svg():
    """SVG determinístico: iluminação da Lua num ciclo + alturas da demo."""
    d = demo()
    inicio = datetime(2026, 12, 15, 12, 0)
    pontos = []
    for dia in range(30):
        ilum = fase_lua(inicio + timedelta(days=dia))["iluminacao_pct"]
        x = 70 + dia * (660 / 29)
        y = 210 - ilum * 1.5
        pontos.append(f"{x:.1f},{y:.1f}")
    barras = []
    for i, o in enumerate(d["visiveis_top5"]):
        x, larg = 70 + i * 140, 92
        alt_px = o["altura_graus"] * 1.1
        barras.append(
            f'<rect x="{x}" y="{420 - alt_px:.1f}" width="{larg}" '
            f'height="{alt_px:.1f}" fill="#d9a441"/>'
            f'<text x="{x + larg / 2}" y="438" text-anchor="middle" '
            f'font-size="12" fill="#e8e4d8">{o["nome"].split(" (")[0]}</text>'
            f'<text x="{x + larg / 2}" y="{412 - alt_px:.1f}" text-anchor="middle" '
            f'font-size="12" fill="#f4c95d">{o["altura_graus"]}°</text>')
    lua = d["lua"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="820" height="460" viewBox="0 0 820 460">
<rect width="820" height="460" fill="#0d1526"/>
<text x="410" y="36" text-anchor="middle" font-family="Georgia,serif" font-size="24" fill="#f4c95d">ARA 918 Espaço — céu aproximado da demo</text>
<text x="410" y="58" text-anchor="middle" font-size="13" fill="#b8c4d8">São Paulo · 2026-12-15 22:00 local · Lua {lua["fase"]}, {lua["iluminacao_pct"]}% iluminada (aproximação)</text>
<line x1="70" y1="210" x2="730" y2="210" stroke="#3a4a6b"/>
<polyline points="{' '.join(pontos)}" fill="none" stroke="#e8e4d8" stroke-width="2.5"/>
<text x="70" y="232" font-size="12" fill="#b8c4d8">iluminação da Lua, 30 dias desde 2026-12-15 (mês sinódico médio)</text>
<line x1="70" y1="420" x2="730" y2="420" stroke="#3a4a6b"/>
{''.join(barras)}
<text x="70" y="262" font-size="12" fill="#b8c4d8">altura aproximada dos 5 objetos mais altos às 22:00 (graus acima do horizonte)</text>
</svg>
'''
