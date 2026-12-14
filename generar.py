#!/usr/bin/env python3
"""
Generador de páginas de afiliado.

Uso:
    python3 generar.py                 # lee productos.json y crea sitio/ y promo/
    python3 generar.py otro.json       # usa otro archivo de datos

Crea:
    sitio/index.html            portada con todos los productos
    sitio/<slug>.html           una página por producto
    promo/<slug>.md             ganchos, texto y guion para TikTok / Instagram
"""
import html
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import editorial
import extras_web
import legal_ads
import otros_proyectos
import textos_auto
from urllib.parse import quote

BASE = Path(__file__).parent
DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / "productos.json"
OUT = BASE / "sitio"
PROMO = BASE / "promo"

CSS = """
:root{--bg:#f3f5f8;--surface:#fff;--stage:#fff;--ink:#0f1b33;--muted:#566377;--line:#dbe1ea;--accent:#2b3a4a;--accent-ink:#fff;
--band:#0f1b33;--band-ink:#eef2f9;--band-muted:#a9b6cc;--ok:#137a4f;--bad:#b3412b;--soft:#e9edf4;--chart:#3d5a80;
--font:"Schibsted Grotesk",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
@media (prefers-color-scheme:dark){:root{--bg:#0b1220;--surface:#121b2d;--ink:#eef2f9;--muted:#9aa7bb;--line:#25314a;--accent:#cfd8e3;--accent-ink:#10161d;
--band:#16233d;--band-ink:#eef2f9;--band-muted:#9fb0cb;--ok:#4cc88a;--bad:#f0907a;--soft:#1a2539;--chart:#8fa8c8;color-scheme:dark}}
*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:72px}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--font);font-size:16px;line-height:1.6;padding-bottom:84px;-webkit-font-smoothing:antialiased}
h1,h2,h3{margin:0;line-height:1.12;letter-spacing:-.02em;text-wrap:balance}
p{margin:0}a{color:inherit}img{max-width:100%}
button{font:inherit;color:inherit}
:focus-visible{outline:3px solid var(--accent);outline-offset:2px;border-radius:6px}
.wrap{width:100%;max-width:1120px;margin-inline:auto;padding-inline:20px}
.muted{color:var(--muted)}.fine{font-size:13px;color:var(--muted);line-height:1.45}
.ribbon{background:#fff3c4;color:#5a4500;font-size:13px;text-align:center;padding:8px 16px;font-weight:600}
.disclose{background:var(--soft);color:var(--muted);font-size:13px;text-align:center;padding:8px 16px}
/* cabecera */
.bar{position:sticky;top:0;z-index:30;background:var(--surface);border-bottom:1px solid var(--line)}
.bar .wrap{display:flex;align-items:center;gap:20px;height:60px}
.brand{white-space:nowrap;font-weight:800;font-size:19px;letter-spacing:-.03em;text-decoration:none;margin-right:auto}
.bar nav{display:flex;align-items:center;gap:20px;font-size:14px;font-weight:500}
.bar nav a{text-decoration:none;color:var(--muted);padding-block:6px;border-bottom:2px solid transparent}
@media (max-width:520px){.bar nav{gap:12px;font-size:13px}.brand{font-size:16px}.bar .wrap{gap:10px}}
.bar nav a:hover{color:var(--ink)}.bar nav a[aria-current=page]{color:var(--ink);border-bottom-color:var(--accent)}
.bar nav .sep{width:1px;height:20px;background:var(--line)}
.bar nav .anc,.bar nav .sep{display:none}
@media (min-width:980px){.bar nav .anc,.bar nav .sep{display:inline-block}}
@media (max-width:899px){.bar .btn{display:none}}
[hidden]{display:none!important}
.crumbs{padding-block:16px 4px;font-size:13px;color:var(--muted)}.crumbs a{text-decoration:none}.crumbs a:hover{text-decoration:underline}
/* botones */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;background:var(--accent);color:var(--accent-ink);text-decoration:none;font-weight:700;font-size:16px;padding:13px 22px;border-radius:10px;border:0;cursor:pointer;transition:filter .15s ease,transform .15s ease;text-align:center}
.btn:hover{filter:brightness(1.07)}.btn:active{transform:translateY(1px)}
.btn.sm{padding:9px 16px;font-size:14px}.btn.block{width:100%;padding-block:16px;font-size:17px}
.btn.line{background:transparent;color:var(--ink);border:1.5px solid var(--line)}.btn.line:hover{border-color:var(--ink);filter:none}
/* hero */
.hero{padding-block:12px 40px}
.hero-grid{display:grid;grid-template-columns:minmax(0,1fr);gap:28px}
@media (min-width:900px){.hero-grid{grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:56px;align-items:start}}
.gallery{display:grid;gap:12px;min-width:0}
.stage{position:relative;aspect-ratio:1/1;background:var(--stage);border:1px solid var(--line);border-radius:14px;overflow:hidden;display:grid;place-items:center}
.stage img#main{width:100%;height:100%;object-fit:contain;display:block;padding:4%;cursor:zoom-in}
.stage .nav{position:absolute;top:50%;translate:0 -50%;width:42px;height:42px;border-radius:50%;border:1px solid var(--line);background:#fff;color:#0f1b33;font-size:22px;line-height:1;cursor:pointer;display:grid;place-items:center;box-shadow:0 1px 3px rgba(15,27,51,.15)}
.stage .nav:hover{border-color:#0f1b33}
.stage .prev{left:12px}.stage .next{right:12px}
.stage .count{position:absolute;right:12px;bottom:12px;background:rgba(15,27,51,.78);color:#fff;font-size:12px;font-weight:600;padding:3px 10px;border-radius:999px;font-variant-numeric:tabular-nums}
.thumbs{display:flex;gap:10px;overflow-x:auto;padding-bottom:4px;scrollbar-width:thin}
.thumbs button{flex:0 0 76px;height:76px;padding:0;border:1.5px solid var(--line);border-radius:10px;overflow:hidden;background:#fff;cursor:pointer}
.thumbs button[aria-current=true]{border-color:var(--ink);box-shadow:0 0 0 1px var(--ink)}
.thumbs img{width:100%;height:100%;object-fit:contain;display:block;padding:4px}
.buybox{display:grid;gap:18px;min-width:0;align-content:start}
.kicker{font-size:14px;color:var(--muted);font-weight:500}
.buybox h1{font-size:clamp(30px,4.6vw,46px);font-weight:800}
.lead{font-size:18px;color:var(--muted);max-width:46ch}
.facts{display:flex;flex-wrap:wrap;gap:10px 10px;margin:0;padding:0;list-style:none}
.facts li{display:grid;gap:0;padding:8px 14px;background:var(--soft);border-radius:10px;min-width:88px}
.facts b{font-size:18px;font-weight:700;font-variant-numeric:tabular-nums;line-height:1.2}
.facts span{font-size:12px;color:var(--muted)}
.buy{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:20px;display:grid;gap:14px}
.price-row{display:flex;align-items:baseline;flex-wrap:wrap;gap:4px 12px}
.price{font-size:38px;font-weight:800;letter-spacing:-.03em;font-variant-numeric:tabular-nums;line-height:1.1}
.from{font-size:14px;color:var(--muted);font-weight:500}
.old{color:var(--muted);text-decoration:line-through;font-variant-numeric:tabular-nums}
.pill{background:rgba(19,122,79,.14);color:var(--ok);font-weight:700;font-size:12px;padding:2px 9px;border-radius:999px;white-space:nowrap}
.score{display:inline-flex;align-items:baseline;gap:3px;background:var(--band);color:var(--band-ink);border-radius:8px;padding:2px 9px;font-weight:800;font-variant-numeric:tabular-nums}
.score small{font-size:11px;font-weight:500;opacity:.8}
/* secciones */
.sec{padding-block:52px;border-top:1px solid var(--line)}
.split{display:grid;gap:22px}
@media (min-width:900px){.split{grid-template-columns:240px minmax(0,1fr);gap:56px}.split>h2{position:sticky;top:84px;align-self:start}}
.sec h2{font-size:clamp(22px,3vw,28px);font-weight:700}
.body{display:grid;gap:18px;min-width:0}
.prose{display:grid;gap:14px;max-width:66ch}
/* veredicto */
.verdict{background:var(--band);color:var(--band-ink);padding-block:52px}
.verdict .wrap{display:grid;gap:32px}
@media (min-width:900px){.verdict .wrap{grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:64px;align-items:start}}
.verdict h2{font-size:clamp(22px,3vw,28px);font-weight:700;margin-bottom:14px}
.verdict .big{font-size:clamp(20px,2.6vw,26px);line-height:1.4;font-weight:500;letter-spacing:-.01em;max-width:34ch}
.fit{display:grid;gap:22px}
.fit h3{font-size:15px;font-weight:700;margin-bottom:8px}
.fit ul,.pc ul{margin:0;padding:0;list-style:none;display:grid;gap:8px}
.fit li{display:flex;gap:10px;color:var(--band-muted)}
.fit .yes li::before,.pc .good li::before{content:"✓";color:var(--ok);font-weight:800;flex:none}
.fit .yes li::before{color:#58d79b}
.fit .no li::before,.pc .bad li::before{content:"✕";font-weight:800;flex:none}
.fit .no li::before{color:#ff9a82}
.pc .bad li::before{color:var(--bad)}
/* ofertas */
.deals{display:grid;border:1px solid var(--line);border-radius:14px;background:var(--surface);overflow:hidden}
.deal{display:grid;grid-template-columns:minmax(0,1fr) auto auto;gap:10px 20px;align-items:center;padding:16px 20px;border-top:1px solid var(--line)}
.deal:first-child{border-top:0}
.deal.best{background:var(--tint)}
.deal .st{display:grid;gap:2px;justify-items:start;min-width:0}
.deal .st strong{font-size:17px}
.deal .pr{font-size:22px;font-weight:800;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
@media (max-width:560px){.deal{grid-template-columns:minmax(0,1fr) auto}.deal .btn{grid-column:1/-1}}
/* pros y contras */
.pc{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:32px}
.pc h3{font-size:16px;font-weight:700;padding-bottom:10px;margin-bottom:12px;border-bottom:2px solid var(--ok)}
.pc .bad h3{border-color:var(--bad)}
.pc li{display:flex;gap:10px}
/* beneficios */
.points{display:grid;gap:0;margin:0;padding:0;list-style:none}
.points li{padding-block:16px;border-top:1px solid var(--line);display:grid;gap:4px}
.points li:first-child{border-top:0;padding-top:0}
.points b{font-size:18px;font-weight:700;letter-spacing:-.01em}
.points span{color:var(--muted);max-width:60ch}
/* tabla */
.tbl{width:100%;border-collapse:collapse}
.tbl th,.tbl td{text-align:left;padding:12px 0;border-top:1px solid var(--line);vertical-align:top}
.tbl tr:first-child th,.tbl tr:first-child td{border-top:0}
.tbl th{width:36%;font-weight:500;color:var(--muted);padding-right:20px}
.tbl td{font-weight:500}
.scroll{overflow-x:auto}
/* opiniones */
.reviews{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px}
.review{border:1px solid var(--line);border-radius:12px;padding:18px;display:grid;gap:8px;align-content:start;background:var(--surface)}
.stars{color:var(--accent);letter-spacing:2px}
.note{border:1.5px dashed var(--line);border-radius:12px;padding:20px;color:var(--muted);max-width:60ch}
/* alternativas */
.alts{display:grid;gap:0;border:1px solid var(--line);border-radius:14px;background:var(--surface);overflow:hidden}
.alt{display:grid;grid-template-columns:64px minmax(0,1fr) auto;gap:16px;align-items:center;padding:12px 16px;border-top:1px solid var(--line);text-decoration:none}
.alt:first-child{border-top:0}.alt:hover{background:var(--soft)}
.alt img{width:64px;height:64px;object-fit:contain;background:#fff;border-radius:8px;padding:4px}
.alt strong{display:block;font-size:16px}
.alt .pr{font-weight:700;font-variant-numeric:tabular-nums;white-space:nowrap}
/* faq */
.faq{display:grid;gap:0;max-width:720px}
.faq details{border-top:1px solid var(--line)}.faq details:last-child{border-bottom:1px solid var(--line)}
.faq summary{cursor:pointer;font-weight:600;padding-block:16px;list-style:none;display:flex;justify-content:space-between;gap:16px}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"+";font-size:20px;line-height:1;color:var(--muted)}
.faq details[open] summary::after{content:"–"}
.faq details p{color:var(--muted);padding-bottom:16px;max-width:62ch}
.src{margin:0;padding-left:18px;display:grid;gap:8px;color:var(--muted)}.src a{color:var(--ink);text-underline-offset:3px}
/* cierre */
.final{padding-block:48px}
.final .box{background:var(--band);color:var(--band-ink);border-radius:16px;padding:clamp(24px,5vw,44px);display:grid;gap:16px;justify-items:start}
.final h2{font-size:clamp(24px,4vw,34px);font-weight:800;max-width:22ch}
.final p{color:var(--band-muted);max-width:52ch}
footer.site{padding-block:32px 28px;border-top:1px solid var(--line);color:var(--muted);font-size:13px}
footer.site p{max-width:72ch}
.sticky{position:fixed;left:0;right:0;bottom:0;z-index:40;background:var(--surface);border-top:1px solid var(--line);padding:10px 16px calc(10px + env(safe-area-inset-bottom,0px));display:flex;align-items:center;justify-content:space-between;gap:12px}
.sticky b{font-size:21px;font-weight:800;font-variant-numeric:tabular-nums;display:block;line-height:1.1}
.sticky span{font-size:12px;color:var(--muted)}
@media (min-width:900px){.sticky{display:none}body{padding-bottom:0}}
/* historial de precios */
.hstats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px 28px}
.hstats div{display:grid;gap:2px;padding-left:14px;border-left:3px solid var(--line)}
.hstats .now{border-color:var(--chart)}.hstats .lo{border-color:var(--ok)}
.hstats b{font-size:26px;font-weight:800;letter-spacing:-.02em;font-variant-numeric:tabular-nums;line-height:1.15}
.hstats span{font-size:13px;color:var(--muted)}
.hnote{font-size:17px;max-width:60ch}
.rng{display:flex;flex-wrap:wrap;gap:6px}
.rng button{border:1.5px solid var(--line);background:var(--surface);border-radius:8px;padding:5px 12px;font-size:13px;font-weight:600;cursor:pointer}
.rng button[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.chart{position:relative;background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:14px 8px 6px}
.chart svg{display:block;width:100%;touch-action:pan-y;outline-offset:2px}
.chart .tip{position:absolute;top:10px;left:0;pointer-events:none;background:var(--surface);color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:6px 10px;font-size:12px;line-height:1.3;white-space:nowrap;box-shadow:0 2px 8px rgba(15,27,51,.12)}
.chart .tip[hidden]{display:none}
.chart .tip b{display:block;font-size:17px;font-variant-numeric:tabular-nums}
.chart .tip span{color:var(--muted)}
.hd summary{cursor:pointer;font-weight:600;font-size:14px}
.hd .scroll{margin-top:10px;max-height:320px}
.hd table{font-variant-numeric:tabular-nums;font-size:14px}
/* zoom */
.lb{position:fixed;inset:0;z-index:100;background:rgba(8,14,26,.92);display:grid;place-items:center;padding:24px}
.lb[hidden]{display:none}
.lb img{max-width:min(96vw,1100px);max-height:88vh;object-fit:contain;background:#fff;border-radius:10px}
.lb button{position:absolute;top:16px;right:16px;background:#fff;color:#0f1b33;border:0;border-radius:8px;padding:9px 16px;font-weight:700;cursor:pointer}
/* portada */
.mast{padding-block:48px 12px;display:grid;gap:14px;max-width:820px}
.mast h1{font-size:clamp(34px,6.4vw,64px);font-weight:800;letter-spacing:-.035em}
.mast p{font-size:19px;color:var(--muted);max-width:56ch}
.filters{display:flex;flex-wrap:wrap;gap:8px;margin-block:26px 22px}
.chip{border:1.5px solid var(--line);background:var(--surface);border-radius:999px;padding:7px 16px;font-size:14px;font-weight:600;cursor:pointer}
.chip[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:28px 22px;padding-bottom:56px}
.tile{display:grid;gap:12px;text-decoration:none;align-content:start;min-width:0}
.tile .ph{aspect-ratio:1/1;background:var(--stage);border:1px solid var(--line);border-radius:14px;overflow:hidden;display:grid;place-items:center}
.tile img{width:100%;height:100%;object-fit:contain;padding:6%;display:block;transition:transform .25s ease}
.tile:hover img{transform:scale(1.03)}
.tile h3{font-size:20px;font-weight:700}.tile:hover h3{text-decoration:underline;text-underline-offset:4px}
.tile p{color:var(--muted);font-size:15px}
.tile .meta{display:flex;justify-content:space-between;align-items:center;gap:10px}
.tile .tp{font-weight:800;font-size:18px;font-variant-numeric:tabular-nums}
/* portada v2 */
.hero-home{padding-block:44px 28px;display:grid;gap:36px}
@media (min-width:980px){.hero-home{grid-template-columns:minmax(0,1.25fr) minmax(0,.9fr);gap:64px;align-items:end}}
.hero-home h1{font-size:clamp(34px,5.6vw,60px);font-weight:800;letter-spacing:-.035em;line-height:1.04;max-width:16ch}
.hero-home .sub{font-size:19px;color:var(--muted);max-width:50ch;margin-top:16px}
.hero-home .meta{font-size:14px;color:var(--muted);margin-top:18px}
.hero-hub{padding-block:48px 24px}.hero-hub h1{font-size:clamp(32px,5.2vw,56px);font-weight:800;letter-spacing:-.035em;line-height:1.05;max-width:20ch}
.hero-hub .sub{font-size:19px;color:var(--muted);max-width:56ch;margin-top:16px}
.secs{display:grid;gap:20px;padding-bottom:40px}@media (min-width:760px){.secs{grid-template-columns:1fr 1fr}}
.seccard{background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:20px;display:flex;flex-direction:column;gap:10px}
.seccard h2{font-size:28px;letter-spacing:-.02em}.seccard ul{list-style:none;padding:0;display:grid;gap:8px;margin-top:4px}
.seccard li{display:grid;font-size:14px}.seccard li span{color:var(--muted);font-size:12px}
.thumbs4{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}.thumbs4 img{width:100%;aspect-ratio:1;object-fit:contain;background:#fff;border-radius:12px;border:1px solid var(--line)}
.cta-row{display:flex;flex-wrap:wrap;gap:12px;margin-top:24px}
.picks{background:var(--surface);border:1px solid var(--line);border-radius:16px;overflow:hidden}
.picks h2{font-size:15px;font-weight:700;padding:16px 20px 12px}
.pick{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 16px;padding:12px 20px;border-top:1px solid var(--line);text-decoration:none}
.pick:hover{background:var(--soft)}
.pick .pl{grid-column:1/-1;font-size:12px;color:var(--muted)}
.pick strong{font-size:16px;font-weight:700;min-width:0;overflow-wrap:anywhere}
.pick .pv{font-weight:800;font-variant-numeric:tabular-nums;white-space:nowrap}
.picks .fine{padding:10px 20px 14px;border-top:1px solid var(--line)}
.tools{display:flex;flex-wrap:wrap;align-items:center;gap:12px 16px;padding-block:20px 18px;border-top:1px solid var(--line)}
.tools .filters{margin:0}
.field{display:flex;align-items:center;gap:8px;font-size:14px;color:var(--muted)}
.field input[type=search],.field select{font:inherit;color:var(--ink);background:var(--surface);border:1.5px solid var(--line);border-radius:10px;padding:8px 12px;min-width:0}
.field input[type=search]{width:min(260px,100%)}
.field input:focus-visible,.field select:focus-visible{outline:3px solid var(--accent);outline-offset:1px}
.tools .count{margin-left:auto;font-size:14px;color:var(--muted);font-variant-numeric:tabular-nums}
.tile .tags{display:flex;flex-wrap:wrap;gap:6px}
.tag{font-size:12px;font-weight:600;background:var(--soft);color:var(--ink);padding:2px 9px;border-radius:999px}
.tile .gancho{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.tile .kick{font-size:13px;color:var(--muted)}
.empty{padding:40px 0;color:var(--muted);text-align:center}
.method{background:var(--surface);border-top:1px solid var(--line);padding-block:52px}
.method .cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:28px 36px;margin-top:22px}
.method h2{font-size:clamp(22px,3vw,28px);font-weight:700}
.method h3{font-size:16px;font-weight:700;margin-bottom:6px}
.method p{color:var(--muted);font-size:15px}
/* comparativa */
.chead{padding-block:40px 10px;display:grid;gap:12px;max-width:760px}
.chead h1{font-size:clamp(30px,5vw,48px);font-weight:800;letter-spacing:-.03em}
.chead p{color:var(--muted);font-size:17px}
.tog{display:inline-flex;align-items:center;gap:8px;font-size:14px;font-weight:600;cursor:pointer}
.tog input{width:18px;height:18px;accent-color:var(--accent)}
.tw{overflow:auto;max-height:76vh;border:1px solid var(--line);border-radius:14px;background:var(--surface);margin-bottom:12px}
.ct{border-collapse:separate;border-spacing:0;width:100%;min-width:860px;font-size:14px}
.ct th,.ct td{padding:11px 14px;text-align:left;border-bottom:1px solid var(--line);white-space:nowrap;font-variant-numeric:tabular-nums}
.ct thead th{position:sticky;top:0;background:var(--surface);z-index:2;font-weight:600;color:var(--muted);font-size:13px;padding-block:0}
.ct thead button{all:unset;cursor:pointer;display:flex;align-items:center;gap:6px;padding-block:12px;width:100%}
.ct thead button:focus-visible{outline:3px solid var(--accent);outline-offset:-3px}
.ct thead th[aria-sort=ascending] button::after{content:"↑"}.ct thead th[aria-sort=descending] button::after{content:"↓"}
.ct thead th[aria-sort]:not([aria-sort=none]){color:var(--ink)}
.ct .c1{position:sticky;left:0;z-index:1;background:var(--surface);min-width:240px}
.ct thead .c1{z-index:3}
.ct tbody tr:hover td,.ct tbody tr:hover th{background:var(--soft)}
.ct .m{display:flex;align-items:center;gap:12px;text-decoration:none;font-weight:600;white-space:normal}
.ct .m img{width:44px;height:44px;object-fit:contain;background:#fff;border-radius:8px;border:1px solid var(--line);padding:2px;flex:none}
.ct .m span{display:grid}.ct .m small{font-weight:400;color:var(--muted);font-size:12px}
.ct td.best{font-weight:800;color:var(--ok)}
.ct td.best::before{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;background:var(--ok);margin-right:7px}
.ct td.na{color:var(--muted)}
.ct tbody tr:last-child td,.ct tbody tr:last-child th{border-bottom:0}
/* navegación entre fichas */
.pager{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px;padding-block:8px 40px}
.pager a{display:grid;gap:2px;padding:16px 20px;border:1px solid var(--line);border-radius:14px;background:var(--surface);text-decoration:none}
.pager a:hover{border-color:var(--ink)}.pager .l{font-size:13px;color:var(--muted)}.pager strong{font-size:17px}
.pager .nx{text-align:right}
footer.site .cols{display:flex;flex-wrap:wrap;gap:8px 24px;margin-bottom:14px}
footer.site .cols a{color:var(--ink);text-underline-offset:3px}
@media (prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
"""

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400;500;600;700;800&display=swap">')

