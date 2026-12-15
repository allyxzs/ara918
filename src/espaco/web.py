"""UI-objeto: observatório noturno — cúpula aberta, telescópio, constelações."""

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 918 Espaço — Observatório</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#070d1a;color:#e8e4d8;
font-family:Georgia,'Times New Roman',serif}
.ceu{position:relative;height:430px;overflow:hidden;
background:linear-gradient(#050914 0%,#0d1b38 55%,#1c2f52 82%,#2a3a2a 100%)}
.estrela{position:absolute;background:#fff;border-radius:50%;opacity:.85}
.constelacao{position:absolute;inset:0;width:100%;height:100%}
.lua{position:absolute;top:44px;right:90px;width:74px;height:74px;border-radius:50%;
background:#e9e2c8;box-shadow:0 0 34px #e9e2c866}
.lua .sombra{position:absolute;inset:0;border-radius:50%;background:#0d1b38;opacity:.92}
h1{position:absolute;top:22px;left:34px;margin:0;font-size:34px;color:#f4c95d;
letter-spacing:2px;text-shadow:0 2px 8px #000}
.slogan{position:absolute;top:66px;left:36px;color:#b8c4d8;font-style:italic}
.aviso{position:absolute;top:96px;left:36px;max-width:430px;color:#8fa3c4;
font-size:13px;line-height:1.45}
/* cúpula do observatório */
.observatorio{position:absolute;bottom:0;left:50%;transform:translateX(-50%);
width:430px;height:250px}
.base{position:absolute;bottom:0;left:35px;width:360px;height:96px;
background:linear-gradient(#4a4038,#33291f);border-radius:6px 6px 0 0}
.base:before{content:"";position:absolute;left:158px;bottom:0;width:44px;height:66px;
background:#191008;border-radius:22px 22px 0 0;box-shadow:inset 0 0 0 3px #6b5836}
.janela{position:absolute;bottom:44px;width:26px;height:32px;background:#f4c95d;
border:3px solid #241a0e;border-radius:13px 13px 0 0;opacity:.9}
.cupula{position:absolute;bottom:96px;left:55px;width:320px;height:160px;
background:radial-gradient(circle at 38% 22%,#7d8aa0,#46536b 55%,#2b3549);
border-radius:320px 320px 0 0;box-shadow:inset -18px 0 30px #0008}
.fenda{position:absolute;bottom:96px;left:196px;width:52px;height:168px;
background:#050914;transform:rotate(9deg);transform-origin:bottom center;
border-left:4px solid #8a97ad;border-right:4px solid #8a97ad}
/* telescópio apontando pela fenda */
.telescopio{position:absolute;bottom:128px;left:212px;width:210px;height:34px;
transform:rotate(-38deg);transform-origin:18px 17px;transition:transform 1.2s}
.tubo{position:absolute;inset:0;background:linear-gradient(#c9a24d,#8a6a24);
border-radius:8px;box-shadow:inset 0 -8px 10px #0007}
.tubo:before{content:"";position:absolute;right:-16px;top:-4px;width:22px;height:42px;
background:#5d4712;border-radius:5px}
.tubo:after{content:"";position:absolute;left:-14px;top:9px;width:16px;height:16px;
background:#2b3549;border-radius:50%}
.montagem{position:absolute;bottom:96px;left:214px;width:14px;height:52px;background:#1c2434}
.montagem:before,.montagem:after{content:"";position:absolute;top:44px;width:70px;
height:9px;background:#1c2434;border-radius:4px}
.montagem:before{left:-58px;transform:rotate(24deg)}
.montagem:after{left:2px;transform:rotate(-24deg)}
.chao{position:absolute;bottom:0;left:0;right:0;height:26px;background:#101a10}
.placa{max-width:980px;margin:-34px auto 34px;position:relative;z-index:2;
background:linear-gradient(#3a2f1c,#2a2113);border:2px solid #a07d2c;border-radius:12px;
padding:22px 26px;box-shadow:0 14px 40px #000a}
.placa h2{margin:0 0 4px;color:#f4c95d;letter-spacing:1px}
.placa p{color:#d8cdb2;line-height:1.55}
form{display:flex;flex-wrap:wrap;gap:10px;align-items:end;margin:14px 0}
label{font-size:13px;color:#b8a97e;display:flex;flex-direction:column;gap:4px}
input{background:#141b2c;color:#f0ead6;border:1px solid #a07d2c;border-radius:6px;
padding:8px;font-family:inherit}
button{background:#d9a441;color:#241a05;border:0;border-radius:6px;padding:10px 18px;
font-family:inherit;font-weight:bold;cursor:pointer}
table{width:100%;border-collapse:collapse;font-size:15px}
th,td{text-align:left;padding:6px 8px;border-bottom:1px solid #57471f}
th{color:#f4c95d}.resumo{display:flex;gap:26px;flex-wrap:wrap}
.resumo b{color:#f4c95d;font-size:20px}
footer{text-align:center;color:#6d7d9c;padding:0 0 28px;font-size:13px}
</style></head><body>
<div class="ceu" id="ceu">
<svg class="constelacao" viewBox="0 0 1200 430" preserveAspectRatio="none">
<!-- Cruzeiro do Sul (esq.) e Órion (dir.), linhas de constelação -->
<g stroke="#7d97c4" stroke-width="1.4" opacity=".75">
<polyline points="150,70 185,150 215,215" fill="none"/>
<polyline points="120,150 250,138" fill="none"/>
<polyline points="880,90 905,160 930,168 955,176 985,105" fill="none"/>
<polyline points="880,90 930,168 985,105" fill="none"/>
</g>
<g fill="#fff"><circle cx="150" cy="70" r="3.4"/><circle cx="185" cy="150" r="3"/>
<circle cx="215" cy="215" r="4"/><circle cx="120" cy="150" r="2.6"/>
<circle cx="250" cy="138" r="2.8"/><circle cx="880" cy="90" r="3.6"/>
<circle cx="905" cy="160" r="2.6"/><circle cx="930" cy="168" r="2.8"/>
<circle cx="955" cy="176" r="2.6"/><circle cx="985" cy="105" r="3.8"/></g>
<text x="118" y="250" fill="#8fa3c4" font-size="14" font-style="italic">Cruzeiro do Sul</text>
<text x="905" y="215" fill="#8fa3c4" font-size="14" font-style="italic">Órion</text>
</svg>
<div class="lua"><div class="sombra" id="sombraLua"></div></div>
<h1>ARA 918 · ESPAÇO</h1>
<div class="slogan">o céu da sua noite, calculado na sua máquina</div>
<div class="aviso">⚠ Aproximações clássicas (mês sinódico, fórmula solar,
hora sideral) — sem dados ao vivo, sem rede. Para planejar a observação,
não para navegação.</div>
<div class="observatorio">
<div class="fenda"></div><div class="cupula"></div>
<div class="montagem"></div>
<div class="telescopio" id="telescopio"><div class="tubo"></div></div>
<div class="base"><div class="janela" style="left:52px"></div>
<div class="janela" style="right:52px"></div></div>
</div><div class="chao"></div></div>

<div class="placa">
<h2>Diário de observação</h2>
<div class="resumo" id="resumo">carregando a noite da demo…</div>
<form id="form">
<label>Latitude <input id="lat" type="number" step="0.01" value="-23.55"></label>
<label>Longitude <input id="lon" type="number" step="0.01" value="-46.63"></label>
<label>Data (UTC) <input id="data" type="date" value="2026-12-16"></label>
<label>Hora (UTC) <input id="hora" type="time" value="01:00"></label>
<button type="submit">Apontar o telescópio</button>
</form>
<div id="resultado"></div>
<p style="font-size:13px">Altura/azimute aproximados de RA/Dec do catálogo
local (sem refração nem precessão). Azimute: 0°=norte, 90°=leste, 180°=sul,
270°=oeste.</p>
</div>
<footer>ARA 918 Espaço · 100% local em 127.0.0.1:9180 · catálogo embutido +
exemplo/catalogo.csv · nenhuma consulta sai desta máquina</footer>
<script>
// estrelas de fundo determinísticas
const ceu=document.getElementById('ceu');let s=918;
for(let i=0;i<130;i++){s=(s*1103515245+12345)%2147483648;const x=s%100;
s=(s*1103515245+12345)%2147483648;const y=s%62;
const e=document.createElement('div');e.className='estrela';
const t=1+(s%3);e.style.cssText=`left:${x}%;top:${y}%;width:${t}px;height:${t}px`;
ceu.appendChild(e);}
function tabela(objetos){
 if(!objetos.length)return '<p>Nenhum objeto do catálogo acima do horizonte.</p>';
 return '<table><tr><th>Objeto</th><th>Constelação</th><th>Mag.</th>'+
 '<th>Altura</th><th>Azimute</th></tr>'+objetos.map(o=>
 `<tr><td>${o.nome}</td><td>${o.constelacao}</td><td>${o.magnitude}</td>`+
 `<td>${o.altura_graus}°</td><td>${o.azimute_graus}°</td></tr>`).join('')+'</table>';}
fetch('/api/demo').then(r=>r.json()).then(d=>{
 document.getElementById('sombraLua').style.transform=
   `translateX(${d.lua.iluminacao_pct*0.62}px)`;
 document.getElementById('resumo').innerHTML=
  `<span>Lua <b>${d.lua.fase}</b> · ${d.lua.iluminacao_pct}% iluminada · idade ${d.lua.idade_dias} d</span>`+
  `<span>Sol ao meio-dia <b>${d.sol_meio_dia_local.altura_graus}°</b> de altura</span>`+
  `<span><b>${d.visiveis_total}</b> de ${d.catalogo_total} objetos visíveis às 22:00 em São Paulo</span>`;
 document.getElementById('resultado').innerHTML=
  '<p>Mais altos na noite da demo (2026-12-15 22:00 local):</p>'+tabela(d.visiveis_top5);
});
document.getElementById('form').addEventListener('submit',async ev=>{
 ev.preventDefault();
 const q=new URLSearchParams({lat:lat.value,lon:lon.value,data:data.value,hora:hora.value});
 const r=await fetch('/api/visiveis?'+q);const d=await r.json();
 document.getElementById('telescopio').style.transform=
   `rotate(${-18-(d.objetos&&d.objetos[0]?d.objetos[0].altura_graus*0.55:20)}deg)`;
 document.getElementById('resultado').innerHTML=d.erro?('<p>'+d.erro+'</p>'):
  `<p>${d.total} objeto(s) acima do horizonte · hora sideral local ${d.hora_sideral_local_h}h · Lua ${d.lua.fase} (${d.lua.iluminacao_pct}%)</p>`+tabela(d.objetos);
});
</script></body></html>
"""
