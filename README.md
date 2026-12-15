# ARA 918 Espaço

![Demonstração do ARA 918 Espaço](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="Logo do ARA 918 Espaço: observatório com cúpula e telescópio">

**O céu da sua noite, calculado na sua máquina.**

Astronomia local e privada: catálogo de estrelas e objetos de céu profundo,
fase da Lua, posição do Sol e o que está acima do horizonte na sua
latitude — tudo calculado na sua máquina, só com a biblioteca padrão do
Python, **sem rede e sem dados ao vivo**.

> ⚠️ **Honestidade científica:** tudo aqui é **aproximação por fórmulas
> clássicas simplificadas**, rotulada como tal na interface e nas saídas.
> A fase da Lua usa o mês sinódico médio desde uma lua nova de referência
> (erro típico de horas na idade); a posição solar usa a fórmula clássica
> simplificada (sem nutação); altura/azimute vêm de RA/Dec com hora sideral
> aproximada (sem refração nem precessão). Serve para planejar uma noite de
> observação a olho nu ou com telescópio amador — não para navegação,
> ocultações ou efemérides precisas. Não há posição de planetas nem dados
> em tempo real: "o céu em tempo real" aqui é o céu calculado para a data
> e hora que você informar.

## O que faz

- **Catálogo local** de 32 objetos (estrelas brilhantes, nebulosas,
  galáxias, aglomerados) com ascensão reta, declinação e magnitude —
  mais leitura de catálogos seus em CSV (`exemplo/catalogo.csv` traz 5
  objetos do hemisfério sul, como as Plêiades e as Nuvens de Magalhães).
- **Fase da Lua aproximada**: idade em dias, percentual iluminado e nome
  da fase para qualquer data.
- **Posição solar aproximada**: RA/declinação, longitude eclíptica e,
  dada a sua latitude/longitude, altura e azimute do Sol.
- **Visibilidade**: quais objetos do catálogo estão acima do horizonte
  numa data/hora e lugar, ordenados por altura, com azimute
  (0° = norte, 90° = leste, 180° = sul, 270° = oeste) e hora sideral local.
- **Missões históricas** registradas (Apollo 11, Voyager 1, Hubble,
  Cassini–Huygens, ISS, James Webb).
- **Observatório web**: cúpula aberta, telescópio que gira para o objeto
  mais alto, constelações do Cruzeiro do Sul e de Órion, Lua com a
  iluminação calculada e diário de observação — formulário chama a API
  local.

## Exemplo real (demo determinística)

`./bin/ara918 demo` fixa a noite de **2026-12-15 às 22:00 em São Paulo**
(lat −23,55, lon −46,63; 01:00 UTC do dia 16) e produz, sempre igual:

- Hora sideral local: **3,538 h**
- Lua: **quarto crescente, 41,7% iluminada, idade de 6,6 dias**
- Sol ao meio-dia local: declinação **−23,28°**, altura **89,5°**
  (quase a pino — perto do solstício de dezembro, o Sol passa quase pelo
  zênite de São Paulo), azimute 55,1°
- Catálogo: **37 objetos** (32 embutidos + 5 do `exemplo/catalogo.csv`),
  **22 visíveis** às 22:00
- Mais alto: **Rigel** (Órion), altura **61,1°**, azimute 62,1°; em seguida
  a Nebulosa de Órion (M42) a 55,3° e Alnilam a 52,6°
- Mais brilhante visível: **Sírius**, magnitude −1,46, altura 44,4°

![Observatório do ARA 918 com os dados da demo](assets/print.png)

![Gráfico gerado pelo próprio código: iluminação da Lua e alturas da demo](assets/grafico.svg)

O gráfico acima é gerado pelo próprio agente (`./bin/ara918 grafico`):
curva de iluminação da Lua por 30 dias e altura dos 5 objetos mais altos
da noite da demo — determinístico byte a byte.

## Como rodar (CLI)

Requer apenas Python 3.10+ (só biblioteca padrão).

```bash
./bin/ara918 demo                       # noite fixa de exemplo (JSON)
./bin/ara918 lua --data 2026-12-15      # fase da Lua (UTC)
./bin/ara918 sol --data 2026-12-15 --hora 15:00 --lat -23.55 --lon -46.63
./bin/ara918 visiveis --lat -23.55 --lon -46.63 --data 2026-12-16 --hora 01:00
./bin/ara918 visiveis --csv exemplo/catalogo.csv
./bin/ara918 catalogo                   # catálogo embutido, por magnitude
./bin/ara918 objeto Órion               # busca por nome ou constelação
./bin/ara918 missoes                    # missões históricas
./bin/ara918 grafico                    # regenera assets/grafico.svg
./bin/ara918 --version
```

Datas e horas são **UTC** (a demo usa 22:00 em São Paulo = 01:00 UTC).
Sem argumentos, `visiveis` usa São Paulo na noite da demo e só o catálogo
embutido: 19 objetos acima do horizonte, Rigel no topo a 61,1°.

Exemplo de saída de `./bin/ara918 lua --data 2026-12-15`:

```json
{
  "data_utc": "2026-12-15 12:00",
  "idade_dias": 6.05,
  "iluminacao_pct": 36.1,
  "fase": "quarto crescente"
}
```

(o JSON completo inclui o rótulo da aproximação usada.)

### Seu próprio catálogo (CSV)

Colunas: `nome,tipo,constelacao,ra_horas,dec_graus,magnitude`
(RA em horas decimais 0–24, Dec em graus −90 a 90). Veja
`exemplo/catalogo.csv` e use com `catalogo --csv` ou `visiveis --csv`.

## Interface web

```bash
./bin/ara918 serve          # http://127.0.0.1:9180
```

Observatório noturno com cúpula, telescópio, constelações e a Lua da
demo; o formulário (latitude, longitude, data e hora UTC) consulta a API
local, gira o telescópio para o objeto mais alto e lista o que está
acima do horizonte. HTML/CSS/JS inline, sem CDN nem fonte externa.

## API JSON (somente localhost)

| Rota | Descrição |
| --- | --- |
| `GET /` | observatório web |
| `GET /api/health` | `{"ok": true, "agente": "ARA 918 Espaço"}` |
| `GET /api/demo` | noite fixa da demo em JSON |
| `GET /api/lua?data=2026-12-15&hora=12:00` | fase aproximada da Lua |
| `GET /api/sol?data=2026-12-15&hora=15:00&lat=-23.55&lon=-46.63` | posição solar + altura/azimute |
| `GET /api/visiveis?lat=-23.55&lon=-46.63&data=2026-12-16&hora=01:00` | objetos acima do horizonte + Lua |
| `GET /api/catalogo` | catálogo embutido completo |

## Testes

```bash
make test        # ou: python3 -m unittest discover -s tests -v
make demo        # demonstração determinística
make grafico     # regenera assets/grafico.svg
make assets      # regenera print.png e demo.gif (requer Pillow, só p/ assets)
make check       # testes + demo + gráfico
```

Os testes conferem, entre outros: lua nova na data de referência e lua
cheia meio ciclo depois; declinação solar de ±23,44° nos solstícios e
~0° no equinócio; Polaris invisível de São Paulo; objeto no zênite a
90°; leitura/validação do CSV de exemplo; demo determinística; e o
servidor (`/api/health`, UI e `/api/visiveis`).

## Privacidade

100% local e privado: o servidor escuta só em `127.0.0.1:9180`, nenhum
comando acessa a rede, não há telemetria nem dependências externas
(só a biblioteca padrão do Python). Sua localização e seus catálogos
nunca saem da máquina.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [LICENSE](LICENSE).
