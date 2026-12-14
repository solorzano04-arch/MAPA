#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VisorEPEN (app funcional con servidor local)
- Sirve el panel de 4 secciones en el navegador.
- Guardar: escribe el XML corregido en  Escritorio/CORREGIDOS/<cong_mes_anio_entrevistador>/<nombre_original>.xml
- Corroborar: consulta el DNI contra RENIEC usando el token de config.json (se ejecuta en el servidor, sin CORS).
- Subir: agrega más XML/ZIP desde el navegador.  Refrescar: recarga.

Requisitos:  pip install openpyxl pyzipper
Uso:         python visor_server.py        (abre un selector para elegir los XML/ZIP iniciales)
"""
import os, sys, io, json, re, time, threading, webbrowser, zipfile
import xml.etree.ElementTree as ET
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import visor2
from visor_epen import construir_caso

# ------------------------------------------------------------------ utilidades
def base_dir():
    return os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))

def _clave(stem):
    for a, b in [("1","$"),("2","%"),("3","$"),("4","@"),("5","&"),("6","/"),
                 ("7","="),("8","?"),("9","_"),("0","+"),("Ñ","@")]:
        stem = stem.replace(a, b)
    return stem

def parse_bytes(nombre, data):
    """Devuelve (nombre_interno, xml_bytes) desde un .xml o un .zip (cifrado o no)."""
    if nombre.lower().endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            info = z.infolist()[0]
        inner = info.filename
        aes = (info.compress_type == 99)
        enc = aes or bool(info.flag_bits & 0x1)
        pwd = _clave(os.path.splitext(inner)[0]).encode() if enc else None
        if aes:
            import pyzipper
            op = pyzipper.AESZipFile
        else:
            op = zipfile.ZipFile
        with op(io.BytesIO(data)) as z:
            if pwd is not None:
                z.setpassword(pwd)
            return inner, z.read(inner)
    return nombre, data

def escritorio():
    home = os.path.expanduser("~")
    if os.name == "nt":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                    r"Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders") as k:
                v = os.path.expandvars(winreg.QueryValueEx(k, "Desktop")[0])
                if os.path.isdir(v):
                    return v
        except Exception:
            pass
    for c in ["Desktop", "OneDrive/Desktop", "OneDrive/Escritorio", "Escritorio"]:
        p = os.path.join(home, *c.split("/"))
        if os.path.isdir(p):
            return p
    p = os.path.join(home, "Desktop"); os.makedirs(p, exist_ok=True); return p

def sanea(s):
    s = re.sub(r'[\\/:*?"<>|]+', "_", str(s or "")).strip()
    return s or "SN"

# ------------------------------------------------------------------ estado
ESTADO = {"archivos": {}, "casos": []}   # archivos: nombre -> {"root":Element, "bytes":data}

def cargar(lista):
    """lista: [(nombre, data_bytes)]  -> parsea y arma casos + guarda el XML original."""
    ESTADO["archivos"].clear(); ESTADO["casos"].clear()
    for nombre, data in lista:
        inner, xmlb = parse_bytes(nombre, data)
        root = ET.fromstring(xmlb)
        caso = construir_caso(inner, root)
        if caso:
            ESTADO["archivos"][inner] = {"root": root, "bytes": xmlb}
            ESTADO["casos"].append(caso)

# ------------------------------------------------------------------ guardar
def _set_all(elem, d):
    """Escribe de vuelta TODOS los campos del dict en los hijos directos del elemento."""
    if elem is None or not isinstance(d, dict):
        return
    for k, v in d.items():
        if v is None or isinstance(v, (dict, list)):
            continue
        if (" " in k) or k.startswith("~"):   # saltar pseudo-campos (fechas combinadas de la vista)
            continue
        e = elem.find(k)
        if e is not None:
            e.text = str(v)

def _por_persona(root, tag, pn):
    for e in root.iter(tag):
        if e.findtext("PERS_NRO") == pn:
            return e
    return None

def patch(root, caso):
    # vivienda (coordenadas y todos sus campos). El hogar (entrevistador/coord/monitor) NO se toca.
    _set_all(root.find(".//T_05_DIG_VIVIENDA"), caso.get("vivienda", {}))
    # miembros: C200 + tablas de detalle (C300...), emparejadas por PERS_NRO
    c200 = {r.findtext("PERS_NRO"): r for r in root.iter("T_05_DIG_C01_C200")}
    for m in caso.get("miembros", []):
        pn = m.get("pers_nro")
        _set_all(c200.get(pn), m.get("c200", {}))
        for tag, d in (m.get("detalle", {}) or {}).items():
            _set_all(_por_persona(root, tag, pn), d)
    # secciones (visitas, conglomerado) por indice
    for tag, rows in (caso.get("secciones", {}) or {}).items():
        els = list(root.iter(tag))
        for i, d in enumerate(rows):
            if i < len(els):
                _set_all(els[i], d)

def carpeta_de(caso):
    viv = caso.get("vivienda", {})
    cong = viv.get("CONG") or (caso.get("secciones", {}).get("T_05_DIG_VISITA_CONG", [{}]) or [{}])[0].get("CONGLOMERADO") or "SN"
    vc = (caso.get("secciones", {}).get("T_05_DIG_VISITA_CONG", []) or [{}])[0]
    mes = vc.get("MESVIS_CONG", "") or ""
    ano = vc.get("ANOVIS_CONG", "") or ""
    ent = (caso.get("hogar", {}).get("NOMENT") or "").split()
    # Formato INEI: APELLIDO_PAT APELLIDO_MAT NOMBRE1 NOMBRE2...  -> el primer NOMBRE es el 3er token
    primer = ent[2] if len(ent) >= 3 else (ent[-1] if ent else "SN")
    return sanea("%s_%s_%s_%s" % (cong, mes, ano, primer))

def guardar(casos_editados):
    base = os.path.join(escritorio(), "CORREGIDOS")
    escritos = []
    for caso in casos_editados:
        arch = caso.get("archivo")
        orig = ESTADO["archivos"].get(arch)
        if not orig:
            continue
        root = orig["root"]
        patch(root, caso)
        carp = os.path.join(base, carpeta_de(caso))
        os.makedirs(carp, exist_ok=True)
        destino = os.path.join(carp, arch)
        ET.ElementTree(root).write(destino, encoding="ISO-8859-1", xml_declaration=True)
        escritos.append(destino)
    return escritos

# ------------------------------------------------------------------ corroborar
CONFIG_EJEMPLO = {
    "_nota": "google_maps_key: tu clave de Google Maps (mapa oficial). Proveedores: RENIEC en cadena (titular -> suplente).",
    "google_maps_key": "",
    "proveedores": [
        {"nombre": "decolecta", "registro": "https://decolecta.com/profile",
         "endpoint": "https://api.decolecta.com/v1/reniec/dni?numero={dni}",
         "auth_header": "Authorization", "auth_value": "Bearer PEGA_TU_TOKEN_DECOLECTA",
         "campo_nombre": "full_name"},
        {"nombre": "apis.net.pe", "registro": "https://apis.net.pe/app",
         "endpoint": "https://api.apis.net.pe/v2/reniec/dni?numero={dni}",
         "auth_header": "Authorization", "auth_value": "Bearer PEGA_TU_TOKEN_APISNETPE",
         "campo_nombre": "nombreCompleto"},
        {"nombre": "factiliza", "registro": "https://factiliza.com",
         "endpoint": "https://api.factiliza.com/v1/dni/info/{dni}",
         "auth_header": "Authorization", "auth_value": "Bearer PEGA_TU_TOKEN_FACTILIZA",
         "campo_nombre": "nombre_completo"},
        {"nombre": "json.pe", "registro": "https://json.pe",
         "endpoint": "https://api.json.pe/api/dni", "method": "POST", "body_dni_field": "dni",
         "auth_header": "Authorization", "auth_value": "Bearer PEGA_TU_TOKEN_JSONPE",
         "campo_nombre": "nombre_completo"}
    ]
}

def cargar_config():
    p = os.path.join(base_dir(), "config.json")
    if not os.path.exists(p):
        open(p, "w", encoding="utf-8").write(json.dumps(CONFIG_EJEMPLO, ensure_ascii=False, indent=2))
    try:
        cfg = json.load(open(p, encoding="utf-8"))
    except Exception:
        return []
    # normaliza: formato viejo (un solo proveedor) -> lista
    if isinstance(cfg, dict) and "proveedores" in cfg:
        return cfg["proveedores"]
    if isinstance(cfg, dict) and "endpoint" in cfg:
        return [cfg]
    return []

def _token_ok(av):
    return av and "PEGA_TU_TOKEN" not in av and "TU_TOKEN_AQUI" not in av

def extraer_nombre(data, prov):
    if isinstance(data, dict) and "data" in data and isinstance(data["data"], dict):
        data = data["data"]
    if not isinstance(data, dict):
        return None
    k = prov.get("campo_nombre")
    if k and data.get(k):
        return str(data[k]).strip()
    for k in ("full_name", "nombreCompleto", "nombre_completo"):
        if data.get(k):
            return str(data[k]).strip()
    nombres = data.get("first_name") or data.get("nombres")
    ap = data.get("first_last_name") or data.get("apellidoPaterno") or data.get("apellido_paterno")
    am = data.get("second_last_name") or data.get("apellidoMaterno") or data.get("apellido_materno")
    full = " ".join([x for x in (ap, am, nombres) if x]).strip()
    return full or None

def _consulta_una(prov, dni):
    import urllib.request, urllib.error
    av = prov.get("auth_value", "")
    if not _token_ok(av):
        return {"estado": "sin_token"}
    url = prov["endpoint"].format(dni=dni)
    headers = {prov.get("auth_header", "Authorization"): av, "Accept": "application/json"}
    metodo = (prov.get("method") or "GET").upper()
    if metodo == "POST":
        campo = prov.get("body_dni_field", "dni")
        cuerpo = json.dumps({campo: dni}).encode("utf-8")
        headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=cuerpo, headers=headers, method="POST")
    else:
        req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=12) as r:
            data = json.loads(r.read().decode("utf-8", "replace"))
        nom = extraer_nombre(data, prov)
        return {"estado": "ok", "nombre": nom} if nom else {"estado": "sin_nombre"}
    except urllib.error.HTTPError as e:
        return {"estado": "http", "code": e.code}
    except Exception as e:
        return {"estado": "err", "msg": "%s: %s" % (type(e).__name__, e)}

def corroborar(dni):
    provs = cargar_config()
    if not provs:
        return {"ok": False, "error": "No hay proveedores configurados en config.json"}
    hubo_token = False
    nf_fuentes = []
    ultimo_err = None
    for prov in provs:
        r = _consulta_una(prov, dni)
        nombre_p = prov.get("nombre", "proveedor")
        if r["estado"] == "ok":
            return {"ok": True, "nombre": r["nombre"], "fuente": nombre_p}
        if r["estado"] == "sin_token":
            continue
        hubo_token = True
        if r["estado"] == "http" and r["code"] == 404:
            nf_fuentes.append(nombre_p)
        elif r["estado"] == "http" and r["code"] in (401, 403):
            ultimo_err = "Token invalido en %s (%d)" % (nombre_p, r["code"])
        elif r["estado"] == "http" and r["code"] == 429:
            ultimo_err = "Sin consultas del mes en %s (429)" % nombre_p
        elif r["estado"] == "http":
            ultimo_err = "HTTP %d en %s" % (r["code"], nombre_p)
        elif r["estado"] == "err":
            ultimo_err = r.get("msg")
        elif r["estado"] == "sin_nombre":
            ultimo_err = "%s no devolvio nombre" % nombre_p
    if not hubo_token:
        return {"ok": False, "error": "Ningun proveedor tiene token configurado en config.json"}
    if nf_fuentes and not ultimo_err:
        return {"ok": False, "nf": True, "error": "DNI no esta en la base (" + ", ".join(nf_fuentes) + ")"}
    return {"ok": False, "error": ultimo_err or "No se pudo consultar"}

# ------------------------------------------------------------------ pagina
OVERRIDE = r"""
<script>
function enviarGuardar(casos){
  fetch('/guardar',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({scope:'todas', casos:casos})})
   .then(r=>r.json()).then(j=>{
     if(j.ok) modalMsg('Guardado ✓', 'Se guardó en <b>Escritorio\\CORREGIDOS</b>:<br><br>'+(j.escritos||[]).map(e=>'• '+String(e).replace(/</g,'&lt;')).join('<br>'), [{txt:'Listo',cls:'am-ok'}]);
     else modalMsg('Error al guardar', (j.error||'No se pudo'), [{txt:'Cerrar',cls:'am-no'}]);
   }).catch(e=>modalMsg('Error de red','No se pudo contactar al servidor local.',[{txt:'Cerrar',cls:'am-no'}]));
}
document.getElementById('bGuardar').onclick=function(){
  if(!CASOS.length){ modalMsg('Sin datos','No hay viviendas cargadas.',[{txt:'OK',cls:'am-ok'}]); return; }
  const picks=[...SELECCION];
  if(picks.length){
    modalMsg('Exportar seleccionadas', '<b>'+picks.length+'</b> vivienda(s) marcada(s) se exportarán a <b>Escritorio\\CORREGIDOS</b>.', [
      {txt:'Cancelar',cls:'am-no'},
      {txt:'Exportar '+picks.length,cls:'am-ok',fn:function(){ enviarGuardar(picks.map(i=>CASOS[i])); }}
    ]);
  } else {
    modalMsg('Exportar', 'No marcaste ninguna vivienda. ¿Qué deseas exportar?', [
      {txt:'Solo la actual',cls:'am-ac',fn:function(){ enviarGuardar([CASOS[sel]]); }},
      {txt:'Todas ('+CASOS.length+')',cls:'am-ok',fn:function(){ enviarGuardar(CASOS); }}
    ]);
  }
};
document.getElementById('bRefrescar').onclick=()=>location.reload();
const _inp=document.createElement('input'); _inp.type='file'; _inp.multiple=true; _inp.accept='.xml,.zip'; _inp.style.display='none'; document.body.appendChild(_inp);
document.getElementById('bSubir').onclick=()=>_inp.click();
_inp.onchange=async()=>{ const fd=new FormData(); for(const f of _inp.files) fd.append('files',f,f.name);
  const r=await fetch('/subir',{method:'POST',body:fd}); const j=await r.json();
  if(j.ok) location.reload(); else modalMsg('No se pudo añadir', (j.error||''), [{txt:'Cerrar',cls:'am-no'}]); };
