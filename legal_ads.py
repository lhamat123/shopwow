"""Páginas legales, banner de consentimiento y huecos publicitarios (desactivados por defecto)."""
from html import escape as esc

F = lambda v, ayuda: esc(v) if v else f'<mark class="fill">[RELLENAR: {esc(ayuda)}]</mark>'

NOTA = ('<p class="fine">Plantilla orientativa generada con los datos de <code>sitio.legal</code> en productos.json. '
        'Revísala y complétala; no sustituye el asesoramiento de un profesional.</p>')


def cfg(site):
    return {"legal": site.get("legal", {}), "ads": site.get("anuncios", {}), "cookies": bool(site.get("banner_cookies"))}


def ads_on(site):
    a = site.get("anuncios", {})
    return bool(a.get("activo") and a.get("cliente") and "XXXX" not in a.get("cliente", ""))


def banner_on(site):
    return (ads_on(site) and site.get("anuncios", {}).get("consentimiento", "propio") == "propio") or bool(site.get("banner_cookies"))


def paginas(site):
    """{archivo: (título, descripción, html del cuerpo)}"""
    L, nombre = site.get("legal", {}), site.get("nombre", "Este sitio")
    ads = ads_on(site)
    tit, nif, dom, mail, web = (F(L.get("titular"), "nombre y apellidos o razón social"), F(L.get("nif"), "NIF/CIF"),
                                F(L.get("domicilio"), "domicilio"), F(L.get("email") or site.get("contacto"), "correo de contacto"),
                                F(L.get("dominio"), "dominio de la web"))
    p = {}
    p["aviso-legal.html"] = ("Aviso legal", "Datos del titular del sitio y condiciones de uso.", f"""
<h1>Aviso legal</h1>
<h2>Titular del sitio</h2>
<p>En cumplimiento del artículo 10 de la Ley 34/2002 (LSSI-CE): el titular de {web} ({esc(nombre)}) es {tit}, con NIF/CIF {nif}, domicilio en {dom} y correo de contacto {mail}.</p>
<h2>Objeto</h2>
<p>{esc(nombre)} publica comparativas y fichas de productos con información técnica, precios de tiendas y enlaces a esas tiendas. No vende productos: la compra se realiza en la tienda enlazada, que es la responsable de la venta, el precio final, el envío y la garantía.</p>
<h2>Enlaces de afiliación y publicidad</h2>
<p>Algunos enlaces son de afiliación: si compras a través de ellos podemos recibir una comisión sin coste adicional para ti. {'El sitio también muestra publicidad de terceros.' if ads else ''} Más información en la <a href="afiliacion.html">página de afiliación</a>.</p>
<h2>Exactitud de la información</h2>
<p>Los precios y la disponibilidad se consultan periódicamente y pueden cambiar en cualquier momento; confirma siempre el precio final en la tienda. Las fichas recogen datos de los fabricantes, de las tiendas y de análisis publicados por terceros, que se citan como fuente.</p>
<h2>Propiedad intelectual</h2>
<p>Los textos y el diseño son del titular. Las marcas, nombres e imágenes de producto pertenecen a sus propietarios y se muestran con fines informativos.</p>
{NOTA}""")
    p["privacidad.html"] = ("Política de privacidad", "Cómo tratamos los datos personales.", f"""
<h1>Política de privacidad</h1>
<h2>Responsable</h2><p>{tit}, NIF/CIF {nif}, {dom}. Contacto: {mail}.</p>
<h2>Qué datos tratamos</h2>
<p>Navegar por el sitio no requiere dar datos personales. Si nos escribes por correo, usaremos tu mensaje y tu dirección solo para responderte (base jurídica: tu consulta, art. 6.1.b RGPD o interés legítimo en atenderla). Los conservaremos mientras sea necesario para atender la consulta y durante los plazos legales.</p>
{'<p>Si aceptas las cookies de publicidad, la red publicitaria y sus proveedores pueden tratar identificadores y datos de navegación según su propia política (ver <a href="cookies.html">política de cookies</a>).</p>' if ads else ''}
<p>Al pulsar un enlace de afiliación salimos a la web de la tienda, que tiene su propia política de privacidad; esa tienda o la red de afiliación pueden colocar cookies para registrar la venta.</p>
<h2>Tus derechos</h2>
<p>Puedes acceder, rectificar, suprimir, oponerte, limitar el tratamiento y pedir la portabilidad escribiendo a {mail}. Si no estás conforme, puedes reclamar ante la Agencia Española de Protección de Datos (aepd.es).</p>
{NOTA}""")
    uso = ('<li><b>Publicidad</b> (solo si las aceptas): la red publicitaria usa cookies e identificadores para mostrar y medir anuncios.</li>' if ads else '')
    p["cookies.html"] = ("Política de cookies", "Qué cookies usa el sitio y cómo gestionarlas.", f"""
<h1>Política de cookies</h1>
<p>Las cookies y tecnologías similares guardan o leen información en tu dispositivo.</p>
<ul>
<li><b>Técnicas</b>: necesarias para el funcionamiento (por ejemplo, recordar tu elección sobre cookies). No requieren consentimiento.</li>
{uso}
<li><b>De terceros al hacer clic en un enlace de afiliación</b>: las tiendas y redes de afiliación pueden colocar cookies en su propia web para registrar la compra.</li>
</ul>
<p>{'Puedes cambiar tu elección en cualquier momento con el enlace «Configurar cookies» del pie de página.' if banner_on(site) else 'Este sitio no usa cookies de seguimiento ni de publicidad propias.'} También puedes borrarlas o bloquearlas desde los ajustes de tu navegador.</p>
{NOTA}""")
    p["afiliacion.html"] = ("Aviso de afiliación", "Cómo ganamos dinero y cómo afecta a lo que recomendamos.", f"""
<h1>Cómo ganamos dinero</h1>
<p>{esc(site.get("aviso_afiliado", ""))}</p>
<h2>Qué significa</h2>
<ul><li>Algunos enlaces a tiendas son de afiliación: si compras tras pulsarlos, la tienda nos paga una comisión. El precio para ti es el mismo.</li>
<li>Como afiliado de Amazon, obtenemos ingresos por las compras adscritas que cumplen los requisitos aplicables (solo si participamos en ese programa).</li>
<li>El orden de las tiendas en cada ficha depende únicamente del precio más bajo encontrado, no de la comisión.</li>
<li>Una ficha no es mejor ni peor por pagar más comisión. No inventamos valoraciones, descuentos ni escasez.</li></ul>
<p>Más sobre nuestro método en <a href="metodologia.html">cómo elaboramos las guías</a>.</p>""")
    p["metodologia.html"] = ("Cómo elaboramos las guías", "De dónde salen los datos, cómo se actualizan los precios y qué es una ficha automática.", f"""
<h1>Cómo elaboramos las guías</h1>
<h2>De dónde salen los datos</h2>
<p>Las especificaciones salen de las fichas de los fabricantes y de las tiendas; las conclusiones (puntos fuertes, débiles, para quién es) salen de análisis publicados por terceros, que citamos en cada ficha. No hacemos pruebas propias de los productos y no lo decimos si no es así.</p>
<h2>Precios y disponibilidad</h2>
<p>Los precios se consultan en tiendas españolas y se actualizan a diario cuando es posible. Cada ficha muestra la fecha de la consulta. Si una tienda indica que el producto está agotado, no lo contamos para el precio mínimo; si un producto está agotado en todas las tiendas durante semanas, lo retiramos.</p>
<h2>Fichas automáticas y revisadas</h2>
<p>Una <b>ficha automática</b> reúne los datos técnicos y los compara con el resto de la guía; lleva un aviso porque todavía no incluye análisis propio. Una ficha <b>revisada</b> incorpora, además, juicios sacados de análisis publicados, con sus fuentes.</p>
<h2>Independencia</h2><p>La comisión no influye en el orden ni en las conclusiones. Detalles en el <a href="afiliacion.html">aviso de afiliación</a>.</p>""")
    return p


