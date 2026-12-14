#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Visor EPEN/ENAMEL (INEI)  ->  App web con buscador  +  Excel

Que hace (al ejecutarlo):
  1. Abre una ventana para elegir UNO O VARIOS archivos .xml
     (tambien acepta los .zip cifrados: los descifra solo).
  2. Te pregunta como quieres llamar la salida.
  3. Genera en tu ESCRITORIO:
        - <nombre>.html  = app con buscador (abres con doble clic, sin instalar).
                           Buscas por vivienda, ubicacion, jefe de hogar, nombre
                           de un miembro o DNI, y ves todo el caso completo.
        - <nombre>.xlsx  = base de datos tabulada (una hoja por tipo de registro).

Requisitos (una sola vez):
    pip install openpyxl pyzipper

Uso:
    python visor_epen.py
"""

import os
import sys
import json
import html
import datetime
import xml.etree.ElementTree as ET

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment


# ===========================================================================
# 1) Descifrado (clave derivada del nombre; solo si eliges un .zip)
# ===========================================================================
def _clave(stem):
    for a, b in [("1", "$"), ("2", "%"), ("3", "$"), ("4", "@"), ("5", "&"),
                 ("6", "/"), ("7", "="), ("8", "?"), ("9", "_"), ("0", "+"),
                 ("Ñ", "@")]:
        stem = stem.replace(a, b)
    return stem


def leer_xml_bytes(path):
    import zipfile
    if path.lower().endswith(".zip"):
        with zipfile.ZipFile(path) as z:
            info = z.infolist()[0]
        inner = info.filename
        aes = (info.compress_type == 99)
        encrypted = aes or bool(info.flag_bits & 0x1)
        pwd = _clave(os.path.splitext(inner)[0]).encode("utf-8") if encrypted else None
        if aes:
            import pyzipper
            opener = pyzipper.AESZipFile
        else:
            opener = zipfile.ZipFile
        with opener(path) as z:
            if pwd is not None:
                z.setpassword(pwd)
            return inner, z.read(inner)
    with open(path, "rb") as f:
        return os.path.basename(path), f.read()


# ===========================================================================
# 2) Parseo generico XML -> tablas (para el Excel)
# ===========================================================================
def _es_registro(el):
    hijos = list(el)
    return len(hijos) > 0 and all(len(list(h)) == 0 for h in hijos)


def _dic(el):
    return {h.tag: (h.text or "").strip() for h in el}


# Tags del esquema ENAMEL/EPEN hogar
VIV_TAG = "T_05_DIG_VIVIENDA"
HOG_TAG = "T_05_DIG_HOGAR"
MIEMBRO_TAG = "T_05_DIG_C01_C200"
PERSONA_TAGS = ["T_05_DIG_C01_C300_01", "T_05_DIG_C01_C300_02",
                "T_05_DIG_C300_VISITA", "T_05_DIG_CONFIDENCIALIDAD"]
HOGAR_SECCIONES = ["T_05_DIG_VISITA", "T_05_DIG_C01_C100",
                   "T_05_DIG_BIENES_PROMOCIONALES", "T_05_DIG_VISITA_CONG"]


def _first(root, tag):
    for el in root.iter(tag):
        return _dic(el)
    return None


def _all(root, tag):
    return [_dic(el) for el in root.iter(tag)]


def _nombre_miembro(m, c300_01_por_pers):
    pn = m.get("PERS_NRO", "")
    c = c300_01_por_pers.get(pn)
    if c and c.get("NOMBRE", "").strip():
        return c["NOMBRE"].strip()
    partes = [m.get("C202A", ""), m.get("C202B", "")]
    nombre = " ".join(p for p in partes if p).strip()
    return nombre or ("Persona " + pn if pn else "Persona")


def construir_caso(archivo, root):
    """Devuelve un dict 'caso' (una vivienda/hogar) para el visor, o None si el
    archivo no es del tipo hogar (en ese caso se maneja aparte)."""
    viv = _first(root, VIV_TAG)
    hog = _first(root, HOG_TAG)
    if viv is None and hog is None:
        return None

    c300_01 = _all(root, "T_05_DIG_C01_C300_01")
    c300_01_por_pers = {r.get("PERS_NRO", ""): r for r in c300_01}

    miembros = []
    for m in _all(root, MIEMBRO_TAG):
        pn = m.get("PERS_NRO", "")
        persona = {}
        for t in PERSONA_TAGS:
            for r in _all(root, t):
                if r.get("PERS_NRO", "") == pn:
                    persona[t] = r
                    break
        miembros.append({
            "pers_nro": pn,
            "nombre": _nombre_miembro(m, c300_01_por_pers),
            "c200": m,
            "detalle": persona,
        })

    secciones = {}
    for t in HOGAR_SECCIONES:
        recs = _all(root, t)
        if recs:
            secciones[t] = recs

    jefe = ""
    if hog:
        jefe = " ".join(x for x in [hog.get("APELLIDO_PATERNO", ""),
                                    hog.get("APELLIDO_MATERNO", ""),
                                    hog.get("NOMBRES", "")] if x).strip()

    ubic = ""
    if viv:
        ubic = " / ".join(x for x in [viv.get("NOMDEP", ""), viv.get("NOMPROV", ""),
                                      viv.get("NOMDIS", ""), viv.get("NOMCCPP", "")] if x)

    # texto de busqueda
    idx = [archivo, jefe, ubic]
    if viv:
        idx += [viv.get("ID", ""), viv.get("VIVIENDA", ""), viv.get("ZONA", ""),
                viv.get("MANZANA_ID", "")]
    if hog:
        idx += [hog.get("NOMENT", ""), hog.get("DNIENT", ""),
                hog.get("NOMCOOR", ""), hog.get("DNICOOR", "")]
    for mb in miembros:
        idx.append(mb["nombre"])
        idx += [mb["c200"].get(k, "") for k in ("C202A", "C202B", "DNI")]

    return {
        "archivo": archivo,
        "root_attrs": dict(root.attrib),
        "id": (viv or hog or {}).get("ID", ""),
        "vivienda_nro": viv.get("VIVIENDA", "") if viv else "",
        "ubicacion": ubic,
        "jefe": jefe,
        "vivienda": viv or {},
        "hogar": hog or {},
        "miembros": miembros,
        "secciones": secciones,
        "busqueda": " ".join(x for x in idx if x).lower(),
    }


def recolectar_tablas(root, archivo, registros):
    for el in root.iter():
        if _es_registro(el):
            d = registros.setdefault(el.tag, {"cols": [], "rows": []})
            fila = {"archivo_origen": archivo}
            for h in el:
                fila[h.tag] = (h.text or "").strip()
                if h.tag not in d["cols"]:
                    d["cols"].append(h.tag)
            d["rows"].append(fila)


# ===========================================================================
# 3) Excel
# ===========================================================================
def _nombre_hoja(tag, usados):
    limpio = tag
    for c in ':\\/?*[]':
        limpio = limpio.replace(c, "_")
    limpio = limpio[:31] or "Hoja"
    base, n = limpio, 2
    while limpio in usados:
        suf = "_%d" % n
        limpio = base[:31 - len(suf)] + suf
        n += 1
    usados.add(limpio)
    return limpio


def escribir_excel(registros, salida):
    wb = Workbook()
    wb.remove(wb.active)
    neg = Font(bold=True)
    usados = set()
    for tag, d in registros.items():
        cols = ["archivo_origen"] + d["cols"]
        ws = wb.create_sheet(_nombre_hoja(tag, usados))
        ws.append(cols)
        for c in ws[1]:
            c.font = neg
            c.alignment = Alignment(horizontal="center")
        for fila in d["rows"]:
            ws.append([str(fila.get(c, "")) for c in cols])
        ws.freeze_panes = "A2"
        for i, col in enumerate(cols, start=1):
            vals = [len(str(f.get(col, ""))) for f in d["rows"]] or [0]
            ws.column_dimensions[ws.cell(row=1, column=i).column_letter].width = \
                min(max(len(col), max(vals)) + 2, 40)
    wb.save(salida)


# ===========================================================================
# 4) App web (HTML + buscador)
# ===========================================================================
_HTML = r"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITULO__</title>
<style>
  :root{--b:#15467a;--b2:#1d5fa8;--bg:#f4f6f9;--line:#dde3ea;--txt:#1b2733;--mut:#6b7a8d}
  *{box-sizing:border-box} body{margin:0;font:15px/1.45 system-ui,Segoe UI,Roboto,Arial;color:var(--txt);background:var(--bg)}
  header{background:var(--b);color:#fff;padding:14px 18px}
  header h1{margin:0;font-size:18px} header .sub{opacity:.85;font-size:12.5px;margin-top:2px}
  .wrap{display:flex;height:calc(100vh - 60px)}
  .lado{width:360px;min-width:300px;border-right:1px solid var(--line);background:#fff;display:flex;flex-direction:column}
  .buscador{padding:12px;border-bottom:1px solid var(--line)}
  #q{width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:8px;font-size:15px}
  .cont{padding:6px 12px;color:var(--mut);font-size:12.5px}
  .lista{overflow:auto;flex:1}
  .item{padding:10px 12px;border-bottom:1px solid #eef1f5;cursor:pointer}
  .item:hover{background:#f0f5fb} .item.sel{background:#e6f0fb;border-left:3px solid var(--b2)}
  .item .t{font-weight:600} .item .m{color:var(--mut);font-size:12.5px}
  .det{flex:1;overflow:auto;padding:18px 22px}
  .det h2{margin:.2em 0 .1em;font-size:19px}
  .chips{color:var(--mut);font-size:13px;margin-bottom:10px}
  .sec{background:#fff;border:1px solid var(--line);border-radius:10px;margin:12px 0;overflow:hidden}
  .sec>summary{cursor:pointer;padding:10px 14px;font-weight:600;background:#fafbfd;list-style:none}
  .sec>summary::-webkit-details-marker{display:none}
  .sec>summary::before{content:"\25B8 ";color:var(--b2)} .sec[open]>summary::before{content:"\25BE "}
  .grid{display:grid;grid-template-columns:200px 1fr;gap:2px 14px;padding:10px 16px}
  .k{color:var(--mut)} .v{font-weight:500;word-break:break-word}
  .mb{border:1px solid var(--line);border-radius:10px;margin:10px 0;background:#fff}
  .mb>summary{cursor:pointer;padding:10px 14px;font-weight:600;list-style:none}
  .mb>summary::-webkit-details-marker{display:none}
  .mb .tag{display:inline-block;background:#eef3f9;color:var(--b);border-radius:20px;padding:1px 9px;font-size:12px;margin-right:6px}
  .vacio{color:var(--mut);padding:40px;text-align:center}
  mark{background:#ffe9a8;padding:0 1px}
  .foot{color:var(--mut);font-size:11.5px;padding:8px 14px}
  .badge{display:inline-block;color:#fff;border-radius:20px;padding:0 7px;font-size:11px;margin-left:5px}
  .badge.rojo{background:#d14343} .badge.ambar{background:#e0922f}
  .chk{display:flex;gap:7px;align-items:center;justify-content:flex-start;margin-top:9px;font-size:13px;color:var(--mut);cursor:pointer}
  .chk input{flex:none;margin:0}
  details.alerta{border:1px solid #e6c6c6;background:#fffafa}
  details.alerta>summary{background:#fbeeee;color:#8a2a2a}
  .alerta ul{margin:4px 0;padding:4px 16px;list-style:none}
  .alerta li{margin:6px 0;padding-left:10px;border-left:3px solid #ccc}
  .alerta li.rojo{border-left-color:#d14343} .alerta li.ambar{border-left-color:#e0922f}
  .alerta b{color:var(--txt)} .alerta .cp{color:#555;font-weight:600}
  .pill{display:inline-block;border-radius:20px;padding:0 8px;font-size:10.5px;font-weight:700;color:#fff;margin-right:7px;vertical-align:1px}
  .pill.rojo{background:#d14343} .pill.ambar{background:#e0922f}
</style></head><body>
<header><h1>__TITULO__</h1><div class="sub">Visor de registros ENAMEL / EPEN &middot; generado __FECHA__</div></header>
<div class="wrap">
  <div class="lado">
    <div class="buscador"><input id="q" placeholder="Buscar vivienda, jefe de hogar, nombre o DNI..." autofocus>
      <label class="chk"><input type="checkbox" id="soloAl"> Solo con alertas</label></div>
    <div class="cont" id="cont"></div>
    <div class="lista" id="lista"></div>
    <div class="foot">Datos confidenciales INEI &middot; archivo local</div>
  </div>
  <div class="det" id="det"><div class="vacio">Selecciona un caso de la izquierda o usa el buscador.</div></div>
</div>
<script id="datos" type="application/json">__DATOS__</script>
<script>
const DATA = JSON.parse(document.getElementById('datos').textContent);
const casos = DATA.casos, otros = DATA.otros||[];
const lista=document.getElementById('lista'), det=document.getElementById('det'),
      cont=document.getElementById('cont'), q=document.getElementById('q');
let sel=-1, filtro="";
const esc=s=>(s==null?"":String(s)).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
// ---- Motor de alertas (heuristico, sin conexion) ----
const NOMBRE_F=["NOMBRES","APELLIDO_PATERNO","APELLIDO_MATERNO","NOMENT","NOMCOOR","NOMMON","C202A","C202B","C202C","NOMBRE"];
const DNI_F=["DNI","DNIENT","DNICOOR","DNIMON"];
const VOC=/[aeiouáéíóúü]/i;
const PLACE=new Set(["XX","XXX","XXXX","XXXXX","NN","SN","S/N","TEST","PRUEBA","ASD","ASDF","ASDFG","QWE","QWER","QWERTY","AAA","ABC","XYZ","NOSE","---","...","."]);
const TECLAS=["asdf","qwer","zxcv","sdfg","wert","hjkl","jkl"];
function tokMal(t){ t=t.trim(); if(t.length<3) return false;
  if(/^(.)\1{2,}$/.test(t)) return true;                 // letra repetida: JJJJ
  if(!VOC.test(t)) return true;                          // sin vocales
  const b=t.toLowerCase(); if(TECLAS.some(k=>b.includes(k))) return true; // teclas seguidas
  return false; }
// rojo = error por regla dura; ambar = sospecha heuristica (revisar)
function revText(v){ v=(v||"").trim(); if(!v) return null;
  if(PLACE.has(v.toUpperCase())) return {sev:"rojo",motivo:"valor de relleno o sin significado"};
  if(/\d/.test(v)) return {sev:"rojo",motivo:"números dentro de un campo de texto"};
  for(const t of v.split(/\s+/)){ if(PLACE.has(t.toUpperCase())) return {sev:"ambar",motivo:"posible sigla sin significado («"+t+"»)"};
    if(tokMal(t)) return {sev:"ambar",motivo:"posible texto sin sentido («"+t+"»)"}; }
  return null; }
function revDni(v){ v=(v||"").trim(); if(!v) return null;
  if(!/^\d{8}$/.test(v)) return {sev:"rojo",motivo:"el DNI debe tener 8 dígitos"};
  if(/^(\d)\1{7}$/.test(v)||v==="12345678") return {sev:"rojo",motivo:"DNI parece de relleno"};
  return null; }
function campo(obj,etq,out){ for(const k of NOMBRE_F){ if(k in obj){ const m=revText(obj[k]); if(m) out.push({donde:etq,campo:k,valor:obj[k],sev:m.sev,motivo:m.motivo}); } }
  for(const k of DNI_F){ if(k in obj){ const m=revDni(obj[k]); if(m) out.push({donde:etq,campo:k,valor:obj[k],sev:m.sev,motivo:m.motivo}); } } }
function validar(c){ const out=[]; campo(c.hogar||{},"Hogar",out);
  (c.miembros||[]).forEach(m=>{ campo(m.c200||{},"Miembro N° "+m.pers_nro,out);
    Object.keys(m.detalle||{}).forEach(t=>campo(m.detalle[t],"Miembro N° "+m.pers_nro+" · "+t.replace('T_05_DIG_',''),out)); });
  out.sort((a,b)=>(a.sev==="rojo"?0:1)-(b.sev==="rojo"?0:1)); return out; }
casos.forEach(c=>c._al=validar(c));
function hl(s){ if(!filtro) return esc(s); const i=String(s).toLowerCase().indexOf(filtro);
  if(i<0) return esc(s); const S=String(s); return esc(S.slice(0,i))+"<mark>"+esc(S.slice(i,i+filtro.length))+"</mark>"+esc(S.slice(i+filtro.length)); }
function filtrar(){ const t=q.value.trim().toLowerCase(); filtro=t;
  const soloAl=document.getElementById('soloAl').checked;
  const vis=casos.map((c,i)=>[c,i]).filter(([c])=>(!t||c.busqueda.indexOf(t)>=0)&&(!soloAl||(c._al&&c._al.length)));
  const nr=c=>(c._al||[]).filter(a=>a.sev==="rojo").length, na=c=>(c._al||[]).filter(a=>a.sev==="ambar").length;
  const cR=casos.filter(c=>nr(c)).length, cA=casos.filter(c=>na(c)).length;
  cont.innerHTML = vis.length+" de "+casos.length+" caso(s)"+(cR?' &middot; <b style="color:#c23">'+cR+' con errores</b>':'')+(cA?' &middot; <b style="color:#b7791f">'+cA+' con presuntos</b>':'');
  lista.innerHTML = vis.map(([c,i])=>
    `<div class="item${i===sel?' sel':''}" onclick="ver(${i})">
      <div class="t">Vivienda ${esc(c.vivienda_nro||'?')} ${c.ubicacion?'&middot; '+hl(c.ubicacion.split(' / ').slice(0,2).join(' / ')):''}${nr(c)?'<span class="badge rojo">'+nr(c)+'</span>':''}${na(c)?'<span class="badge ambar">'+na(c)+'</span>':''}</div>
      <div class="m">${c.jefe?('Jefe: '+hl(c.jefe)):'(sin jefe)'} &middot; id ${esc(c.id)}</div>
    </div>`).join('') || '<div class="cont">Sin coincidencias.</div>';
}
document.getElementById('soloAl').addEventListener('change',filtrar);
function tabla(obj){ const ks=Object.keys(obj).filter(k=>String(obj[k]).trim()!=="");
  if(!ks.length) return '<div class="cont" style="padding:10px 16px">(sin datos)</div>';
  return '<div class="grid">'+ks.map(k=>`<div class="k">${esc(k)}</div><div class="v">${hl(obj[k])}</div>`).join('')+'</div>'; }
function seccion(tit,obj,abierto){ return `<details class="sec"${abierto?' open':''}><summary>${esc(tit)}</summary>${tabla(obj)}</details>`; }
function ver(i){ sel=i; filtrar(); const c=casos[i]; if(!c) return;
  let h=`<h2>Vivienda ${esc(c.vivienda_nro||'?')} &middot; ${esc((c.ubicacion||'').split(' / ').slice(0,3).join(' / '))}</h2>`;
  h+=`<div class="chips">id ${esc(c.id)} &middot; archivo ${esc(c.archivo)} &middot; ${c.miembros.length} miembro(s)${c.jefe?' &middot; Jefe: '+esc(c.jefe):''}</div>`;
  const al=c._al||validar(c);
  if(al.length){ const rj=al.filter(a=>a.sev==="rojo").length, am=al.length-rj;
    const resumen=[rj?rj+" error"+(rj>1?"es":""):"", am?am+" presunto"+(am>1?"s":""):""].filter(Boolean).join(", ");
    h+=`<details class="sec alerta" open><summary>⚠ Alertas — ${resumen}</summary><ul>`+
    al.map(a=>`<li class="${a.sev}"><span class="pill ${a.sev}">${a.sev==="rojo"?"ERROR":"REVISAR"}</span><b>${esc(a.donde)}</b> &middot; <span class="cp">${esc(a.campo)}</span> = “${hl(a.valor)}” — ${esc(a.motivo)}</li>`).join('')+`</ul></details>`; }
  h+=seccion('Vivienda', c.vivienda, true);
  if(Object.keys(c.hogar).length) h+=seccion('Hogar / informante', c.hogar, true);
  h+=`<h3 style="margin:16px 0 4px">Miembros del hogar (${c.miembros.length})</h3>`;
  c.miembros.forEach(m=>{ h+=`<details class="mb"><summary><span class="tag">N° ${esc(m.pers_nro)}</span>${hl(m.nombre)}</summary>`+
     seccion('Datos (C200)', m.c200, false);
     Object.keys(m.detalle||{}).forEach(t=>{ h+=seccion(t.replace('T_05_DIG_',''), m.detalle[t], false); });
     h+='</details>'; });
  const sk=Object.keys(c.secciones||{});
  if(sk.length){ h+=`<h3 style="margin:16px 0 4px">Otras secciones del hogar</h3>`;
    sk.forEach(t=>{ (c.secciones[t]||[]).forEach((r,ix)=>{ h+=seccion(t.replace('T_05_DIG_','')+(c.secciones[t].length>1?(' #'+(ix+1)):''), r, false); }); }); }
  det.innerHTML=h; det.scrollTop=0;
}
q.addEventListener('input',filtrar);
filtrar();
if(casos.length===1) ver(0);
</script></body></html>"""