TONES = ["#dfe5ee", "#e6e1d8", "#dbe3e8", "#e8dfe3"]

FAVICON = ('<link rel="icon" href="data:image/svg+xml,'
           '%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 32 32%27%3E%3Crect width=%2732%27 height=%2732%27 rx=%277%27 fill=%27%230f1b33%27/%3E'
           '%3Cpath d=%27M8 18v-3a8 8 0 0 1 16 0v3%27 fill=%27none%27 stroke=%27white%27 stroke-width=%272.6%27 stroke-linecap=%27round%27/%3E'
           '%3Crect x=%277%27 y=%2717%27 width=%275%27 height=%278%27 rx=%272%27 fill=%27%232b3a4a%27/%3E%3Crect x=%2720%27 y=%2717%27 width=%275%27 height=%278%27 rx=%272%27 fill=%27%232b3a4a%27/%3E%3C/svg%3E">')


CSS2 = otros_proyectos.CSS + legal_ads.CSS + """
.crit{max-width:760px}.crit h2{margin:0 0 10px}.crit h3{margin:22px 0 8px;font-size:1.05rem}.crit p{line-height:1.65;margin:0 0 12px}
.autonote{margin:18px 0 0;padding:12px 16px;border-radius:12px;background:var(--tint);font-size:.92rem;line-height:1.5}
/* ===== v3: un color de campo por sección, escala grande, superficies planas ===== */
:root{--field:#d6d2c8;--field-ink:#1c1a16;--r:24px;--tint:#e9edf4;--tag:#d3dbe8}
body[data-sec=auriculares],.panel[data-sec=auriculares]{--tint:#edf3ee;--tag:#d3e1d7;--field:#b9cdbf;--field-ink:#12231a;--accent:#2d5a46;--accent-ink:#fff}
body[data-sec=moviles],.panel[data-sec=moviles]{--tint:#f1efea;--tag:#e0dccf;--field:#d9d3c7;--field-ink:#1f1d19;--accent:#3f3a30;--accent-ink:#fff}
body[data-sec=audio],.panel[data-sec=audio]{--tint:#ebf1f5;--tag:#cddbe5;--field:#b3c6d3;--field-ink:#0f2230;--accent:#2c5873;--accent-ink:#fff}
body[data-sec=ordenadores],.panel[data-sec=ordenadores]{--tint:#f3ecee;--tag:#e4d4d8;--field:#d5c2c6;--field-ink:#2a1b1f;--accent:#5d3d45;--accent-ink:#fff}
body[data-sec=televisores],.panel[data-sec=televisores]{--tint:#eef0f4;--tag:#d9dde6;--field:#c9cfdc;--field-ink:#171c2b;--accent:#2f3a5c;--accent-ink:#fff}
body[data-sec=hub]{--accent:#2b3a4a}
@media (prefers-color-scheme:dark){:root{--tint:#1a2539;--tag:#2b3b59}
body[data-sec=auriculares],.panel[data-sec=auriculares]{--tint:#1b2622;--tag:#2f4339}
body[data-sec=moviles],.panel[data-sec=moviles]{--tint:#252320;--tag:#413d35}
body[data-sec=audio],.panel[data-sec=audio]{--tint:#18232c;--tag:#2c4254}
body[data-sec=ordenadores],.panel[data-sec=ordenadores]{--tint:#261e21;--tag:#45353a}
body[data-sec=televisores],.panel[data-sec=televisores]{--tint:#1d212c;--tag:#363d52}
body[data-sec],.panel[data-sec]{--accent:var(--field);--accent-ink:var(--field-ink)}
.pill{background:rgba(76,200,138,.18)}}
.hero .fine{color:inherit;opacity:.78}
.deal.best .pill{background:rgba(255,255,255,.6);color:var(--field-ink)}
body{background:var(--bg)}
html.js .rv{opacity:0;transform:translateY(20px);transition:opacity .55s cubic-bezier(.2,.7,.2,1),transform .55s cubic-bezier(.2,.7,.2,1);transition-delay:var(--d,0ms)}
html.js .rv.in{opacity:1;transform:none}
.disclose{background:var(--ink);color:var(--bg);font-size:12.5px}
/* cabecera */
.bar{background:var(--bg);backdrop-filter:none;border-bottom:0}
.bar .wrap{height:68px}
.brand{font-size:22px;letter-spacing:-.045em;display:inline-flex;align-items:center;gap:9px}
.brand::before{content:"";width:.7em;height:.7em;border-radius:50%;background:var(--field);flex:none;box-shadow:inset 0 0 0 .2em var(--bg),0 0 0 .13em var(--field)}
.bar nav{gap:4px}
.bar nav a{padding:8px 14px;border-radius:14px;border-bottom:0;color:var(--ink);font-weight:600;transition:background .15s}
.bar nav a:hover{background:var(--tint);color:var(--ink)}
.bar nav a[aria-current=page]{background:var(--field);color:var(--field-ink)}
.bar nav .sep{background:transparent;width:12px}
@media (min-width:980px) and (max-width:1499px){.bar nav .anc,.bar nav .sep{display:none}}
@media (max-width:1180px){.bar nav a{padding:8px 10px}}
@media (max-width:620px){.bar .wrap{flex-wrap:wrap;height:auto;padding-block:10px 6px;row-gap:4px}.bar nav{width:100%;order:3;overflow-x:auto;gap:2px;font-size:14px;scrollbar-width:none}.bar nav a{padding:7px 12px;white-space:nowrap}.bar .btn{display:none}}
.btn{border-radius:16px;padding:15px 26px;transition:transform .18s cubic-bezier(.2,.7,.2,1),filter .15s}
.btn:hover{transform:translateY(-2px)}
.btn.line{border:2px solid currentColor;color:inherit}.btn.line:hover{border-color:currentColor;background:rgba(128,128,128,.14)}
/* banda de color */
.band{background:var(--field);color:var(--field-ink)}
.band .btn{background:var(--field-ink);color:var(--field)}
.band .btn.line{background:transparent;color:var(--field-ink)}
.hero-home{padding-block:clamp(40px,7vw,96px) clamp(40px,6vw,80px);gap:clamp(28px,5vw,64px)}
@media (min-width:980px){.hero-home{grid-template-columns:minmax(0,1.5fr) minmax(0,.9fr);align-items:center}}
.hero-home h1{font-size:clamp(42px,8vw,112px);line-height:.94;letter-spacing:-.05em;max-width:11ch;text-wrap:balance}
.hero-home .sub{color:inherit;opacity:.85;font-size:clamp(17px,1.6vw,21px);max-width:46ch;margin-top:22px}
.hero-home .meta{color:inherit;opacity:.86;margin-top:14px}
.picks{background:rgba(255,255,255,.6);color:var(--field-ink);border:0;border-radius:28px;padding:10px}
.picks h2{padding:14px 16px 6px;font-size:14px}
.pick{border-top:0;border-radius:16px;padding:12px 16px;transition:background .15s,transform .2s}
.pick:hover{background:rgba(255,255,255,.75);transform:translateX(4px)}
.pick .pl{color:inherit;opacity:.65}.pick .pv{font-size:17px}
.picks .fine{border-top:0;color:inherit;opacity:.65;padding:8px 16px 12px}
/* filtros y rejilla */
.tools{border-top:0;padding-block:36px 22px}
.chip{border:0;background:var(--tint);padding:9px 18px;font-weight:700;transition:background .15s,transform .15s}
.chip:hover{transform:translateY(-1px)}
.chip[aria-pressed=true]{background:var(--field);color:var(--field-ink)}
.field input[type=search],.field select{border:0;background:var(--tint);border-radius:14px;padding:10px 14px}
.grid{gap:16px;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));padding-bottom:88px}
.tile{position:relative;background:var(--tint);border-radius:var(--r);padding:12px 12px 20px;gap:14px;transition:transform .3s cubic-bezier(.2,.7,.2,1)}
.tile:hover{transform:translateY(-4px)}
.tile::after{content:"";position:absolute;top:24px;right:24px;width:13px;height:13px;border-radius:50%;background:var(--tint);box-shadow:inset 0 1px 2px rgba(0,0,0,.18)}
.tile .ph{border:0;border-radius:18px;background:#fff}
.tile>div:nth-child(2),.tile .tags,.tile .meta{padding-inline:8px}
.tile h3{font-size:22px;letter-spacing:-.03em;line-height:1.1}
.tile:hover h3{text-decoration:none}
.tile .kick{font-weight:600;color:var(--ink);opacity:.78}
.tile .tp{font-size:28px;font-weight:800;letter-spacing:-.04em}
.tag{background:var(--tag);color:var(--ink);font-weight:600}
@media (min-width:760px){
 .tile:nth-child(9n+1){grid-column:span 2;grid-template-columns:1fr 1fr;grid-template-rows:auto auto 1fr;align-content:stretch;column-gap:18px}
 .tile:nth-child(9n+1) .ph{grid-row:1/span 4;aspect-ratio:auto;min-height:300px}
 .tile:nth-child(9n+1) h3{font-size:clamp(28px,3vw,40px)}
 .tile:nth-child(9n+1) .meta{align-self:end}
}
.method{background:var(--tint);border-top:0;padding-block:96px}
.method h2{font-size:clamp(30px,4.4vw,56px);font-weight:800;letter-spacing:-.04em}
.method .cols{gap:36px 48px;margin-top:36px}
.method h3{font-size:19px}
/* ficha de producto */
.crumbs{padding-block:18px 14px}
.hero{background:var(--field);color:var(--field-ink);padding-block:8px 56px}
.hero .kicker,.hero .lead{color:inherit;opacity:.78}
.hero .btn{background:var(--accent);color:var(--accent-ink)}
.stage{border:0;border-radius:32px;background:#fff}
.stage .nav{box-shadow:none;border:0}
.thumbs button{border:0;border-radius:14px;box-shadow:0 0 0 0 transparent;transition:box-shadow .15s,transform .15s}
.thumbs button[aria-current=true]{box-shadow:0 0 0 3px var(--field-ink)}
.buybox h1{font-size:clamp(36px,5.6vw,72px);line-height:.98;letter-spacing:-.045em}
.facts li{background:rgba(255,255,255,.58);color:var(--field-ink);border-radius:16px;padding:10px 16px}
.facts span{color:inherit;opacity:.7}
.buy{background:var(--bg);color:var(--ink);border:0;border-radius:var(--r);padding:24px}
.price{font-size:clamp(44px,6vw,64px);letter-spacing:-.05em}
.sec{border-top:0;padding-block:clamp(56px,8vw,104px)}
main>.sec:nth-of-type(even){background:var(--tint)}
.sec h2{font-size:clamp(28px,3.6vw,44px);font-weight:800;letter-spacing:-.04em;line-height:1}
@media (min-width:900px){.split{grid-template-columns:300px minmax(0,1fr)}}
.points li{border-top:0;padding-block:18px}.points b{font-size:20px}
.tbl th,.tbl td{border-top:0;padding:13px 16px}.tbl tr:nth-child(odd) th,.tbl tr:nth-child(odd) td{background:rgba(128,128,128,.1)}
.tbl th{border-radius:12px 0 0 12px}.tbl td{border-radius:0 12px 12px 0}
.verdict .big{font-size:clamp(24px,3.2vw,40px);line-height:1.2;letter-spacing:-.03em;max-width:28ch}
.verdict h2{font-size:clamp(28px,3.6vw,44px);font-weight:800;letter-spacing:-.04em}
.deals{border:0;background:transparent;gap:10px;overflow:visible}
.deal{border-top:0;background:var(--surface);border-radius:20px;padding:18px 22px;transition:transform .2s}
.deal:hover{transform:translateX(4px)}
.deal.best{background:var(--field);color:var(--field-ink)}
.deal.best .fine{color:inherit;opacity:.72}
.deal.best .btn{background:var(--field-ink);color:var(--field)}
.deal .pr{font-size:28px;letter-spacing:-.04em}
.alts{border:0;background:transparent;gap:10px;overflow:visible}
.alt{border-top:0;background:var(--surface);border-radius:20px;padding:12px 18px;transition:transform .2s}
.alt:hover{background:var(--surface);transform:translateX(4px)}
.alt img{border-radius:12px}
.faq{max-width:760px;gap:10px}
.faq details{border:0;background:var(--surface);border-radius:20px;padding-inline:22px}
.faq details:last-child{border:0}
.faq summary{padding-block:20px;font-size:18px;font-weight:700;letter-spacing:-.02em}
.faq summary::after{content:"+";width:32px;height:32px;border-radius:50%;background:var(--field);color:var(--field-ink);display:grid;place-items:center;flex:none}
.faq details[open] summary::after{content:"–"}
.final{padding-block:24px 72px}
.final .box{background:var(--field);color:var(--field-ink);border-radius:36px;padding:clamp(32px,7vw,88px)}
.final h2{font-size:clamp(34px,6.4vw,84px);line-height:.95;letter-spacing:-.05em;max-width:14ch}
.final p{color:inherit;opacity:.8;font-size:18px}
.final .btn{background:var(--field-ink);color:var(--field)}
.chart,.rng button{border:0}.chart{background:var(--tint);border-radius:var(--r)}
.rng button{background:var(--tint)}.rng button[aria-pressed=true]{background:var(--field);color:var(--field-ink)}
.pager a{border:0;background:var(--tint);border-radius:20px;padding:22px 26px;transition:transform .2s}
.pager a:hover{transform:translateY(-3px)}.pager strong{font-size:22px;letter-spacing:-.03em}
.sticky{border-top:0;background:var(--bg);box-shadow:0 -10px 30px rgba(0,0,0,.08)}
footer.site{border-top:0;background:var(--ink);color:var(--bg);padding-block:56px 48px}
footer.site p{opacity:.8}
footer.site .cols a{color:var(--bg)}
/* comparativa */
.chead{padding-block:clamp(36px,6vw,80px) clamp(28px,4vw,56px);max-width:none}
.chead h1{font-size:clamp(40px,7vw,96px);line-height:.95;letter-spacing:-.05em;max-width:14ch}
.chead p{color:inherit;opacity:.82;max-width:60ch;font-size:18px}
.tw{border:0;background:var(--tint);border-radius:var(--r);padding:8px}
.ct thead th{background:var(--field);color:var(--field-ink);border-bottom:0}
.ct thead th:first-child{border-radius:16px 0 0 16px}.ct thead th:last-child{border-radius:0 16px 16px 0}
.ct thead th[aria-sort]:not([aria-sort=none]){color:var(--field-ink)}
.ct th,.ct td{border-bottom:0}
.ct .c1{background:var(--tint)}.ct tbody tr:nth-child(even) td,.ct tbody tr:nth-child(even) th{background:rgba(128,128,128,.07)}
.ct thead .c1{background:var(--field)}
.ct .m img{border:0;border-radius:12px}
/* portada del sitio */
.hub-hero{background:var(--ink);color:var(--bg);overflow:hidden}
.hub-hero .wrap{display:grid;gap:40px;padding-block:clamp(40px,7vw,96px)}
@media (min-width:980px){.hub-hero .wrap{grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);align-items:center;gap:64px}}
.hub-hero h1{font-size:clamp(46px,9.6vw,150px);line-height:.88;letter-spacing:-.06em;max-width:9ch}
.hub-hero .sub{font-size:clamp(17px,1.7vw,22px);opacity:.8;max-width:40ch;margin-top:26px}
.finder{background:var(--bg);color:var(--ink);border-radius:32px;padding:clamp(20px,3vw,32px);display:grid;gap:16px;min-width:0}
.finder h2{font-size:26px;font-weight:800;letter-spacing:-.04em;line-height:1}
.finder .seg{display:flex;flex-wrap:wrap;gap:6px}
.finder .seg button{border:0;background:var(--soft);border-radius:12px;padding:8px 14px;font-weight:700;font-size:14px;cursor:pointer}
.finder .seg button[aria-pressed=true]{background:var(--ink);color:var(--bg)}
.finder .amt{display:flex;align-items:baseline;gap:10px;font-weight:800;letter-spacing:-.05em}
.finder .amt output{font-size:clamp(44px,6vw,64px);line-height:1;font-variant-numeric:tabular-nums}
.finder .amt span{font-size:15px;font-weight:600;letter-spacing:0;color:var(--muted)}
.finder input[type=range]{width:100%;accent-color:var(--accent);height:34px}
.finder ol{list-style:none;margin:0;padding:0;display:grid;gap:6px}
.finder li a{display:grid;grid-template-columns:44px minmax(0,1fr) auto;gap:12px;align-items:center;text-decoration:none;background:var(--soft);border-radius:16px;padding:8px 14px 8px 8px;transition:transform .15s}
.finder li a:hover{transform:translateX(4px)}
.finder li img{width:44px;height:44px;object-fit:contain;background:#fff;border-radius:10px}
.finder li b{display:block;font-size:15px;letter-spacing:-.01em;line-height:1.2}.finder li small{font-size:12px;color:var(--muted)}
.finder li .pr{font-weight:800;font-variant-numeric:tabular-nums;letter-spacing:-.02em}
.finder .foot{display:flex;justify-content:space-between;align-items:center;gap:12px;font-size:14px;color:var(--muted)}
.finder .foot select{font:inherit;color:var(--ink);background:var(--soft);border:0;border-radius:10px;padding:6px 10px}
.ticker{background:var(--field);color:var(--field-ink);overflow:hidden;white-space:nowrap;padding-block:16px;font-size:clamp(22px,3.4vw,40px);font-weight:800;letter-spacing:-.04em}
body[data-sec=hub] .ticker{background:#d6d2c8;color:#1c1a16}
.ticker div{display:inline-flex;animation:tick 60s linear infinite}
.ticker span{padding-inline:.5em}.ticker span::after{content:"✦";margin-left:1em;opacity:.5;font-size:.7em}
@keyframes tick{to{transform:translateX(-50%)}}
.panel{background:var(--field);color:var(--field-ink);padding-block:clamp(48px,8vw,112px);overflow:hidden}
.panel-in{display:grid;gap:36px;align-items:center}
@media (min-width:900px){.panel-in{grid-template-columns:minmax(0,1.2fr) minmax(0,.9fr);gap:48px}.panel:nth-of-type(even) .collage{order:-1}}
.panel h2{font-size:clamp(44px,8.2vw,124px);line-height:.88;letter-spacing:-.06em;font-weight:800}
.panel .pmeta{font-size:20px;font-weight:600;margin-top:18px;opacity:.8}
.panel ul{list-style:none;margin:26px 0 0;padding:0;display:grid;gap:8px;max-width:520px}
.panel li{display:grid;gap:0;background:rgba(255,255,255,.45);border-radius:16px;padding:10px 16px}
.panel li span{font-size:12.5px;opacity:.7}.panel li b{font-size:17px;letter-spacing:-.02em}
.panel .btn{background:var(--field-ink);color:var(--field)}.panel .btn.line{background:transparent;color:var(--field-ink)}
.collage{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;height:clamp(360px,46vw,580px);overflow:hidden;width:100%;max-width:640px;justify-self:center;-webkit-mask-image:linear-gradient(transparent,#000 14%,#000 86%,transparent);mask-image:linear-gradient(transparent,#000 14%,#000 86%,transparent)}
.collage .col{display:block;animation:colup 36s linear infinite;will-change:transform}
.collage .col:nth-child(2){animation-direction:reverse;animation-duration:44s}
.collage .col:nth-child(3){animation-duration:52s}
.collage .set{display:grid;gap:14px;padding-bottom:14px}
.collage figure{margin:0;background:#fff;border-radius:24px;aspect-ratio:1;overflow:hidden;display:grid;place-items:center}
.collage img{width:100%;height:100%;object-fit:contain;padding:9%;display:block}
.panel:hover .collage .col{animation-play-state:paused}
@keyframes colup{to{transform:translateY(-50%)}}
.verdict{background:var(--tint);color:var(--ink)}
.verdict .fit li{color:var(--muted)}.verdict .fit h3{color:var(--ink)}
.verdict .fit .yes li::before{color:var(--ok)}.verdict .fit .no li::before{color:var(--bad)}
/* ===== v3.1: movimiento sutil ===== */
@keyframes rise{from{opacity:0;transform:translateY(16px)}}
@keyframes wrise{from{transform:translateY(108%)}}
@keyframes zin{from{transform:scale(1.07)}}
.w{display:inline-block;overflow:hidden;vertical-align:top;padding:.04em .02em .1em;margin:-.04em -.02em -.1em}
.w>span{display:inline-block;animation:wrise .85s cubic-bezier(.2,.75,.15,1) backwards;animation-delay:calc(var(--i,0)*55ms + 80ms)}
.prog{position:fixed;left:0;top:0;height:3px;width:100%;background:var(--accent);transform:scaleX(0);transform-origin:0 50%;z-index:60;pointer-events:none}
.stage img#main{animation:zin 1.3s cubic-bezier(.2,.7,.2,1) backwards}
.facts li,.pick,.picks h2,.hero .kicker,.hero .lead,.hero .buy{animation:rise .7s cubic-bezier(.2,.7,.2,1) backwards;animation-delay:calc(var(--k,0)*70ms + 380ms)}
.facts li:nth-child(2),.pick:nth-of-type(2){--k:1}.facts li:nth-child(3),.pick:nth-of-type(3){--k:2}.pick:nth-of-type(4){--k:3}.pick:nth-of-type(5){--k:4}
.hero .lead{--k:1}.hero .buy{--k:3}
.btn{position:relative;overflow:hidden;isolation:isolate}
.btn::before{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(100deg,transparent 35%,rgba(255,255,255,.32) 50%,transparent 65%);transform:translateX(-130%)}
.btn:hover::before{transform:translateX(130%);transition:transform .75s cubic-bezier(.3,.6,.2,1)}
.btn:active{transform:scale(.97)}
.tile .ph img{transition:transform .8s cubic-bezier(.2,.7,.2,1)}
.tile:hover .ph img{transform:scale(1.07)}
.tile::after{transition:transform .4s cubic-bezier(.3,1.6,.4,1)}.tile:hover::after{transform:scale(1.35)}
.tag{transition:transform .2s}.tile:hover .tag{transform:translateY(-2px)}
.shuf .tile:not([hidden]){animation:rise .5s cubic-bezier(.2,.7,.2,1) backwards;animation-delay:calc(var(--k,0)*28ms)}
.shuf tr:not([hidden]){animation:rise .4s cubic-bezier(.2,.7,.2,1) backwards;animation-delay:calc(var(--k,0)*18ms)}
.ct tbody tr td,.ct tbody tr th{transition:background .2s}
.finder li{animation:rise .4s cubic-bezier(.2,.7,.2,1) backwards}.finder li:nth-child(2){animation-delay:50ms}.finder li:nth-child(3){animation-delay:100ms}.finder li:nth-child(4){animation-delay:150ms}.finder li:nth-child(5){animation-delay:200ms}
.finder output{display:inline-block;transition:transform .2s cubic-bezier(.3,1.6,.4,1)}.finder output.bump{transform:scale(1.07)}
.faq details{transition:background .2s}.faq details[open]{background:var(--tint)}
.faq summary::after{transition:transform .3s cubic-bezier(.3,1.4,.4,1)}.faq details[open] summary::after{transform:rotate(180deg)}
.deal.best .btn{animation:nudge 3.2s ease-in-out 1.5s infinite}
@keyframes nudge{0%,88%,100%{transform:none}92%{transform:translateX(5px)}96%{transform:translateX(-2px)}}
.pager a strong{transition:letter-spacing .3s}.pager a:hover strong{letter-spacing:-.01em}
.collage figure{transition:none}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important}.prog{display:none}}
img{transition:opacity .45s ease}
img.ldg{opacity:0}
.tile .ph,.stage,.thumbs button,.alt img,.ct .m img,.collage figure,.finder li img{background-color:#fff;background-image:linear-gradient(100deg,transparent 30%,rgba(120,130,150,.14) 50%,transparent 70%);background-size:220% 100%;animation:shim 1.4s ease-in-out infinite}
.tile img,.stage img,.thumbs img,.alt img,.ct .m img,.collage img,.finder li img{backface-visibility:hidden}
@keyframes shim{from{background-position:120% 0}to{background-position:-120% 0}}
@media (prefers-reduced-motion:reduce){.tile .ph,.stage,.thumbs button,.alt img,.ct .m img,.collage figure,.finder li img{animation:none}img{transition:none}}
@media (prefers-reduced-motion:reduce){html.js .rv{opacity:1;transform:none}.ticker div{animation:none}.collage .col{animation:none}}
"""