const _bBorrar=document.getElementById('bBorrar');
if(_bBorrar) _bBorrar.onclick=function(){
  modalMsg('Borrar todo', '¿Borrar TODO lo cargado para empezar de cero? Luego usa "Añadir XML".', [
    {txt:'Cancelar',cls:'am-no'},
    {txt:'Borrar todo',cls:'am-ok',fn:function(){ fetch('/borrar',{method:'POST'}).then(r=>r.json()).then(j=>{ if(j.ok) location.reload(); else modalMsg('Error',(j.error||''),[{txt:'Cerrar',cls:'am-no'}]); }); }}
  ]);
};
window.corroborar=async function(btn){ const row=btn.closest('.row'); const dni=(row.querySelector('.v').textContent||'').trim();
  let box=row.nextElementSibling; if(!box||!box.classList.contains('res')){box=document.createElement('div');row.after(box);}
  box.className='res'; box.style.background=''; box.style.color=''; box.textContent='Consultando…';
  try{ const r=await fetch('/corroborar',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({dni})});
    const j=await r.json();
    if(!j.ok){ if(j.nf){ box.className='res'; box.style.background='#fff7e6'; box.style.color='#8a6d1a'; box.textContent='ℹ '+j.error; } else { box.className='res bad'; box.textContent='⚠ '+(j.error||'no se pudo'); } return; }
    const memb=row.closest('.memb'); let nomRaw=memb?memb.querySelector('summary').textContent.replace(/N°\s*\d+/,'').trim():'';
    const _n=s=>String(s||'').toUpperCase().normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/\s+/g,' ').trim();
    const escrito=_n(nomRaw), real=_n(j.nombre||''), realRaw=(j.nombre||'').toUpperCase();
    if(!escrito){ box.className='res'; box.style.background='#eef5ff'; box.style.color='#1d5fa8'; box.innerHTML='Según '+(j.fuente||'padrón')+': <b>'+realRaw+'</b> (sin nombre escrito para comparar)'; return; }
    const tok=s=>new Set(s.split(/\s+/).filter(x=>x.length>2));
    const a=tok(escrito),b=tok(real); let inter=0; a.forEach(x=>{if(b.has(x))inter++;});
    const coincide = inter>=2 || (a.size&&inter===a.size);
    box.className='res '+(coincide?'ok':'bad');
    box.innerHTML = coincide
      ? '✓ Coincide — según '+(j.fuente||'padrón')+': <b>'+realRaw+'</b>'
      : '✗ DISCREPANCIA — escrito: <b>'+nomRaw.toUpperCase()+'</b> · '+(j.fuente||'padrón')+': <b>'+realRaw+'</b>';
  }catch(e){ box.className='res bad'; box.textContent='⚠ error de red'; }
};
</script>
"""

def cargar_gmaps_key():
    p = os.path.join(base_dir(), "config.json")
    try:
        cfg = json.load(open(p, encoding="utf-8"))
        return cfg.get("google_maps_key", "") if isinstance(cfg, dict) else ""
    except Exception:
        return ""

def pagina():
    html = visor2.generar(ESTADO["casos"], visor2.cargar_preg())
    inj = "<script>window.GMAPS_KEY=%s;</script>" % json.dumps(cargar_gmaps_key() or "")
    return html.replace("</body>", inj + OVERRIDE + "</body>")

# ------------------------------------------------------------------ servidor
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, code, body, ctype="application/json"):
        b = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path == "/" or self.path.startswith("/?"):
            self._send(200, pagina(), "text/html; charset=utf-8")
        else:
            self._send(404, "{}")
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0)); raw = self.rfile.read(n)
        if self.path == "/guardar":
            try:
                payload = json.loads(raw.decode("utf-8"))
                if isinstance(payload, list):           # compat formato viejo
                    casos = payload
                else:
                    casos = payload.get("casos", [])
                    if payload.get("scope") == "actual":
                        i = payload.get("sel", 0)
                        casos = [casos[i]] if 0 <= i < len(casos) else []
                escritos = guardar(casos)
                self._send(200, json.dumps({"ok": True, "escritos": escritos}, ensure_ascii=False))
            except Exception as e:
                self._send(200, json.dumps({"ok": False, "error": str(e)}))
        elif self.path == "/borrar":
            try:
                ESTADO["archivos"].clear(); ESTADO["casos"].clear()
                self._send(200, json.dumps({"ok": True}))
            except Exception as e:
                self._send(200, json.dumps({"ok": False, "error": str(e)}))
        elif self.path == "/corroborar":
            try:
                dni = json.loads(raw.decode("utf-8")).get("dni", "")
                self._send(200, json.dumps(corroborar(dni), ensure_ascii=False))
            except Exception as e:
                self._send(200, json.dumps({"ok": False, "error": str(e)}))
        elif self.path == "/subir":
            try:
                nuevos = parse_multipart(self.headers.get("Content-Type", ""), raw)
                lista = [(f["name"], f["data"]) for f in nuevos]
                # agregar a lo existente
                actuales = [(a, ESTADO["archivos"][a]["bytes"]) for a in ESTADO["archivos"]]
                cargar(actuales + lista)
                self._send(200, json.dumps({"ok": True}))
            except Exception as e:
                self._send(200, json.dumps({"ok": False, "error": str(e)}))
        else:
            self._send(404, "{}")

def parse_multipart(ctype, body):
    m = re.search(r'boundary=(.+)$', ctype)
    if not m:
        return []
    bnd = ("--" + m.group(1)).encode()
    out = []
    for part in body.split(bnd):
        if b"Content-Disposition" not in part:
            continue
        head, _, data = part.partition(b"\r\n\r\n")
        fn = re.search(rb'filename="([^"]*)"', head)
        if not fn or not fn.group(1):
            continue
        out.append({"name": fn.group(1).decode("utf-8", "replace"), "data": data.rstrip(b"\r\n")})
    return out

# ------------------------------------------------------------------ arranque
def elegir_archivos():
    import tkinter as tk
    from tkinter import filedialog
    root = tk.Tk(); root.withdraw()
    paths = filedialog.askopenfilenames(
        title="Selecciona los XML (o ZIP cifrados) de la operación",
        filetypes=[("XML y ZIP", "*.xml *.zip"), ("Todos", "*.*")])
    root.destroy()
    return list(paths)

def main():
    paths = sys.argv[1:] or elegir_archivos()
    if not paths:
        return
    cargar([(os.path.basename(p), open(p, "rb").read()) for p in paths])
    if not ESTADO["casos"]:
        print("No se pudo leer ningún caso."); return
    cargar_config()  # crea config.json de ejemplo si no existe
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    port = srv.server_address[1]
    url = "http://127.0.0.1:%d/" % port
    print("VisorEPEN en", url, "-", len(ESTADO["casos"]), "vivienda(s)")
    threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    main()
