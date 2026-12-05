#!/usr/bin/env python3
"""Genera los temas de color de index.html a partir de paletas.json.

Uso (desde la raíz del repositorio):
    python3 tools/temas/generar_temas.py                 # regenera index.html
    python3 tools/temas/generar_temas.py --solo-verificar  # solo revisa contraste, no escribe

Qué hace:
  1. Lee tools/temas/paletas.json.
  2. Convierte cada paleta en las variables de color de la aplicación.
  3. Comprueba el contraste del texto (WCAG AA). Si algo queda bajo el mínimo, avisa y no escribe.
  4. Reemplaza, entre marcadores TEMAS:..., el CSS, la tarjeta de selección y los scripts de index.html.
     La primera vez, si los marcadores no existen, los inserta en su lugar.

Solo usa la biblioteca estándar de Python 3.
"""
import argparse
import html as htmlmod
import json
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent

# El tema predeterminado (Azul JW) vive en el CSS base de index.html; aquí solo se usa para su vista previa.
DEFAULT = dict(id='azul', nombre='Azul JW', modo=None, fondo='#f2f4f8', tarjeta='#ffffff', borde='#d6dce8',
               acento1='#4a6da7', acento2='#7b4f9d', texto1='#1b2434')
DEFAULT_THEME_COLORS = {'light': '#223a63', 'dark': '#0a1220'}
HEX = re.compile(r'^#[0-9a-fA-F]{6}$')
ID = re.compile(r'^[a-z][a-z0-9-]{1,23}$')


# ---------- utilidades de color ----------
def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hx(c):
    return '#%02x%02x%02x' % tuple(max(0, min(255, round(v))) for v in c)


def mix(a, b, t):
    ra, rb = rgb(a), rgb(b)
    return hx([ra[i] + (rb[i] - ra[i]) * t for i in range(3)])


