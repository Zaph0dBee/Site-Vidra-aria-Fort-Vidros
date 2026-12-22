"""Gera as páginas de serviço e de guia a partir de paginas.json.

Uso:  python gerar.py

O visual (CSS, cabeçalho, rodapé, barra do celular) é copiado do index.html, que continua
sendo editado à mão. Depois de mexer no index.html ou no paginas.json, rode de novo.
Cria <slug>/index.html, a lista de links da página inicial e, quando DOMINIO estiver
preenchido, sitemap.xml, canonical e a linha Sitemap do robots.txt.
"""
import html
import json
import re
from pathlib import Path
from urllib.parse import quote

DOMINIO = ""  # ex.: "https://www.fortvidros.com.br" (sem barra no fim). Vazio = ainda sem domínio definitivo.

RAIZ = Path(__file__).parent
ZAP = "5518996270516"
# fotos usadas só nas páginas novas (as demais têm o tamanho no index.html)
TAMANHOS = {"assets/5.webp": (343, 513), "assets/11.webp": (226, 225), "assets/13.webp": (600, 600),
            "assets/15.webp": (480, 480), "assets/16.webp": (720, 1280), "assets/17.webp": (622, 358),
            "assets/foto-guarda-corpo.webp": (310, 290)}

CSS_PAGINA = """
.pg-topo{background:var(--garrafa);color:var(--branco);padding:clamp(1.5rem,4vw,2.5rem) 0 clamp(2rem,5vw,3rem)}
.pg-topo h1{font-size:clamp(1.9rem,5.5vw,3.2rem);font-weight:800;max-width:22ch}
.pg-topo .lead{margin-top:1rem;color:var(--aqua);max-width:60ch}
.pg-topo .acoes,.pg-cta .acoes{display:flex;flex-wrap:wrap;gap:.75rem;margin-top:1.5rem}
.trilha ol{list-style:none;padding:0;display:flex;flex-wrap:wrap;gap:.4rem;font-size:.9rem;color:var(--aqua);margin-bottom:1.25rem}
.trilha li+li::before{content:"/";margin-right:.4rem;opacity:.6}
.pg-corpo{padding-block:clamp(2rem,5vw,3rem) clamp(3rem,7vw,5rem)}
.pg-corpo>*{max-width:46rem}
.pagina section{padding:0;margin-top:2.5rem}
.pagina h2{font-size:clamp(1.45rem,3.6vw,1.9rem);max-width:none;line-height:1.15}
.pagina section>p,.pagina section>ul{margin-top:.9rem}
.pagina section li{margin-top:.4rem}
.pg-fotos{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:.75rem}
.pg-fotos img{width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;border-radius:10px;background:var(--aqua-2)}
.pg-cta{margin-top:3rem;padding:1.5rem;background:var(--aqua-2);border-left:4px solid var(--trena);border-radius:var(--raio)}
.pg-cta p{margin-top:.75rem}
.pg-cta small{display:block;margin-top:1rem;color:#465356}
.pg-rel ul{list-style:none;padding:0;margin-top:.75rem}
.pg-rel a{display:block;padding:.7rem 0;border-bottom:1px solid #CFDCE6;font-weight:600}
"""

e = html.escape


def pedaco(padrao, texto):
    m = re.search(padrao, texto, re.S)
    assert m, f"não achei no index.html: {padrao}"
    return m.group(0)


def para_subpasta(trecho):
    """Links e arquivos do index.html são relativos; numa subpasta precisam começar com /."""
    trecho = trecho.replace('href="#"', 'href="/"').replace('href="#', 'href="/#')
    trecho = trecho.replace('"assets/', '"/assets/').replace("(assets/", "(/assets/")
    return re.sub(r'href="(?!https?:|tel:|mailto:|/|#)([^"]+)"', r'href="/\1"', trecho)


def zap(texto):
    return f"https://wa.me/{ZAP}?text={quote(texto)}"


def frase_curta(descricao):
    partes, fora = re.split(r"(?<=[.?!])\s+", descricao), ""
    for p in partes:
        fora = (fora + " " + p).strip()
        if len(fora) >= 40:
            break
    return fora