def escribir_html(casos, otros, salida, titulo):
    datos = json.dumps({"casos": casos, "otros": otros}, ensure_ascii=False)
    datos = datos.replace("</", "<\\/")
    doc = (_HTML.replace("__TITULO__", html.escape(titulo))
                .replace("__FECHA__", datetime.datetime.now().strftime("%d/%m/%Y %H:%M"))
                .replace("__DATOS__", datos))
    with open(salida, "w", encoding="utf-8") as f:
        f.write(doc)


# ===========================================================================
# 5) Proceso principal (sin GUI, reutilizable/testeable)
# ===========================================================================
def procesar(paths, salida_html, salida_xlsx):
    casos, otros, registros, errores = [], [], {}, []
    for p in paths:
        try:
            nombre, data = leer_xml_bytes(p)
            root = ET.fromstring(data)
            recolectar_tablas(root, nombre, registros)
            caso = construir_caso(nombre, root)
            if caso:
                casos.append(caso)
            else:
                otros.append({"archivo": nombre, "root": root.tag,
                              "attrs": dict(root.attrib)})
        except Exception as e:
            errores.append((os.path.basename(p), "%s: %s" % (type(e).__name__, e)))
    titulo = os.path.splitext(os.path.basename(salida_html))[0]
    escribir_html(casos, otros, salida_html, titulo)
    escribir_excel(registros, salida_xlsx)
    return {"casos": len(casos), "otros": len(otros),
            "registros": sum(len(d["rows"]) for d in registros.values()),
            "errores": errores}


