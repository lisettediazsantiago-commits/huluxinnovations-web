# Shared chrome for the HuLux site: head, skip link, nav, mobile menu, footer.
SITE = "https://huluxinnovations.com"

# page key -> (EN file, ES file)
PAGES = {
    "home":       ("index.html",      "es/index.html"),
    "about":      ("about.html",      "es/about.html"),
    "research":   ("research.html",   "es/investigacion.html"),
    "innovation": ("innovation.html", "es/innovacion.html"),
    "memorigems": ("memorigems.html", "es/memorigems.html"),
    "advisory":   ("advisory.html",   "es/asesoria.html"),
    "education":  ("education.html",  "es/education.html"),
    "contact":    ("contact.html",    "es/contacto.html"),
}

NAV = {
    "en": [("home", "Home"), ("about", "About"), ("research", "Research &amp; Frameworks"),
           ("innovation", "Innovation"), ("advisory", "Advisory &amp; Education")],
    "es": [("home", "Inicio"), ("about", "Quiénes somos"), ("research", "Investigación"),
           ("innovation", "Innovación"), ("advisory", "Asesoría y educación")],
}
T = {
    "en": dict(contact="Contact", skip="Skip to main content", menu_open="Open menu", menu_close="Close menu",
               other="es", other_short="ES", other_long="Español", other_title="Ver en español",
               explore="Explore", org="Organization", connect="Connect", leadership="Leadership",
               email="Email", rights="© 2026 HuLux Innovations, LLC. All rights reserved.",
               tagline="Innovation begins with understanding people.", mainnav="Main", mg="MyMemoriGems.com",
               newtab="(opens in a new tab)", logo_alt="HuLux Innovations mark", memorigems="MemoriGems"),
    "es": dict(contact="Contacto", skip="Saltar al contenido principal", menu_open="Abrir menú", menu_close="Cerrar menú",
               other="en", other_short="EN", other_long="English", other_title="View in English",
               explore="Explorar", org="Organización", connect="Contacto", leadership="Liderazgo",
               email="Correo electrónico", rights="© 2026 HuLux Innovations, LLC. Todos los derechos reservados.",
               tagline="La innovación comienza por comprender a las personas.", mainnav="Principal", mg="MyMemoriGems.com",
               newtab="(se abre en una pestaña nueva)", logo_alt="Logotipo de HuLux Innovations", memorigems="MemoriGems"),
}


# full labels where the desktop bar uses a short one (mobile menu and footer)
NAV_FULL = {"es": {"research": "Investigación y marcos conceptuales"}}

GLOBE = '<svg class="globe" aria-hidden="true" focusable="false" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9.5"/><path d="M2.5 12h19M12 2.5c2.6 2.7 3.9 5.9 3.9 9.5s-1.3 6.8-3.9 9.5c-2.6-2.7-3.9-5.9-3.9-9.5s1.3-6.8 3.9-9.5z"/></svg>'


def clean(path):
    p = path[:-5] if path.endswith(".html") else path
    if p == "index":
        return SITE + "/"
    if p.endswith("/index"):
        return SITE + "/" + p[:-6]
    return SITE + "/" + p


def rel(from_lang, to_path):
    """Relative href from a page in from_lang folder to a repo-relative path."""
    if from_lang == "es":
        return to_path[3:] if to_path.startswith("es/") else "../" + to_path
    return to_path


def head(lang, key, title, desc, extra=""):
    en, es = PAGES[key]
    me = en if lang == "en" else es
    up = "" if lang == "en" else "../"
    locale = "en_US" if lang == "en" else "es_US"
    img = f"{SITE}/assets/share-{lang}.jpg"
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{clean(me)}">
<link rel="alternate" hreflang="en" href="{clean(en)}">
<link rel="alternate" hreflang="es" href="{clean(es)}">
<link rel="alternate" hreflang="x-default" href="{clean(en)}">
<link rel="icon" type="image/jpeg" href="{up}assets/hulux-mark.jpg">
<meta property="og:type" content="website">
<meta property="og:site_name" content="HuLux Innovations">
<meta property="og:locale" content="{locale}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{clean(me)}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<script>document.documentElement.classList.add('js')</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@400;500;600&family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;1,300;1,400&family=Inter:wght@300;400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}styles.css">
{extra}</head>
<body>
"""


def nav(lang, key):
    t = T[lang]
    en, es = PAGES[key]
    me = en if lang == "en" else es
    other = es if lang == "en" else en
    oth = rel(lang, other)
    home = rel(lang, PAGES["home"][0 if lang == "en" else 1])
    up = "" if lang == "en" else "../"
    cur = "advisory" if key == "education" else key

    def links(full=False):
        out = []
        for k, label in NAV[lang]:
            if full:
                label = NAV_FULL.get(lang, {}).get(k, label)
            href = rel(lang, PAGES[k][0 if lang == "en" else 1])
            ac = ' aria-current="page"' if k == cur else ""
            out.append(f'<a href="{href}"{ac}>{label}</a>')
        return out

    contact_href = rel(lang, PAGES["contact"][0 if lang == "en" else 1])
    cac = ' aria-current="page"' if key == "contact" else ""
    desk = "\n      ".join(links())
    mob = "\n  ".join(links(full=True))
    return f"""<a class="skip-link" href="#main">{t['skip']}</a>