SCRIPT_MOTION = """
(function(){
var d=document.documentElement;
[].slice.call(document.images).forEach(function(im){
 if(im.complete&&im.naturalWidth>0)return;
 im.classList.add('ldg');
 var done=function(){im.classList.remove('ldg')};
 im.addEventListener('load',done);im.addEventListener('error',function(){setTimeout(done,600)});
});
setTimeout(function(){[].slice.call(document.querySelectorAll('img.ldg')).forEach(function(im){im.classList.remove('ldg')})},8000);
if(matchMedia('(prefers-reduced-motion:reduce)').matches)return;
var sel='.sec .split>*,.tile,.panel .panel-in>*,.verdict .wrap>*,.final .box,.deal,.alt,.method .cols>div,.finder,.pager a';
var els=[].slice.call(document.querySelectorAll(sel));
d.classList.add('js');
var pend=els.slice(),tick=0;
function check(){tick=0;var h=innerHeight*1.3;pend=pend.filter(function(el){var r=el.getBoundingClientRect();if(r.top<h&&r.bottom>-40){el.classList.add('in');return false}return true})}
function sched(){if(!tick)tick=requestAnimationFrame(check)}
els.forEach(function(el){var p=el.parentElement,k=[].indexOf.call(p.children,el);el.classList.add('rv');el.style.setProperty('--d',Math.min(k%6,5)*70+'ms')});
addEventListener('scroll',sched,{passive:true});addEventListener('resize',sched);check();
setTimeout(function(){els.forEach(function(el){el.classList.add('in')})},6000);
// titulares: entran palabra a palabra
[].slice.call(document.querySelectorAll('.hero-home h1,.hub-hero h1,.chead h1,.buybox h1')).forEach(function(h){
 var t=h.textContent.trim();if(!t||h.children.length)return;
 h.setAttribute('aria-label',t);h.textContent='';
 t.split(/\\s+/).forEach(function(w,i,a){var o=document.createElement('span');o.className='w';o.setAttribute('aria-hidden','true');var n=document.createElement('span');n.style.setProperty('--i',i);n.textContent=w;o.appendChild(n);h.appendChild(o);if(i<a.length-1)h.appendChild(document.createTextNode(' '))});
});
// barra de progreso de lectura
var bar=document.createElement('div');bar.className='prog';bar.setAttribute('aria-hidden','true');document.body.appendChild(bar);
var pt=0;function prog(){pt=0;var m=document.documentElement.scrollHeight-innerHeight;bar.style.transform='scaleX('+(m>0?Math.min(1,scrollY/m):0)+')'}
addEventListener('scroll',function(){if(!pt)pt=requestAnimationFrame(prog)},{passive:true});prog();
})();
"""

SCRIPT_FINDER = """
(function(){
var D=JSON.parse(document.getElementById('fdata').textContent),sec='',max=300,ord='desc',
box=document.getElementById('flist'),out=document.getElementById('fmax'),rng=document.getElementById('frng'),
cnt=document.getElementById('fcnt'),more=document.getElementById('fmore'),seg=[].slice.call(document.querySelectorAll('#fseg button')),
FB=__FB__;
function eur(n){return n.toLocaleString('es-ES')+' €'}
function draw(){
 var max=+rng.value,l=D.filter(function(p){return (!sec||p.s===sec)&&p.p&&p.p<=max});
 l.sort(function(a,b){return ord==='desc'?b.p-a.p:a.p-b.p});
 out.textContent=eur(max);out.classList.add('bump');clearTimeout(out._t);out._t=setTimeout(function(){out.classList.remove('bump')},140);cnt.textContent=l.length+(l.length===1?' modelo':' modelos');
 box.textContent='';
 l.slice(0,5).forEach(function(p){
  var li=document.createElement('li'),a=document.createElement('a'),im=document.createElement('img'),w=document.createElement('span'),b=document.createElement('b'),s=document.createElement('small'),pr=document.createElement('span');
  a.href=p.u;im.src=p.i||FB;im.alt='';im.loading='lazy';im.addEventListener('error',function(){im.src=FB});
  b.textContent=p.n;s.textContent=p.c;pr.className='pr';pr.textContent=eur(p.p);
  w.appendChild(b);w.appendChild(s);a.appendChild(im);a.appendChild(w);a.appendChild(pr);li.appendChild(a);box.appendChild(li)});
 if(!l.length){var e=document.createElement('li');e.className='fine';e.textContent='Ningún modelo llega a ese precio. Sube un poco el presupuesto.';box.appendChild(e)}
 var target=sec?(D.filter(function(p){return p.s===sec})[0]||{}).h:null;more.href=target||'#secciones';more.textContent=sec?'Ver la guía completa':'Ver las guías'}
seg.forEach(function(b){b.addEventListener('click',function(){sec=b.dataset.s;seg.forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});draw()})});
document.addEventListener('error',function(e){var t=e.target;if(t&&t.tagName==='IMG'&&!t.dataset.fb){t.dataset.fb='1';t.src=FB}},true);[].slice.call(document.images).forEach(function(t){if(t.complete&&t.naturalWidth===0&&!t.dataset.fb){t.dataset.fb='1';t.src=FB}});
rng.addEventListener('input',draw);document.getElementById('ford').addEventListener('change',function(e){ord=e.target.value;draw()});draw();
})();
"""


def esc(s):
    return html.escape("" if s is None else str(s), quote=True)


def money(n, cur, lang):
    if n is None:
        return ""
    s = f"{n:,.2f}"
    if lang.startswith("es") and cur == "EUR":
        s = s.replace(",", "X").replace(".", ",").replace("X", ".")
        return f"{s} €"
    sym = {"EUR": "€", "USD": "$", "MXN": "$", "COP": "$", "GBP": "£"}.get(cur, cur + " ")
    return f"{sym}{s}"


def num(x, lang):
    s = f"{x:.1f}"
    return s.replace(".", ",") if lang.startswith("es") else s


def placeholder(i=0, label="Imagen no disponible"):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600"><rect width="600" height="600" fill="{TONES[i % 4]}"/>'
           '<g fill="none" stroke="#7b8798" stroke-width="3"><rect x="190" y="190" width="220" height="220" rx="18"/>'
           '<circle cx="250" cy="250" r="22"/><path d="M200 380l70-70 50 50 40-40 50 60"/></g>'
           f'<text x="300" y="470" text-anchor="middle" font-family="sans-serif" font-size="22" fill="#5b6676">{esc(label)}</text></svg>')
    return "data:image/svg+xml;charset=utf-8," + quote(svg)


FALLBACK = placeholder(0)


def images(p):
    imgs = [u for u in p.get("imagenes", []) if u]
    if imgs:
        return imgs, True
    return [placeholder(i, f"Foto {i + 1}") for i in range(3)], False


def paras(text):
    return "".join(f"<p>{esc(t.strip())}</p>" for t in re.split(r"\n\s*\n", text or "") if t.strip())


def ul(items):
    return "".join(f"<li>{esc(x)}</li>" for x in items)


def offers(p):
    """Ofertas ordenadas por precio (la más barata primero). Acepta también el formato antiguo."""
    lst = p.get("ofertas")
    if not lst:
        lst = [{"tienda": p.get("tienda", "la tienda"), "enlace": p.get("enlace", ""),
                "precio": p.get("precio"), "envio": p.get("envio", "")}]
    out = []
    for o in lst:
        if o.get("stock") is False:  # agotada: no cuenta para el precio mínimo
            o = dict(o, precio=None, envio="Agotado en esta tienda")
        elif o.get("ultima_comprobacion"):
            try:
                if (datetime.now().astimezone() - datetime.fromisoformat(o["ultima_comprobacion"])).days > 7:
                    o = dict(o, envio=(o.get("envio", "") + " · Precio sin actualizar").strip(" ·"))
            except ValueError:
                pass
        out.append(o)
    return sorted(out, key=lambda o: (o.get("precio") is None, o.get("precio") or 0))


CTX = {"slug": "web"}
SUBID_REGLAS = [("amazon.", "ascsubtag"), ("awin1.com", "clickref"), ("tradedoubler.com", "epi")]


def con_subid(o, site=None):
    """Añade a los enlaces de afiliado una marca con la página de origen (Amazon: ascsubtag; Awin: clickref; Tradedoubler: epi),
    para que el panel de la red diga qué página vendió. Reglas extra en sitio.subid = {"trozo-del-dominio": "parametro"}; sitio.subid=false lo apaga."""
    url = o.get("enlace") or "#"
    cfg = (site if site is not None else SITE_CFG).get("subid", {})
    if cfg is False or not o.get("afiliado") or url == "#" or "TU-" in url:
        return url
    reglas = SUBID_REGLAS + list((cfg or {}).items())
    base, _, frag = url.partition("#")
    host = re.sub(r"^https?://", "", base).split("/")[0].lower()
    val = re.sub(r"[^a-z0-9-]", "", str(CTX["slug"]).lower())[:40]
    for trozo, par in reglas:
        if trozo in host and (par + "=") not in base and val:
            base += ("&" if "?" in base else "?") + f"{par}={val}"
            break
    return base + ("#" + frag if frag else "")


def link_attrs(o):
    return f'href="{esc(con_subid(o))}" target="_blank" rel="sponsored nofollow noopener"'


def price_label(p, cur, lang):
    o = offers(p)
    base = money(o[0].get("precio"), cur, lang)
    if not base:
        return "Ver precio"
    return ("Desde " if len(o) > 1 else "") + base


def head(title, desc, site, extra=""):
    return (f'<!doctype html><html lang="{esc(site.get("idioma", "es"))}"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            f'<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">'
            f'<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">'
            f'{extra}{FAVICON}{FONTS}<style>{CSS}{CSS2}</style></head><body>')


def top(site, ejemplo):
    r = '<div class="ribbon">Datos de ejemplo: sustituye este producto por uno real en productos.json</div>' if ejemplo else ""
    return f'{r}<div class="disclose">{esc(site["aviso_afiliado"])}</div>'


def footer(site):
    return ('<footer class="site"><div class="wrap"><div class="cols"><a href="auriculares.html">Auriculares</a>'
            '<a href="moviles.html">Móviles</a><a href="audio.html">Audio</a><a href="ordenadores.html">Ordenadores</a><a href="televisores.html">Televisores</a><a href="comparativa-auriculares.html">Comparativa de auriculares</a>'
            '<a href="comparativa-moviles.html">Comparativa de móviles</a><a href="comparativa-audio.html">Comparativa de audio</a><a href="comparativa-ordenadores.html">Comparativa de ordenadores</a><a href="comparativa-televisores.html">Comparativa de televisores</a><a href="metodologia.html">Cómo elaboramos estas guías</a><a href="mapa-del-sitio.html">Mapa del sitio</a><a href="guias.html">Guías por presupuesto</a><a href="bajadas-de-precio.html">Bajadas de precio</a><a href="mi-comparador.html">Mi comparador</a></div>'
            f'<p>{esc(site["aviso_afiliado"])} Los precios son orientativos '
            'y pueden cambiar; confirma siempre el precio final en la tienda.</p>'
            '<p class="legal-links" style="margin-top:8px"><a href="aviso-legal.html">Aviso legal</a> · <a href="privacidad.html">Privacidad</a> · '
            '<a href="cookies.html">Cookies</a>' + (' · <a href="#" data-cookies>Configurar cookies</a>' if legal_ads.banner_on(site) else '') + ' · <a href="afiliacion.html">Afiliación</a></p>'
            f'<p style="margin-top:8px">Contacto: {esc(site.get("contacto", ""))}</p></div></footer>')