# ===========================================================================
# 6) Escritorio + interfaz
# ===========================================================================
def escritorio():
    home = os.path.expanduser("~")
    if os.name == "nt":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                    r"Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders") as k:
                val = os.path.expandvars(winreg.QueryValueEx(k, "Desktop")[0])
                if os.path.isdir(val):
                    return val
        except Exception:
            pass
    for cand in ["Desktop", "OneDrive/Desktop", "OneDrive/Escritorio", "Escritorio"]:
        p = os.path.join(home, *cand.split("/"))
        if os.path.isdir(p):
            return p
    p = os.path.join(home, "Desktop")
    os.makedirs(p, exist_ok=True)
    return p


def _libre(carpeta, nombre, ext):
    destino = os.path.join(carpeta, nombre + ext)
    if not os.path.exists(destino):
        return destino
    n = 2
    while True:
        cand = os.path.join(carpeta, "%s_%d%s" % (nombre, n, ext))
        if not os.path.exists(cand):
            return cand
        n += 1


def main():
    import tkinter as tk
    from tkinter import filedialog, simpledialog, messagebox
    root = tk.Tk()
    root.withdraw()

    paths = filedialog.askopenfilenames(
        title="Selecciona uno o varios XML (o ZIP cifrados)",
        filetypes=[("XML y ZIP", "*.xml *.zip"), ("XML", "*.xml"),
                   ("ZIP", "*.zip"), ("Todos", "*.*")])
    if not paths:
        return
    nombre = simpledialog.askstring("Nombre de la salida",
        "¿Cómo quieres llamar los archivos (app y Excel)?",
        initialvalue="viviendas_epen")
    if nombre is None:
        return
    nombre = (nombre.strip() or "viviendas_epen")

    desk = escritorio()
    html_out = _libre(desk, nombre, ".html")
    xlsx_out = _libre(desk, nombre, ".xlsx")
    try:
        r = procesar(list(paths), html_out, xlsx_out)
    except Exception as e:
        messagebox.showerror("Error", "No se pudo generar:\n%s" % e)
        return

    msg = ("Listo. Guardado en el Escritorio:\n\n"
           "App con buscador:\n%s\n\nBase de datos (Excel):\n%s\n\n"
           "Viviendas: %d   |   Registros: %d" %
           (html_out, xlsx_out, r["casos"], r["registros"]))
    if r["otros"]:
        msg += "\n(%d archivo(s) de otro tipo incluidos solo en el Excel)" % r["otros"]
    if r["errores"]:
        msg += "\n\nCon %d archivo(s) con error." % len(r["errores"])
    messagebox.showinfo("Listo", msg)
    try:
        import webbrowser
        webbrowser.open("file://" + html_out.replace("\\", "/"))
    except Exception:
        pass


if __name__ == "__main__":
    main()
