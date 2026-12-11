"""Build the HuLux founder-review branch from the d7b8eeb baseline.
Run from anywhere: python3 build.py /path/to/huluxinnovations-web
"""
import os, shutil, re, subprocess, sys, html
sys.path.insert(0, os.path.dirname(__file__))
from chrome import page, PAGES, clean, SITE
import bodies_en as EN, bodies_es as ES

REPO = sys.argv[1]
PUB = os.path.join(REPO, "public")
BASE = "d7b8eeb"


def base(path):
    return subprocess.run(["git", "-C", REPO, "show", f"{BASE}:public/{path}"], capture_output=True, text=True, check=True).stdout


CAUTION = {
    "en": "Please don't include patient information or other sensitive health details. We'll reply by email to continue the conversation.",
    "es": "Por favor, no incluya información de pacientes ni otros datos de salud delicados. Le responderemos por correo electrónico para continuar la conversación.",
}


def reduce_forms(html):
    """Reduced inquiry form (FM-02, founder decision 11 Dec): no free-text fields.
    Keeps name, email, optional organization and the existing select menus."""
    if "<form" not in html:
        return html
    lang = "es" if 'lang="es"' in html[:200] else "en"
    # free-text message box and its hint
    html = re.sub(r'\n\s*<div class="field"><label for="[a-z]-msg">.*?</textarea></div>', "", html, flags=re.S)
    # other free-text fields: role (contact), audience (education)
    html = re.sub(r'\n\s*<div class="field"><label for="(?:f-role|s-aud)">[^\n]*?</div>', "", html)
    # organization stays optional everywhere
    html = re.sub(r'(<input id="[a-z]-org" name="organization"[^>]*?) required', r"\1", html)
    # one caution above the send button, read with the form's fields
    html = html.replace('<input class="hp" type="text" name="_gotcha"',
                        f'<p class="field-hint form-caution">{CAUTION[lang]}</p>\n      <input class="hp" type="text" name="_gotcha"')
    return html


def root_links(html):
    """Spanish pages are also served at /es (no trailing slash), where a relative
    link such as "contacto.html" would resolve to /contacto. Make every local
    link and asset on a Spanish page root-relative so it works from any URL."""
    def fix(m):
        attr, url = m.group(1), m.group(2)
        if re.match(r"(?:[a-z]+:|#|/|data:)", url):
            return m.group(0)
        url = "/" + url[3:] if url.startswith("../") else "/es/" + url
        return f'{attr}="{url}"'
    return re.sub(r'\b(href|src)="([^"]*)"', fix, html)


def write(path, text):
    if path.endswith(".html"):
        text = reduce_forms(text).replace("HuLux Innovations, LLC", "HuLux Innovations LLC")
        if path.startswith("es/"):
            text = root_links(text)
    full = os.path.join(PUB, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w").write(text)


# ---------- new and rewritten pages ----------
for key, name in [("home", "HOME"), ("about", "ABOUT"), ("research", "RESEARCH"), ("innovation", "INNOVATION"),
                  ("memorigems", "MEMORIGEMS"), ("contact", "CONTACT")]:
    for lang, mod in (("en", EN), ("es", ES)):
        d = getattr(mod, name)
        body = d["body"]
        if lang == "es":
            body = body.replace("Con<em>versemos.</em>", "<em>Conversemos.</em>")
        path = PAGES[key][0 if lang == "en" else 1]
        extra = ""
        if key == "home":
            extra = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization",'
                     '"name":"HuLux Innovations","url":"https://huluxinnovations.com/","logo":"https://huluxinnovations.com/assets/hulux-mark.jpg",'
                     '"sameAs":["https://www.linkedin.com/company/hulux-innovations/"]}</script>\n')
        write(path, page(lang, key, d["title"], d["desc"], body, extra))


# ---------- advisory and education: keep their content, apply the approved fixes ----------
def body_of(src):
    start = src.index("</nav>", src.index('<nav class="mobile-menu"')) + len("</nav>")
    end = src.index("<!-- FOOTER -->") if "<!-- FOOTER -->" in src else src.index('<footer')
    return src[start:end].strip("\n")


def meta(src):
    t = html.unescape(re.search(r"<title>(.*?)</title>", src).group(1))
    d = html.unescape(re.search(r'<meta name="description" content="(.*?)">', src).group(1))
    return t, d