CSS = """
.fill{background:#fff3b0;color:#3a2f00;padding:0 4px;border-radius:4px}
.adslot{display:none;margin:28px auto;max-width:1120px;padding-inline:20px;text-align:center}
.adslot.on{display:block;min-height:120px}
.adslot .adl{display:block;font-size:11px;letter-spacing:.08em;text-transform:uppercase;opacity:.6;margin-bottom:6px}
.cb{position:fixed;left:12px;right:12px;bottom:12px;z-index:90;max-width:720px;margin-inline:auto;background:#1c1f24;color:#f2f2ef;border-radius:16px;padding:16px 18px;box-shadow:0 10px 40px rgba(0,0,0,.35);font-size:14px;line-height:1.5}
.cb[hidden]{display:none}
.cb a{color:#cfe3ff;text-decoration:underline}
.cb .bt{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.cb button{font:inherit;font-weight:600;border:0;border-radius:999px;padding:9px 16px;cursor:pointer;background:#f2f2ef;color:#1c1f24}
.cb button.sec{background:transparent;color:#f2f2ef;box-shadow:inset 0 0 0 1px #8b929c}
.cb label{display:flex;gap:8px;align-items:center;margin-top:8px}
.cb .cfg{display:none}.cb.open .cfg{display:block}
"""