def lum(h):
    def f(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = rgb(h)
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contraste(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def asegurar(fg, bg, minimo=4.5):
    """Acerca el texto a blanco o negro hasta cumplir el contraste mínimo."""
    if contraste(fg, bg) >= minimo:
        return fg
    destino = '#ffffff' if lum(bg) < 0.4 else '#000000'
    for i in range(1, 41):
        c = mix(fg, destino, i / 40)
        if contraste(c, bg) >= minimo:
            return c
    return destino


def mejor_sobre(fondo, opciones):
    return max(opciones, key=lambda o: contraste(o, fondo))


# ---------- paletas ----------
def cargar_paletas():
    datos = json.loads((AQUI / 'paletas.json').read_text(encoding='utf-8'))
    paletas, ids = [], set()
    for n, p in enumerate(datos['paletas'], 1):
        etiqueta = f'paleta #{n} ({p.get("id", "?")})'
        for k in ('id', 'nombre', 'modo', 'fondo', 'tarjeta', 'borde', 'acento1', 'acento2', 'texto1', 'texto2'):
            if k not in p:
                sys.exit(f'Error: a {etiqueta} le falta "{k}".')
        if not ID.match(p['id']) or p['id'] == 'azul':
            sys.exit(f'Error: {etiqueta}: el id debe ser en minúsculas, sin espacios (a-z, 0-9, guion) y distinto de "azul".')
        if p['id'] in ids:
            sys.exit(f'Error: el id "{p["id"]}" está repetido.')
        ids.add(p['id'])
        if p['modo'] not in ('claro', 'oscuro'):
            sys.exit(f'Error: {etiqueta}: "modo" debe ser "claro" u "oscuro".')
        for k in ('fondo', 'tarjeta', 'borde', 'acento1', 'acento2', 'texto1', 'texto2'):
            if not HEX.match(p[k]):
                sys.exit(f'Error: {etiqueta}: "{k}" debe ser un color #RRGGBB (recibido {p[k]!r}).')
        paletas.append(dict(p, modo_css='dark' if p['modo'] == 'oscuro' else 'light'))
    return paletas


def tokens(p, informe):
    dark = p['modo_css'] == 'dark'
    bg, card, line = p['fondo'].lower(), p['tarjeta'].lower(), p['borde'].lower()
    a1, a2, t1, t2 = p['acento1'].lower(), p['acento2'].lower(), p['texto1'].lower(), p['texto2'].lower()
    s2 = mix(card, line, 0.12)
    for f in (0.6, 0.45, 0.3, 0.2, 0.12):
        s2 = mix(card, line, f)
        if contraste(t2, s2) >= 4.5:
            break
    t = {'--bg': bg, '--surface': card, '--surface-2': s2, '--field': bg if dark else card,
         '--ink': t1, '--muted': t2, '--line': line, '--brand': a1,
         '--brand-hover': mix(a1, '#ffffff', 0.14) if dark else mix(a1, '#000000', 0.14),
         '--on-brand': mejor_sobre(a1, ['#ffffff', bg if dark else t1]),
         '--link': asegurar(a1, card, 4.5)}
    for nombre, col in (('ministry', a1), ('theo', a2)):
        fondo_chip = mix(card, col, 0.18 if dark else 0.12)
        t[f'--{nombre}'] = col
        t[f'--{nombre}-bg'] = fondo_chip
        t[f'--{nombre}-text'] = asegurar(col, fondo_chip, 4.5)
        t[f'--on-{nombre}'] = mejor_sobre(col, ['#ffffff', bg if dark else t1])
    bueno = '#4ade80' if dark else '#15803d'
    t['--good-bg'] = mix(card, bueno, 0.16)
    t['--good'] = asegurar(bueno, t['--good-bg'], 4.5)
    peligro = '#f87171' if dark else '#dc2626'
    t['--danger-bg'] = mix(card, peligro, 0.14)
    t['--danger'] = asegurar(peligro, card, 4.5)
    t['--on-danger'] = mejor_sobre(t['--danger'], ['#ffffff', bg if dark else t1])
    r, g, b = rgb(a1)
    t['--focus'] = f'rgba({r}, {g}, {b}, 0.35)'
    t['--head-bg'], t['--head-ink'], t['--head-muted'], t['--head-accent'] = bg, t1, t2, a1
    controles = [
        ('texto / fondo', t1, bg, 4.5), ('texto / tarjeta', t1, card, 4.5), ('texto 2 / tarjeta', t2, card, 4.5),
        ('texto 2 / superficie 2', t2, s2, 4.5), ('texto / superficie 2', t1, s2, 4.5),
        ('enlace / tarjeta', t['--link'], card, 4.5), ('texto sobre acento 1', t['--on-brand'], a1, 3.0),
        ('ministerio: texto / chip', t['--ministry-text'], t['--ministry-bg'], 4.5),
        ('teocráticas: texto / chip', t['--theo-text'], t['--theo-bg'], 4.5),
        ('texto sobre ministerio', t['--on-ministry'], a1, 3.0), ('texto sobre teocráticas', t['--on-theo'], a2, 3.0),
        ('meta cumplida', t['--good'], t['--good-bg'], 4.5), ('peligro / tarjeta', t['--danger'], card, 4.5),
        ('texto sobre peligro', t['--on-danger'], t['--danger'], 3.0), ('cabecera: texto 2 / fondo', t2, bg, 4.5),
    ]
    for etiqueta, fg, fondo, minimo in controles:
        informe.append((p['id'], etiqueta, round(contraste(fg, fondo), 2), minimo))
    return t


# ---------- piezas generadas ----------
def js_str(s):
    return json.dumps(s, ensure_ascii=False)


def css_temas(paletas, informe):
    bloques = []
    for p in paletas:
        t = tokens(p, informe)
        cuerpo = '\n'.join(f'  {k}: {v};' for k, v in t.items())
        bloques.append(f':root[data-palette="{p["id"]}"] {{\n{cuerpo}\n  color-scheme: {p["modo_css"]};\n}}')
    estatico = '''
html[data-palette] .app-head { border-bottom: 1px solid var(--line); }
html[data-palette] .ring-track { stroke: var(--line); }

.theme-fieldset { border: 0; padding: 0; margin: 0; min-width: 0; }
.theme-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 10px; }
.theme-item { min-width: 0; position: relative; }
.theme-opt {
  position: relative; display: flex; flex-direction: column; gap: 4px; height: 100%; padding: 8px; cursor: pointer;
  border: 2px solid var(--line); border-radius: 10px; background: var(--field); color: var(--ink); min-width: 0;
}
.theme-opt:hover { border-color: var(--muted); }
.btn-check:checked + .theme-opt { border-color: var(--brand); box-shadow: 0 0 0 3px var(--focus); }
.btn-check:focus-visible + .theme-opt { outline: 2px solid var(--link); outline-offset: 2px; }
.theme-prev { display: block; height: 62px; padding: 8px; margin-bottom: 4px; border-radius: 7px; background: var(--pb); border: 1px solid var(--pl); }
.tp-card { display: flex; align-items: center; gap: 5px; height: 100%; padding: 0 8px; border-radius: 5px; background: var(--pc); border: 1px solid var(--pl); }
.tp-card i { display: block; width: 14px; height: 14px; border-radius: 50%; flex: none; }
.tp-d1 { background: var(--p1); }
.tp-d2 { background: var(--p2); }
.tp-line { display: block; flex: 1; min-width: 0; height: 5px; border-radius: 3px; background: var(--pt); opacity: .85; }
.theme-name { font-weight: 700; line-height: 1.2; overflow-wrap: anywhere; }
.theme-mode { font-size: .8rem; color: var(--muted); }
.theme-tick {
  display: none; position: absolute; top: 14px; right: 14px; width: 22px; height: 22px; place-items: center;
  border-radius: 50%; background: var(--brand); color: var(--on-brand); font-size: .8rem; font-weight: 700;
}
.btn-check:checked + .theme-opt .theme-tick { display: grid; }
@media (max-width: 575.98px) { .theme-grid { grid-template-columns: 1fr 1fr; } }'''
    return ('/* Temas de color. Bloque generado por tools/temas/generar_temas.py: no editar a mano. */\n'
            + '\n'.join(bloques) + '\n' + estatico)


def tarjeta_opcion(p, marcada=False):
    modo = {'oscuro': 'Oscuro', 'claro': 'Claro', None: 'Automático'}[p['modo']]
    estilo = (f"--pb:{p['fondo'].lower()};--pc:{p['tarjeta'].lower()};--pl:{p['borde'].lower()};"
              f"--p1:{p['acento1'].lower()};--p2:{p['acento2'].lower()};--pt:{p['texto1'].lower()}")
    nombre = htmlmod.escape(p['nombre'])
    return f'''
            <div class="theme-item">
              <input type="radio" class="btn-check" name="themePick" id="th-{p['id']}" value="{p['id']}"{' checked' if marcada else ''}>
              <label class="theme-opt" for="th-{p['id']}">
                <span class="theme-prev" style="{estilo}"><span class="tp-card"><i class="tp-d1"></i><i class="tp-d2"></i><b class="tp-line"></b></span></span>
                <span class="theme-name">{nombre}</span>
                <span class="theme-mode">{modo}</span>
                <span class="theme-tick" aria-hidden="true">✓</span>
              </label>
            </div>'''


def html_tarjeta(paletas):
    opciones = tarjeta_opcion(DEFAULT, True) + ''.join(tarjeta_opcion(p) for p in paletas)
    return f'''      <article class="card panel" id="personalizacion">
        <div class="card-body">
          <h2 class="panel-title">Personalización</h2>
          <p class="mb-0" style="color:var(--muted)">Elige los colores de la aplicación. La elección se guarda en este dispositivo.</p>
          <fieldset class="theme-fieldset">
            <legend class="lbl">Tema</legend>
            <div class="theme-grid">{opciones}
            </div>
          </fieldset>
          <p class="hint" id="themeStatus" aria-live="polite" style="margin:0">Tema activo: Azul JW (cambia a claro u oscuro según tu dispositivo).</p>
        </div>
      </article>'''


def js_cabecera(paletas):
    modos = '{ ' + ', '.join(f'{js_str(p["id"])}: {js_str(p["modo_css"])}' for p in paletas) + ' }'
    return f'''<script>
(function () {{
  try {{
    var m = {modos};
    var v = localStorage.getItem('registro-horas-theme');
    if (Object.prototype.hasOwnProperty.call(m, v)) {{
      var h = document.documentElement;
      h.setAttribute('data-palette', v);
      h.setAttribute('data-theme', m[v]);
    }}
  }} catch (e) {{ /* sin almacenamiento: queda el tema predeterminado */ }}
}})();
</script>'''


def js_cuerpo(paletas):
    entradas = [f"azul: {{ name: 'Azul JW', mode: null, color: null, status: 'Azul JW (cambia a claro u oscuro según tu dispositivo)' }}"]
    for p in paletas:
        estado = f"{p['nombre']} ({p['modo']})"
        entradas.append(f"{js_str(p['id'])}: {{ name: {js_str(p['nombre'])}, mode: {js_str(p['modo_css'])}, "
                        f"color: {js_str(p['fondo'].lower())}, status: {js_str(estado)} }}")
    temas = '{\n    ' + ',\n    '.join(entradas) + '\n  }'
    return '''<script>
(function () {
  'use strict';
  var KEY = 'registro-horas-theme';
  var THEMES = ''' + temas + ''';
  var DEFAULT_COLORS = { light: '#223a63', dark: '#0a1220' };
  var html = document.documentElement;
  function own(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }
  function saved() { try { var v = localStorage.getItem(KEY); return own(THEMES, v) ? v : 'azul'; } catch (e) { return 'azul'; } }
  function toast(msg) {
    var box = document.getElementById('toasts'); if (!box) return;
    var el = document.createElement('div');
    el.className = 'toast app-toast show'; el.setAttribute('role', 'status');
    var b = document.createElement('div'); b.className = 'toast-body'; b.textContent = msg;
    el.appendChild(b); box.appendChild(el);
    setTimeout(function () { if (el.parentNode) el.parentNode.removeChild(el); }, 3000);
  }
  function apply(id) {
    var t = THEMES[id];
    if (id === 'azul') { html.removeAttribute('data-palette'); html.removeAttribute('data-theme'); }
    else { html.setAttribute('data-palette', id); html.setAttribute('data-theme', t.mode); }
    var metas = document.querySelectorAll('meta[name="theme-color"]');
    for (var i = 0; i < metas.length; i++) {
      var dark = /dark/.test(metas[i].getAttribute('media') || '');
      metas[i].setAttribute('content', t.color || (dark ? DEFAULT_COLORS.dark : DEFAULT_COLORS.light));
    }
    var radio = document.getElementById('th-' + id); if (radio) radio.checked = true;
    var st = document.getElementById('themeStatus'); if (st) st.textContent = 'Tema activo: ' + t.status + '.';
  }
  apply(saved());
  var radios = document.querySelectorAll('input[name="themePick"]');
  for (var i = 0; i < radios.length; i++) {
    radios[i].addEventListener('change', function (e) {
      var id = e.target.value; if (!own(THEMES, id)) return;
      apply(id);
      try { localStorage.setItem(KEY, id); } catch (err) { toast('Este navegador no guarda la elección: el tema se perderá al cerrar.'); return; }
      toast('Tema aplicado: ' + THEMES[id].name + '.');
    });
  }
})();
</script>'''


# ---------- marcadores en index.html ----------
REGIONES = {
    'CABECERA': ('<!-- TEMAS:CABECERA:INICIO (generado) -->', '<!-- TEMAS:CABECERA:FIN -->'),
    'CSS': ('/* TEMAS:CSS:INICIO (generado) */', '/* TEMAS:CSS:FIN */'),
    'TARJETA': ('<!-- TEMAS:TARJETA:INICIO (generado) -->', '<!-- TEMAS:TARJETA:FIN -->'),
    'JS': ('<!-- TEMAS:JS:INICIO (generado) -->', '<!-- TEMAS:JS:FIN -->'),
}
# Dónde insertar cada región la primera vez que se ejecuta (cuando aún no hay marcadores).
ANCLAS = {
    'CABECERA': ('después', '<link rel="manifest" href="manifest.webmanifest">'),
    'CSS': ('antes', '</style>'),
    'TARJETA': ('antes_del_article_de', '<h2 class="panel-title">Copia de seguridad</h2>'),
    'JS': ('antes', '</body>'),
}


def unico(texto, ancla):
    if texto.count(ancla) != 1:
        sys.exit(f'Error: el ancla {ancla[:60]!r} aparece {texto.count(ancla)} veces en index.html (debe ser 1).')
    return texto.index(ancla)


def colocar(doc, clave, contenido):
    ini, fin = REGIONES[clave]
    bloque = f'{ini}\n{contenido}\n{fin}'
    if ini in doc:
        if doc.count(ini) != 1 or doc.count(fin) != 1 or doc.index(ini) > doc.index(fin):
            sys.exit(f'Error: los marcadores de {clave} están dañados en index.html.')
        a, b = doc.index(ini), doc.index(fin) + len(fin)
        return doc[:a] + bloque + doc[b:]
    modo, ancla = ANCLAS[clave]
    i = unico(doc, ancla)
    if modo == 'después':
        i += len(ancla)
        return doc[:i] + '\n' + bloque + doc[i:]
    if modo == 'antes_del_article_de':
        i = doc.rindex('<article', 0, i)
        return doc[:i] + bloque + '\n      ' + doc[i:]
    return doc[:i] + bloque + '\n' + doc[i:]


def main():
    ap = argparse.ArgumentParser(description='Genera los temas de color de index.html desde paletas.json')
    ap.add_argument('--index', default=str(RAIZ / 'index.html'), help='ruta de index.html')
    ap.add_argument('--solo-verificar', action='store_true', help='solo revisa el contraste, no escribe')
    ap.add_argument('--ignorar-contraste', action='store_true', help='escribe aunque el contraste quede bajo el mínimo')
    args = ap.parse_args()

    paletas = cargar_paletas()
    informe = []
    css = css_temas(paletas, informe)
    bajos = [r for r in informe if r[2] < r[3]]
    print(f'Paletas: {", ".join(p["id"] for p in paletas)}')
    print(f'Controles de contraste: {len(informe)} | bajo el mínimo: {len(bajos)}')
    for id_, etiqueta, valor, minimo in bajos:
        print(f'  BAJO  {id_}: {etiqueta} = {valor} (mínimo {minimo})')
    if bajos and not args.ignorar_contraste:
        sys.exit('No se escribió nada: ajusta los colores de la paleta (o usa --ignorar-contraste).')
    if args.solo_verificar:
        return

    ruta = Path(args.index)
    doc = ruta.read_text(encoding='utf-8')
    doc = colocar(doc, 'CABECERA', js_cabecera(paletas))
    doc = colocar(doc, 'CSS', css)
    doc = colocar(doc, 'TARJETA', html_tarjeta(paletas))
    doc = colocar(doc, 'JS', js_cuerpo(paletas))
    ruta.write_text(doc, encoding='utf-8')
    print(f'Listo: {ruta} ({len(doc.encode("utf-8"))} bytes).')
    print('Recuerda subir VERSION en sw.js (y la versión en "Acerca de") para que los dispositivos renueven su copia.')


if __name__ == '__main__':
    main()