HINT = {
    "en": '<p class="field-hint" id="{id}-hint">Please don\'t include patient information or other sensitive health details.</p>',
    "es": '<p class="field-hint" id="{id}-hint">Por favor, no incluya información de pacientes ni otros datos de salud delicados.</p>',
}
SUBNAV = {
    "en": ('<nav class="subnav reveal" aria-label="Advisory &amp; Education"><a href="advisory.html"{a}>Advisory</a><a href="education.html"{e}>Speaking &amp; Workshops</a></nav>'),
    "es": ('<nav class="subnav reveal" aria-label="Asesoría y educación"><a href="asesoria.html"{a}>Asesoría</a><a href="education.html"{e}>Conferencias y talleres</a></nav>'),
}

COMMON = [
    ("VOCES®", "VOCES"), ("VOCES<sup>®</sup>", "VOCES"),
    ("MemoriGems<span class=\"reg\">®</span>", "MemoriGems<span class=\"reg\">™</span>"),
    ("MemoriGems®", "MemoriGems™"),
    ('src="lisette-headshot.jpg"', 'src="assets/lisette-headshot.webp" width="600" height="1048"'),
    ('src="../lisette-headshot.jpg"', 'src="../assets/lisette-headshot.webp" width="600" height="1048"'),
]
FIX = {
    ("advisory", "en"): [
        ("Book a discovery call", "Request a discovery call"),
        (' <span class="adv-badge">Most chosen</span>', ""),
        ('<p class="adv-role">CEO, HuLux Innovations™</p>', '<p class="adv-role">Founder &amp; Chief Executive Officer, HuLux Innovations LLC</p>'),
        # inquiry-based terms (AD-07, founder decision 11 Dec)
        ('<span class="price">From $3,000</span><span class="time">About 2 to 3 weeks</span>', '<span class="price">Pricing on request</span><span class="time">Timeline set in your proposal</span>'),
        ('<span class="price">Scoped to your organization</span><span class="time">Usually 4 to 6 weeks</span>', '<span class="price">Pricing on request</span><span class="time">Timeline set in your proposal</span>'),
        ('<span class="price">Monthly, scoped to your needs</span>', '<span class="price">Pricing on request</span>'),
        ("Role-play sessions with your team, then 30 days of support while it settles in.", "Role-play sessions with your team, with follow-up support agreed in your proposal."),
        ("We build the system with your team, train them, and stay for the first 30 days.", "We build the system with your team, train them, and support the transition as agreed in your proposal."),
        ("two training sessions · 30 days of support", "two training sessions · follow-up support as agreed"),
        ("A short note about your organization and your patients is enough. We'll reply within two business days to set up a discovery call.", "A few details about your organization are enough. We'll reply by email to arrange a discovery call."),
        ("We read every message personally and will reply within two business days.", "We read every message personally."),
        ("Every tier is available in English, Spanish, or both.", "Every engagement starts with a written proposal that sets out scope, fees, timeline and follow-up support. Bilingual engagement options are available based on project scope and capacity."),
        ("Everything is yours at the end, in your own drive, ready for new staff.", "Deliverables, handoff arrangements and usage rights are defined in your engagement agreement."),
        ("What your team keeps", "Typical deliverables"),
        ("<li>8 years in healthcare and patient experience</li>", "<li>More than 14 years of multidisciplinary professional experience</li>"),
        ("<li>M.S., Organizational Management</li>", "<li>Academic background in psychology and organizational management</li>"),
    ],
    ("advisory", "es"): [
        ("Agende una llamada inicial", "Solicite una llamada inicial"),
        ("Agende una llamada", "Solicite una llamada inicial"),
        (' <span class="adv-badge">El más elegido</span>', ""),
        ('<p class="adv-role">CEO, HuLux Innovations™</p>', '<p class="adv-role">Fundadora y directora ejecutiva, HuLux Innovations LLC</p>'),
        ('<span class="price">Desde $3,000</span><span class="time">Unas 2 a 3 semanas</span>', '<span class="price">Precio a solicitud</span><span class="time">Plazo según su propuesta</span>'),
        ('<span class="price">Según su organización</span><span class="time">Normalmente 4 a 6 semanas</span>', '<span class="price">Precio a solicitud</span><span class="time">Plazo según su propuesta</span>'),
        ('<span class="price">Mensual, según sus necesidades</span>', '<span class="price">Precio a solicitud</span>'),
        ("Sesiones de práctica con su equipo y 30 días de apoyo mientras se adapta.", "Sesiones de práctica con su equipo, con apoyo de seguimiento acordado en su propuesta."),
        ("Construimos el sistema con su equipo, lo capacitamos y le acompañamos los primeros 30 días.", "Construimos el sistema con su equipo, lo capacitamos y le acompañamos en la transición según lo acordado en su propuesta."),
        ("dos capacitaciones · 30 días de apoyo", "dos capacitaciones · apoyo de seguimiento según lo acordado"),
        ("Basta con una nota breve sobre su organización y sus pacientes. Le responderemos en un plazo de dos días laborables para agendar una llamada inicial.", "Bastan unos datos sobre su organización. Le responderemos por correo electrónico para coordinar una llamada inicial."),
        ("Leemos cada mensaje personalmente y le responderemos en un plazo de dos días laborables.", "Leemos cada mensaje personalmente."),
        ("Cada nivel está disponible en inglés, en español o en ambos.", "Cada colaboración comienza con una propuesta escrita que establece el alcance, los honorarios, el plazo y el apoyo de seguimiento. Las opciones de colaboración bilingüe están disponibles según el alcance del proyecto y nuestra capacidad."),
        ("Al final todo es suyo, en su propio drive, listo para el personal nuevo.", "Los entregables, la transición y los derechos de uso se definen en su acuerdo de servicios."),
        ("Lo que su equipo conserva", "Entregables habituales"),
        ("<li>8 años en salud y experiencia del paciente</li>", "<li>Más de 14 años de experiencia profesional multidisciplinaria</li>"),
        ("<li>Maestría en Gestión Organizacional</li>", "<li>Formación académica en psicología y gestión organizacional</li>"),
    ],
    ("education", "en"): [
        ("Lisette Diaz-Santiago</strong>, CEO of HuLux Innovations™", "Lisette Diaz-Santiago</strong>, Founder and Chief Executive Officer of HuLux Innovations"),
        ('<a class="t-more" href="#inquire">Learn more →</a>', '<a class="t-more" href="#inquire">Ask about this talk →</a>'),
        ("Why a familiar, trusted voice can steady us before medicine or treatment ever begins — and how communication itself can become a first intervention.",
         "Why a familiar, trusted voice matters from the very first conversation — and how communication shapes the experience of care."),
        ("VOCES is the research foundation behind HuLux. Each product is a different application of one larger human-centered communication framework.",
         "VOCES is the conceptual framework at the heart of HuLux's communication and care work. MemoriGems and Tethra each apply its principles in a different setting."),
        ("The human-centered research foundation — how identity, voice, trust, and emotion shape understanding.",
         "A conceptual framework for how identity, voice, trust and emotion shape understanding."),
        ("Voice-first identity preservation and emotional connection in dementia care.",
         "Voice-first connection for people living with early to mild stages of dementia and those who accompany them."),
        ("New tools across healthcare, aging, caregiving, and human connection — each rooted in the same framework.",
         "Possible future tools in healthcare, aging, caregiving and human connection."),
        ('alt="Lisette Diaz-Santiago, CEO of HuLux Innovations"', 'alt="Lisette Diaz-Santiago, Founder and CEO of HuLux Innovations"'),
        ("CEO, HuLux Innovations™ · Co-Founder, MemoriGems<span class=\"reg\">™</span> · Creator of the VOCES Framework",
         "Founder &amp; Chief Executive Officer, HuLux Innovations LLC · Co-Founder, MemoriGems<span class=\"reg\">™</span> · Creator of the VOCES Framework"),
        ('\n      <a class="btn btn-ghost" href="assets/hulux-speaker-kit.pdf" download>Download Speaker Information</a>', ""),
        ("Lisette Diaz-Santiago, Ed.M.", "Lisette Diaz-Santiago, M.Ed."),
        ("Independent researcher", "Independent Scholar"),
        ("Tell us about your event and audience, and we'll be in touch to shape a session that fits.", "Share a few details about your event, and we'll be in touch by email to shape a session that fits."),
        ("<li>CEO of HuLux Innovations</li>", "<li>Founder &amp; Chief Executive Officer, HuLux Innovations LLC</li>"),
        ("<li>Co-Founder of MemoriGems™</li>", "<li>Co-Founder, MemoriGems™</li>"),
        ("Drawn from an active, evolving research program.", "Drawn from an evolving research agenda."),
        ("Voice-first identity preservation for people living with dementia.", "Voice-first connection for people living with early to mild stages of dementia."),
        ("The human-centered framework behind everything HuLux builds.", "The conceptual framework behind HuLux's communication and care work."),
    ],
    ("education", "es"): [
        ("Lisette Diaz-Santiago</strong>, CEO de HuLux Innovations™", "Lisette Diaz-Santiago</strong>, fundadora y directora ejecutiva de HuLux Innovations"),
        ('<a class="t-more" href="#inquire">Más información →</a>', '<a class="t-more" href="#inquire">Pregunte por esta charla →</a>'),
        ('alt="Lisette Diaz-Santiago, CEO de HuLux Innovations"', 'alt="Lisette Diaz-Santiago, fundadora y directora ejecutiva de HuLux Innovations"'),
        ("CEO, HuLux Innovations™ · Cofundadora, MemoriGems<span class=\"reg\">™</span> · Creadora del marco VOCES",
         "Fundadora y directora ejecutiva, HuLux Innovations LLC · Cofundadora, MemoriGems<span class=\"reg\">™</span> · Creadora del marco VOCES"),
        ('\n      <a class="btn btn-ghost" href="../assets/hulux-speaker-kit.pdf" download>Descargar información de la conferencista (en inglés)</a>', ""),
        ("Lisette Diaz-Santiago, Ed.M.", "Lisette Diaz-Santiago, M.Ed."),
        ("Investigadora independiente", "Académica independiente"),
        ("Cuéntenos sobre su evento y su público, y nos comunicaremos con usted para diseñar una sesión a su medida.", "Comparta algunos datos sobre su evento y nos comunicaremos con usted por correo electrónico para diseñar una sesión a su medida."),
        ("<li>CEO de HuLux Innovations</li>", "<li>Fundadora y directora ejecutiva, HuLux Innovations LLC</li>"),
        ("<li>Cofundadora de MemoriGems™</li>", "<li>Cofundadora, MemoriGems™</li>"),
        ("VOCES es la base de investigación detrás de HuLux. Cada producto es una aplicación distinta de un mismo marco más amplio de comunicación centrada en las personas.",
         "VOCES es el marco conceptual en el centro del trabajo de comunicación y cuidado de HuLux. MemoriGems y Tethra aplican sus principios, cada uno en un contexto distinto."),
        ("La base de investigación centrada en las personas — cómo la identidad, la voz, la confianza y la emoción moldean la comprensión.",
         "Un marco conceptual sobre cómo la identidad, la voz, la confianza y la emoción moldean la comprensión."),
        ("Nutrida por un programa de investigación activo y en evolución.", "Nutrida por una agenda de investigación en evolución."),
    ],
}