SECCIONES = {
    "Auriculares": {"slug": "auriculares", "plural": "auriculares", "orden": ["Gama alta", "Calidad-precio", "Open-ear", "Básicos"],
                    "titular": "Guía de auriculares inalámbricos: {n} modelos comparados",
                    "subtitulo": "Fichas técnicas, precios de tiendas españolas y las conclusiones de análisis publicados. Cada dato enlaza a su fuente.",
                    "sort": "Más autonomía con estuche"},
    "Móviles": {"slug": "moviles", "plural": "móviles", "orden": ["Gama alta", "Calidad-precio", "Económicos"],
                "titular": "Guía de móviles: {n} modelos comparados",
                "subtitulo": "Fichas técnicas, precios de tiendas españolas y las conclusiones de análisis publicados. Cada dato enlaza a su fuente.",
                "sort": "Más batería"},
    "Audio": {"slug": "audio", "plural": "equipos de audio", "orden": ["Auriculares over-ear", "Altavoces", "Barras de sonido"],
              "titular": "Guía de audio: {n} equipos comparados",
              "subtitulo": "Auriculares de diadema, altavoces y barras de sonido: fichas técnicas, precios de tiendas españolas y las conclusiones de análisis publicados.",
              "sort": "Más autonomía"},
    "Ordenadores": {"slug": "ordenadores", "plural": "ordenadores", "orden": ["Portátiles gaming", "Portátiles trabajo", "Mini PC", "Sobremesa"],
                    "titular": "Guía de ordenadores: {n} modelos comparados",
                    "subtitulo": "Portátiles, mini PC y sobremesa con buena relación potencia-precio: fichas técnicas, precios de tiendas españolas y las conclusiones de análisis publicados.",
                    "sort": "Más batería"},
    "Televisores": {"slug": "televisores", "plural": "televisores", "orden": ["OLED", "QLED y Mini-LED", "LED"],
                    "titular": "Guía de televisores: {n} modelos comparados",
                    "subtitulo": "Televisores OLED, QLED, Mini-LED y LED con buena relación calidad-precio: fichas técnicas, precios de tiendas españolas y las conclusiones de análisis publicados.",
                    "sort": "Más pulgadas"},
}


def sec_of(p):
    return p.get("seccion") or "Auriculares"


def sec_cfg(p_or_name):
    n = p_or_name if isinstance(p_or_name, str) else sec_of(p_or_name)
    return SECCIONES.get(n, SECCIONES["Auriculares"])


def pmin(p):
    pr = [o["precio"] for o in offers(p) if o.get("precio")]
    return min(pr) if pr else None


def comp(p):
    return p.get("comparativa") or {}


def horas(h):
    return (f"{h:g}").replace(".", ",") + " h"


def ordered_products(site, prods):
    def key(p):
        c = sec_cfg(p)
        rank = {x: i for i, x in enumerate(c["orden"])}
        return (list(SECCIONES).index(sec_of(p)) if sec_of(p) in SECCIONES else 9, rank.get(p.get("categoria"), 99),
                pmin(p) is None, pmin(p) or 0)
    return sorted(prods, key=key)


def site_header(site, current="", anchors=None, cta="", sec=None):
    links = [("auriculares.html", "Auriculares", "auriculares"), ("moviles.html", "Móviles", "moviles"), ("audio.html", "Audio", "audio"), ("ordenadores.html", "Ordenadores", "ordenadores"), ("televisores.html", "Televisores", "televisores")]
    if sec:
        links.append((f"comparativa-{sec_cfg(sec)['slug']}.html", "Comparativa", "comparativa"))
    nav = "".join(f'<a href="{h}"{" aria-current=\"page\"" if k == current else ""}>{t}</a>' for h, t, k in links)
    sub = ""
    if anchors:
        sub = '<span class="sep" aria-hidden="true"></span>' + "".join(anchors)
    return (f'<header class="bar"><div class="wrap"><a class="brand" href="index.html">{esc(site["nombre"])}</a>'
            f'<nav aria-label="Principal">{nav}{sub}</nav>{cta}</div></header>')


def picks(prods, cur, lang):
    """Atajos calculados con los datos: cada uno sale de un campo concreto, no de una opinión."""
    out = []
    priced = [p for p in prods if pmin(p)]
    if prods and sec_of(prods[0]) == "Televisores":
        if priced:
            c = min(priced, key=pmin)
            out.append(("Más barato de la guía", c, money(pmin(c), cur, lang)))
        for lab, cat in [("OLED más barato", "OLED"), ("QLED o Mini-LED más barato", "QLED y Mini-LED"), ("LED más barato", "LED")]:
            cand = [p for p in priced if p.get("categoria") == cat]
            if cand:
                c = min(cand, key=pmin)
                out.append((lab, c, money(pmin(c), cur, lang)))
        cand = [p for p in priced if comp(p).get("pulgadas")]
        if cand:
            c = max(cand, key=lambda p: comp(p)["pulgadas"] / pmin(p))
            out.append(("Más pulgadas por euro", c, f"{comp(c)['pulgadas'] / pmin(c) * 100:.1f} pulgadas por 100 €".replace(".", ",")))
        cand = [p for p in prods if comp(p).get("hz")]
        if cand:
            c = max(cand, key=lambda p: comp(p)["hz"])
            out.append(("Mayor frecuencia de pantalla", c, f"{comp(c)['hz']:g} Hz"))
        return out
    if prods and sec_of(prods[0]) == "Ordenadores":
        if priced:
            c = min(priced, key=pmin)
            out.append(("Más barato de la guía", c, money(pmin(c), cur, lang)))
        for lab, cat in [("Portátil gaming más barato", "Portátiles gaming"), ("Portátil de trabajo más barato", "Portátiles trabajo"), ("Mini PC más barato", "Mini PC"), ("Sobremesa más barato", "Sobremesa")]:
            cand = [p for p in priced if p.get("categoria") == cat]
            if cand:
                c = min(cand, key=pmin)
                out.append((lab, c, money(pmin(c), cur, lang)))
        lig = [p for p in prods if p.get("categoria") == "Portátiles trabajo" and comp(p).get("peso_g")]
        if lig:
            c = min(lig, key=lambda p: comp(p)["peso_g"])
            out.append(("Portátil de trabajo más ligero", c, f"{comp(c)['peso_g'] / 1000:.2f} kg".replace(".", ",")))
        cand = [p for p in prods if comp(p).get("ram_gb")]
        if cand:
            c = max(cand, key=lambda p: comp(p)["ram_gb"])
            out.append(("Más memoria RAM", c, f"{comp(c)['ram_gb']:g} GB"))
        return out
    if prods and sec_of(prods[0]) == "Audio":
        if priced:
            c = min(priced, key=pmin)
            out.append(("Más barato de la guía", c, money(pmin(c), cur, lang)))
        for lab, cat, anc in [("Over-ear con cancelación más barato", "Auriculares over-ear", True), ("Altavoz más barato", "Altavoces", False),
                              ("Barra de sonido más barata", "Barras de sonido", False)]:
            cand = [p for p in priced if p.get("categoria") == cat and (not anc or comp(p).get("anc") == "Sí")]
            if cand:
                c = min(cand, key=pmin)
                out.append((lab, c, money(pmin(c), cur, lang)))
        for lab, k, fmt in [("Más autonomía con batería", "autonomia_h", lambda v: f"{v:g} h"), ("Más potencia declarada", "potencia_w", lambda v: f"{v:g} W")]:
            cand = [p for p in prods if comp(p).get(k)]
            if cand:
                c = max(cand, key=lambda p: comp(p)[k])
                out.append((lab, c, fmt(comp(c)[k])))
        return out
    if prods and sec_of(prods[0]) == "Móviles":
        if priced:
            c = min(priced, key=pmin)
            out.append(("Más barato de la guía", c, money(pmin(c), cur, lang)))
        for lab, k, fmt in [("Más batería", "bateria_mah", lambda v: f"{v:,.0f} mAh".replace(",", ".")),
                            ("Carga más rápida", "carga_w", lambda v: f"{v:g} W"),
                            ("Más años de actualizaciones", "actualizaciones_anos", lambda v: f"{v:g} años")]:
            cand = [p for p in prods if comp(p).get(k)]
            if cand:
                c = max(cand, key=lambda p: comp(p)[k])
                out.append((lab, c, fmt(comp(c)[k])))
        top = [p for p in priced if p.get("categoria") == "Gama alta"]
        if top:
            c = min(top, key=pmin)
            out.append(("Gama alta más barata", c, money(pmin(c), cur, lang)))
        return out
    if priced:
        c = min(priced, key=pmin)
        out.append(("Más barato de la guía", c, money(pmin(c), cur, lang)))
        anc = [p for p in priced if comp(p).get("anc") == "Sí"]
        if anc:
            c = min(anc, key=pmin)
            out.append(("Más barato con cancelación de ruido", c, money(pmin(c), cur, lang)))
    bat = [p for p in prods if comp(p).get("autonomia_total_h")]
    if bat:
        c = max(bat, key=lambda p: comp(p)["autonomia_total_h"])
        out.append(("Más autonomía con estuche", c, horas(comp(c)["autonomia_total_h"])))
    oe = [p for p in priced if comp(p).get("tipo") == "Open-ear"]
    if oe:
        c = min(oe, key=pmin)
        out.append(("Open-ear más barato", c, money(pmin(c), cur, lang)))
    top = [p for p in priced if p.get("categoria") == "Gama alta"]
    if top:
        c = min(top, key=pmin)
        out.append(("Gama alta más barata", c, money(pmin(c), cur, lang)))
    return out


def section(sec_id, title, body):
    return (f'<section class="sec" id="{sec_id}"><div class="wrap split"><h2>{esc(title)}</h2>'
            f'<div class="body">{body}</div></div></section>')


SCRIPT_PRODUCT = """
(function(){
var FB=__FB__;
var data=JSON.parse(document.getElementById('gal').textContent),i=0;
var main=document.getElementById('main'),count=document.getElementById('count'),
thumbs=[].slice.call(document.querySelectorAll('.thumbs button')),lb=document.getElementById('lb'),lbimg=lb.querySelector('img');
function show(n){i=(n+data.length)%data.length;main.classList.add('ldg');main.onload=main.onerror=function(){main.classList.remove('ldg')};main.src=data[i];lbimg.src=data[i];if(count)count.textContent=(i+1)+' / '+data.length;
thumbs.forEach(function(b,k){b.setAttribute('aria-current',k===i?'true':'false')})}
thumbs.forEach(function(b,k){b.addEventListener('click',function(){show(k)})});
var pv=document.getElementById('prev'),nx=document.getElementById('next');
if(pv)pv.addEventListener('click',function(){show(i-1)});if(nx)nx.addEventListener('click',function(){show(i+1)});
main.addEventListener('click',function(){lbimg.src=data[i];lb.hidden=false});
lb.addEventListener('click',function(){lb.hidden=true});
document.addEventListener('keydown',function(e){if(e.key==='Escape')lb.hidden=true;
if(lb.hidden&&data.length>1){if(e.key==='ArrowLeft')show(i-1);if(e.key==='ArrowRight')show(i+1)}});
document.addEventListener('error',function(e){var t=e.target;if(t&&t.tagName==='IMG'&&!t.dataset.fb){t.dataset.fb='1';t.src=FB}},true);
[].slice.call(document.images).forEach(function(t){if(t.complete&&t.naturalWidth===0&&!t.dataset.fb){t.dataset.fb='1';t.src=FB}});
})();
"""

SCRIPT_INDEX = """
(function(){
var FB=__FB__;
var chips=[].slice.call(document.querySelectorAll('.chip')),tiles=[].slice.call(document.querySelectorAll('.tile'));
chips.forEach(function(c){c.addEventListener('click',function(){chips.forEach(function(x){x.setAttribute('aria-pressed',x===c?'true':'false')});
tiles.forEach(function(k){k.hidden=!!c.dataset.cat&&k.dataset.cat!==c.dataset.cat})})});
document.addEventListener('error',function(e){var t=e.target;if(t&&t.tagName==='IMG'&&!t.dataset.fb){t.dataset.fb='1';t.src=FB}},true);
[].slice.call(document.images).forEach(function(t){if(t.complete&&t.naturalWidth===0&&!t.dataset.fb){t.dataset.fb='1';t.src=FB}});
})();
"""


MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def fecha_es(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {MESES[int(m) - 1]} {y}"


def history_section(p, site):
    """Sección 'Evolución del precio' a partir de p['historial'] = [{"fecha": "AAAA-MM-DD", "precio": 0.0}, ...]."""
    from datetime import date
    raw = p.get("historial") or []
    if len(raw) < 2:
        return ""
    lang, cur = site.get("idioma", "es"), site.get("moneda", "EUR")
    pts = sorted((x["fecha"], float(x["precio"])) for x in raw)
    prices = [v for _, v in pts]
    lo, hi, last = min(prices), max(prices), prices[-1]
    lo_d, hi_d, last_d = pts[prices.index(lo)][0], pts[prices.index(hi)][0], pts[-1][0]
    first_d = pts[0][0]
    days = (date.fromisoformat(last_d) - date.fromisoformat(first_d)).days
    changes = sum(1 for a, b in zip(prices, prices[1:]) if a != b)
    pct_lo = (last - lo) / lo * 100
    pct_hi = (hi - last) / hi * 100
    if pct_lo <= 3:
        note = "Ahora está en su precio más bajo del periodo o muy cerca."
    else:
        note = (f"Ahora cuesta un {pct_lo:.0f} % más que su mínimo ({money(lo, cur, lang)}, {fecha_es(lo_d)}) "
                f"y un {pct_hi:.0f} % menos que su máximo ({money(hi, cur, lang)}).")
    note += f" El precio ha cambiado {changes} veces en {days} días."
    sym = money(1, cur, lang).replace("1,00", "").replace("1.00", "").strip()
    stats = (f'<div class="hstats"><div class="now"><b>{money(last, cur, lang)}</b><span>Ahora · {fecha_es(last_d)}</span></div>'
             f'<div class="lo"><b>{money(lo, cur, lang)}</b><span>Mínimo · {fecha_es(lo_d)}</span></div>'
             f'<div><b>{money(hi, cur, lang)}</b><span>Máximo · {fecha_es(hi_d)}</span></div></div>')
    src = p.get("historial_fuente") or {}
    src_html = ""
    if src:
        link = f'<a href="{esc(src.get("url", "#"))}" target="_blank" rel="noopener nofollow">{esc(src.get("texto", "fuente"))}</a>'
        approx = " Valores aproximados leídos del gráfico original (margen de unos 3 €)." if src.get("aproximado") else ""
        src_html = f'<p class="fine">Fuente: {link}.{approx} Precio en {esc(src.get("tienda", offers(p)[0].get("tienda", "la tienda")))}.</p>'
    rows, prev = "", None
    for d, v in pts:
        delta = "" if prev is None else ("sin cambio" if v == prev else f'{"+" if v > prev else "−"}{money(abs(v - prev), cur, lang)}')
        rows += f"<tr><td>{fecha_es(d)}</td><td>{money(v, cur, lang)}</td><td>{delta}</td></tr>"
        prev = v
    table = ('<details class="hd"><summary>Ver los datos en tabla</summary><div class="scroll"><table class="tbl">'
             f'<thead><tr><th>Fecha</th><th>Precio</th><th>Cambio</th></tr></thead><tbody>{rows}</tbody></table></div></details>')
    data = json.dumps({"pts": [[d, v] for d, v in pts], "sym": sym or "€"})
    body = (f'<p class="hnote">{esc(note)}</p>{stats}<div class="rng" id="rng" role="group" aria-label="Periodo"></div>'
            f'<div class="chart" id="chart"><svg id="hsvg" role="img" tabindex="0" aria-label="Gráfico de línea del precio entre '
            f'{fecha_es(first_d)} y {fecha_es(last_d)}. Mínimo {money(lo, cur, lang)}, máximo {money(hi, cur, lang)}, actual '
            f'{money(last, cur, lang)}. Hay una tabla con los datos debajo."></svg><div class="tip" id="tip" hidden></div></div>'
            f'{src_html}{table}<script type="application/json" id="hdata">{data}</script>')
    return section("historial", "Evolución del precio", body)


SCRIPT_HIST = """
(function(){
var el=document.getElementById('hdata');if(!el)return;
var raw=JSON.parse(el.textContent),SYM=raw.sym,DAY=864e5;
var pts=raw.pts.map(function(p){return{t:Date.parse(p[0]+'T00:00:00Z'),v:p[1]}});
var svg=document.getElementById('hsvg'),box=document.getElementById('chart'),tip=document.getElementById('tip'),rng=document.getElementById('rng');
var NS='http://www.w3.org/2000/svg';
var fD=new Intl.DateTimeFormat('es-ES',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'});
var fS=new Intl.DateTimeFormat('es-ES',{day:'numeric',month:'short',timeZone:'UTC'});
var fM=new Intl.DateTimeFormat('es-ES',{month:'short',timeZone:'UTC'});
function money(v){var r=Math.round(v*100)/100;return r.toLocaleString('es-ES',{minimumFractionDigits:r%1?2:0,maximumFractionDigits:2})+' '+SYM}
var T0=pts[0].t,T1=pts[pts.length-1].t,range=0,hover=null,geo=null;
var RANGES=[['1 mes',30],['3 meses',90],['6 meses',182],['Todo',0]].filter(function(r){return r[1]===0||r[1]<(T1-T0)/DAY});
function valueAt(t){var v=pts[0].v;for(var i=0;i<pts.length;i++){if(pts[i].t<=t)v=pts[i].v;else break}return v}
function mk(n,a,txt){var e=document.createElementNS(NS,n);for(var k in a)e.setAttribute(k,a[k]);if(txt!=null)e.textContent=txt;return e}
function niceStep(span){var c=[1,2,5,10,20,25,50,100],t=span/4;for(var i=0;i<c.length;i++)if(c[i]>=t)return c[i];return 100}
function draw(){
 svg.textContent='';
 var W=Math.max(box.clientWidth-16,280),H=W<520?240:300,m={l:46,r:W<520?44:56,t:22,b:30};
 var t0=range?Math.max(T0,T1-range*DAY):T0,t1=T1;
 var vs=[{t:t0,v:valueAt(t0)}];pts.forEach(function(p){if(p.t>t0&&p.t<=t1)vs.push(p)});
 var min=Infinity,max=-Infinity,minP=null;vs.forEach(function(p){if(p.v<min){min=p.v;minP=p}if(p.v>max)max=p.v});
 var pad=Math.max((max-min)*.12,2),step=niceStep(max-min+2*pad);
 var y0=Math.floor((min-pad)/step)*step,y1=Math.ceil((max+pad)/step)*step;
 var X=function(t){return m.l+(t-t0)/Math.max(t1-t0,1)*(W-m.l-m.r)},Y=function(v){return m.t+(y1-v)/(y1-y0)*(H-m.t-m.b)};
 svg.setAttribute('viewBox','0 0 '+W+' '+H);svg.setAttribute('height',H);
 for(var g=y0;g<=y1+1e-9;g+=step){svg.appendChild(mk('line',{x1:m.l,x2:W-m.r,y1:Y(g),y2:Y(g),stroke:'var(--line)','stroke-width':1}));
  svg.appendChild(mk('text',{x:m.l-8,y:Y(g)+4,'text-anchor':'end','font-size':12,fill:'var(--muted)'},Math.round(g)))}
 var span=(t1-t0)/DAY,ticks=[];
 if(span>100){var d=new Date(t0);d=Date.UTC(d.getUTCFullYear(),d.getUTCMonth()+1,1);while(d<=t1){ticks.push([d,fM.format(d)]);var n=new Date(d);d=Date.UTC(n.getUTCFullYear(),n.getUTCMonth()+1,1)}}
 else{var st=span>40?14:7,tt=t0;while(tt<=t1){ticks.push([tt,fS.format(tt)]);tt+=st*DAY}}
 var lastX=-99;ticks.forEach(function(k){var x=X(k[0]);if(x-lastX<38||x>W-m.r+2)return;lastX=x;
  svg.appendChild(mk('line',{x1:x,x2:x,y1:H-m.b,y2:H-m.b+4,stroke:'var(--line)'}));
  svg.appendChild(mk('text',{x:x,y:H-8,'text-anchor':'middle','font-size':12,fill:'var(--muted)'},k[1]))});
 var d='M'+X(vs[0].t)+','+Y(vs[0].v);for(var i=1;i<vs.length;i++)d+=' H'+X(vs[i].t)+' V'+Y(vs[i].v);d+=' H'+X(t1);
 svg.appendChild(mk('path',{d:d+' V'+(H-m.b)+' H'+X(vs[0].t)+' Z',fill:'var(--chart)','fill-opacity':.1,stroke:'none'}));
 svg.appendChild(mk('path',{d:d,fill:'none',stroke:'var(--chart)','stroke-width':2,'stroke-linejoin':'round','stroke-linecap':'round'}));
 function mark(t,v,color,label,below){var x=X(t),y=Y(v);
  svg.appendChild(mk('circle',{cx:x,cy:y,r:5,fill:color,stroke:'var(--surface)','stroke-width':2}));
  var anchor=x>W-m.r-60?'end':(x<m.l+50?'start':'middle'),tx=anchor==='end'?x+4:(anchor==='start'?x-4:x);
  svg.appendChild(mk('text',{x:tx,y:below?y+20:y-11,'text-anchor':anchor,'font-size':12,'font-weight':700,fill:'var(--ink)'},label))}
 if(min!==max)mark(minP.t,min,'var(--ok)','Mínimo '+money(min),true);
 mark(t1,valueAt(t1),'var(--chart)','Ahora '+money(valueAt(t1)),false);
 var cross=mk('line',{y1:m.t,y2:H-m.b,stroke:'var(--muted)','stroke-width':1,visibility:'hidden'}),dot=mk('circle',{r:5,fill:'var(--chart)',stroke:'var(--surface)','stroke-width':2,visibility:'hidden'});
 svg.appendChild(cross);svg.appendChild(dot);
 geo={t0:t0,t1:t1,X:X,Y:Y,m:m,W:W};
 function show(t){t=Math.min(t1,Math.max(t0,Math.round(t/DAY)*DAY));hover=t;var x=X(t),v=valueAt(t);
  cross.setAttribute('x1',x);cross.setAttribute('x2',x);cross.setAttribute('visibility','visible');
  dot.setAttribute('cx',x);dot.setAttribute('cy',Y(v));dot.setAttribute('visibility','visible');
  tip.textContent='';var b=document.createElement('b');b.textContent=money(v);var s=document.createElement('span');s.textContent=fD.format(t);tip.appendChild(b);tip.appendChild(s);tip.hidden=false;
  var tw=tip.offsetWidth,left=x+8+8;if(left+tw>box.clientWidth-4)left=x-tw+8-8;tip.style.left=Math.max(4,left)+'px'}
 function hide(){cross.setAttribute('visibility','hidden');dot.setAttribute('visibility','hidden');tip.hidden=true;hover=null}
 svg.onpointermove=function(e){var r=svg.getBoundingClientRect(),x=(e.clientX-r.left)*(W/r.width);show(t0+(x-m.l)/(W-m.l-m.r)*(t1-t0))};
 svg.onpointerleave=hide;svg.onblur=hide;
 svg.onkeydown=function(e){var k=e.key==='ArrowLeft'?-1:e.key==='ArrowRight'?1:0;if(!k)return;e.preventDefault();show((hover==null?t1:hover)+k*(e.shiftKey?7:1)*DAY)};
}
function buttons(){rng.textContent='';if(RANGES.length<2){rng.hidden=true;return}
 RANGES.forEach(function(r){var b=document.createElement('button');b.type='button';b.textContent=r[0];b.setAttribute('aria-pressed',String(range===r[1]));
  b.onclick=function(){range=r[1];buttons();draw()};rng.appendChild(b)})}
buttons();draw();
if(window.ResizeObserver){var w=box.clientWidth;new ResizeObserver(function(){if(Math.abs(box.clientWidth-w)>2){w=box.clientWidth;draw()}}).observe(box)}else window.addEventListener('resize',draw);
})();
"""


def titulo_corto(name, tope=48):
    """Para <title>: sin la parte entre paréntesis y, si aún es largo, cortado en una palabra (Google corta a ~60 caracteres)."""
    m = re.search(r"\s*\(([^)]*)\)?", name)
    n = name[:m.start()].strip() if m and (len(m.group(1)) > 12 or "," in m.group(1) or "/" in m.group(1)) else name
    if len(n) > tope:
        n = n[:tope].rsplit(" ", 1)[0]
    return n


def product_page(p, site, by_slug):
    CTX["slug"] = p["slug"]
    lang, cur = site.get("idioma", "es"), site.get("moneda", "EUR")
    imgs, real = images(p)
    offs = offers(p)
    best = offs[0]
    multi = len(offs) > 1
    name, store = p["nombre"], best.get("tienda", "la tienda")
    price_val = best.get("precio")
    price_txt = money(price_val, cur, lang) or "Ver precio"
    price = ("Desde " if multi and price_val else "") + price_txt
    cta = p.get("cta") or (f"Ver mejor precio en {store}" if multi and price_val else f"Ver precio en {store}")
    fecha = p.get("fecha_precio", "")
    desc = p.get("gancho") or p.get("resumen", "")

    old = ""
    if p.get("precio_anterior") and price_val:
        pct = round((1 - price_val / p["precio_anterior"]) * 100)
        old = f'<span class="old">{money(p["precio_anterior"], cur, lang)}</span><span class="pill">-{pct}%</span>'
    score = f'<span class="score">{num(p["nota"], lang)}<small>/10</small></span>' if p.get("nota") else ""

    # galería
    many = len(imgs) > 1
    thumbs = ""
    if many:
        thumbs = '<div class="thumbs">' + "".join(
            f'<button type="button" aria-label="Ver foto {k + 1}" aria-current="{"true" if k == 0 else "false"}">'
            f'<img alt="" loading="lazy" src="{esc(u)}"{" referrerpolicy=\"no-referrer\"" if real else ""}></button>'
            for k, u in enumerate(imgs)) + "</div>"
    arrows = ('<button type="button" class="nav prev" id="prev" aria-label="Foto anterior">‹</button>'
              '<button type="button" class="nav next" id="next" aria-label="Foto siguiente">›</button>'
              f'<span class="count" id="count">1 / {len(imgs)}</span>') if many else ""
    credit = f'<p class="fine">Imagen: {esc(p["credito_imagen"])}</p>' if p.get("credito_imagen") else ""
    gallery = (f'<div class="gallery"><div class="stage"><img id="main" alt="{esc(name)}" src="{esc(imgs[0])}"'
               f'{" referrerpolicy=\"no-referrer\"" if real else ""}>{arrows}</div>{thumbs}{credit}</div>')

    facts = ""
    if p.get("destacados"):
        facts = '<ul class="facts">' + "".join(f"<li><b>{esc(v)}</b><span>{esc(l)}</span></li>" for v, l in p["destacados"]) + "</ul>"

    kicker = " · ".join(x for x in [p.get("categoria"), p.get("marca")] if x)
    buy = (f'<div class="buy"><div class="price-row">{"<span class=from>Desde</span>" if multi and price_val else ""}'
           f'<span class="price">{price_txt}</span>{old}</div>'
           f'<a class="btn block" {link_attrs(best)}>{esc(cta)}</a>'
           f'<p class="fine">{"Comparamos " + str(len(offs)) + " tiendas. " if multi else ""}Precio orientativo a {esc(fecha)}. '
           'Confirma el precio final, el envío y la devolución en la tienda.</p></div>')
    hero = (f'<section class="hero"><div class="wrap hero-grid">{gallery}<div class="buybox">'
            f'<p class="kicker">{esc(kicker)} {score}</p><h1>{esc(name)}</h1><p class="lead">{esc(p.get("gancho", ""))}</p><button type="button" class="favb" data-slug="{esc(p["slug"])}" aria-pressed="false">♡ Guardar</button>'
            f'{facts}{buy}</div></div></section>')

    verdict = (f'<section class="verdict" id="veredicto"><div class="wrap"><div><h2>Nuestra sugerencia</h2>'
               f'<p class="big">{esc(p.get("resumen", ""))}</p></div><div class="fit">'
               f'<div class="yes"><h3>Es para ti si</h3><ul>{ul(p.get("ideal_para", []))}</ul></div>'
               f'<div class="no"><h3>Mejor evítalo si</h3><ul>{ul(p.get("evitar_si", []))}</ul></div></div></div></section>')

    parts = [verdict]
    _crit = editorial.html(p, TODOS)
    if _crit:
        parts.append(_crit)
    if p.get("estado") == "automatica":
        parts.insert(0, '<section class="sec"><div class="wrap"><p class="autonote"><b>Ficha automática.</b> Reúne los datos técnicos del producto y los compara con el resto de la guía. '
                        'Todavía no incluye un análisis propio ni opiniones sobre su uso real.</p></div></section>')

    if multi:
        rows = ""
        for k, o in enumerate(offs):
            badge = '<span class="pill">Mejor precio</span>' if (k == 0 and o.get("precio")) else ""
            rows += (f'<div class="deal{" best" if badge else ""}"><div class="st"><strong>{esc(o.get("tienda", ""))}</strong>{badge}'
                     f'<span class="fine">{esc(o.get("envio", ""))}</span></div>'
                     f'<div class="pr">{money(o.get("precio"), cur, lang) or "Ver precio"}</div>'
                     f'<a class="btn sm{"" if badge else " line"}" {link_attrs(o)}>Ir a {esc(o.get("tienda", ""))}</a></div>')
        parts.append(section("donde", "Dónde comprarlo",
                             f'<p class="muted">Ordenadas de menor a mayor precio. Precios orientativos a {esc(fecha)}: '
                             f'confirma el precio final y el envío en cada tienda.</p><div class="deals">{rows}</div>'))

    hist = history_section(p, site)
    if hist:
        parts.append(hist)

    if p.get("beneficios"):
        pts = "".join(f'<li><b>{esc(b["titulo"])}</b><span>{esc(b["texto"])}</span></li>' for b in p["beneficios"])
        parts.append(section("analisis", "Por qué merece la pena", f'<ul class="points">{pts}</ul>'))

    parts.append(section("balance", "Lo mejor y lo peor",
                         f'<div class="pc"><div class="good"><h3>Lo mejor</h3><ul>{ul(p.get("pros", []))}</ul></div>'
                         f'<div class="bad"><h3>Lo peor</h3><ul>{ul(p.get("contras", []))}</ul></div></div>'))

    if p.get("descripcion"):
        parts.append(section("descripcion", "Qué es y cómo es", f'<div class="prose">{paras(p["descripcion"])}</div>'))

    if p.get("caracteristicas"):
        rows = "".join(f'<tr><th scope="row">{esc(k)}</th><td>{esc(v)}</td></tr>' for k, v in p["caracteristicas"])
        parts.append(section("ficha", "Características", f'<div class="scroll"><table class="tbl">{rows}</table></div>'))

    if p.get("opiniones"):
        cards = "".join(
            f'<article class="review"><span class="stars" aria-label="{o.get("estrellas", 5)} de 5">'
            f'{"★" * int(o.get("estrellas", 5))}{"☆" * (5 - int(o.get("estrellas", 5)))}</span><p>{esc(o["texto"])}</p>'
            f'<span class="fine">{esc(o.get("nombre", ""))}{" · " + esc(o["fuente"]) if o.get("fuente") else ""}</span></article>'
            for o in p["opiniones"])
        parts.append(section("opiniones", "Opiniones de usuarios", f'<div class="reviews">{cards}</div>'))
    elif p.get("ejemplo"):
        parts.append(section("opiniones", "Opiniones de usuarios",
                             '<div class="note"><strong>Espacio para opiniones reales.</strong> Añade en "opiniones" comentarios de '
                             'clientes verificados o de reseñas públicas, con su fuente. Si no tienes ninguno, deja la lista vacía '
                             'y esta sección no aparecerá.</div>'))

    alts = [by_slug[s] for s in p.get("alternativas", []) if s in by_slug and s != p["slug"]]
    if len(alts) < 4:
        ref = pmin(p) or 0
        pool = [q for q in by_slug.values() if q["slug"] != p["slug"] and q not in alts]
        pool.sort(key=lambda q: (q.get("categoria") != p.get("categoria"), abs((pmin(q) or ref) - ref)))
        alts += pool[:4 - len(alts)]
    if alts:
        rows = ""
        for a in alts:
            ai, areal = images(a)
            rows += (f'<a class="alt" href="{esc(a["slug"])}.html"><img alt="" loading="lazy" src="{esc(ai[0])}"'
                     f'{" referrerpolicy=\"no-referrer\"" if areal else ""}><div><strong>{esc(a["nombre"])}</strong>'
                     f'<span class="fine">{esc(a.get("gancho", ""))}</span></div><span class="pr">{price_label(a, cur, lang)}</span></a>')
        parts.append(section("alternativas", "Otras opciones", f'<div class="alts">{rows}</div>'))

    if p.get("faq"):
        qa = "".join(f'<details{" open" if k == 0 else ""}><summary>{esc(f["q"])}</summary><p>{esc(f["a"])}</p></details>'
                     for k, f in enumerate(p["faq"]))
        parts.append(section("faq", "Preguntas frecuentes", f'<div class="faq">{qa}</div>'))

    if p.get("fuentes"):
        items = "".join(f'<li><a href="{esc(f["url"])}" target="_blank" rel="noopener nofollow">{esc(f["titulo"])}</a></li>'
                        for f in p["fuentes"])
        parts.append(section("fuentes", "Fuentes consultadas", f'<ul class="src">{items}</ul>'))

    closing = (f'<section class="final"><div class="wrap"><div class="box"><h2>¿Te encaja {esc(name)}?</h2>'
               f'<p>{"Compara las " + str(len(offs)) + " tiendas y elige la que mejor te encaje en precio y envío." if multi else "Mira el precio actual, el envío y la devolución en " + esc(store) + "."}</p>'
               f'<a class="btn" {link_attrs(best)}>{esc(cta)}</a></div></div></section>')

    schema = ""
    if not p.get("ejemplo"):
        ld = {"@context": "https://schema.org", "@type": "Product", "name": name, "description": p.get("resumen", ""),
              "image": imgs[0] if real else None, "brand": {"@type": "Brand", "name": p.get("marca", "")}}
        prices = [o["precio"] for o in offs if o.get("precio") is not None]
        if prices:
            ld["offers"] = {"@type": "AggregateOffer", "priceCurrency": cur, "lowPrice": min(prices),
                            "highPrice": max(prices), "offerCount": len(prices),
                            "availability": "https://schema.org/InStock"}
        schema = f'<script type="application/ld+json">{json.dumps({k: v for k, v in ld.items() if v}, ensure_ascii=False)}</script>'

    nav = ['<a class="anc" href="#veredicto">Resumen</a>']
    if multi:
        nav.append('<a class="anc" href="#donde">Tiendas</a>')
    nav += ['<a class="anc" href="#ficha">Características</a>', '<a class="anc" href="#faq">Preguntas</a>']

    order = list(by_slug)
    k = order.index(p["slug"]) if p["slug"] in order else -1
    pager = ""
    if k >= 0:
        prv = by_slug[order[k - 1]] if k > 0 else None
        nxt = by_slug[order[k + 1]] if k < len(order) - 1 else None
        pager = ('<div class="wrap pager">'
                 + (f'<a href="{esc(prv["slug"])}.html"><span class="l">← Anterior</span><strong>{esc(prv["nombre"])}</strong></a>' if prv else "")
                 + (f'<a class="nx" href="{esc(nxt["slug"])}.html"><span class="l">Siguiente →</span><strong>{esc(nxt["nombre"])}</strong></a>' if nxt else "")
                 + '</div>')
    sticky_btn = ('<a class="btn" href="#donde">Ver tiendas</a>' if multi
                  else f'<a class="btn" {link_attrs(best)}>{esc(cta)}</a>')

    h = head(f"{titulo_corto(name)}: opinión y precio | {site['nombre']}", desc, site, schema)
    h += top(site, p.get("ejemplo"))
    h += site_header(site, sec_cfg(p)["slug"], nav, f'<a class="btn sm" {link_attrs(best)}>{"Ver precio" if not price_val else "Comprar"}</a>', sec=sec_of(p))
    h += (f'<div class="wrap crumbs"><a href="{sec_cfg(p)["slug"]}.html">{esc(sec_of(p))}</a> / {esc(p.get("categoria", ""))} / {esc(name)}</div>')
    h += "<main>" + hero + "".join(parts) + closing + pager + "</main>"
    h += footer(site)
    h += f'<div class="sticky"><div><b>{price}</b><span>{esc(name)}</span></div>{sticky_btn}</div>'
    h += '<div class="lb" id="lb" hidden><button type="button">Cerrar</button><img alt=""></div>'
    h += f'<script type="application/json" id="gal">{json.dumps(imgs)}</script>'
    h += f'<script>{SCRIPT_PRODUCT.replace("__FB__", json.dumps(FALLBACK))}</script>'
    if p.get("historial"):
        h += f'<script>{SCRIPT_HIST}</script>'
    h += '</body></html>'
    return h


SCRIPT_HOME = """
(function(){
var FB=__FB__;
var grid=document.getElementById('grid'),base=[].slice.call(grid.children),q=document.getElementById('q'),sort=document.getElementById('sort'),
chips=[].slice.call(document.querySelectorAll('.chip')),count=document.getElementById('count'),empty=document.getElementById('empty'),cat='';
function num(t,k){var v=parseFloat(t.dataset[k]);return isNaN(v)?null:v}
function cmp(a,b,k,d){var x=num(a,k),y=num(b,k);if(x===null&&y===null)return 0;if(x===null)return 1;if(y===null)return -1;return (x-y)*d}
function apply(){
 var term=q.value.trim().toLowerCase(),shown=0,list=base.slice(),s=sort.value;
 if(s==='precio-asc')list.sort(function(a,b){return cmp(a,b,'price',1)});
 else if(s==='precio-desc')list.sort(function(a,b){return cmp(a,b,'price',-1)});
 else if(s==='autonomia')list.sort(function(a,b){return cmp(a,b,'bat',-1)});
 else if(s==='nombre')list.sort(function(a,b){return a.dataset.name.localeCompare(b.dataset.name,'es')});
 list.forEach(function(t){grid.appendChild(t);var ok=(!cat||t.dataset.cat===cat)&&(!term||t.dataset.q.indexOf(term)>-1);t.hidden=!ok;if(ok)shown++});
 count.textContent=(shown===base.length?base.length:shown+' de '+base.length)+' modelos';empty.hidden=shown>0}
function go(){apply();var k=0;base.forEach(function(t){if(!t.hidden)t.style.setProperty('--k',Math.min(k++,14))});grid.classList.remove('shuf');void grid.offsetWidth;grid.classList.add('shuf')}
chips.forEach(function(c){c.addEventListener('click',function(){cat=c.dataset.cat;chips.forEach(function(x){x.setAttribute('aria-pressed',x===c?'true':'false')});go()})});
q.addEventListener('input',go);sort.addEventListener('change',go);apply();
document.addEventListener('error',function(e){var t=e.target;if(t&&t.tagName==='IMG'&&!t.dataset.fb){t.dataset.fb='1';t.src=FB}},true);
[].slice.call(document.images).forEach(function(t){if(t.complete&&t.naturalWidth===0&&!t.dataset.fb){t.dataset.fb='1';t.src=FB}});
})();
"""

SCRIPT_COMPARE = """
(function(){
var FB=__FB__;
var tb=document.querySelector('#ct tbody'),rows=[].slice.call(tb.rows),ths=[].slice.call(document.querySelectorAll('#ct thead th')),
chips=[].slice.call(document.querySelectorAll('.chip')),anc=document.getElementById('onlyanc')||{checked:false,addEventListener:function(){}},count=document.getElementById('count'),cat='',key=null,dir=1;
function val(r,k){var v=r.dataset[k];if(v===undefined||v==='')return null;var n=parseFloat(v);return (k==='name'||k==='cat'||k==='tipo')?v:(isNaN(n)?null:n)}
function apply(){
 var list=rows.slice();
 if(key){list.sort(function(a,b){var x=val(a,key),y=val(b,key);if(x===null&&y===null)return 0;if(x===null)return 1;if(y===null)return -1;
  return (typeof x==='string'?x.localeCompare(y,'es'):x-y)*dir})}
 var shown=0;list.forEach(function(r){tb.appendChild(r);var ok=(!cat||r.dataset.cat===cat)&&(!anc.checked||r.dataset.anc==='1');r.hidden=!ok;if(ok)shown++});
 count.textContent=(shown===rows.length?rows.length:shown+' de '+rows.length)+' modelos'}
ths.forEach(function(th){var b=th.querySelector('button');if(!b)return;b.addEventListener('click',function(){
 var k=b.dataset.k;if(key===k)dir=-dir;else{key=k;dir=['bat1','bat2','bt','ip','bat','carga','cam','upd','ram','pant','aut','pot'].indexOf(k)>-1?-1:1}
 ths.forEach(function(t){t.setAttribute('aria-sort','none')});th.setAttribute('aria-sort',dir===1?'ascending':'descending');go()})});
function go(){apply();var k=0;rows.forEach(function(r){if(!r.hidden)r.style.setProperty('--k',Math.min(k++,16))});tb.classList.remove('shuf');void tb.offsetWidth;tb.classList.add('shuf')}
chips.forEach(function(c){c.addEventListener('click',function(){cat=c.dataset.cat;chips.forEach(function(x){x.setAttribute('aria-pressed',x===c?'true':'false')});go()})});
anc.addEventListener('change',go);apply();
document.addEventListener('error',function(e){var t=e.target;if(t&&t.tagName==='IMG'&&!t.dataset.fb){t.dataset.fb='1';t.src=FB}},true);
[].slice.call(document.images).forEach(function(t){if(t.complete&&t.naturalWidth===0&&!t.dataset.fb){t.dataset.fb='1';t.src=FB}});
})();
"""


def cat_chips(prods):
    cats = []
    for p in prods:
        c = p.get("categoria")
        if c and c not in cats:
            cats.append(c)
    return ('<div class="filters" role="group" aria-label="Filtrar por categoría">'
            '<button class="chip" type="button" aria-pressed="true" data-cat="">Todos</button>' + "".join(
                f'<button class="chip" type="button" aria-pressed="false" data-cat="{esc(c)}">{esc(c)}</button>' for c in cats) + "</div>")


def ip_num(s):
    m = re.search(r"(\d+)\s*$", s or "")
    return m.group(1) if m else ""


def comparativa_page(site, prods, sec="Auriculares"):
    lang, cur = site.get("idioma", "es"), site.get("moneda", "EUR")
    cfg = sec_cfg(sec)
    phones = sec == "Móviles"
    audio = sec == "Audio"
    pcs = sec == "Ordenadores"
    tv = sec == "Televisores"
    prices = [pmin(p) for p in prods if pmin(p)]
    best_price = min(prices) if prices else None

    def best_of(k):
        v = [comp(p).get(k) for p in prods if comp(p).get(k)]
        return max(v) if v else None

    def cell(text, best=False):
        if text in (None, ""):
            return '<td class="na">–</td>'
        return f'<td{" class=best" if best else ""}>{esc(text)}</td>'

    def miles(v):
        return f"{v:,.0f}".replace(",", ".")

    if tv:
        cols = [("name", "Modelo", "c1"), ("price", "Desde", ""), ("tipo", "Tipo", ""), ("pulg", "Tamaño", ""), ("panel", "Panel", ""),
                ("hz", "Frecuencia", ""), ("hdr", "HDR", ""), ("smart", "Sistema", ""), ("hdmi", "HDMI 2.1", "")]
    elif pcs:
        cols = [("name", "Modelo", "c1"), ("price", "Desde", ""), ("tipo", "Tipo", ""), ("cpu", "Procesador", ""), ("gpu", "Gráfica", ""),
                ("ram", "RAM / SSD", ""), ("pant", "Pantalla", ""), ("peso", "Peso", ""), ("bat", "Batería", "")]
    elif audio:
        ab = {k: best_of(k) for k in ("autonomia_h", "potencia_w")}
        cols = [("name", "Modelo", "c1"), ("price", "Desde", ""), ("tipo", "Tipo", ""), ("conn", "Conectividad", ""), ("aut", "Autonomía", ""),
                ("anc", "Cancelación", ""), ("pot", "Potencia", ""), ("can", "Canales", ""), ("ip", "Resistencia", ""), ("peso", "Peso", "")]
    elif phones:
        bb = {k: best_of(k) for k in ("bateria_mah", "carga_w", "camara_mp", "actualizaciones_anos")}
        cols = [("name", "Modelo", "c1"), ("price", "Desde", ""), ("pant", "Pantalla", ""), ("cpu", "Procesador", ""),
                ("ram", "RAM / Almac.", ""), ("bat", "Batería", ""), ("carga", "Carga", ""), ("cam", "Cámara", ""), ("upd", "Actualizaciones", "")]
    else:
        b1m, b2m = best_of("autonomia_auricular_h"), best_of("autonomia_total_h")
        cols = [("name", "Modelo", "c1"), ("price", "Desde", ""), ("anc", "Cancelación", ""), ("bat1", "Por auricular", ""),
                ("bat2", "Con estuche", ""), ("bt", "Bluetooth", ""), ("ip", "Resistencia", ""), ("tipo", "Tipo", "")]
    rows = ""
    for p in prods:
        c = comp(p)
        imgs, real = images(p)
        pm = pmin(p)
        first = (f'<th class="c1" scope="row"><a class="m" href="{esc(p["slug"])}.html"><img alt="" loading="lazy" src="{esc(imgs[0])}"'
                 f'{" referrerpolicy=\"no-referrer\"" if real else ""}><span>{esc(p["nombre"])}<small>{esc(p.get("categoria", ""))}</small></span></a></th>')
        pc = cell(money(pm, cur, lang) if pm else "Ver precio", best=(pm is not None and pm == best_price))
        if tv:
            rows += (f'<tr data-cat="{esc(p.get("categoria", ""))}" data-name="{esc(p["nombre"].lower())}" data-price="{pm if pm else ""}" '
                     f'data-tipo="{esc(p.get("categoria", ""))}" data-pulg="{c.get("pulgadas") or ""}" data-hz="{c.get("hz") or ""}" '
                     f'data-hdmi="{c.get("hdmi_21") if c.get("hdmi_21") is not None else ""}">' + first + pc + cell(p.get("categoria"))
                     + cell(f'{c["pulgadas"]:g}″' if c.get("pulgadas") else None) + cell(c.get("panel"))
                     + cell(f'{c["hz"]:g} Hz' if c.get("hz") else None) + cell(c.get("hdr")) + cell(c.get("smart_tv"))
                     + cell(f'{c["hdmi_21"]:g}' if c.get("hdmi_21") is not None else None) + "</tr>")
        elif pcs:
            ram = None
            if c.get("ram_gb") and c.get("almacenamiento_gb"):
                ram = f'{c["ram_gb"]:g} GB / {c["almacenamiento_gb"]:g} GB'
            elif c.get("ram_gb"):
                ram = f'{c["ram_gb"]:g} GB'
            pe = c.get("peso_g")
            pant = (f'{num(c["pantalla_pulgadas"], lang)}″' + (f' · {esc(c["panel"])}' if c.get("panel") else "")) if c.get("pantalla_pulgadas") else None
            rows += (f'<tr data-cat="{esc(p.get("categoria", ""))}" data-name="{esc(p["nombre"].lower())}" data-price="{pm if pm else ""}" '
                     f'data-tipo="{esc(p.get("categoria", ""))}" data-ram="{c.get("ram_gb") or ""}" data-pant="{c.get("pantalla_pulgadas") or ""}" '
                     f'data-peso="{pe or ""}" data-bat="{c.get("bateria_wh") or ""}">' + first + pc + cell(p.get("categoria")) + cell(c.get("procesador"))
                     + cell(c.get("grafica")) + cell(ram) + cell(pant)
                     + cell((f'{pe/1000:.2f} kg'.replace(".", ",")) if pe else None) + cell(f'{c["bateria_wh"]:g} Wh' if c.get("bateria_wh") else None) + "</tr>")
        elif audio:
            au, po, pe = c.get("autonomia_h"), c.get("potencia_w"), c.get("peso_g")
            rows += (f'<tr data-cat="{esc(p.get("categoria", ""))}" data-name="{esc(p["nombre"].lower())}" data-price="{pm if pm else ""}" '
                     f'data-tipo="{esc(p.get("categoria", ""))}" data-aut="{au or ""}" data-anc="{1 if c.get("anc") == "Sí" else 0}" data-pot="{po or ""}" '
                     f'data-ip="{ip_num(c.get("resistencia"))}" data-peso="{pe or ""}">' + first + pc + cell(p.get("categoria")) + cell(c.get("conectividad"))
                     + cell(horas(au) if au else None, bool(au and au == ab["autonomia_h"])) + cell(c.get("anc") if c.get("anc") not in (None, "–") else None)
                     + cell(f'{po:g} W' if po else None, bool(po and po == ab["potencia_w"])) + cell(c.get("canales")) + cell(c.get("resistencia"))
                     + cell((f'{pe/1000:.1f} kg'.replace(".", ",") if pe >= 2000 else f'{pe:g} g') if pe else None) + "</tr>")
        elif phones:
            pant = f'{num(c["pantalla_pulgadas"], lang)}″' + (f' · {c["hz"]:g} Hz' if c.get("hz") else "") if c.get("pantalla_pulgadas") else None
            ram = None
            if c.get("ram_gb") and c.get("almacenamiento_gb"):
                ram = f'{c["ram_gb"]:g} / {c["almacenamiento_gb"]:g} GB'
            elif c.get("ram_gb"):
                ram = f'{c["ram_gb"]:g} GB RAM'
            elif c.get("almacenamiento_gb"):
                ram = f'{c["almacenamiento_gb"]:g} GB'
            rows += (f'<tr data-cat="{esc(p.get("categoria", ""))}" data-name="{esc(p["nombre"].lower())}" data-price="{pm if pm else ""}" '
                     f'data-pant="{c.get("pantalla_pulgadas") or ""}" data-ram="{c.get("ram_gb") or ""}" data-bat="{c.get("bateria_mah") or ""}" '
                     f'data-carga="{c.get("carga_w") or ""}" data-cam="{c.get("camara_mp") or ""}" data-upd="{c.get("actualizaciones_anos") or ""}">'
                     + first + pc + cell(pant) + cell(c.get("procesador")) + cell(ram)
                     + cell(f'{miles(c["bateria_mah"])} mAh' if c.get("bateria_mah") else None, bool(c.get("bateria_mah") and c["bateria_mah"] == bb["bateria_mah"]))
                     + cell(f'{c["carga_w"]:g} W' if c.get("carga_w") else None, bool(c.get("carga_w") and c["carga_w"] == bb["carga_w"]))
                     + cell(f'{c["camara_mp"]:g} MP' if c.get("camara_mp") else None, bool(c.get("camara_mp") and c["camara_mp"] == bb["camara_mp"]))
                     + cell(f'{c["actualizaciones_anos"]:g} años' if c.get("actualizaciones_anos") else None,
                            bool(c.get("actualizaciones_anos") and c["actualizaciones_anos"] == bb["actualizaciones_anos"]))
                     + "</tr>")
        else:
            b1, b2 = c.get("autonomia_auricular_h"), c.get("autonomia_total_h")
            rows += (f'<tr data-cat="{esc(p.get("categoria", ""))}" data-anc="{1 if c.get("anc") == "Sí" else 0}" data-name="{esc(p["nombre"].lower())}" '
                     f'data-price="{pm if pm else ""}" data-bat1="{b1 or ""}" data-bat2="{b2 or ""}" data-bt="{esc(c.get("bluetooth") or "")}" '
                     f'data-ip="{ip_num(c.get("resistencia"))}" data-tipo="{esc(c.get("tipo", ""))}">' + first + pc + cell(c.get("anc"))
                     + cell(horas(b1) if b1 else None, best=bool(b1 and b1 == b1m))
                     + cell(horas(b2) if b2 else None, best=bool(b2 and b2 == b2m))
                     + cell(c.get("bluetooth")) + cell(c.get("resistencia")) + cell(c.get("tipo")) + "</tr>")
    nosort = {"cpu", "conn", "can", "gpu", "panel", "hdr", "smart"}
    thead = "".join(
        f'<th scope="col"{" class=c1" if cl else ""}>' + (t if k in nosort else f'<button type="button" data-k="{k}">{t}</button>') + "</th>"
        if k in nosort else f'<th scope="col" aria-sort="none"{" class=c1" if cl else ""}><button type="button" data-k="{k}">{t}</button></th>'
        for k, t, cl in cols)
    if tv:
        intro = ("Precio, tamaño, tipo de panel, frecuencia, HDR, sistema y puertos HDMI 2.1 en una sola tabla. Pulsa el título de una columna para ordenar. "
                 "Los mejores valores no se marcan: un OLED y un LED básico no se compran con el mismo criterio.")
        tog = ""
        fine = ("Datos de las fichas del fabricante, de las tiendas y de los análisis enlazados en cada modelo. Cada precio corresponde al tamaño indicado; "
                "otros tamaños del mismo modelo cuestan distinto. La frecuencia es la nativa del panel según la ficha. Los precios son el más bajo encontrado "
                "entre las tiendas consultadas y pueden cambiar.")
        desc = "Tabla para comparar precio, tamaño, panel, frecuencia, HDR y conexiones de cada televisor."
    elif pcs:
        intro = ("Precio, procesador, gráfica, memoria, pantalla, peso y batería en una sola tabla. Pulsa el título de una columna para ordenar. "
                 "Los mejores valores de cada columna no se marcan: cada tipo de ordenador tiene un uso distinto.")
        tog = ""
        fine = ("Datos de las fichas del fabricante, de las tiendas y de los análisis enlazados en cada modelo. Cada precio corresponde a una configuración concreta "
                "(procesador, memoria y disco indicados en la ficha); otras versiones del mismo modelo cuestan distinto. Los precios son el más bajo encontrado "
                "entre las tiendas consultadas y pueden cambiar.")
        desc = "Tabla para comparar precio, procesador, gráfica, memoria, pantalla, peso y batería de cada ordenador."
    elif audio:
        intro = ("Precio, conectividad, autonomía, cancelación de ruido, potencia y canales en una sola tabla. Pulsa el título de una columna para ordenar. "
                 "En verde, el mejor valor de cada columna.")
        tog = ""
        fine = ("Datos de las fichas del fabricante, de las tiendas y de los análisis enlazados en cada modelo. La autonomía y la potencia son las que declara "
                "el fabricante y no son comparables entre auriculares, altavoces y barras: úsalas dentro de cada tipo. Los precios son el más bajo "
                "encontrado entre las tiendas consultadas y pueden cambiar.")
        desc = "Tabla para comparar precio, autonomía, cancelación de ruido, potencia y conectividad de cada equipo de audio."
    elif phones:
        intro = ("Precio, pantalla, procesador, memoria, batería, carga, cámara y años de actualizaciones en una sola tabla. "
                 "Pulsa el título de una columna para ordenar. En verde, el mejor valor de cada columna.")
        tog = ""
        fine = ("Datos de las fichas del fabricante, de las tiendas y de los análisis enlazados en cada modelo. La memoria es la de la versión a la que "
                "corresponde el precio; otras versiones cuestan distinto. La cámara es la del sensor principal. Los precios son el más bajo encontrado "
                "entre las tiendas consultadas y pueden cambiar.")
        desc = "Tabla para comparar precio, pantalla, batería, carga, cámara y actualizaciones de cada móvil."
    else:
        intro = ("Precio, cancelación de ruido, autonomía y conectividad en una sola tabla. Pulsa el título de una columna para ordenar. "
                 "En verde, el mejor valor de cada columna.")
        tog = '<label class="tog"><input type="checkbox" id="onlyanc"> Solo con cancelación de ruido</label>'
        fine = ("Datos de las fichas del fabricante, de las tiendas y de los análisis enlazados en cada modelo. "
                "La autonomía varía según el fabricante mida con o sin cancelación de ruido y con qué volumen: consulta la ficha de cada modelo. "
                "Los precios son el más bajo encontrado entre las tiendas consultadas y pueden cambiar.")
        desc = "Tabla para comparar precio, cancelación de ruido, autonomía, Bluetooth y resistencia de cada modelo."
    h = head(f"Comparativa de {len(prods)} {cfg['plural']} | {site['nombre']}", desc, site)
    h += top(site, False) + site_header(site, "comparativa", sec=sec)
    h += (f'<main><section class="band"><div class="wrap"><div class="chead"><h1>Comparativa de {len(prods)} {cfg["plural"]}</h1><p>{intro}</p></div></div></section>'
          f'<div class="wrap"><div class="tools">{cat_chips(prods)}{tog}<span class="count" id="count" aria-live="polite"></span></div>'
          f'<div class="tw"><table class="ct" id="ct"><thead><tr>{thead}</tr></thead><tbody>{rows}</tbody></table></div>'
          f'<p class="fine" style="padding-bottom:48px;max-width:70ch">{fine}</p></div></main>')
    h += footer(site)
    h += f'<script>{SCRIPT_COMPARE.replace("__FB__", json.dumps(FALLBACK))}</script></body></html>'
    return h


def index_page(site, prods, sec="Auriculares"):
    lang, cur = site.get("idioma", "es"), site.get("moneda", "EUR")
    cfg = sec_cfg(sec)
    phones = sec == "Móviles"
    audio = sec == "Audio"
    pcs = sec == "Ordenadores"
    tv = sec == "Televisores"
    n = len(prods)
    fechas = sorted(p["fecha_precio"] for p in prods if p.get("fecha_precio"))
    tiles = ""
    for p in prods:
        imgs, real = images(p)
        c = comp(p)
        pm = pmin(p)
        tags = ""
        batv = c.get("bateria_mah") if phones else (c.get("autonomia_h") if audio else (c.get("bateria_wh") if pcs else (c.get("pulgadas") if tv else c.get("autonomia_total_h"))))
        if tv:
            tags += f'<span class="tag">{esc(p.get("categoria", ""))}</span>'
            if c.get("pulgadas"):
                tags += f'<span class="tag">{c["pulgadas"]:g}″</span>'
            if c.get("hz"):
                tags += f'<span class="tag">{c["hz"]:g} Hz</span>'
            if c.get("smart_tv"):
                tags += f'<span class="tag">{esc(c["smart_tv"])}</span>'
        elif pcs:
            tags += f'<span class="tag">{esc(p.get("categoria", ""))}</span>'
            if c.get("gpu_dedicada") == "Sí" and c.get("grafica"):
                tags += f'<span class="tag">{esc(c["grafica"])}</span>'
            if c.get("ram_gb") and c.get("almacenamiento_gb"):
                tags += f'<span class="tag">{c["ram_gb"]:g} / {c["almacenamiento_gb"]:g} GB</span>'
            if c.get("pantalla_pulgadas"):
                tags += f'<span class="tag">{num(c["pantalla_pulgadas"], lang)}″</span>'
        elif audio:
            tags += f'<span class="tag">{esc(p.get("categoria", ""))}</span>'
            if c.get("anc") == "Sí":
                tags += '<span class="tag">Con cancelación</span>'
            if c.get("autonomia_h"):
                tags += f'<span class="tag">{horas(c["autonomia_h"])}</span>'
            if c.get("canales"):
                tags += f'<span class="tag">{esc(c["canales"])}</span>'
        elif phones:
            if c.get("pantalla_pulgadas"):
                tags += f'<span class="tag">{num(c["pantalla_pulgadas"], lang)}″{" · " + format(c["hz"], "g") + " Hz" if c.get("hz") else ""}</span>'
            if c.get("ram_gb") and c.get("almacenamiento_gb"):
                tags += f'<span class="tag">{c["ram_gb"]:g} / {c["almacenamiento_gb"]:g} GB</span>'
            if c.get("bateria_mah"):
                tags += f'<span class="tag">{c["bateria_mah"]:,.0f} mAh</span>'.replace(",", ".")
        elif c.get("anc"):
            tags += f'<span class="tag">{"Con cancelación" if c["anc"] == "Sí" else "Sin cancelación"}</span>'
        if not phones and not audio and not pcs and not tv and c.get("autonomia_total_h"):
            tags += f'<span class="tag">{horas(c["autonomia_total_h"])} con estuche</span>'
        if not phones and not audio and not pcs and not tv and c.get("tipo") == "Open-ear":
            tags += '<span class="tag">Open-ear</span>'
        q = " ".join([p["nombre"], p.get("marca", ""), p.get("categoria", "")] + p.get("etiquetas", [])).lower()
        no = len(offers(p))
        tiles += (f'<a class="tile" href="{esc(p["slug"])}.html" data-cat="{esc(p.get("categoria", ""))}" data-name="{esc(p["nombre"].lower())}" '
                  f'data-price="{pm if pm else ""}" data-bat="{batv or ""}" data-q="{esc(q)}">'
                  f'<div class="ph"><img alt="{esc(p["nombre"])}" loading="lazy" src="{esc(imgs[0])}"{" referrerpolicy=\"no-referrer\"" if real else ""}></div>'
                  f'<div><span class="kick">{esc(p.get("marca", ""))} · {esc(p.get("categoria", ""))}</span><h3>{esc(p["nombre"])}</h3>'
                  f'<p class="gancho">{esc(p.get("gancho", ""))}</p></div><div class="tags">{tags}</div>'
                  f'<div class="meta"><span class="tp">{price_label(p, cur, lang)}</span>'
                  f'<span class="fine">{no} {"tienda" if no == 1 else "tiendas"}</span></div></a>')
    pk = "".join(f'<a class="pick" href="{esc(p["slug"])}.html"><span class="pl">{esc(lab)}</span><strong>{esc(p["nombre"])}</strong>'
                 f'<span class="pv">{esc(val)}</span></a>' for lab, p, val in picks(prods, cur, lang))
    note = ('Calculados con precio y ficha técnica de cada televisor. Cada precio corresponde al tamaño indicado en la ficha.'
            if tv else 'Calculados con precio y ficha técnica de cada ordenador. Cada precio corresponde a una configuración concreta.'
            if pcs else 'Calculados con precio y ficha técnica de cada equipo. Autonomía y potencia son las que declara el fabricante y no se pueden comparar entre tipos.'
            if audio else 'Calculados con precio y ficha técnica de cada modelo. Los datos de batería y carga son los de la ficha y no equivalen a la duración real.'
            if phones else 'Calculados con precio y ficha técnica de cada modelo. La autonomía es la que indica la ficha, y suele bajar con la cancelación de ruido activada.')
    picks_html = (f'<aside class="picks" aria-label="Atajos"><h2>Atajos según los datos</h2>{pk}<p class="fine">{note}</p></aside>') if pk else ""
    rango = (f'comprobados entre el {fecha_es(fechas[0])} y el {fecha_es(fechas[-1])}' if fechas and fechas[0] != fechas[-1]
             else (f'comprobados el {fecha_es(fechas[0])}' if fechas else "orientativos"))
    cats = len({p.get("categoria") for p in prods})
    method = ('<section class="method" id="metodo"><div class="wrap"><h2>Cómo elaboramos esta guía</h2><div class="cols">'
              '<div><h3>De dónde sale cada dato</h3><p>De las fichas de fabricantes y tiendas y de análisis publicados por medios especializados. '
              'Cada modelo enlaza sus fuentes al final de la página.</p></div>'
              f'<div><h3>Cómo tratamos los precios</h3><p>Precios de tiendas españolas, {esc(rango)}. Son orientativos y cambian a menudo. '
              'Ordenamos las tiendas por precio, nunca por comisión.</p></div>'
              '<div><h3>Qué no hacemos</h3><p>No hemos probado estos modelos, así que no ponemos notas propias ni opiniones inventadas. '
              'Resumimos lo que dicen las fuentes.</p></div>'
              '<div><h3>Enlaces de afiliado</h3><p>Si compras desde un enlace de esta web podemos recibir una comisión, sin coste extra para ti. '
              'No cambia el orden ni lo que contamos.</p></div></div></div></section>')
    titular = cfg["titular"].format(n=n)
    h = head(f"{titular} | {site['nombre']}", (f'{sec}: ' + cfg["subtitulo"]) if not cfg["subtitulo"].startswith(sec) else cfg["subtitulo"], site)
    h += top(site, any(p.get("ejemplo") for p in prods)) + site_header(site, cfg["slug"], sec=sec)
    h += (f'<main><section class="band"><div class="wrap"><div class="hero-home"><div><h1>{esc(titular)}</h1>'
          f'<p class="sub">{esc(cfg["subtitulo"])}</p>'
          f'<p class="meta">{n} modelos · {cats} categorías · precios {esc(rango)}</p>'
          f'<div class="cta-row"><a class="btn" href="comparativa-{cfg["slug"]}.html">Ver la comparativa</a>'
          '<a class="btn line" href="#modelos">Ir a los modelos</a></div></div>' + picks_html + '</div></div></section>'
          + ticker(prods) + '<div class="wrap"><div class="tools" id="modelos">' + cat_chips(prods) +
          '<label class="field">Buscar <input type="search" id="q" placeholder="Modelo o marca" autocomplete="off"></label>'
          '<label class="field">Ordenar <select id="sort"><option value="categoria">Por categoría</option>'
          f'<option value="precio-asc">Precio: de menor a mayor</option><option value="precio-desc">Precio: de mayor a menor</option>'
          f'<option value="autonomia">{cfg["sort"]}</option><option value="nombre">Nombre</option></select></label>'
          '<span class="count" id="count" aria-live="polite"></span></div>'
          f'<div class="grid" id="grid">{tiles}</div>'
          '<p class="empty" id="empty" hidden>Ningún modelo coincide con la búsqueda. Prueba con otra marca o quita el filtro.</p></div></main>')
    h += legal_ads.slot(site, "guia") + method + footer(site)
    h += f'<script>{SCRIPT_HOME.replace("__FB__", json.dumps(FALLBACK))}</script></body></html>'
    return h



def ticker(prods):
    brands = []
    for p in prods:
        m = p.get("marca")
        if m and m not in brands:
            brands.append(m)
    if not brands:
        return ""
    inner = "".join(f"<span>{esc(b)}</span>" for b in brands)
    return f'<div class="ticker" aria-hidden="true"><div>{inner}{inner}</div></div>'


def hub_page(site, prods):
    lang, cur = site.get("idioma", "es"), site.get("moneda", "EUR")
    panels, fdata = "", []
    for name, cfg in SECCIONES.items():
        ps = [p for p in prods if sec_of(p) == name]
        if not ps:
            continue
        priced = [pmin(p) for p in ps if pmin(p)]
        order = sorted(ps, key=lambda p: (-(len(p.get("imagenes") or [])), pmin(p) or 1e9))[:15]

        def fig(p):
            return (f'<figure><img alt="" loading="lazy" src="{esc(images(p)[0][0])}"'
                    f'{" referrerpolicy=\"no-referrer\"" if images(p)[1] else ""}></figure>')
        cols = ""
        for k in range(3):
            grp = order[k::3]
            one = "".join(fig(p) for p in grp)
            cols += f'<div class="col"><div class="set">{one}</div><div class="set" aria-hidden="true">{one}</div></div>'
        figs = cols
        pk = "".join(f'<li><span>{esc(lab)}</span><b>{esc(pp["nombre"])} · {esc(val)}</b></li>' for lab, pp, val in picks(ps, cur, lang)[:3])
        panels += (f'<section class="panel" data-sec="{cfg["slug"]}"><div class="wrap panel-in"><div><h2>{esc(name)}</h2>'
                   f'<p class="pmeta">{len(ps)} modelos · desde {money(min(priced), cur, lang) if priced else "–"}</p><ul>{pk}</ul>'
                   f'<div class="cta-row"><a class="btn" href="{cfg["slug"]}.html">Ver la guía</a>'
                   f'<a class="btn line" href="comparativa-{cfg["slug"]}.html">Comparativa</a></div></div>'
                   f'<div class="collage">{figs}</div></div></section>')
        for p in ps:
            if pmin(p):
                fdata.append({"n": p["nombre"], "s": cfg["slug"], "p": round(pmin(p)), "u": f'{p["slug"]}.html',
                              "i": images(p)[0][0] if images(p)[1] else "", "c": p.get("categoria", ""), "h": f'{cfg["slug"]}.html'})
    hi = max([d["p"] for d in fdata] or [100])
    top_v = int(-(-hi // 50) * 50)
    segs = '<button type="button" aria-pressed="true" data-s="">Todo</button>' + "".join(
        f'<button type="button" aria-pressed="false" data-s="{c["slug"]}">{esc(n)}</button>' for n, c in SECCIONES.items()
        if any(sec_of(p) == n for p in prods))
    finder = ('<div class="finder" id="buscador"><h2>Dime tu presupuesto</h2>'
              f'<div class="seg" id="fseg" role="group" aria-label="Tipo de producto">{segs}</div>'
              f'<div class="amt"><span>Hasta</span><output id="fmax">300 €</output></div>'
              f'<input id="frng" type="range" min="20" max="{top_v}" step="10" value="300" aria-label="Presupuesto máximo en euros">'
              '<ol id="flist" aria-live="polite"></ol>'
              '<div class="foot"><span id="fcnt"></span><label>Ordenar <select id="ford"><option value="desc">Mayor precio primero</option>'
              '<option value="asc">Menor precio primero</option></select></label><a id="fmore" href="#secciones">Ver las guías</a></div></div>')
    method = ('<section class="method" id="metodo"><div class="wrap"><h2>Cómo elaboramos estas guías</h2><div class="cols">'
              '<div><h3>De dónde sale cada dato</h3><p>De las fichas de fabricantes y tiendas y de análisis publicados por medios especializados. '
              'Cada modelo enlaza sus fuentes al final de la página.</p></div>'
              '<div><h3>Cómo tratamos los precios</h3><p>Precios de tiendas españolas comprobados en las fechas que indica cada ficha. Son orientativos y cambian a menudo. '
              'Ordenamos las tiendas por precio, nunca por comisión.</p></div>'
              '<div><h3>Qué no hacemos</h3><p>No hemos probado estos modelos, así que no ponemos notas propias ni opiniones inventadas. '
              'Resumimos lo que dicen las fuentes.</p></div>'
              '<div><h3>Enlaces de afiliado</h3><p>Si compras desde un enlace de esta web podemos recibir una comisión, sin coste extra para ti. '
              'No cambia el orden ni lo que contamos.</p></div></div></div></section>')
    h = head(f"{site['nombre']} | {site.get('titular', '')}", site.get("subtitulo", ""), site)
    h += top(site, False) + site_header(site, "")
    h += (f'<main><section class="hub-hero"><div class="wrap"><div><h1>{esc(site.get("titular", ""))}</h1>'
          f'<p class="sub">{esc(site.get("subtitulo", ""))}</p></div>{finder}</div></section>'
          + ticker(prods) + f'<div id="secciones">{panels}</div></main>')
    h += method + footer(site)
    h += f'<script type="application/json" id="fdata">{json.dumps(fdata, ensure_ascii=False).replace("</", "<\\/")}</script>'
    h += f'<script>{SCRIPT_FINDER.replace("__FB__", json.dumps(FALLBACK))}</script></body></html>'
    return h


def promo(p, site):
    lang, cur = site.get("idioma", "es"), site.get("moneda", "EUR")
    offs = offers(p)
    name = p["nombre"]
    price = money(offs[0].get("precio"), cur, lang)
    if price and len(offs) > 1:
        price_line = f"Compara {len(offs)} tiendas, desde {price}. Enlace en la bio."
    elif price:
        price_line = f"Precio orientativo: {price}. Enlace en la bio."
    else:
        price_line = "Mira el precio actualizado en el enlace de la bio."
    pros = p.get("pros", [])[:3]
    ideal = (p.get("ideal_para") or ["quien busca algo así"])[0]
    tags = " ".join("#" + re.sub(r"\W", "", t) for t in p.get("etiquetas", []))
    cierre = f"Lo encuentras desde {price} aproximadamente" if price else "Mira el precio actualizado"
    lines = [f"# Material de promoción: {name}", "",
             "## Ganchos para los primeros 3 segundos",
             f"1. {p.get('gancho', name)}",
             f"2. Antes de comprar {name}, mira esto.",
             f"3. Si eres {ideal.lower()}, esto te interesa.",
             f"4. Lo bueno y lo malo de {name}, sin rodeos.", "",
             "## Texto para la publicación (Instagram / TikTok)",
             f"{p.get('gancho', name)}", "",
             *[f"✔ {x}" for x in pros], "",
             price_line,
             "Incluye enlace de afiliado.", "", tags, "",
             "## Guion de vídeo de 30 segundos",
             f"- 0-3 s · Gancho: \"{p.get('gancho', name)}\" (muestra el producto en pantalla).",
             f"- 3-10 s · Problema: qué le pasa a {ideal.lower()} sin este producto.",
             "- 10-24 s · Demostración: enseña en uso estas tres ventajas: " + "; ".join(pros) + ".",
             f"- 24-28 s · Honestidad: \"Ojo, {(p.get('contras') or ['no es perfecto'])[0].lower()}\".",
             f"- 28-30 s · Cierre: \"{cierre}, enlace en mi perfil. Es un enlace de afiliado.\"", "",
             "## Consejos",
             "- Muestra el producto real o fotos propias; los vídeos con uso real convierten mejor.",
             "- Responde en comentarios con el enlace de la página, no con promesas de resultados.",
             "- Menciona siempre que el enlace es de afiliado (obligatorio en España y la UE y en EE. UU.).", ""]
    return "\n".join(lines)


SITE_CFG = {}
TODOS = []


def themed(html, slug):
    html = html.replace("<body>", f'<body data-sec="{slug}">', 1)
    band = otros_proyectos.html(SITE_CFG)
    if band:
        i = html.find("<footer")
        html = html[:i] + band + html[i:] if i != -1 else html.replace("</body>", band + "</body>", 1)
    extra = legal_ads.banner_html(SITE_CFG)
    if legal_ads.banner_on(SITE_CFG) or legal_ads.ads_on(SITE_CFG):
        extra += f"<script>{legal_ads.script(SITE_CFG)}</script>"
    extra += estadisticas_html(SITE_CFG)
    if "</header>" in html:
        html = html.replace("</header>", "</header>" + extras_web.barra_html(), 1)
        html = html.replace("</head>", extras_web.CSS + "</head>", 1)
        extra += extras_web.labels_html() + extras_web.JS
    html = html.replace(' loading="lazy"', ' loading="lazy" decoding="async"').replace('<img id="main"', '<img id="main" fetchpriority="high"')
    return html.replace("</body>", f"{extra}<script>{SCRIPT_MOTION}</script></body>", 1)


def estadisticas_html(site):
    """Visitas y clics hacia tiendas con GoatCounter (gratis, sin cookies). Solo si sitio.goatcounter tiene el código."""
    cod = (site.get("goatcounter") or "").strip()
    if not cod and (BASE / "goatcounter.txt").exists():
        cod = (BASE / "goatcounter.txt").read_text(encoding="utf-8").strip()
    if not cod or "TU-" in cod:
        return ""
    return ('<script data-goatcounter="https://%s.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'
            '<script>document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a[rel~=sponsored]");'
            'if(!a||!window.goatcounter||!goatcounter.count)return;var h="";try{h=new URL(a.href).hostname.replace(/^www\\./,"")}catch(x){}'
            'goatcounter.count({path:"ir/"+h,title:"Clic a "+h+" desde "+location.pathname,event:true})},true)</script>' % cod)


def pagina_simple(site, titulo, desc, cuerpo):
    return (head(f"{titulo} · {site.get('nombre', '')}", desc, site) + top(site, False) + site_header(site)
            + f'<main><section class="sec"><div class="wrap"><div class="prose">{cuerpo}</div></div></section></main>' + footer(site) + "</body></html>")


def seo_final(site):
    """Con sitio.url_base definido: canonical, og:url, sitemap.xml y robots.txt. Sin él, no hace nada."""
    base = (site.get("url_base") or "").strip().rstrip("/")
    if not base or "tudominio" in base:
        return
    urls = []
    for f in sorted(OUT.glob("*.html")):
        h = f.read_text(encoding="utf-8")
        url = base + "/" + ("" if f.name == "index.html" else f.name)
        if "rel=\"canonical\"" not in h:
            h = h.replace("</head>", f'<link rel="canonical" href="{url}"><meta property="og:url" content="{url}"></head>', 1)
            f.write_text(h, encoding="utf-8")
        if 'name="robots" content="noindex' not in h:
            urls.append(url)
    hoy = datetime.now().date().isoformat()
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                     + "".join(f"<url><loc>{u}</loc><lastmod>{hoy}</lastmod></url>" for u in urls) + "</urlset>", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n", encoding="utf-8")


def actualizar_historial(todos_cfg, publicados):
    """registro/historial.json: fecha de alta y de baja de cada ficha. La primera vez, las existentes quedan como base (sin fecha de alta)."""
    f = BASE / "registro" / "historial.json"
    try:
        h = json.loads(f.read_text(encoding="utf-8"))
    except Exception:
        h = None
    hoy = datetime.now().date().isoformat()
    base = h is None
    h = h or {}
    pub = {p["slug"]: p for p in publicados}
    for slug, p in pub.items():
        e = h.setdefault(slug, {"alta": None if base else hoy})
        e.update(nombre=p["nombre"], seccion=sec_of(p), baja=None)
    for slug, e in h.items():
        if slug not in pub and not e.get("baja"):
            e["baja"] = hoy
    f.parent.mkdir(exist_ok=True)
    f.write_text(json.dumps(h, ensure_ascii=False, indent=0), encoding="utf-8")
    return h


def mapa_page(site, prods, hist=None):
    """Mapa del sitio: secciones -> tipos -> productos con su imagen. Se regenera con cada ejecución de los robots."""
    hoy = datetime.now().strftime("%d/%m/%Y")
    cuerpo, items, pos = "", [], 0
    for n, c in SECCIONES.items():
        ps = [p for p in prods if sec_of(p) == n]
        if not ps:
            continue
        orden = c.get("orden", [])
        tipos = {}
        for p in ps:
            tipos.setdefault(p.get("categoria") or "Otros", []).append(p)
        claves = [t for t in orden if t in tipos] + [t for t in tipos if t not in orden]
        cuerpo += (f'<section class="mp-sec" id="{c["slug"]}"><div class="mp-head"><h2><a href="{c["slug"]}.html">{esc(n)}</a></h2>'
                   f'<p>{len(ps)} productos en {len(claves)} líneas · <a href="comparativa-{c["slug"]}.html">Comparativa</a></p></div>')
        for t in claves:
            cuerpo += f'<h3>{esc(t)} <small>{len(tipos[t])}</small></h3><div class="mp-grid">'
            for p in sorted(tipos[t], key=lambda x: x["nombre"]):
                imgs = [i for i in (p.get("imagenes") or []) if isinstance(i, str) and i.startswith("http")]
                pr = [o["precio"] for o in offers(p) if isinstance(o.get("precio"), (int, float))]
                precio = f'<em>desde {min(pr):,.0f} €</em>'.replace(",", ".") if pr else ""
                img = (f'<img alt="{esc(p["nombre"])}" loading="lazy" referrerpolicy="no-referrer" src="{esc(imgs[0])}">' if imgs else '<span class="mp-noimg"></span>')
                cuerpo += f'<a class="mp-card" data-p="{min(pr) if pr else 0}" href="{esc(p["slug"])}.html" data-q="{esc((p["nombre"] + " " + (p.get("marca") or "")).lower())}">{img}<span>{esc(p["nombre"])}</span>{precio}</a>'
                pos += 1
                items.append({"@type": "ListItem", "position": pos, "url": f'{(site.get("url_base") or "").rstrip("/")}/{p["slug"]}.html', "name": p["nombre"]})
            cuerpo += "</div>"
        cuerpo += "</section>"

    hist = hist or {}
    def fdate(d):
        return datetime.fromisoformat(d).strftime("%d/%m/%Y")
    altas = sorted([(e["alta"], sl, e) for sl, e in hist.items() if e.get("alta") and not e.get("baja")], reverse=True)[:8]
    bajas = sorted([(e["baja"], sl, e) for sl, e in hist.items() if e.get("baja")], reverse=True)[:8]
    pubs = {p["slug"]: p for p in prods}
    try:
        tr = json.loads((BASE / "registro" / "trafico.json").read_text(encoding="utf-8"))
    except Exception:
        tr = None
    pop = []
    if tr:
        cuenta = {}
        for x in tr.get("hits", []):
            m = re.search(r"([^/]+)\.html$", str(x.get("path") or ""))
            if m and not x.get("event") and m.group(1) in pubs:
                cuenta[m.group(1)] = cuenta.get(m.group(1), 0) + (x.get("count") or 0)
        pop = sorted(cuenta.items(), key=lambda kv: -kv[1])[:8]
    def lista(filas, vacio):
        return "<ol>" + "".join(filas) + "</ol>" if filas else f'<p class="mp-vacio">{vacio}</p>'
    f_altas = [f'<li><a href="{esc(sl)}.html">{esc(e["nombre"])}</a> <small>{esc(e["seccion"])} · {fdate(d)}</small></li>' for d, sl, e in altas if sl in pubs]
    f_bajas = [f'<li>{esc(e["nombre"])} <small>{esc(e["seccion"])} · retirado el {fdate(d)}</small></li>' for d, sl, e in bajas]
    f_pop = [f'<li><a href="{esc(sl)}.html">{esc(pubs[sl]["nombre"])}</a> <small>{n} visitas</small></li>' for sl, n in pop]
    novedades = ('<div class="mp-nov">'
                 '<div><h2>Últimos añadidos</h2>' + lista(f_altas, "Aún no se ha añadido ninguno desde que empezó el registro.") + '</div>'
                 '<div><h2>Retirados</h2>' + lista(f_bajas, "No se ha retirado ninguno.") + '</div>'
                 '<div><h2>Más populares</h2>' + lista(f_pop, "Aparecerá cuando haya datos de visitas.") + '</div></div>')
    orden_sel = ('<label class="mp-ord">Ordenar por precio <select id="mp-o"><option value="">Por defecto</option>'
                 '<option value="desc">De más caro a más barato</option><option value="asc">De más barato a más caro</option></select></label>')
    css = ("<style>.mp-nov{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr))}.mp-nov>div{border:1px solid var(--line,#ccd3da);border-radius:10px;padding:14px;background:var(--card,#fff);min-width:0}"
           ".mp-nov h2{font-size:1.05rem;margin:0 0 8px}.mp-nov ol{margin:0;padding-left:1.2em;display:grid;gap:4px}.mp-nov small,.mp-vacio{opacity:.7}.mp-vacio{margin:0}.mp-ord{display:flex;gap:8px;align-items:center}"
           ".mp-ord select{padding:8px;border:1px solid var(--line,#ccd3da);border-radius:8px;font:inherit;background:var(--card,#fff);color:inherit}.mp-wrap{display:grid;gap:26px}.mp-top{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;justify-content:space-between}"
           ".mp-top input{flex:1 1 240px;min-width:0;padding:10px 12px;border:1px solid var(--line,#ccd3da);border-radius:8px;font:inherit;background:var(--card,#fff);color:inherit}"
           ".mp-head{display:flex;flex-wrap:wrap;gap:4px 16px;align-items:baseline;border-bottom:2px solid var(--line,#ccd3da);padding-bottom:6px}.mp-head h2{margin:0;font-size:1.5rem}.mp-head p{margin:0;opacity:.75}"
           ".mp-sec h3{margin:18px 0 8px;font-size:1rem}.mp-sec h3 small{opacity:.6;font-weight:400}"
           ".mp-grid{display:grid;gap:10px;grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}"
           ".mp-card{display:grid;gap:6px;grid-template-rows:auto 1fr auto;padding:10px;border:1px solid var(--line,#ccd3da);border-radius:10px;text-decoration:none;color:inherit;background:var(--card,#fff);min-width:0}"
           ".mp-card img,.mp-noimg{width:100%;aspect-ratio:1/1;object-fit:contain;background:#fff;border-radius:6px;display:block}.mp-noimg{background:var(--line,#e5e9ed)}"
           ".mp-card span{font-size:.86rem;line-height:1.3;overflow-wrap:anywhere}.mp-card em{font-style:normal;font-size:.8rem;opacity:.75}.mp-card:hover{border-color:currentColor}"
           ".mp-card[hidden]{display:none}</style>")
    js = ("<script>(function(){var i=document.getElementById('mp-q');if(!i)return;i.addEventListener('input',function(){var q=i.value.toLowerCase().trim();"
          "document.querySelectorAll('.mp-card').forEach(function(c){c.hidden=q&&c.dataset.q.indexOf(q)<0})});"
          "var o=document.getElementById('mp-o'),orig=[];document.querySelectorAll('.mp-grid').forEach(function(g){orig.push([g,[].slice.call(g.children)])});"
          "o.addEventListener('change',function(){orig.forEach(function(x){var a=x[1].slice();if(o.value)a.sort(function(p,q){return (o.value=='asc'?1:-1)*(p.dataset.p-q.dataset.p)});a.forEach(function(c){x[0].appendChild(c)})})})})()</script>")
    ld = json.dumps({"@context": "https://schema.org", "@type": "CollectionPage", "name": "Mapa del sitio",
                     "mainEntity": {"@type": "ItemList", "numberOfItems": len(items), "itemListElement": items}}, ensure_ascii=False).replace("</", "<\\/")
    top_ = (f'<div class="mp-top"><p style="margin:0">{pos} productos · actualizado el {hoy} con cada ejecución de los robots</p>'
            f'<input id="mp-q" type="search" placeholder="Buscar un producto o marca" aria-label="Buscar un producto o marca">{orden_sel}</div>')
    return (head(f"Mapa del sitio · {site.get('nombre', '')}", f"Todas las secciones y los {pos} productos de {site.get('nombre', '')}, ordenados por tipo y con su imagen.", site)
            + f'<script type="application/ld+json">{ld}</script>' + top(site, False) + site_header(site)
            + f'<main><section class="sec"><div class="wrap">{css}<h1>Mapa del sitio</h1><div class="mp-wrap">{novedades}{top_}{cuerpo}</div></div></section></main>'
            + footer(site) + js + "</body></html>")


def bajadas_page(site, prods, hp):
    bs = extras_web.bajadas(prods, hp, pmin, offers)
    dias = max((len(v) for v in hp.values()), default=0)
    filas = ""
    for p, antes, ahora, pct, motivo in bs[:60]:
        imgs = [i for i in (p.get("imagenes") or []) if isinstance(i, str) and i.startswith("http")]
        img = f'<img alt="{esc(p["nombre"])}" loading="lazy" referrerpolicy="no-referrer" src="{esc(imgs[0])}">' if imgs else '<span class="mp-noimg"></span>'
        filas += (f'<a class="mp-card" href="{esc(p["slug"])}.html">{img}<span>{esc(p["nombre"])}</span>'
                  f'<em>{money(antes, "EUR", "es")} → <b>{money(ahora, "EUR", "es")}</b> (−{pct:.0f} %)<br>{esc(motivo)}</em></a>')
    cuerpo = (f'<div class="mp-grid">{filas}</div>' if filas else
              '<p class="mp-vacio">Hoy no hay bajadas que contar. Cada día los robots comparan el precio más bajo de cada producto con el de la comprobación anterior; cuando uno baja, aparece aquí.</p>')
    nota = (f'<p>Se compara el precio más bajo de cada producto con el de la comprobación anterior (historial de {dias} días registrados), '
            'o con el precio anterior que indica la tienda. Los precios cambian: confirma siempre el final en la tienda.</p>')
    css = ("<style>.mp-grid{display:grid;gap:10px;grid-template-columns:repeat(auto-fill,minmax(190px,1fr))}.mp-card{display:grid;gap:6px;grid-template-rows:auto 1fr auto;padding:10px;border:1px solid rgba(128,138,150,.4);border-radius:10px;text-decoration:none;color:inherit;min-width:0}"
           ".mp-card img,.mp-noimg{width:100%;aspect-ratio:1/1;object-fit:contain;background:#fff;border-radius:6px;display:block}.mp-card em{font-style:normal;font-size:.85rem}.mp-vacio{opacity:.8}</style>")
    return (head(f"Bajadas de precio · {site.get('nombre', '')}", "Productos cuyo precio más bajo ha bajado desde la última comprobación.", site)
            + top(site, False) + site_header(site)
            + f'<main><section class="sec"><div class="wrap">{css}<h1>Bajadas de precio</h1>{nota}{cuerpo}</div></section></main>' + footer(site) + "</body></html>")


def comparador_page(site):
    return (head(f"Mi comparador · {site.get('nombre', '')}", "Compara lado a lado los productos que has guardado.", site, '<meta name="robots" content="noindex,follow">')
            + top(site, False) + site_header(site)
            + '<main><section class="sec"><div class="wrap"><h1>Mi comparador</h1><p>Los productos que guardas se quedan solo en tu navegador; no enviamos nada a ningún servidor.</p><div id="cmp"></div></div></section></main>'
            + footer(site) + "</body></html>")


METRICAS = {  # criterio de orden por sección: (campo de comparativa, texto del criterio, formato del dato)
    "Auriculares": ("autonomia_total_h", "mayor autonomía con estuche", "{:g} h con estuche"),
    "Móviles": ("bateria_mah", "mayor batería", "{:,.0f} mAh"),
    "Audio": ("potencia_w", "mayor potencia", "{:g} W"),
    "Ordenadores": ("ram_gb", "más memoria RAM", "{:g} GB de RAM"),
    "Televisores": ("pulgadas", "más pulgadas", "{:g} pulgadas"),
}
UMBRALES = [50, 75, 100, 150, 200, 250, 300, 400, 500, 600, 700, 800, 1000, 1200, 1500, 2000, 2500]


def _num(x):
    try:
        return float(x)
    except Exception:
        return None


def _slugify(t):
    import unicodedata
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def definir_guias(prods):
    """Guías generadas solo con los datos: tope de precio (con umbrales que dejan entre 4 y n-3 productos) y una por tipo con 4+ productos."""
    guias = []
    for n, c in SECCIONES.items():
        ps = [p for p in prods if sec_of(p) == n and pmin(p)]
        if len(ps) < 8:
            continue
        precios = sorted(pmin(p) for p in ps)
        ok = [t for t in UMBRALES if 4 <= sum(1 for x in precios if x <= t) <= len(ps) - 3]
        if len(ok) > 3:
            ok = [ok[0], ok[len(ok) // 2], ok[-1]]
        for t in ok:
            sel = [p for p in ps if pmin(p) <= t]
            guias.append({"archivo": f"mejores-{c['slug']}-menos-de-{t}-euros.html", "sec": n, "titulo": f"Mejores {c['plural']} por menos de {t} €",
                          "que": f"{c['plural']} con un precio mínimo de {t} € o menos", "prods": sel})
        tipos = {}
        for p in ps:
            tipos.setdefault(p.get("categoria") or "Otros", []).append(p)
        for t, sel in tipos.items():
            if len(sel) >= 4 and len(sel) < len(ps):
                guias.append({"archivo": f"mejores-{c['slug']}-{_slugify(t)}.html", "sec": n, "titulo": f"Mejores {c['plural']}: {t}",
                              "que": f"{c['plural']} de la línea «{t}»", "prods": sel})
    return guias


def guia_page(site, g, todas):
    n = g["sec"]
    campo, crit, fmt = METRICAS.get(n, (None, "menor precio", ""))
    def valor(p):
        return _num(comp(p).get(campo)) if campo else None
    orden = sorted(g["prods"], key=lambda p: (valor(p) is None, -(valor(p) or 0), pmin(p)))
    items, cards = [], ""
    for i, p in enumerate(orden, 1):
        imgs = [x for x in (p.get("imagenes") or []) if isinstance(x, str) and x.startswith("http")]
        img = f'<img alt="{esc(p["nombre"])}" loading="lazy" referrerpolicy="no-referrer" src="{esc(imgs[0])}">' if imgs else '<span class="mp-noimg"></span>'
        v = valor(p)
        dato = (fmt.format(v).replace(",", ".") if v is not None and fmt else "")
        cards += (f'<a class="mp-card" href="{esc(p["slug"])}.html"><b class="gn">{i}</b>{img}<span>{esc(p["nombre"])}</span>'
                  f'<em>desde {money(pmin(p), "EUR", "es")}{" · " + esc(dato) if dato else ""}</em></a>')
        items.append({"@type": "ListItem", "position": i, "url": f'{(site.get("url_base") or "").rstrip("/")}/{p["slug"]}.html', "name": p["nombre"]})
    otras = "".join(f'<li><a href="{esc(x["archivo"])}">{esc(x["titulo"])}</a></li>' for x in todas if x["sec"] == n and x is not g)
    intro = (f'<p>{len(orden)} {esc(g["que"])}, ordenados por <b>{esc(crit)}</b> (y, a igualdad, por precio). '
             'No hemos probado estos productos: el orden sale de los datos de las fichas técnicas, no de una nota nuestra, y los precios cambian, '
             'así que confírmalos en la tienda. Cada ficha enlaza sus fuentes.</p>')
    css = ("<style>.mp-grid{display:grid;gap:10px;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));margin:16px 0}.mp-card{position:relative;display:grid;gap:6px;grid-template-rows:auto 1fr auto;padding:10px;border:1px solid rgba(128,138,150,.4);border-radius:10px;text-decoration:none;color:inherit;min-width:0}"
           ".mp-card img,.mp-noimg{width:100%;aspect-ratio:1/1;object-fit:contain;background:#fff;border-radius:6px;display:block}.mp-card em{font-style:normal;font-size:.85rem;opacity:.8}"
           ".gn{position:absolute;top:8px;left:8px;background:#0e1b2e;color:#fff;border-radius:99px;min-width:24px;height:24px;display:grid;place-items:center;font-size:.8rem}.otras{display:grid;gap:6px;padding-left:1.2em}</style>")
    ld = json.dumps({"@context": "https://schema.org", "@type": "ItemList", "name": g["titulo"], "numberOfItems": len(items), "itemListElement": items},
                    ensure_ascii=False).replace("</", "<\\/")
    desc = f'{len(orden)} {g["que"]}, ordenados por {crit}. Con precio, ficha y fuentes de cada uno.'
    return (head(f"{g['titulo']} | {site['nombre']}", desc, site, f'<script type="application/ld+json">{ld}</script>') + top(site, False) + site_header(site)
            + f'<main><section class="sec"><div class="wrap">{css}<h1>{esc(g["titulo"])}</h1>{intro}<div class="mp-grid">{cards}</div>'
            + (f'<h2>Otras guías de {esc(n.lower())}</h2><ul class="otras">{otras}</ul>' if otras else "")
            + f'<p><a href="guias.html">Todas las guías</a></p></div></section></main>' + footer(site) + "</body></html>")


def guias_indice(site, todas):
    cuerpo = ""
    for n in SECCIONES:
        gs = [g for g in todas if g["sec"] == n]
        if gs:
            cuerpo += f'<h2>{esc(n)}</h2><ul class="otras">' + "".join(f'<li><a href="{esc(g["archivo"])}">{esc(g["titulo"])}</a> <small>({len(g["prods"])})</small></li>' for g in gs) + "</ul>"
    return (head(f"Guías por presupuesto y tipo | {site['nombre']}", "Guías de compra por tope de precio y por tipo de producto, generadas con los datos de las fichas.", site)
            + top(site, False) + site_header(site)
            + f'<main><section class="sec"><div class="wrap"><style>.otras{{display:grid;gap:6px;padding-left:1.2em}}</style><h1>Guías por presupuesto y tipo</h1>'
              f'<p>Listas de productos ordenadas con un criterio que se explica en cada una. No hemos probado los productos.</p>{cuerpo}</div></section></main>'
            + footer(site) + "</body></html>")


def main():
    cfg = json.loads(DATA.read_text(encoding="utf-8"))
    global SITE_CFG, TODOS
    SITE_CFG = cfg["sitio"]
    todos = [p for p in cfg["productos"] if p.get("estado") != "borrador" and p.get("activo") is not False]
    for p in todos:
        if p.get("estado") == "automatica":
            textos_auto.completar(p, todos)
    TODOS = todos
    site, prods = cfg["sitio"], ordered_products(cfg["sitio"], todos)
    for p in cfg["productos"]:  # una ficha retirada o en borrador no debe quedar publicada de antes
        if p not in todos:
            for carpeta, ext in ((OUT, "html"), (PROMO, "md")):
                (carpeta / f"{p['slug']}.{ext}").unlink(missing_ok=True)
    by_sec = {n: {p["slug"]: p for p in prods if sec_of(p) == n} for n in SECCIONES}
    OUT.mkdir(exist_ok=True)
    PROMO.mkdir(exist_ok=True)
    hp = extras_web.registrar(prods, pmin)
    extras_web.aplicar_a_fichas(prods, hp)
    for p in prods:
        for o in offers(p):
            if not o.get("afiliado") or not o.get("enlace") or "TU-" in o.get("enlace", ""):
                print(f"Aviso: '{p['slug']}' / {o.get('tienda', '?')} todavía no tiene tu enlace de afiliado real.")
        pagina = themed(product_page(p, site, by_sec.get(sec_of(p)) or {p["slug"]: p}), sec_cfg(p)["slug"])
        if p.get("estado") == "automatica" and not site.get("indexar_automaticas", True):
            pagina = pagina.replace("</head>", '<meta name="robots" content="noindex,follow"></head>', 1)
        (OUT / f"{p['slug']}.html").write_text(pagina, encoding="utf-8")
        (PROMO / f"{p['slug']}.md").write_text(promo(p, site), encoding="utf-8")
    for archivo, (tit, desc, cuerpo) in legal_ads.paginas(site).items():
        (OUT / archivo).write_text(themed(pagina_simple(site, tit, desc, cuerpo), "hub"), encoding="utf-8")
    (OUT / "index.html").write_text(themed(hub_page(site, prods), "hub"), encoding="utf-8")
    hist = actualizar_historial(cfg["productos"], todos)
    (OUT / "buscar.json").write_text(json.dumps(extras_web.indice(prods, pmin, offers, sec_of), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (OUT / "bajadas-de-precio.html").write_text(themed(bajadas_page(site, prods, hp), "hub"), encoding="utf-8")
    (OUT / "mi-comparador.html").write_text(themed(comparador_page(site), "hub"), encoding="utf-8")
    for vf in list(BASE.glob("google*.html")) + [BASE / "BingSiteAuth.xml"]:   # ficheros de verificación de Search Console / Bing
        if vf.exists():
            (OUT / vf.name).write_bytes(vf.read_bytes())
    todas_guias = definir_guias(prods)
    for f in OUT.glob("mejores-*.html"):
        f.unlink()
    for gd in todas_guias:
        (OUT / gd["archivo"]).write_text(themed(guia_page(site, gd, todas_guias), "hub"), encoding="utf-8")
    (OUT / "guias.html").write_text(themed(guias_indice(site, todas_guias), "hub"), encoding="utf-8")
    (OUT / "mapa-del-sitio.html").write_text(themed(mapa_page(site, prods, hist), "hub"), encoding="utf-8")
    (BASE / "registro").mkdir(exist_ok=True)
    (BASE / "registro" / "imagenes_sitemap.json").write_text(json.dumps(
        {f'{p["slug"]}.html': [i for i in (p.get("imagenes") or []) if isinstance(i, str) and i.startswith("http")][:3] for p in prods}, ensure_ascii=False), encoding="utf-8")
    for n, c in SECCIONES.items():
        ps = [p for p in prods if sec_of(p) == n]
        if ps:
            (OUT / f"{c['slug']}.html").write_text(themed(index_page(site, ps, n), c["slug"]), encoding="utf-8")
            (OUT / f"comparativa-{c['slug']}.html").write_text(themed(comparativa_page(site, ps, n), c["slug"]), encoding="utf-8")
    seo_final(cfg["sitio"])
    try:
        import estadisticas
        estadisticas.pagina(cfg)
    except Exception as e:
        print("Aviso: no se pudo crear el panel de estadísticas:", e)
    try:
        import i18n
        i18n.construir(cfg["sitio"])
    except Exception as e:  # los idiomas nunca deben impedir publicar la web en español
        print("Aviso: no se pudieron generar los idiomas:", e)
    print(f"Listo: {len(prods)} productos -> {OUT}/ y {PROMO}/")


if __name__ == "__main__":
    main()