def pagina(p, home, por_slug):
    style = para_subpasta(pedaco(r"<style>.*?</style>", home)).replace("</style>", CSS_PAGINA + "</style>")
    agendar = "/?servico=" + quote(p["servico"]) + "#agendar" if p["servico"] else "/#agendar"
    link_zap = zap(f"Olá! Vi a página \"{p['nome']}\" no site da Fort Vidros e quero tirar uma dúvida.")
    comum = "\n".join(para_subpasta(pedaco(pad, home)) for pad in (
        r'<footer class="rodape">.*?</footer>', r'<a class="zap".*?</a>', r'<div class="barra".*?</div>'))
    topo = para_subpasta(pedaco(r'<header class="topo">.*?</header>', home))
    comum = re.sub(r'href="https://wa\.me/\d+\?text=[^"]*"', f'href="{e(link_zap)}"', comum)
    topo, comum = (t.replace('href="/#agendar"', f'href="{e(agendar)}"') for t in (topo, comum))

    url = f"{DOMINIO}/{p['slug']}/"
    cabeca = [f"<title>{e(p['title'])}</title>", f'<meta name="description" content="{e(p["description"])}">',
              '<meta property="og:type" content="article">', '<meta property="og:locale" content="pt_BR">',
              f'<meta property="og:title" content="{e(p["title"])}">',
              f'<meta property="og:description" content="{e(p["description"])}">',
              f'<meta property="og:image" content="{DOMINIO}/assets/og.jpg">',
              '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">']
    if DOMINIO:
        trilha = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": DOMINIO + "/"},
            {"@type": "ListItem", "position": 2, "name": p["nome"], "item": url}]}
        cabeca += [f'<link rel="canonical" href="{url}">', f'<meta property="og:url" content="{url}">',
                   '<script type="application/ld+json">' + json.dumps(trilha, ensure_ascii=False) + "</script>"]

    fotos = ""
    if p["imagens"]:
        imgs = []
        for i, im in enumerate(p["imagens"]):
            w, h = TAMANHOS[im["arquivo"]]
            imgs.append(f'<img src="/{im["arquivo"]}" alt="{e(im["alt"])}" width="{w}" height="{h}"' + (' loading="lazy">' if i else ">"))
        fotos = '<div class="pg-fotos">' + "".join(imgs) + "</div>"

    secoes = ""
    for s in p["secoes"]:
        secoes += f"<section><h2>{e(s['h2'])}</h2>" + "".join(f"<p>{e(t)}</p>" for t in s.get("paragrafos", []))
        if s.get("lista"):
            secoes += "<ul>" + "".join(f"<li>{e(t)}</li>" for t in s["lista"]) + "</ul>"
        secoes += "</section>"
    perguntas = "".join(f"<details><summary>{e(q['p'])}</summary><p>{e(q['r'])}</p></details>" for q in p["perguntas"])
    rel = "".join(f'<li><a href="/{r}/">{e(por_slug[r]["nome"])}</a></li>' for r in p["relacionados"])

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{chr(10).join(cabeca)}
<link rel="preload" href="/assets/fontes/bricolage.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fontes/figtree.woff2" as="font" type="font/woff2" crossorigin>
<link rel="icon" href="/assets/favicon.png" type="image/png">
{style}
</head>
<body>
<!-- Gerado por gerar.py a partir de paginas.json. Não edite à mão. -->
<a class="btn btn-primario pular" href="#conteudo">Pular para o conteúdo</a>
{topo}
<main id="conteudo" tabindex="-1">
<article class="pagina">
<div class="pg-topo"><div class="wrap">
<nav class="trilha" aria-label="Trilha de navegação"><ol><li><a href="/">Início</a></li><li aria-current="page">{e(p['nome'])}</li></ol></nav>
<h1>{e(p['h1'])}</h1>
<p class="lead">{e(p['intro'])}</p>
<div class="acoes"><a class="btn btn-primario" href="{e(link_zap)}" target="_blank" rel="noopener">Tirar dúvida no WhatsApp</a><a class="btn btn-claro" href="{e(agendar)}">Agendar atendimento</a></div>
</div></div>
<div class="wrap pg-corpo">
{fotos}
{secoes}
<section class="faq"><h2>Perguntas frequentes</h2>{perguntas}</section>
<aside class="pg-cta"><h2>Fale com a Fort Vidros</h2><p>{e(p['cta'])}</p>
<div class="acoes"><a class="btn btn-primario" href="{e(link_zap)}" target="_blank" rel="noopener">Chamar no WhatsApp</a><a class="btn btn-escuro" href="{e(agendar)}">Agendar atendimento</a></div>
<small>Av. Vereador José Gomes Duda, 822, Pacaembu-SP · <a href="tel:+551838622300">(18) 3862-2300</a> · Segunda a sexta, 8h às 12h e 13h30 às 18h. Sábado, 8h às 12h.</small></aside>
<nav class="pg-rel" aria-label="Veja também"><section><h2>Veja também</h2><ul>{rel}<li><a href="/#servicos">Todos os serviços</a></li></ul></section></nav>
</div>
</article>
</main>
{comum}
<script>
document.getElementById("ano").textContent=new Date().getFullYear();
addEventListener("click",e=>document.querySelectorAll("header details").forEach(d=>{{if(!d.contains(e.target)||e.target.closest("a"))d.open=false}}));
addEventListener("keydown",e=>{{if(e.key==="Escape")document.querySelectorAll("header details").forEach(d=>d.open=false)}});
</script>
</body>
</html>
"""


def main():
    home = (RAIZ / "index.html").read_text(encoding="utf-8")
    paginas = json.loads((RAIZ / "paginas.json").read_text(encoding="utf-8"))
    por_slug = {p["slug"]: p for p in paginas}
    servicos = set(re.findall(r'\{nome:"([^"]+)"\}', home)) | {"Outro / não sei"}
    for src, w, h in re.findall(r'<img src="(assets/[^"]+)"[^>]*?width="(\d+)" height="(\d+)"', home):
        TAMANHOS.setdefault(src, (int(w), int(h)))

    # conferência: erro aqui é melhor que página quebrada no ar
    assert len(por_slug) == len(paginas), "slug repetido"
    for p in paginas:
        assert re.fullmatch(r"[a-z0-9-]+", p["slug"]), p["slug"]
        assert len(p["title"]) <= 60 and len(p["description"]) <= 160, p["slug"]
        assert p["servico"] in servicos | {""}, (p["slug"], p["servico"])  # "" = sem serviço pré-escolhido
        assert all(r in por_slug and r != p["slug"] for r in p["relacionados"]), p["slug"]
        for im in p["imagens"]:
            assert (RAIZ / im["arquivo"]).is_file() and im["arquivo"] in TAMANHOS, im["arquivo"]
    assert len({p["title"] for p in paginas}) == len(paginas), "title repetido"

    # menu do topo (computador e celular), antes das páginas, que copiam o cabeçalho
    def sub(titulo, tipo, resto):
        return f'<details class="sub"><summary>{titulo}</summary><div>' + "".join(
            f'<a href="{p["slug"]}/">{e(p["nome"])}</a>' for p in paginas if p["tipo"] == tipo) + resto + "</div></details>"
    menu = (sub("Serviços", "servico", '<a href="#servicos">Ver todos os serviços</a>')
            + '<a href="#diferenciais">Por que nós</a>'
            + sub("Dúvidas", "guia", '<a href="#duvidas">Perguntas frequentes</a>')
            + '<a href="#local">Onde estamos</a>')
    home, n = re.subn(r"(<!-- menu:inicio[^>]*-->).*?(<!-- menu:fim -->)", lambda m: m[1] + menu + m[2], home, flags=re.S)
    assert n == 2, "marcador menu não encontrado 2 vezes no index.html"

    for p in paginas:
        pasta = RAIZ / p["slug"]
        pasta.mkdir(exist_ok=True)
        (pasta / "index.html").write_text(pagina(p, home, por_slug), encoding="utf-8", newline="\n")

    # lista de links na página inicial
    def lista(tipo):
        return '<ul class="guias-lista">' + "".join(
            f'<li><a href="{p["slug"]}/"><b>{e(p["nome"])}</b><span>{e(frase_curta(p["description"]))}</span></a></li>'
            for p in paginas if p["tipo"] == tipo) + "</ul>"
    bloco = f"<h3>Por serviço</h3>\n    {lista('servico')}\n    <h3>Guias práticos</h3>\n    {lista('guia')}"
    home, n = re.subn(r"(<!-- guias:inicio[^>]*-->).*?(<!-- guias:fim -->)", lambda m: f"{m[1]}\n    {bloco}\n    {m[2]}", home, flags=re.S)
    assert n == 1, "marcador guias não encontrado no index.html"
    seo = '<meta property="og:image" content="assets/og.jpg">'
    if DOMINIO:
        seo = f'<link rel="canonical" href="{DOMINIO}/">\n<meta property="og:url" content="{DOMINIO}/">\n<meta property="og:image" content="{DOMINIO}/assets/og.jpg">'
    home, n = re.subn(r"(<!-- seo:inicio[^>]*-->).*?(<!-- seo:fim -->)", lambda m: f"{m[1]}\n{seo}\n{m[2]}", home, flags=re.S)
    assert n == 1, "marcador seo não encontrado no index.html"
    for alvo in re.findall(r'href="([a-z0-9-]+)/"', home):
        assert alvo in por_slug, f"index.html aponta para página que não existe: {alvo}/"
    (RAIZ / "index.html").write_text(home, encoding="utf-8", newline="\n")

    robots = "User-agent: *\nAllow: /\n"
    if DOMINIO:
        urls = [DOMINIO + "/"] + [f"{DOMINIO}/{p['slug']}/" for p in paginas]
        (RAIZ / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8", newline="\n")
        robots += f"Sitemap: {DOMINIO}/sitemap.xml\n"
    else:
        (RAIZ / "sitemap.xml").unlink(missing_ok=True)
    (RAIZ / "robots.txt").write_text(robots, encoding="utf-8", newline="\n")
    print(f"{len(paginas)} páginas geradas" + ("" if DOMINIO else " (sem DOMINIO: sitemap e canonical ficam para depois)"))


if __name__ == "__main__":
    main()