<!-- NAV -->
<header class="nav">
  <div class="wrap">
    <a class="brand" href="{home}">
      <img src="{up}assets/hulux-mark.jpg" alt="{t['logo_alt']}">
      <span class="btext">Hu<b>Lux</b> Innovations<sup class="tm">™</sup></span>
    </a>
    <nav class="nav-links" aria-label="{t['mainnav']}">
      {desk}
      <a class="lang-link" href="{oth}" hreflang="{t['other']}" lang="{t['other']}">{GLOBE}<span>{t['other_long']}</span></a>
      <a class="btn btn-primary" href="{contact_href}"{cac}>{t['contact']}</a>
    </nav>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="mobile-menu" aria-label="{t['menu_open']}" data-open-label="{t['menu_open']}" data-close-label="{t['menu_close']}"><span></span><span></span><span></span></button>
  </div>
</header>
<nav class="mobile-menu" id="mobile-menu" aria-label="{t['mainnav']}">
  {mob}
  <a class="lang-link" href="{oth}" hreflang="{t['other']}" lang="{t['other']}">{GLOBE}<span>{t['other_long']}</span></a>
  <a class="btn btn-primary" href="{contact_href}"{cac}>{t['contact']}</a>
</nav>
<main id="main" tabindex="-1">
"""


def footer(lang):
    t = T[lang]
    L = lambda k: rel(lang, PAGES[k][0 if lang == "en" else 1])
    labels = dict(NAV[lang]); labels.update(NAV_FULL.get(lang, {}))
    up = "" if lang == "en" else "../"
    return f"""</main>

<!-- FOOTER -->
<footer class="footer">
  <div class="wrap">
    <div class="top">
      <div>
        <a class="brand" href="{L('home')}"><span class="bmark" aria-hidden="true">H</span><span class="btext">Hu<b>Lux</b> Innovations<sup class="tm">™</sup></span></a>
        <p class="tagline">{t['tagline']}</p>
      </div>
      <div class="cols">
        <div class="col"><h2 class="fh">{t['explore']}</h2><a href="{L('research')}">{labels['research']}</a><a href="{L('innovation')}">{labels['innovation']}</a><a href="{L('memorigems')}">MemoriGems™</a><a href="{L('advisory')}">{labels['advisory']}</a></div>
        <div class="col"><h2 class="fh">{t['org']}</h2><a href="{L('about')}">{labels['about']}</a><a href="{L('about')}#leadership">{t['leadership']}</a><a href="{L('contact')}">{t['contact']}</a></div>
        <div class="col"><h2 class="fh">{t['connect']}</h2><a href="mailto:lisettediazsantiago@huluxinnovations.com">{t['email']}</a><a href="https://www.linkedin.com/company/hulux-innovations/" target="_blank" rel="noopener">LinkedIn<span class="sr-only"> {t['newtab']}</span></a><a href="https://mymemorigems.com/{'es' if lang=='es' else ''}" target="_blank" rel="noopener">{t['mg']}<span class="sr-only"> {t['newtab']}</span></a></div>
      </div>
    </div>
    <div class="bottom">
      <span>{t['rights']}</span>
    </div>
  </div>
</footer>

<script src="{up}script.js"></script>
</body>
</html>
"""


def page(lang, key, title, desc, body, extra=""):
    return head(lang, key, title, desc, extra) + nav(lang, key) + body.strip("\n") + "\n" + footer(lang)