def banner_html(site):
    if not banner_on(site):
        return ""
    return ('<div class="cb" id="cb" role="dialog" aria-label="Cookies" hidden><p><b>Cookies.</b> Usamos cookies técnicas y, si lo aceptas, de publicidad. '
            'Puedes aceptarlas, rechazarlas o elegir. Más en la <a href="cookies.html">política de cookies</a>.</p>'
            '<div class="cfg"><label><input type="checkbox" checked disabled> Técnicas (necesarias)</label>'
            '<label><input type="checkbox" id="cb-pub"> Publicidad</label></div>'
            '<div class="bt"><button id="cb-ok">Aceptar todo</button><button class="sec" id="cb-no">Rechazar</button>'
            '<button class="sec" id="cb-cfg">Configurar</button><button class="sec" id="cb-save" style="display:none">Guardar elección</button></div></div>')


def script(site):
    a = site.get("anuncios", {})
    cli = a.get("cliente", "")
    ext = a.get("consentimiento") == "externo"
    on = ads_on(site)
    return ("(function(){var K='cons_v1',ADS=%s,CLI=%s,EXT=%s,cb=document.getElementById('cb');"
            "function get(){try{return JSON.parse(localStorage.getItem(K)||'null')}catch(e){return null}}"
            "function put(v){try{localStorage.setItem(K,JSON.stringify(v))}catch(e){}}"
            "function ads(){if(!ADS||window.__adsOn)return;window.__adsOn=1;var s=document.createElement('script');s.async=1;"
            "s.src='https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client='+CLI;s.crossOrigin='anonymous';"
            "s.onload=function(){document.querySelectorAll('.adslot').forEach(function(e){e.classList.add('on');try{(window.adsbygoogle=window.adsbygoogle||[]).push({})}catch(x){}})};"
            "document.head.appendChild(s)}"
            "function apply(c){if(c&&c.pub)ads()}"
            "if(EXT){ads();return}"
            "var c=get();if(c)apply(c);else if(cb)cb.hidden=false;"
            "if(cb){var q=function(i){return document.getElementById(i)};"
            "q('cb-ok').onclick=function(){var v={pub:1,t:Date.now()};put(v);cb.hidden=true;apply(v)};"
            "q('cb-no').onclick=function(){put({pub:0,t:Date.now()});cb.hidden=true};"
            "q('cb-cfg').onclick=function(){cb.classList.add('open');q('cb-save').style.display='';q('cb-cfg').style.display='none'};"
            "q('cb-save').onclick=function(){var v={pub:q('cb-pub').checked?1:0,t:Date.now()};put(v);cb.hidden=true;apply(v)};"
            "document.querySelectorAll('[data-cookies]').forEach(function(l){l.addEventListener('click',function(e){e.preventDefault();cb.hidden=false;cb.classList.add('open');q('cb-save').style.display='';q('cb-cfg').style.display='none'})})}"
            "})();") % ("true" if on else "false", repr(cli).replace("'", '"'), "true" if ext else "false")


def slot(site, nombre):
    if not ads_on(site):
        return ""
    a = site["anuncios"]
    sid = (a.get("slots") or {}).get(nombre)
    if not sid:
        return ""
    return (f'<aside class="adslot" aria-label="Publicidad"><span class="adl">Publicidad</span>'
            f'<ins class="adsbygoogle" style="display:block" data-ad-client="{esc(a["cliente"])}" data-ad-slot="{esc(sid)}" '
            'data-ad-format="auto" data-full-width-responsive="true"></ins></aside>')