def patch(key, lang, meta_fix=None):
    path = PAGES[key][0 if lang == "en" else 1]
    src = base(path)
    title, desc = meta(src)
    body = body_of(src)
    for a, b in COMMON + FIX[(key, lang)]:
        body = body.replace(a, b)
    # Spanish Borrowed Courage line: replace whatever follows the known opening
    if key == "education" and lang == "es":
        body = re.sub(r"Por qué una voz familiar y de confianza puede darnos calma[^<]*",
                      "Por qué una voz familiar y de confianza importa desde la primera conversación — y cómo la comunicación moldea la experiencia del cuidado.", body)
        for a, b in [("Preservación de la identidad basada en la voz para personas que viven con demencia.", "Conexión centrada en la voz para personas que viven con demencia en sus etapas iniciales o leves."),
                     ("Preservación de la identidad basada en la voz y conexión emocional en el cuidado de la demencia.", "Conexión centrada en la voz para personas que viven con demencia en sus etapas iniciales o leves y para quienes las acompañan."),
                     ("Nuevas herramientas para la salud, el envejecimiento, el cuidado y la conexión humana — todas arraigadas en el mismo marco.", "Posibles herramientas futuras para la salud, el envejecimiento, el cuidado y la conexión humana."),
                     ("El marco centrado en las personas detrás de todo lo que HuLux construye.", "El marco conceptual detrás del trabajo de comunicación y cuidado de HuLux.")]:
            assert a in body, a
            body = body.replace(a, b)
    # patient-information hint above each message box
    for tid in ("a-msg", "s-msg"):
        if f'id="{tid}"' in body:
            body = re.sub(rf'(<label for="{tid}">.*?</label>)(<textarea id="{tid}")',
                          lambda m: m.group(1) + HINT[lang].format(id=tid) + m.group(2).replace("<textarea", f'<textarea aria-describedby="{tid}-hint"'), body, count=1)
    # forms on these pages: say which language the sender used
    body = body.replace('<input type="hidden" name="_subject"', f'<input type="hidden" name="language" value="{"English" if lang=="en" else "Español"}">\n      <input type="hidden" name="_subject"', 1)
    # sub-navigation inside the page hero
    sn = SUBNAV[lang].format(a=' aria-current="page"' if key == "advisory" else "", e=' aria-current="page"' if key == "education" else "")
    body = re.sub(r'(<section class="page-hero[^"]*">\s*<div class="wrap">)', lambda m: m.group(1) + "\n    " + sn, body, count=1)
    if meta_fix:
        for a, b in meta_fix:
            desc = desc.replace(a, b)
    write(path, page(lang, key, html.escape(title, quote=True), html.escape(desc, quote=True), body))
    return body


