#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera la PROPUESTA visual del panel en 4 secciones (mockup con datos reales)."""
import sys, os, json, html, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xml.etree.ElementTree as ET
from visor_epen import construir_caso, leer_xml_bytes

def casos_de(paths):
    out = []
    for p in paths:
        nombre, data = leer_xml_bytes(p)
        c = construir_caso(nombre, ET.fromstring(data))
        if c:
            out.append(c)
    return out

TEMPLATE = r"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>__TITULO__</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>
:root{--b:#0f3e6e;--b2:#1d5fa8;--bg:#eef2f6;--card:#fff;--line:#dde4ec;--txt:#1b2733;--mut:#6b7a8d;
--ok:#2e7d46;--rojo:#d14343;--ambar:#e0922f}
*{box-sizing:border-box}html,body{height:100%}
body{margin:0;font:14px/1.45 system-ui,Segoe UI,Roboto,Arial;color:var(--txt);background:linear-gradient(180deg,#eef2f6,#e6edf5)}
header{background:linear-gradient(90deg,var(--b),var(--b2));color:#fff;padding:9px 16px;display:flex;align-items:center;gap:16px;flex-wrap:wrap;box-shadow:0 2px 10px rgba(15,62,110,.25);position:relative;z-index:5}
header h1{margin:0;font-size:16px;font-weight:700;white-space:nowrap}
header .sub{opacity:.8;font-size:11.5px}
.tools{margin-left:auto;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.tools input{width:300px;max-width:42vw;padding:8px 11px;border:0;border-radius:7px;font-size:14px}
.btn{border:0;border-radius:7px;padding:8px 12px;font-size:13px;font-weight:600;cursor:pointer;color:#fff;background:rgba(255,255,255,.18)}
.btn:hover{background:rgba(255,255,255,.3)}
.btn.g{background:#2e7d46}.btn.g:hover{background:#246b3a}
.wrap{display:flex;height:calc(100vh - 52px)}
.lado{width:290px;min-width:250px;background:var(--card);border-right:1px solid var(--line);display:flex;flex-direction:column}
.lcap{padding:9px 12px;color:var(--mut);font-size:12px;border-bottom:1px solid var(--line)}
.lista{overflow:auto;flex:1}
.item{padding:9px 12px;border-bottom:1px solid #eef1f5;cursor:pointer}
.item:hover{background:#f0f5fb}.item.sel{background:#e6f0fb;border-left:3px solid var(--b2)}
.item .cp{font-weight:700;font-size:13.5px;display:flex;justify-content:space-between;align-items:center;gap:6px}
.item .vn{font-weight:600;font-size:10px;color:#fff;background:var(--b2);border-radius:20px;padding:1px 7px;white-space:nowrap}
.item .loc{color:var(--mut);font-size:11.5px;margin:1px 0 7px;padding-bottom:6px;border-bottom:1px dashed #e6ecf3}
.item .kv{display:flex;gap:7px;font-size:12px;margin:3px 0;line-height:1.3}
.item .kv .lab{color:var(--mut);min-width:74px;font-size:9.5px;text-transform:uppercase;letter-spacing:.3px;padding-top:2px}
.item .kv .val{font-weight:600;flex:1;word-break:break-word}
.badge{display:inline-block;color:#fff;border-radius:20px;padding:0 6px;font-size:10.5px;margin-left:4px}
.badge.rojo{background:var(--rojo)}.badge.ambar{background:var(--ambar)}
.main{flex:1;display:flex;flex-direction:column;overflow:hidden}
.alertbar{padding:7px 14px;background:#fff6f6;border-bottom:1px solid #f0d8d8;font-size:12.5px;color:#8a2a2a;display:flex;gap:14px;flex-wrap:wrap;align-items:center}
.alertbar b{color:#b7791f}
.grid{flex:1;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:12px;padding:12px;overflow:auto}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;display:flex;flex-direction:column;overflow:hidden;box-shadow:0 3px 14px rgba(20,40,70,.08);transition:box-shadow .18s}
.card:hover{box-shadow:0 6px 22px rgba(20,40,70,.12)}
.card>h3{margin:0;padding:11px 15px;font-size:13.5px;font-weight:700;background:linear-gradient(90deg,#f3f7fc,#eef3fa);border-bottom:1px solid var(--line);display:flex;align-items:center;gap:9px}
.card>h3 .ico{width:5px;height:18px;border-radius:3px;background:linear-gradient(180deg,var(--b2),var(--b));box-shadow:0 1px 3px rgba(29,95,168,.4)}
.card .body{padding:8px 12px;overflow:auto;flex:1}
.row{display:grid;grid-template-columns:200px 1fr auto;gap:8px;align-items:center;padding:4px 0;border-bottom:1px dotted #eef1f5}
.row .k{color:var(--mut);font-size:12.5px;line-height:1.25}
.cod{font-size:9px;color:#aab4c0;font-weight:400}
.row .v{font-weight:600;word-break:break-word}
.row .v input{width:100%;padding:4px 6px;border:1px solid var(--b2);border-radius:5px;font-size:13px}
.mini{border:1px solid var(--line);background:#fff;border-radius:6px;padding:2px 8px;font-size:11.5px;cursor:pointer;color:var(--b2);font-weight:600;white-space:nowrap}
.mini:hover{background:#eef5fd}.mini.save{color:#fff;background:var(--ok);border-color:var(--ok)}
.mini.corr{color:#7a4ea0;border-color:#e0d4ef}.mini.corr:hover{background:#f4eefb}
.edited{background:#fff8e6}
.memb{border:1px solid var(--line);border-radius:9px;margin:6px 0;background:#fff}
.memb>summary{cursor:pointer;padding:8px 11px;font-weight:600;list-style:none;display:flex;align-items:center;gap:8px}
.memb>summary::-webkit-details-marker{display:none}
.tag{background:#eef3f9;color:var(--b);border-radius:20px;padding:0 8px;font-size:11px}
.sub{border:1px solid var(--line);border-radius:9px;margin:6px 0}
.sub>summary{cursor:pointer;padding:8px 11px;font-weight:600;list-style:none;font-size:12.5px}
.sub>summary::-webkit-details-marker{display:none}
mark{background:#ffe08a;padding:0 1px}
.pill{display:inline-block;border-radius:20px;padding:0 7px;font-size:10px;font-weight:700;color:#fff;margin-right:6px}
.pill.rojo{background:var(--rojo)}.pill.ambar{background:var(--ambar)}
.note{font-size:11.5px;color:var(--mut);margin-left:6px}
.res{margin:-2px 0 8px 208px;padding:5px 9px;border-radius:7px;font-size:12px;font-weight:600}
.res.ok{background:#e9f7ee;color:#1e6b38;border:1px solid #bfe3cb}
.res.bad{background:#fdeaea;color:#a12a2a;border:1px solid #f0c0c0}
.res .demo{opacity:.65;font-style:italic;font-weight:400}
.filtros{display:flex;gap:6px;padding:9px 10px 4px}
.chip{flex:1;border:1px solid var(--line);background:#fff;border-radius:20px;padding:4px 4px;font-size:11px;font-weight:600;cursor:pointer;opacity:.5}
.chip.on{opacity:1}
.chip[data-e=azul].on{border-color:#1d5fa8;color:#1d5fa8;background:#eef5fd}
.chip[data-e=ambar].on{border-color:#e0922f;color:#b7791f;background:#fff6ea}
.chip[data-e=rojo].on{border-color:#d14343;color:#a12a2a;background:#fdeaea}
.item.e-azul{border-left:4px solid #1d5fa8}
.item.e-ambar{border-left:4px solid #e0922f}
.item.e-rojo{border-left:4px solid #d14343}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:7px;flex:none}
.d-azul{background:#1d5fa8}.d-ambar{background:#e0922f}.d-rojo{background:#d14343}
.empty{padding:50px;text-align:center;color:var(--mut)}
.switch{display:inline-flex;align-items:center;gap:7px;cursor:pointer;color:#fff;font-size:12px;white-space:nowrap}
.switch input{position:absolute;opacity:0;width:0;height:0}
.switch .slider{width:38px;height:20px;background:rgba(255,255,255,.3);border-radius:20px;position:relative;transition:.2s;flex:none}
.switch .slider::before{content:"";position:absolute;width:16px;height:16px;left:2px;top:2px;background:#fff;border-radius:50%;transition:.2s}
.switch input:checked + .slider{background:#39b36b}
.switch input:checked + .slider::before{transform:translateX(18px)}
.switch.dk{color:#444;font-size:11px}
.switch.dk .slider{background:#cdd5de;width:34px;height:18px}
.switch.dk .slider::before{width:14px;height:14px}
.switch.dk input:checked + .slider{background:#1d5fa8}
.switch.dk input:checked + .slider::before{transform:translateX(16px)}
.mapbtn{border:1px solid var(--b2);background:#eef5fd;border-radius:6px;padding:3px 10px;font-size:12px;cursor:pointer;color:var(--b2);font-weight:600}
.mapbtn:hover{background:#dbeafd}
.ovl{display:none;position:fixed;inset:0;background:rgba(10,20,35,.55);z-index:999;align-items:center;justify-content:center}
.mbox{background:#fff;border-radius:12px;width:720px;max-width:94vw;overflow:hidden;box-shadow:0 10px 40px rgba(0,0,0,.3)}
.mbox.max{width:96vw;max-width:96vw}
.mbox.max #mapDiv{height:76vh}
.mbox.max #mapGenDiv{height:76vh}
.mbox .mh{display:flex;align-items:center;gap:8px;padding:10px 14px;background:#f7f9fc;border-bottom:1px solid var(--line);font-weight:700;font-size:14px}
.mbox .mh .x{margin-left:auto;cursor:pointer;color:var(--mut);font-size:20px;line-height:1;border:0;background:none}
#mapDiv{height:430px;width:100%;background:#4a5540}
.mco{display:flex;gap:8px;padding:10px 14px;flex-wrap:wrap}
.mco label{font-size:11px;color:var(--mut);display:block}
.mco input{width:100%;padding:5px 7px;border:1px solid var(--line);border-radius:5px;font-size:12.5px}
.mco .fld{flex:1;min-width:120px}
.mft{display:flex;gap:8px;padding:10px 14px;border-top:1px solid var(--line);justify-content:flex-end}
.mft button{border:0;border-radius:7px;padding:7px 16px;font-size:13px;font-weight:600;cursor:pointer}
.mft .ok{background:#2e7d46;color:#fff}.mft .no{background:#eef1f5;color:#444}
.mhint{font-size:11.5px;color:var(--mut);padding:0 14px 6px}
.pac-container{z-index:10000}
.pick{margin-right:5px;cursor:pointer}
.pick input{cursor:pointer;width:15px;height:15px;vertical-align:-2px;accent-color:#2e7d46}
.amov{display:none;position:fixed;inset:0;background:rgba(15,25,40,.5);z-index:1200;align-items:center;justify-content:center}
.ambox{background:#fff;border-radius:14px;width:460px;max-width:92vw;overflow:hidden;box-shadow:0 18px 50px rgba(0,0,0,.35);animation:amin .14s ease-out}
@keyframes amin{from{transform:translateY(8px);opacity:.6}to{transform:translateY(0);opacity:1}}
.am-h{padding:15px 20px;font-weight:700;font-size:16px;border-bottom:1px solid var(--line);background:#f7f9fc}
.am-b{padding:18px 20px;font-size:14px;color:#2b3440;line-height:1.65;max-height:52vh;overflow:auto}
.am-f{padding:12px 20px 16px;display:flex;gap:10px;justify-content:flex-end;flex-wrap:wrap}
.am-btn{border:0;border-radius:9px;padding:9px 18px;font-size:13.5px;font-weight:600;cursor:pointer}
.am-ok{background:#2e7d46;color:#fff}.am-no{background:#eef1f5;color:#444}.am-ac{background:#1d5fa8;color:#fff}
</style></head><body>
<header>
  <div><h1>__TITULO__</h1><div class="sub">Visor ENAMEL / EPEN</div></div>
  <div class="tools">
    <input id="q" placeholder="Buscar en TODO (sin tildes): peon, DNI, coordenada...">
    <button class="btn" id="bSubir">➕ Añadir XML</button>
    <button class="btn" id="bBorrar">🗑 Borrar todo</button>
    <button class="btn" id="bRefrescar">⟳ Refrescar</button>
    <button class="btn" id="bMapaGen">🗺 Mapa general</button>
    <button class="btn" id="bRevisar">🔍 Revisar</button>
    <button class="btn" id="bDniPeru">🔎 DNI Perú</button>
    <label class="switch" title="Apágalo para ocultar los campos técnicos de sistema"><span>Vista total</span><input type="checkbox" id="swVista" checked><span class="slider"></span></label>
    <button class="btn g" id="bGuardar">💾 Guardar</button>
  </div>
</header>
<div class="wrap">
  <div class="lado">
    <div class="filtros">
      <button class="chip" data-e="azul">🔵 Bien</button>
      <button class="chip" data-e="ambar">🟠 Presunto</button>
      <button class="chip" data-e="rojo">🔴 Error</button>
    </div>
    <div class="lcap" id="cont"></div>
    <div class="lista" id="lista"></div>
  </div>
  <div class="main" id="main"><div class="empty">Selecciona una vivienda.</div></div>
</div>
<div class="ovl" id="mapOverlay">
  <div class="mbox">
    <div class="mh">📍 Editar coordenadas en el mapa <span id="mTit" style="font-weight:400;color:#6b7a8d;font-size:12px"></span><label class="switch dk" style="margin-left:14px" title="Mostrar u ocultar etiquetas/calles de Google"><span>Etiquetas</span><input type="checkbox" id="swLbl" checked><span class="slider"></span></label><button class="x" id="mMax" onclick="toggleMax()" title="Maximizar" style="margin-left:auto">⛶</button><button class="x" onclick="cerrarMapa()" title="Cerrar">×</button></div>
    <div style="padding:8px 14px 2px"><input id="mBuscar" autocomplete="off" placeholder="🔍 Buscar dirección o lugar..." style="width:100%;padding:7px 10px;border:1px solid var(--line);border-radius:6px;font-size:13px"></div>
    <div id="mapDiv"></div>
    <div class="mhint">Busca una dirección o arrastra el pin. Latitud y longitud se actualizan solas; la altitud se consulta al mover (editable).</div>
    <div class="mco">
      <div class="fld"><label>Latitud</label><input id="mLat"></div>
      <div class="fld"><label>Longitud</label><input id="mLon"></div>
      <div class="fld"><label>Altitud (m)</label><input id="mAlt"></div>
    </div>
    <div class="mft">
      <button class="no" style="margin-right:auto" onclick="verEnEarth()">🌎 Ver en Google Earth</button>
      <button class="no" onclick="cerrarMapa()">✗ Cancelar</button>
      <button class="ok" onclick="confirmarMapa()">✓ Confirmar</button>
    </div>
  </div>
</div>
<div class="ovl" id="mapGenOverlay">
  <div class="mbox">
    <div class="mh">🗺 Mapa general — todas las viviendas <span id="mgTit" style="font-weight:400;color:#6b7a8d;font-size:12px"></span><label class="switch dk" style="margin-left:14px" title="Mostrar u ocultar etiquetas/calles"><span>Etiquetas</span><input type="checkbox" id="mgLbl" checked><span class="slider"></span></label><button class="x" id="mgMax" onclick="toggleMaxGen()" title="Maximizar" style="margin-left:auto">⛶</button><button class="x" onclick="cerrarMapaGen()" title="Cerrar">×</button></div>
    <div style="padding:8px 14px 2px"><input id="mgBuscar" autocomplete="off" placeholder="🔍 Buscar dirección o lugar..." style="width:100%;padding:7px 10px;border:1px solid var(--line);border-radius:6px;font-size:13px"></div>
    <div style="padding:2px 14px 6px;font-size:11.5px;color:var(--mut)"><span style="color:#d14343;font-weight:700">●</span> activa (se arrastra) &nbsp; <span style="color:#1d5fa8;font-weight:700">●</span> otras — clic para editarla</div>
    <div id="mapGenDiv" style="height:430px;width:100%;background:#4a5540"></div>
    <div class="mhint">Clic en un punto azul para pasar a esa vivienda; arrastra el pin rojo para corregir. "Confirmar" deja listas todas las que moviste (luego 💾 Guardar las escribe).</div>
    <div class="mco">
      <div class="fld"><label>Vivienda activa</label><input id="mgWho" readonly></div>
      <div class="fld"><label>Latitud</label><input id="mgLat"></div>
      <div class="fld"><label>Longitud</label><input id="mgLon"></div>
      <div class="fld"><label>Altitud (m)</label><input id="mgAlt"></div>
    </div>
    <div class="mft">
      <button class="no" style="margin-right:auto" onclick="verEnEarthGen()">🌎 Ver en Google Earth</button>
      <button class="no" onclick="cerrarMapaGen()">✗ Cancelar</button>
      <button class="ok" onclick="confirmarMapaGen()">✓ Confirmar — guarda todas</button>
    </div>
  </div>
</div>
<div class="amov" id="appModal"><div class="ambox"><div class="am-h"></div><div class="am-b"></div><div class="am-f"></div></div></div>
<script id="datos" type="application/json">__DATOS__</script>
<script id="preg" type="application/json">__PREG__</script>
<script id="valores" type="application/json">__VALORES__</script>
<script>
const CASOS=JSON.parse(document.getElementById('datos').textContent);
const PREG=JSON.parse(document.getElementById('preg').textContent);
const VALORES=JSON.parse(document.getElementById('valores').textContent);
let SIMPLE=false; // por defecto se ve TODO; el switch "Vista total" controla ocultar los tecnicos
const BASURA=new Set(["CONF_1","CONF_2","CONF_3_1","CONF_3_2","CONF_3_3","CONF_3_4","CONF_3_5",
 "CONF_4_1","CONF_4_2","CONF_4_3","CONF_4_4","CONF_4_5","CONF_4_6","CONF_4_7","CONF_4_8","CONF_4_9","CONF_4_10","CONF_5",
 "LLAVE_PANEL","ESTADO_ENVIO","VERSION_EXPORTACION","ULTIMA_PREG_RESP","USUCRE","USUREG","ID"]);
function esBasura(k){ return BASURA.has(k); }
function esFecha(k,v){
  if(/^FEC/.test(k) || /FECHA/i.test(k)) return true;                 // FECCRE, FECREG, etc.
  if(typeof v==='string' && /^\s*\d{1,2}\/\d{1,2}\/\d{4}/.test(v)) return true;  // valor con formato de fecha
  return false;
}
let MAPGRUPOS=[];
function botonMapa(lat,lon,alt,latP,lonP,altP,tit){
  if(lat==null||String(lat).trim()===''||lon==null||String(lon).trim()==='') return '';
  const i=MAPGRUPOS.length; MAPGRUPOS.push({lat:lat,lon:lon,alt:alt,latP:latP,lonP:lonP,altP:altP,tit:tit});
  return '<button class="mapbtn" onclick="abrirMapa('+i+')">📍 Editar en mapa</button>';
}
function cap(s){ s=String(s).toLowerCase(); s=s.charAt(0).toUpperCase()+s.slice(1);
  return s.replace(/\bdni\b/gi,'DNI').replace(/\bud\b/gi,'Ud'); }
const FIELD_LABELS={LATITUD:'Latitud',LONGITUD:'Longitud',ALTITUD:'Altitud (m)',
 LATI_2:'Latitud (visita)',LONG_2:'Longitud (visita)',ALTI_2:'Altitud (visita)',
 LATITUD_CONG:'Latitud (cong.)',LONGITUD_CONG:'Longitud (cong.)',ALTITUD_CONG:'Altitud (cong.)',
 NOMDEP:'Departamento',NOMPROV:'Provincia',NOMDIS:'Distrito',NOMCCPP:'Centro poblado',
 CONG:'Conglomerado',CONGLOMERADO:'Conglomerado',VIVIENDA:'N° vivienda',ZONA:'Zona',
 SELVIV:'N° de selección',VIVREEM:'Vivienda de reemplazo',TIPVIA:'Tipo de vía',THOGAR:'Total de hogares',
 MANZANA_ID:'Manzana',NOMVIA:'Vía',NROPTA:'N° puerta',PISO:'Piso',TELEF:'Teléfono',
 NOMENT:'Entrevistador',DNIENT:'DNI entrevistador',NOMCOOR:'Coordinador',DNICOOR:'DNI coordinador',
 NOMMON:'Monitor/Supervisor',DNIMON:'DNI monitor',RESULT:'Resultado',PERS_NRO:'N° persona',
 HOGAR_ID:'N° hogar',C201:'N° de orden',C202A:'Nombres',C202B:'Apellido paterno',
 C202C:'Apellido materno',C203:'Parentesco con el jefe',C203A:'Código parentesco (panel)',
 C204:'¿Es miembro del hogar?',C205:'¿Se encuentra presente?',C206:'¿Está 30 días en el hogar?',
 C207:'Sexo',C208:'Edad (años)',C209:'Estado conyugal',C210:'N° celular',C210A:'Tiene celular',C302:'DNI'};
function etiqueta(k){ if(FIELD_LABELS[k])return FIELD_LABELS[k];
  const m=k.match(/^C(\d{3}[A-Z]?)(?:_|$)/);
  if(m){ const code=m[1]; if(PREG[code])return cap(PREG[code]);
    const base=code.replace(/[A-Z]$/,''); if(PREG[base])return cap(PREG[base]); }
  return k; }
function valorLegible(k,val){ const raw=(val==null?'':String(val)).trim();
  const cat=VALORES[k];
  if(cat && raw!=='' && cat[raw]!==undefined)
    return '<b style="color:#0C447C">'+esc(raw)+'</b> <span style="color:#444">· '+esc(cat[raw])+'</span>';
  return hl(val); }
const COORD=["LATITUD","LONGITUD","ALTITUD","LATI_2","LONG_2","ALTI_2","LATITUD_CONG","LONGITUD_CONG","ALTITUD_CONG"];
const NOMS=["NOMBRES","APELLIDO_PATERNO","APELLIDO_MATERNO","NOMENT","NOMCOOR","NOMMON","C202A","C202B","C202C","NOMBRE"];
const DNIS=["DNI","DNIENT","DNICOOR","DNIMON","C302"];
const esc=s=>(s==null?"":String(s)).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const norm=s=>(s==null?"":String(s)).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'');
let sel=0, filtro="";
function textoCaso(c){ // TODO lo que contiene, para el buscador global
  let t=[c.archivo,c.id,c.ubicacion,c.jefe];
  const push=o=>{for(const k in o)t.push(k+" "+o[k]);};
  push(c.vivienda);push(c.hogar);
  (c.miembros||[]).forEach(m=>{t.push(m.nombre);push(m.c200);Object.values(m.detalle||{}).forEach(push);});
  Object.values(c.secciones||{}).forEach(a=>a.forEach(push));
  return norm(t.join(" "));
}
CASOS.forEach(c=>{c._txt=textoCaso(c);});
// ---- estado por vivienda: azul=bien, ambar=presunto, rojo=error ----
const VOC=/[aeiouáéíóúü]/i;
const PLACE=new Set(["XX","XXX","XXXX","NN","SN","TEST","PRUEBA","ASDF","QWERTY","AAA","ABC","XYZ"]);
const TECLAS=["asdf","qwer","zxcv","sdfg","wert","hjkl"];
function tokMal(t){t=(t||"").trim();if(t.length<3)return false;if(/^(.)\1{2,}$/.test(t))return true;if(!VOC.test(t))return true;const b=t.toLowerCase();return TECLAS.some(k=>b.includes(k));}
function revText(v){v=(v||"").trim();if(!v)return null;if(PLACE.has(v.toUpperCase()))return'rojo';if(/\d/.test(v))return'rojo';for(const t of v.split(/\s+/)){if(PLACE.has(t.toUpperCase())||tokMal(t))return'ambar';}return null;}
function revDni(v){v=(v||"").trim();if(!v)return null;if(!/^\d{8}$/.test(v))return'rojo';if(/^(\d)\1{7}$/.test(v)||v==="12345678")return'rojo';return null;}
function estadoCaso(c){let rojo=false,ambar=false;(c.miembros||[]).forEach(m=>{['C202A','C202B','C202C'].forEach(k=>{const r=revText(m.c200[k]);if(r==='rojo')rojo=true;else if(r==='ambar')ambar=true;});if(revDni(dniMiembro(m))==='rojo')rojo=true;});return rojo?'rojo':(ambar?'ambar':'azul');}
CASOS.forEach(c=>{c._estado=estadoCaso(c);});
const FILTROS={azul:true,ambar:true,rojo:true};
function hl(s){ if(!filtro)return esc(s); const n=norm(s),i=n.indexOf(filtro); if(i<0)return esc(s);
  const S=String(s);return esc(S.slice(0,i))+"<mark>"+esc(S.slice(i,i+filtro.length))+"</mark>"+esc(S.slice(i+filtro.length)); }

const FECHA_LABEL={C301:'Fecha de nacimiento'};
const FAM_LABEL={VIS:'Fecha/hora de visita', VIT:'Fecha/hora', RESFIN:'Fecha resultado final', VRES:'Fecha resultado'};
function parteFecha(k){
  var m;
  if(m=k.match(/^(DIA|MES|ANIO|ANO|HOR|MIN)(VIS|VIT)(_CONG|_PER_FIN|_PER)?$/)) return [m[2]+(m[3]||''), (m[1]==='ANO'?'ANIO':m[1])];
  if(m=k.match(/^(.+?)_(DIA|MES|ANIO|ANO)(_\d+)?$/)) return [m[1]+(m[3]||''), (m[2]==='ANO'?'ANIO':m[2])];
  if(m=k.match(/^VRES_(D|M|A)$/)) return ['VRES', ({D:'DIA',M:'MES',A:'ANIO'})[m[1]]];
  return null;
}
function combinarFechas(obj){
  const fam={};
  for(const k in obj){ const pf=parteFecha(k); if(pf){ const f=pf[0],p=pf[1]; (fam[f]=fam[f]||{partes:{},keys:[]}); fam[f].partes[p]=obj[k]; fam[f].keys.push(k); } }
  const out={}, used=new Set();
  for(const f in fam){ const g=fam[f], p=g.partes;
    const a=+p.ANIO, mm=+p.MES;
    if(p.ANIO!==undefined&&p.MES!==undefined&&a>=1900&&a<=2099&&mm>=1&&mm<=12){
      g.keys.forEach(k=>used.add(k));
      let s=(p.DIA!==undefined?String(p.DIA).padStart(2,'0'):'—')+'/'+String(p.MES).padStart(2,'0')+'/'+p.ANIO;
      if(p.HOR!==undefined) s+=' '+String(p.HOR).padStart(2,'0')+':'+String(p.MIN===undefined?'0':p.MIN).padStart(2,'0');
      const suf=(f.match(/(_CONG|_PER_FIN|_PER|_\d+)$/)||[])[1]||'';
      const base=f.slice(0, f.length-suf.length);
      let lbl=FECHA_LABEL[base]||FAM_LABEL[base]||('Fecha '+base);
      let variante=false;
      if(suf==='_CONG'){lbl+=' (cong.)';variante=true;}
      else if(suf==='_PER'){lbl+=' (periodo)';variante=true;}
      else if(suf==='_PER_FIN'){lbl+=' (fin periodo)';variante=true;}
      else if(/^_\d+$/.test(suf)){lbl+=' #'+suf.slice(1);}
      out[(variante?'~':'')+lbl]=s;
    }
  }
  for(const k in obj){ if(!used.has(k)) out[k]=obj[k]; }
  return out;
}
function dniMiembro(m){ const d=(m.detalle&&m.detalle['T_05_DIG_C01_C300_01'])||{}; return d.C302||""; }
function filaDniMiembro(m,idx){ const val=dniMiembro(m);
  const _p='miembros.'+idx+'.detalle.T_05_DIG_C01_C300_01.C302';
  return `<div class="row" data-k="C302" data-path="${_p}"><div class="k" style="color:#7a4ea0;font-weight:700">DNI (C302)</div>`+
    `<div class="v">${hl(val)}</div>`+
    `<div class="acc"><button class="mini" onclick="editar(this)">Editar</button> <button class="mini corr" onclick="corroborar(this)">Corroborar</button></div></div>`; }
// ---- fila de campo, con Editar/Corroborar ----
function fila(obj,k,label,allowEdit,path){
  let dk=k;
  if(typeof k==='string' && k.charAt(0)==='~'){ dk=k.slice(1); }
  if(SIMPLE && esBasura(dk)) return "";
  const val=obj[k]!==undefined?obj[k]:"";
  const editable=allowEdit && !!path && !/\s/.test(dk) && !esFecha(dk,val);  // editable todo salvo fechas y fechas combinadas
  const corr=allowEdit && DNIS.includes(dk);
  let acc="";
  if(editable) acc+=`<button class="mini" onclick="editar(this)">Editar</button>`;
  if(corr) acc+=` <button class="mini corr" onclick="corroborar(this)">Corroborar</button>`;
  const lab=label||etiqueta(dk);
  return `<div class="row" data-k="${esc(dk)}"${path?` data-path="${esc(path)}"`:''}><div class="k">${esc(lab)}${lab!==dk?` <span class="cod">${esc(dk)}</span>`:''}</div>`+
         `<div class="v">${editable?hl(val):valorLegible(dk,val)}</div><div class="acc">${acc}</div></div>`;
}
function editar(btn){
  const row=btn.closest('.row'), v=row.querySelector('.v'), orig=v.textContent;
  const esDni=DNIS.includes(row.dataset.k);
  const inp = esDni
    ? `<input inputmode="numeric" maxlength="8" value="${esc(orig)}" oninput="this.value=this.value.replace(/\D/g,'').slice(0,8)">`
    : `<input style="text-transform:uppercase" value="${esc(orig)}" oninput="this.value=this.value.toUpperCase().replace(/^\s+/,'').replace(/\s{2,}/g,' ')">`;
  v.innerHTML=inp;
  row.querySelector('.acc').innerHTML=`<button class="mini save" onclick="guardarCampo(this)">Guardar</button> `+
    `<button class="mini" onclick="cancelar(this,'${esc(orig)}')">Cancelar</button>`;
  v.querySelector('input').focus();
}
function guardarCampo(btn){
  const row=btn.closest('.row'), inp=row.querySelector('input');
  const esDni=DNIS.includes(row.dataset.k);
  const nv=esDni ? inp.value.replace(/\D/g,'').slice(0,8)
                 : inp.value.toUpperCase().replace(/\s+/g,' ').trim();  // texto: MAYUSCULAS, sin dobles ni espacios de borde; DNI: solo numeros, tope 8
  if(row.dataset.path) setPath(CASOS[sel], row.dataset.path, nv);
  row.querySelector('.v').innerHTML=hl(nv); row.classList.add('edited');
  // si edité nombres/apellidos de un miembro, refresco su encabezado y el panel izquierdo
  const p=row.dataset.path||'';
  const mm=p.match(/^miembros\.(\d+)\.c200\.C202[ABC]$/);
  if(mm){ const idx=+mm[1], m=CASOS[sel].miembros[idx], c2=m.c200||{};
    const nom=[c2.C202A,c2.C202B,c2.C202C].filter(Boolean).join(' ');
    m.nombre=nom;
    const memb=row.closest('.memb'); const sum=memb&&memb.querySelector('summary');
    if(sum) sum.innerHTML='<span class="tag">N° '+esc(m.pers_nro)+'</span>'+hl(nom);
    if(idx===0){ CASOS[sel].jefe=nom; }
    CASOS[sel]._txt=textoCaso(CASOS[sel]); pintarLista();
  }
  row.querySelector('.acc').innerHTML=`<button class="mini" onclick="editar(this)">Editar</button>`+
    (DNIS.includes(row.dataset.k)?` <button class="mini corr" onclick="corroborar(this)">Corroborar</button>`:"");
}
function cancelar(btn,orig){ const row=btn.closest('.row'); row.querySelector('.v').innerHTML=hl(orig);
  row.querySelector('.acc').innerHTML=`<button class="mini" onclick="editar(this)">Editar</button>`+
    (DNIS.includes(row.dataset.k)?` <button class="mini corr" onclick="corroborar(this)">Corroborar</button>`:""); }
function corroborar(btn){ const row=btn.closest('.row'); let box=row.nextElementSibling;
  if(!box||!box.classList.contains('res')){ box=document.createElement('div'); row.after(box); }
  box.className='res bad';
  box.innerHTML='✗ No coincide — según padrón: <u>(nombre real)</u> <span class="demo">· demo (conecta API/padrón)</span>'; }

function tabla(obj,campos,ae,pp){ return campos.filter(k=>k in obj).map(k=>fila(obj,k,null,ae,pp?pp+'.'+k:null)).join(''); }
const REG_FIN=["FECCRE","FECREG","ID","USUCRE","USUREG"];
function tablaAll(obj,ae,pp){ obj=combinarFechas(obj);
  const keys=Object.keys(obj);
  const main=keys.filter(k=>REG_FIN.indexOf(k)<0), tail=keys.filter(k=>REG_FIN.indexOf(k)>=0);
  return main.concat(tail).map(k=>fila(obj,k,null,ae,pp?pp+'.'+k:null)).join(''); }
const VIV_SHOWN=["CONG","VIVIENDA","NOMDEP","NOMPROV","NOMDIS","NOMCCPP","NOMVIA","NROPTA","PISO","LATITUD","LONGITUD","ALTITUD"];
const HOG_SHOWN=["RESULT","NOMENT","DNIENT","NOMCOOR","DNICOOR","NOMMON","DNIMON"];
function tablaExcepto(obj,excl,ae,pp){ obj=combinarFechas(obj);
  const keys=Object.keys(obj).filter(k=>excl.indexOf(k.replace(/^~/,''))<0);
  const main=keys.filter(k=>REG_FIN.indexOf(k)<0), tail=keys.filter(k=>REG_FIN.indexOf(k)>=0);
  return main.concat(tail).map(k=>fila(obj,k,null,ae,pp?pp+'.'+k:null)).join(''); }
function setPath(root,path,val){ const ks=path.split('.'); let o=root; for(let i=0;i<ks.length-1;i++){ o=o[ks[i]]; if(o==null)return; } o[ks[ks.length-1]]=val; }

// ---------- editor de coordenadas en mapa satelital ----------
let _mapa=null,_marker=null,_ctx=null,_gmap=null,_gmarker=null,_gLoad=0,_gCbs=[],_gac=null,_ltile=null,_gacTry=0;
function loadGmaps(cb){
  if(window.google&&window.google.maps){cb();return;}
  _gCbs.push(cb);
  if(_gLoad) return; _gLoad=1;
  window.__gmReady=function(){ _gCbs.forEach(f=>f()); _gCbs=[]; };
  const s=document.createElement('script');
  s.src='https://maps.googleapis.com/maps/api/js?key='+encodeURIComponent(window.GMAPS_KEY)+'&libraries=places&callback=__gmReady';
  s.async=true; s.onerror=function(){ _gLoad=0; }; document.head.appendChild(s);
}
function _pinGoogle(la,lo,ok){
  const c={lat:ok?la:-9.52,lng:ok?lo:-77.53};
  if(!_gmap){ _gmap=new google.maps.Map(document.getElementById('mapDiv'),{center:c,zoom:ok?18:6,mapTypeId:'hybrid',streetViewControl:false,fullscreenControl:false,mapTypeControl:true}); }
  else { _gmap.setCenter(c); _gmap.setZoom(ok?18:6); }
  if(_gmarker) _gmarker.setMap(null);
  _gmarker=new google.maps.Marker({position:c,map:_gmap,draggable:true});
  _gmarker.addListener('dragend',function(){ const p=_gmarker.getPosition(); document.getElementById('mLat').value=p.lat(); document.getElementById('mLon').value=p.lng(); autoAlt(p.lat(),p.lng()); });
  // buscador de direcciones (Google Places Autocomplete)
  if(!_gac && google.maps.places){
    _gac=new google.maps.places.Autocomplete(document.getElementById('mBuscar'),{fields:['geometry']});
    _gac.addListener('place_changed',function(){ const pl=_gac.getPlace();
      if(pl&&pl.geometry&&pl.geometry.location){ const loc=pl.geometry.location;
        _gmap.setCenter(loc); _gmap.setZoom(18); _gmarker.setPosition(loc);
        document.getElementById('mLat').value=loc.lat(); document.getElementById('mLon').value=loc.lng(); autoAlt(loc.lat(),loc.lng()); } });
  }
  if(_gac) _gac.bindTo('bounds',_gmap);
  setTimeout(function(){ google.maps.event.trigger(_gmap,'resize'); _gmap.setCenter(c); },60);
}
function abrirMapa(i){
  const g=MAPGRUPOS[i]; if(!g) return; _ctx=g;
  document.getElementById('mTit').textContent=g.tit?('· '+g.tit):'';
  document.getElementById('mLat').value=g.lat; document.getElementById('mLon').value=g.lon; document.getElementById('mAlt').value=(g.alt==null?'':g.alt);
  document.getElementById('mapOverlay').style.display='flex';
  const la=parseFloat(g.lat), lo=parseFloat(g.lon), ok=!isNaN(la)&&!isNaN(lo);
  if(window.GMAPS_KEY){ loadGmaps(function(){ _pinGoogle(la,lo,ok); }); return; }
  setTimeout(()=>{
    if(typeof L==='undefined') return; // fallback sin key: teselas de Google via Leaflet
    if(!_mapa){
      _mapa=L.map('mapDiv');
      _ltile=L.tileLayer('https://{s}.google.com/vt/lyrs=y&x={x}&y={y}&z={z}',{subdomains:['mt0','mt1','mt2','mt3'],maxZoom:20,attribution:'Imágenes © Google'}).addTo(_mapa);
    }
    const c=[ok?la:-9.52, ok?lo:-77.53];
    _mapa.setView(c, ok?18:6);
    if(_marker) _mapa.removeLayer(_marker);
    _marker=L.marker(c,{draggable:true}).addTo(_mapa);
    _marker.on('dragend',()=>{ const p=_marker.getLatLng(); document.getElementById('mLat').value=p.lat; document.getElementById('mLon').value=p.lng; autoAlt(p.lat,p.lng); });
    _mapa.invalidateSize();
  },90);
}
function autoAlt(lat,lon){
  const el=document.getElementById('mAlt'); el.value='…';
  if(window.google&&google.maps&&google.maps.ElevationService){
    try{
      new google.maps.ElevationService().getElevationForLocations({locations:[{lat:+lat,lng:+lon}]},function(res,status){
        if(status==='OK'&&res&&res[0]&&res[0].elevation!=null){ el.value=res[0].elevation; }
        else { _altMeteo(lat,lon,el); }
      });
      return;
    }catch(e){}
  }
  _altMeteo(lat,lon,el);
}
function _altMeteo(lat,lon,el){
  fetch('https://api.open-meteo.com/v1/elevation?latitude='+lat+'&longitude='+lon)
    .then(r=>r.json()).then(j=>{ el.value=(j&&j.elevation&&j.elevation.length)?j.elevation[0]:''; })
    .catch(()=>{ el.value=''; });
}
function verEnEarth(){ const la=document.getElementById('mLat').value.trim(), lo=document.getElementById('mLon').value.trim();
  if(la&&lo) window.open('https://earth.google.com/web/search/'+la+','+lo, '_blank'); }
function cerrarModal(){ document.getElementById('appModal').style.display='none'; }
function modalMsg(titulo, cuerpoHTML, botones){
  const ov=document.getElementById('appModal');
  ov.querySelector('.am-h').textContent=titulo;
  ov.querySelector('.am-b').innerHTML=cuerpoHTML;
  const ft=ov.querySelector('.am-f'); ft.innerHTML='';
  (botones||[{txt:'OK',cls:'am-ok'}]).forEach(function(b){ const btn=document.createElement('button'); btn.className='am-btn '+(b.cls||'am-no'); btn.textContent=b.txt; btn.onclick=function(){ cerrarModal(); if(b.fn) b.fn(); }; ft.appendChild(btn); });
  ov.style.display='flex';
}
let _max=false;
function toggleMax(){
  _max=!_max;
  const box=document.querySelector('#mapOverlay .mbox');
  if(box) box.classList.toggle('max',_max);
  document.getElementById('mMax').textContent=_max?'🗗':'⛶';
  document.getElementById('mMax').title=_max?'Restaurar':'Maximizar';
  setTimeout(function(){
    if(_gmap){ google.maps.event.trigger(_gmap,'resize'); if(_gmarker) _gmap.setCenter(_gmarker.getPosition()); }
    if(_mapa){ _mapa.invalidateSize(); if(_marker) _mapa.setView(_marker.getLatLng()); }
  },140);
}
function cerrarMapa(){ document.getElementById('mapOverlay').style.display='none'; }
function confirmarMapa(){
  if(!_ctx) return cerrarMapa();
  const lat=document.getElementById('mLat').value.trim(), lon=document.getElementById('mLon').value.trim(), alt=document.getElementById('mAlt').value.trim();
  const c=CASOS[sel];
  if(_ctx.latP) setPath(c,_ctx.latP,lat);
  if(_ctx.lonP) setPath(c,_ctx.lonP,lon);
  if(_ctx.altP && alt!=='' && alt!=='…') setPath(c,_ctx.altP,alt);
  cerrarMapa(); render(sel);
}

// ---------- MAPA GENERAL: todas las viviendas a la vez ----------
var _GEN={pts:[],byi:{},active:null,gmap:null,gmk:{},gac:null,lmap:null,lmk:{},ltile:null,staged:{},max:false};
function _genPuntos(){ var out=[],byi={};
  CASOS.forEach(function(c,i){ var v=c.vivienda||{}; var la=parseFloat(v.LATITUD), lo=parseFloat(v.LONGITUD);
    if(!isNaN(la)&&!isNaN(lo)){ var p={i:i,lat:la,lon:lo,alt:(v.ALTITUD==null?'':v.ALTITUD),sel:(v.SELVIV!=null?String(v.SELVIV):''),viv:(c.vivienda_nro!=null?String(c.vivienda_nro):(v.VIVIENDA!=null?String(v.VIVIENDA):''))}; out.push(p); byi[i]=p; } });
  _GEN.pts=out; _GEN.byi=byi; return out;
}
function _genActP(){ return _GEN.byi[_GEN.active]||_GEN.pts[0]; }
function _genCoord(p){ var s=_GEN.staged[p.i]; return (s&&s.lat!=null)?[parseFloat(s.lat),parseFloat(s.lon)]:[p.lat,p.lon]; }
function abrirMapaGeneral(){
  var pts=_genPuntos();
  if(!pts.length){ modalMsg('Mapa general','Ninguna vivienda cargada tiene coordenadas válidas (latitud y longitud) para mostrar en el mapa.',[{txt:'Entendido',cls:'am-ok'}]); return; }
  _GEN.staged={}; _GEN.active=(_GEN.byi[sel]?sel:pts[0].i);
  document.getElementById('mgTit').textContent='· '+pts.length+' vivienda(s)';
  document.getElementById('mapGenOverlay').style.display='flex';
  if(window.GMAPS_KEY){ loadGmaps(function(){ _genGoogle(); }); }
  else { setTimeout(function(){ _genLeaflet(); },90); }
  _genPanel();
}
function _genGoogle(){
  var ap=_genActP(), ac=_genCoord(ap);
  if(!_GEN.gmap){ _GEN.gmap=new google.maps.Map(document.getElementById('mapGenDiv'),{center:{lat:ac[0],lng:ac[1]},zoom:16,mapTypeId:(document.getElementById('mgLbl').checked?'hybrid':'satellite'),streetViewControl:false,fullscreenControl:false,mapTypeControl:true}); }
  else { _GEN.gmap.setCenter({lat:ac[0],lng:ac[1]}); }
  Object.keys(_GEN.gmk).forEach(function(k){ try{_GEN.gmk[k].setMap(null);}catch(e){} }); _GEN.gmk={};
  _GEN.pts.forEach(function(p){ var co=_genCoord(p), act=(p.i===_GEN.active);
    var mk=new google.maps.Marker({position:{lat:co[0],lng:co[1]},map:_GEN.gmap,draggable:true,
      title:'Sel '+(p.sel||'?')+' · Viv '+(p.viv||'?'), zIndex:act?999:1,
      label:{text:(p.sel||'·'),color:'#fff',fontSize:'10px',fontWeight:'700'},
      icon:{path:google.maps.SymbolPath.CIRCLE,scale:act?12:9,fillColor:act?'#d14343':'#1d5fa8',fillOpacity:1,strokeColor:'#fff',strokeWeight:2}});
    mk.addListener('click',function(){ _genActivar(p.i); });
    mk.addListener('dragstart',function(){ if(p.i!==_GEN.active) _genActivar(p.i); });
    mk.addListener('dragend',function(){ var q=mk.getPosition(); _genStage(p.i,q.lat(),q.lng(),true); });
    _GEN.gmk[p.i]=mk;
  });
  if(!_GEN.gac && google.maps.places){ _GEN.gac=new google.maps.places.Autocomplete(document.getElementById('mgBuscar'),{fields:['geometry']});
    _GEN.gac.addListener('place_changed',function(){ var pl=_GEN.gac.getPlace(); if(pl&&pl.geometry&&pl.geometry.location){ _GEN.gmap.setCenter(pl.geometry.location); _GEN.gmap.setZoom(18); } }); }
  if(_GEN.gac) _GEN.gac.bindTo('bounds',_GEN.gmap);
  setTimeout(function(){ google.maps.event.trigger(_GEN.gmap,'resize'); _GEN.gmap.setCenter({lat:ac[0],lng:ac[1]}); },60);
}
function _genLicon(act,p){ var col=act?'#d14343':'#1d5fa8';
  return L.divIcon({className:'genpin',iconSize:[1,1],iconAnchor:[0,0],
    html:'<div style="position:absolute;transform:translate(-50%,-100%);text-align:center;white-space:nowrap">'+
      '<div style="display:inline-block;background:'+(act?col:'#fff')+';color:'+(act?'#fff':'#0C447C')+';border:1px solid '+(act?col:'#cdd5de')+';border-radius:8px;padding:1px 5px;line-height:1.25;font:700 11px system-ui"><div>Sel '+(p.sel||'?')+'</div><div style="font-weight:400;font-size:11px">Viv '+(p.viv||'?')+'</div></div>'+
      '<div style="color:'+col+';font-size:18px;line-height:.7">▾</div></div>'});
}
function _genLeaflet(){
  if(typeof L==='undefined') return;
  var ap=_genActP(), ac=_genCoord(ap);
  if(!_GEN.lmap){ _GEN.lmap=L.map('mapGenDiv');
    _GEN.ltile=L.tileLayer('https://{s}.google.com/vt/lyrs=y&x={x}&y={y}&z={z}',{subdomains:['mt0','mt1','mt2','mt3'],maxZoom:20,attribution:'© Google'}).addTo(_GEN.lmap); }
  _GEN.lmap.setView(ac,16);
  Object.keys(_GEN.lmk).forEach(function(k){ try{_GEN.lmap.removeLayer(_GEN.lmk[k]);}catch(e){} }); _GEN.lmk={};
  _GEN.pts.forEach(function(p){ var co=_genCoord(p), act=(p.i===_GEN.active);
    var mk=L.marker(co,{draggable:true,icon:_genLicon(act,p),zIndexOffset:act?1000:0}).addTo(_GEN.lmap);
    mk.on('click',function(){ _genActivar(p.i); });
    mk.on('dragstart',function(){ if(p.i!==_GEN.active) _genActivar(p.i); });
    mk.on('dragend',function(){ var q=mk.getLatLng(); _genStage(p.i,q.lat,q.lng,true); });
    _GEN.lmk[p.i]=mk;
  });
  _GEN.lmap.invalidateSize();
}
function _genActivar(i){ if(_GEN.byi[i]==null) return; _GEN.active=i; if(i!==sel) render(i);
  if(window.GMAPS_KEY){ Object.keys(_GEN.gmk).forEach(function(k){ var act=(+k===i),mk=_GEN.gmk[k];
    try{ mk.setIcon({path:google.maps.SymbolPath.CIRCLE,scale:act?12:9,fillColor:act?'#d14343':'#1d5fa8',fillOpacity:1,strokeColor:'#fff',strokeWeight:2}); mk.setZIndex(act?999:1); }catch(e){} }); }
  else { Object.keys(_GEN.lmk).forEach(function(k){ var act=(+k===i),mk=_GEN.lmk[k],p=_GEN.byi[+k]; try{ mk.setIcon(_genLicon(act,p)); mk.setZIndexOffset(act?1000:0);}catch(e){} }); }
  _genPanel();
}
function _genPanel(){ var p=_genActP(); if(!p) return; var co=_genCoord(p), s=_GEN.staged[p.i];
  document.getElementById('mgWho').value='Sel '+(p.sel||'?')+' · Viv '+(p.viv||'?');
  document.getElementById('mgLat').value=co[0]; document.getElementById('mgLon').value=co[1];
  document.getElementById('mgAlt').value=(s&&s.alt!=null?s.alt:(p.alt==null?'':p.alt));
}
function _genStage(i,lat,lon,fetchAlt){ var p=_GEN.byi[i]; if(!p) return;
  _GEN.staged[i]=_GEN.staged[i]||{}; _GEN.staged[i].lat=lat; _GEN.staged[i].lon=lon;
  if(i===_GEN.active){ document.getElementById('mgLat').value=lat; document.getElementById('mgLon').value=lon; }
  if(fetchAlt) _genAlt(i,lat,lon);
}
function _genAlt(i,lat,lon){ var el=(i===_GEN.active)?document.getElementById('mgAlt'):null; if(el) el.value='…';
  var done=function(a){ _GEN.staged[i]=_GEN.staged[i]||{}; _GEN.staged[i].alt=a; if(el) el.value=a; };
  if(window.google&&google.maps&&google.maps.ElevationService){ try{
    new google.maps.ElevationService().getElevationForLocations({locations:[{lat:+lat,lng:+lon}]},function(res,st){
      if(st==='OK'&&res&&res[0]&&res[0].elevation!=null) done(res[0].elevation); else _genAltMeteo(i,lat,lon,done); }); return;
  }catch(e){} }
  _genAltMeteo(i,lat,lon,done);
}
function _genAltMeteo(i,lat,lon,done){ fetch('https://api.open-meteo.com/v1/elevation?latitude='+lat+'&longitude='+lon).then(r=>r.json()).then(j=>{ done((j&&j.elevation&&j.elevation.length)?j.elevation[0]:''); }).catch(()=>done('')); }
function verEnEarthGen(){ var la=document.getElementById('mgLat').value.trim(), lo=document.getElementById('mgLon').value.trim(); if(la&&lo) window.open('https://earth.google.com/web/search/'+la+','+lo,'_blank'); }
function toggleMaxGen(){ _GEN.max=!_GEN.max; var box=document.querySelector('#mapGenOverlay .mbox'); if(box) box.classList.toggle('max',_GEN.max);
  document.getElementById('mgMax').textContent=_GEN.max?'🗗':'⛶';
  setTimeout(function(){ if(_GEN.gmap){ google.maps.event.trigger(_GEN.gmap,'resize'); } if(_GEN.lmap){ _GEN.lmap.invalidateSize(); } },140);
}
function cerrarMapaGen(){ document.getElementById('mapGenOverlay').style.display='none'; }
function confirmarMapaGen(){
  var ap=_genActP();
  if(ap){ var la=document.getElementById('mgLat').value.trim(), lo=document.getElementById('mgLon').value.trim(), al=document.getElementById('mgAlt').value.trim();
    if(la!==''&&lo!==''){ _GEN.staged[ap.i]=_GEN.staged[ap.i]||{}; _GEN.staged[ap.i].lat=la; _GEN.staged[ap.i].lon=lo; if(al!==''&&al!=='…') _GEN.staged[ap.i].alt=al; } }
  var n=0;
  Object.keys(_GEN.staged).forEach(function(k){ var s=_GEN.staged[k], c=CASOS[+k]; if(!c||!c.vivienda) return;
    if(s.lat!=null&&s.lat!=='') setPath(c,'vivienda.LATITUD',String(s.lat));
    if(s.lon!=null&&s.lon!=='') setPath(c,'vivienda.LONGITUD',String(s.lon));
    if(s.alt!=null&&s.alt!==''&&s.alt!=='…') setPath(c,'vivienda.ALTITUD',String(s.alt));
    n++; });
  cerrarMapaGen(); render(sel);
  modalMsg('Coordenadas listas', n?('Se actualizaron '+n+' vivienda(s). Recuerda pulsar 💾 Guardar para escribirlas en el XML.'):'No moviste ninguna vivienda.',[{txt:'OK',cls:'am-ok'}]);
}

// ---------- AUDITORIA: minusculas y doble espacio ----------
function _malTexto(k,val){
  if(typeof val!=='string' || !val) return null;
  if(DNIS.includes(k) || esFecha(k,val) || esBasura(k)) return null;
  var dbl=/\s{2,}/.test(val) || /^\s|\s$/.test(val);
  var low=/[a-záéíóúüñ]/.test(val);
  return (dbl||low) ? {dbl:dbl, low:low} : null;
}
function _walkCaso(caso,i,out){
  function rec(obj,base){ for(var k in obj){ if(!obj.hasOwnProperty(k)) continue; var val=obj[k], path=base?base+'.'+k:k;
    if(val && typeof val==='object'){ rec(val,path); } else { var m=_malTexto(k,val); if(m) out.push({i:i,path:path,key:k,val:val}); } } }
  if(caso.vivienda) rec(caso.vivienda,'vivienda');
  if(caso.hogar) rec(caso.hogar,'hogar');
  if(caso.miembros) caso.miembros.forEach(function(m,mi){ if(m.c200) rec(m.c200,'miembros.'+mi+'.c200'); if(m.detalle) rec(m.detalle,'miembros.'+mi+'.detalle'); });
  if(caso.visitas) caso.visitas.forEach(function(v,vi){ rec(v,'visitas.'+vi); });
}
function auditar(){
  var pr=[]; CASOS.forEach(function(c,i){ _walkCaso(c,i,pr); });
  if(!pr.length){ modalMsg('Revisión','✓ Todo limpio: ningún campo con minúsculas ni doble espacio.',[{txt:'OK',cls:'am-ok'}]); return; }
  var html='<div style="max-height:42vh;overflow:auto">';
  pr.slice(0,250).forEach(function(p){ var v=CASOS[p.i].vivienda||{}; var et=(v.SELVIV!=null?('Sel '+v.SELVIV):('Viv '+(CASOS[p.i].vivienda_nro||'?')));
    html+='<div style="padding:4px 0;border-bottom:1px solid #eef1f5;font-size:12.5px"><b>'+esc(String(et))+'</b> · '+esc(p.key)+': <span style="color:#b33">'+esc(p.val)+'</span></div>'; });
  html+='</div>';
  modalMsg('Revisión — '+pr.length+' campo(s) por corregir (minúscula o doble espacio)', html, [
    {txt:'Cerrar',cls:'am-no'},
    {txt:'Normalizar todo',cls:'am-ok',fn:function(){ var n=0; pr.forEach(function(p){ var nv=String(p.val).toUpperCase().replace(/\s+/g,' ').trim(); if(nv!==p.val){ setPath(CASOS[p.i],p.path,nv); n++; } }); render(sel); pintarLista(); modalMsg('Listo','Se normalizaron '+n+' campo(s) (MAYÚSCULAS, sin dobles ni espacios de borde). Recuerda 💾 Guardar para escribirlo al XML.',[{txt:'OK',cls:'am-ok'}]); }}
  ]);
}

function render(i){ sel=i; MAPGRUPOS=[]; pintarLista(); const c=CASOS[i]; if(!c){document.getElementById('main').innerHTML='<div class="empty">No hay viviendas. Usa ➕ Añadir XML.</div>';return;}
  const v=c.vivienda||{}, h=c.hogar||{};
  const ubic=['NOMDEP','NOMPROV','NOMDIS','NOMCCPP'].map(k=>v[k]).filter(Boolean).join(' / ');
  // SECCION 1: Vivienda + coords
  let s1=`<div class="card"><h3><span class="ico"></span>1 · Vivienda y ubicación</h3><div class="body">`+
    fila(v,'CONG','Conglomerado',true,'vivienda.CONG')+fila(v,'VIVIENDA','N° vivienda',true,'vivienda.VIVIENDA')+
    `<div class="row"><div class="k">Ubicación</div><div class="v">${hl(ubic)}</div><div></div></div>`+
    fila(v,'NOMVIA','Vía',true,'vivienda.NOMVIA')+fila(v,'NROPTA','N° puerta',true,'vivienda.NROPTA')+fila(v,'PISO','Piso',true,'vivienda.PISO')+
    tablaExcepto(v, VIV_SHOWN, true, 'vivienda')+
    `<div class="row"><div class="k" style="color:var(--b2);font-weight:700">COORDENADAS · editables</div><div></div><div>`+botonMapa(v.LATITUD,v.LONGITUD,v.ALTITUD,'vivienda.LATITUD','vivienda.LONGITUD','vivienda.ALTITUD','Vivienda')+`</div></div>`+
    fila(v,'LATITUD','Latitud',true,'vivienda.LATITUD')+fila(v,'LONGITUD','Longitud',true,'vivienda.LONGITUD')+fila(v,'ALTITUD','Altitud (m)',true,'vivienda.ALTITUD')+
    `</div></div>`;
  // SECCION 2: Hogar + entrevistador
  let s2=`<div class="card"><h3><span class="ico"></span>2 · Hogar y entrevistador <span style="margin-left:auto;font-size:10.5px;color:var(--mut);font-weight:600">🔒 bloqueado</span></h3><div class="body">`+
    `<div class="row"><div class="k">Jefe de hogar</div><div class="v">${hl(c.jefe)}</div><div></div></div>`+
    fila(h,'RESULT','Resultado',false)+
    `<div class="row"><div class="k" style="color:var(--b2);font-weight:700">ENTREVISTADOR</div><div></div><div></div></div>`+
    fila(h,'NOMENT','Nombre',false)+fila(h,'DNIENT','DNI',false)+
    `<div class="row"><div class="k" style="color:var(--b2);font-weight:700">COORDINADOR</div><div></div><div></div></div>`+
    fila(h,'NOMCOOR','Nombre',false)+fila(h,'DNICOOR','DNI',false)+
    (('NOMMON' in h)?fila(h,'NOMMON','Monitor/Supervisor',false)+fila(h,'DNIMON','DNI monitor',false):"")+
    tablaExcepto(h, HOG_SHOWN, false, 'hogar')+
    `</div></div>`;
  // SECCION 3: Miembros
  let s3=`<div class="card"><h3><span class="ico"></span>3 · Miembros del hogar (${(c.miembros||[]).length}) <span style="margin-left:auto;font-size:10.5px;color:var(--mut);font-weight:600">✎ editable</span></h3><div class="body">`;
  (c.miembros||[]).forEach((m,idx)=>{ s3+=`<details class="memb"><summary><span class="tag">N° ${esc(m.pers_nro)}</span>${hl(m.nombre)}</summary><div style="padding:4px 10px">`+
     filaDniMiembro(m,idx)+ tablaAll(m.c200,true,'miembros.'+idx+'.c200')+ Object.keys(m.detalle||{}).map(tag=>tablaAll(m.detalle[tag],true,'miembros.'+idx+'.detalle.'+tag)).join('') +`</div></details>`; });
  s3+=`</div></div>`;
  // SECCION 4: Visitas y conglomerado
  let s4=`<div class="card"><h3><span class="ico"></span>4 · Visitas y conglomerado</h3><div class="body">`;
  const resLbl=r2=>{ const rv=r2&&r2.RESVIS!=null?String(r2.RESVIS).trim():''; return (rv&&VALORES.RESVIS&&VALORES.RESVIS[rv])?(' · '+VALORES.RESVIS[rv]):''; };
  (c.secciones&&c.secciones.T_05_DIG_VISITA||[]).forEach((r,ix)=>{ const pp='secciones.T_05_DIG_VISITA.'+ix;
    const mb=botonMapa(r.LATI_2,r.LONG_2,r.ALTI_2,pp+'.LATI_2',pp+'.LONG_2',pp+'.ALTI_2','Visita #'+(ix+1));
    s4+=`<details class="sub"${ix===0?' open':''}><summary>Visita #${ix+1}${resLbl(r)}</summary><div style="padding:2px 10px">`+
      (mb?`<div class="row"><div class="k" style="color:var(--b2);font-weight:700">Coordenadas (visita)</div><div></div><div>${mb}</div></div>`:'')+
      tablaAll(r,true,pp)+`</div></details>`; });
  (c.secciones&&c.secciones.T_05_DIG_VISITA_CONG||[]).forEach((r,ix)=>{ const pp='secciones.T_05_DIG_VISITA_CONG.'+ix;
    const mb=botonMapa(r.LATITUD_CONG,r.LONGITUD_CONG,r.ALTITUD_CONG,pp+'.LATITUD_CONG',pp+'.LONGITUD_CONG',pp+'.ALTITUD_CONG','Conglomerado');
    s4+=`<details class="sub"><summary>Visita conglomerado #${ix+1}${resLbl(r)}</summary><div style="padding:2px 10px">`+
      (mb?`<div class="row"><div class="k" style="color:var(--b2);font-weight:700">Coordenadas (cong.)</div><div></div><div>${mb}</div></div>`:'')+
      tablaAll(r,true,pp)+`</div></details>`; });
  s4+=`</div></div>`;

  document.getElementById('main').innerHTML=`<div class="grid">${s1}${s2}${s3}${s4}</div>`;
}
let SELECCION=new Set();
function visibles(){ return CASOS.map((c,i)=>[c,i]).filter(([c])=>(!filtro||c._txt.indexOf(filtro)>=0)&&FILTROS[c._estado]); }
function togglePick(i,on){ if(on)SELECCION.add(i); else SELECCION.delete(i); pintarLista(); }
function toggleAll(on){ visibles().forEach(([c,i])=>{ if(on)SELECCION.add(i); else SELECCION.delete(i); }); pintarLista(); }
function pintarLista(){
  document.querySelectorAll('.chip').forEach(ch=>ch.classList.toggle('on',FILTROS[ch.dataset.e]));
  const vis=visibles();
  const selVis=vis.filter(([c,i])=>SELECCION.has(i)).length;
  document.getElementById('cont').innerHTML=
    '<label class="pick" style="display:flex;align-items:center;gap:7px;cursor:pointer;margin-bottom:5px" onclick="event.stopPropagation()"><input type="checkbox" id="selAll" onchange="toggleAll(this.checked)"><span style="font-weight:700;color:#1b2733">Seleccionar todas</span></label>'+
    '<div>'+vis.length+' de '+CASOS.length+' vivienda(s) <span id="selCount" style="color:#2e7d46;font-weight:700">'+(SELECCION.size?SELECCION.size+' seleccionada(s)':'')+'</span></div>';
  const sa=document.getElementById('selAll'); if(sa){ sa.checked=selVis>0&&selVis===vis.length; sa.indeterminate=selVis>0&&selVis<vis.length; }
  document.getElementById('lista').innerHTML=vis.map(([c,i])=>{
    const v=c.vivienda||{}, h=c.hogar||{};
    const ccpp=v.NOMCCPP||'-', dis=v.NOMDIS||'', prov=v.NOMPROV||'';
    return `<div class="item e-${c._estado}${i===sel?' sel':''}" onclick="render(${i})">`+
      `<div class="cp"><label class="pick" onclick="event.stopPropagation()"><input type="checkbox" ${SELECCION.has(i)?'checked':''} onchange="togglePick(${i},this.checked)"></label><span class="dot d-${c._estado}"></span>${hl(ccpp)}<span class="vn">Viv ${esc(c.vivienda_nro||'?')}</span></div>`+
      `<div class="loc">${hl(dis)}${dis&&prov?' · ':''}${hl(prov)}</div>`+
      `<div class="kv"><span class="lab">Jefe hogar</span><span class="val">${hl(c.jefe||'-')}</span></div>`+
      `<div class="kv"><span class="lab">DNI jefe</span><span class="val">${hl((c.miembros&&c.miembros[0]&&dniMiembro(c.miembros[0]))||'—')}</span></div>`+
      `<div class="kv"><span class="lab">Entrevistador</span><span class="val">${hl(h.NOMENT||'-')}</span></div>`+
      `</div>`;
  }).join('')||'<div class="lcap">Sin coincidencias.</div>';
}
document.querySelectorAll('.chip').forEach(ch=>ch.onclick=()=>{FILTROS[ch.dataset.e]=!FILTROS[ch.dataset.e];pintarLista();});
document.getElementById('q').addEventListener('input',e=>{filtro=norm(e.target.value);pintarLista();if(CASOS[sel])render(sel);});
document.getElementById('bGuardar').onclick=()=>alert('En el .exe, Guardar sobrescribe el XML ORIGINAL con tus correcciones.');
document.getElementById('bSubir').onclick=()=>alert('Subir: cargar más XML/ZIP a la vista (se implementa en la versión final).');
document.getElementById('bRefrescar').onclick=()=>alert('Refrescar: recargar la vista (se implementa en la versión final).');
document.getElementById('swVista').addEventListener('change',e=>{ SIMPLE=!e.target.checked; if(CASOS[sel]) render(sel); });
document.getElementById('swLbl').addEventListener('change',function(e){
  const lbl=e.target.checked;
  if(_gmap) _gmap.setMapTypeId(lbl?'hybrid':'satellite');
  if(_mapa&&_ltile){ _mapa.removeLayer(_ltile);
    _ltile=L.tileLayer('https://{s}.google.com/vt/lyrs='+(lbl?'y':'s')+'&x={x}&y={y}&z={z}',{subdomains:['mt0','mt1','mt2','mt3'],maxZoom:20}).addTo(_mapa); }
});
document.getElementById('bMapaGen').onclick=abrirMapaGeneral;
document.getElementById('bDniPeru').onclick=function(){ window.open('https://dniperu.com/','_blank'); };
document.getElementById('bRevisar').onclick=auditar;
document.getElementById('mgLbl').addEventListener('change',function(e){ var lbl=e.target.checked;
  if(_GEN.gmap) _GEN.gmap.setMapTypeId(lbl?'hybrid':'satellite');
  if(_GEN.lmap&&_GEN.ltile){ _GEN.lmap.removeLayer(_GEN.ltile);
    _GEN.ltile=L.tileLayer('https://{s}.google.com/vt/lyrs='+(lbl?'y':'s')+'&x={x}&y={y}&z={z}',{subdomains:['mt0','mt1','mt2','mt3'],maxZoom:20}).addTo(_GEN.lmap); } });
['mgLat','mgLon','mgAlt'].forEach(function(id){ var el=document.getElementById(id); if(!el) return;
  el.addEventListener('change',function(){ var ap=_genActP(); if(!ap) return; _GEN.staged[ap.i]=_GEN.staged[ap.i]||{};
    var la=document.getElementById('mgLat').value.trim(),lo=document.getElementById('mgLon').value.trim(),al=document.getElementById('mgAlt').value.trim();
    if(la!=='')_GEN.staged[ap.i].lat=la; if(lo!=='')_GEN.staged[ap.i].lon=lo; if(al!==''&&al!=='…')_GEN.staged[ap.i].alt=al;
    if(window.GMAPS_KEY&&_GEN.gmk[ap.i]&&la!==''&&lo!==''){try{_GEN.gmk[ap.i].setPosition({lat:+la,lng:+lo});}catch(e){}}
    if(!window.GMAPS_KEY&&_GEN.lmk[ap.i]&&la!==''&&lo!==''){try{_GEN.lmk[ap.i].setLatLng([+la,+lo]);}catch(e){}} }); });
pintarLista(); render(0);
</script></body></html>"""

def cargar_preg():
    try:
        import dic_data
        return dic_data.PREG
    except Exception:
        pass
    try:
        return json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dic", "dic.json"), encoding="utf-8"))
    except Exception:
        return {}

def cargar_valores():
    try:
        import dic_valores
        return dic_valores.VALORES
    except Exception:
        return {}

def generar(casos, preg):
    datos = json.dumps(casos, ensure_ascii=False).replace("</", "<\\/")
    pregj = json.dumps(preg, ensure_ascii=False).replace("</", "<\\/")
    valj = json.dumps(cargar_valores(), ensure_ascii=False).replace("</", "<\\/")
    return (TEMPLATE.replace("__TITULO__", "VisorEPEN · Panel 4 secciones")
            .replace("__FECHA__", datetime.datetime.now().strftime("%d/%m/%Y %H:%M"))
            .replace("__DATOS__", datos).replace("__PREG__", pregj)
            .replace("__VALORES__", valj))

def main():
    paths = sys.argv[1:-1]; salida = sys.argv[-1]
    casos = casos_de(paths)
    open(salida, "w", encoding="utf-8").write(generar(casos, cargar_preg()))
    print("ok", len(casos), "casos ->", salida)

if __name__ == "__main__":
    main()