patch("advisory", "en"); patch("advisory", "es")
patch("education", "en", [("Lisette Diaz-Santiago, CEO of HuLux Innovations", "Lisette Diaz-Santiago, Founder and CEO of HuLux Innovations")])
patch("education", "es", [("Lisette Diaz-Santiago, CEO de HuLux Innovations", "Lisette Diaz-Santiago, fundadora y directora ejecutiva de HuLux Innovations")])

# ---------- 404 ----------
write("404.html", """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Page not found · Página no encontrada — HuLux Innovations</title>
<meta name="robots" content="noindex">
<link rel="icon" type="image/jpeg" href="/assets/hulux-mark.jpg">
<link rel="stylesheet" href="/assets/fonts.css">
<link rel="stylesheet" href="/styles.css">
</head>
<body>
<header class="nav scrolled"><div class="wrap"><a class="brand" href="/"><img src="/assets/hulux-mark.jpg" alt="HuLux Innovations"><span class="btext">Hu<b>Lux</b> Innovations<sup class="tm">™</sup></span></a></div></header>
<main id="main" class="nf">
  <div class="wrap nf-grid">
    <section class="nf-block" id="nf-en" lang="en">
      <span class="eyebrow">404</span>
      <h1>We can't find that page.</h1>
      <p>It may have moved, or the address may be mistyped.</p>
      <p class="nf-links"><a class="btn btn-primary" href="/">Go to the homepage</a> <a class="btn btn-ghost" href="/contact">Contact us</a></p>
    </section>
    <section class="nf-block" id="nf-es" lang="es">
      <span class="eyebrow">404</span>
      <h2 class="nf-h">No encontramos esa página.</h2>
      <p>Puede que se haya movido o que la dirección tenga un error.</p>
      <p class="nf-links"><a class="btn btn-primary" href="/es">Ir a la página de inicio</a> <a class="btn btn-ghost" href="/es/contacto">Contáctenos</a></p>
    </section>
  </div>
</main>
<script>
// Spanish addresses show Spanish first
if (location.pathname.indexOf('/es') === 0) {
  var g = document.querySelector('.nf-grid'), es = document.getElementById('nf-es'), en = document.getElementById('nf-en');
  g.insertBefore(es, en);
  document.documentElement.lang = 'es';
  var h1 = en.querySelector('h1'), h2 = es.querySelector('h2');
  var n1 = document.createElement('h2'); n1.className = 'nf-h'; n1.textContent = h1.textContent; h1.replaceWith(n1);
  var n2 = document.createElement('h1'); n2.textContent = h2.textContent; h2.replaceWith(n2);
  document.title = 'Página no encontrada · Page not found — HuLux Innovations';
}
</script>
</body>
</html>
""")

# ---------- sitemap and robots ----------
urls = []
for key, (en, es) in PAGES.items():
    for me in (en, es):
        urls.append(f"""  <url>
    <loc>{clean(me)}</loc>
    <xhtml:link rel="alternate" hreflang="en" href="{clean(en)}"/>
    <xhtml:link rel="alternate" hreflang="es" href="{clean(es)}"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{clean(en)}"/>
  </url>""")
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(urls) + "\n</urlset>\n")
write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")

# ---------- styles ----------
css = base("styles.css")
css = css.replace(".reveal{opacity:0;transform:translateY(24px);transition:opacity .8s ease,transform .8s ease}",
                  ".js .reveal{opacity:0;transform:translateY(24px);transition:opacity .8s ease,transform .8s ease}")
css = css.replace(".reveal.in{opacity:1;transform:none}", ".js .reveal.in{opacity:1;transform:none}")
css += open(os.path.join(os.path.dirname(__file__), "additions.css")).read()
write("styles.css", css)

# ---------- self-hosted fonts (SIL OFL 1.1) ----------
FD = os.path.join(os.path.dirname(__file__), "fonts")
os.makedirs(os.path.join(PUB, "assets", "fonts"), exist_ok=True)
for f in os.listdir(FD):
    if f == "fonts.css":
        write("assets/fonts.css", open(os.path.join(FD, f)).read())
    else:
        shutil.copy(os.path.join(FD, f), os.path.join(PUB, "assets", "fonts", f))

# ---------- script ----------
write("script.js", open(os.path.join(os.path.dirname(__file__), "script.js")).read())

# ---------- remove files that should not be public ----------
for f in ("mintComfort.jpg", "lavenderRoutine.jpg", "es/placeholder.txt", "vercel.json", "assets/hulux-speaker-kit.pdf"):
    p = os.path.join(PUB, f)
    if os.path.exists(p):
        os.remove(p)
print("built")
