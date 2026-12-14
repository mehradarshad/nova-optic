#!/usr/bin/env python3
"""
Generate the bilingual ophthalmic equipment portfolio in dist/.
Run python3 build.py from the project directory.

Images are picked up automatically from src/assets/img/ by filename:
    cat-<slug>.jpg          one per category  (cat-laser.jpg)
    brand-logo-<slug>.png   brand logo        (brand-logo-elviro.png)
    product-<slug>.jpg      one per device    (product-lazentra-slit-lamp.jpg)
Cards without photographs use a text layout. See IMAGES.md.
"""

import base64
import json
import re
import shutil
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
DIST = ROOT / "dist"
SRC = ROOT / "src"
IMG_DIR = SRC / "assets" / "img"

site = json.loads((ROOT / "data" / "site.json").read_text("utf-8"))
catalog = json.loads((ROOT / "data" / "products.json").read_text("utf-8"))
NEWS = json.loads((ROOT / "data" / "news.json").read_text("utf-8"))["items"]
NEWS.sort(key=lambda event: event["date"], reverse=True)
UI_EN = json.loads((ROOT / "data" / "ui_en.json").read_text("utf-8"))["map"]
# longest first, so a long sentence is never broken up by one of its own words
UI_EN_ORDERED = sorted(UI_EN.items(), key=lambda kv: -len(kv[0]))
CATEGORIES = catalog["categories"]
BRANDS = catalog["brands"]
ICONS = {
    "compare": '<rect x="3" y="5" width="7" height="14" rx="2"/><rect x="14" y="5" width="7" height="14" rx="2"/><path d="M6.5 9v4M17.5 11v4"/>',
    "diagnostics": '<circle cx="12" cy="12" r="3"/><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7-10-7-10-7z"/>',
    "laser": '<path d="M13 2 4.1 13.4a.7.7 0 0 0 .55 1.13H11l-1 7.47 8.9-11.4a.7.7 0 0 0-.55-1.13H12z"/>',
    "refraction": '<circle cx="6" cy="15" r="4"/><circle cx="18" cy="15" r="4"/><path d="M10 15h4M2 11l2-5M22 11l-2-5"/>',
    "tonometry": '<path d="M12 21a9 9 0 1 1 9-9"/><path d="M12 12l4.5-4.5"/><circle cx="12" cy="12" r="1.2"/>',
    "units": '<path d="M5 11V6a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v5"/><path d="M3 11h18v6H3z"/><path d="M6 17v4M18 17v4"/>',
    "optics": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3.5"/>',
    "home": '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/>',
    "glasses": '<circle cx="6" cy="15" r="4"/><circle cx="18" cy="15" r="4"/><path d="M10 15h4M2 11l2-5M22 11l-2-5"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 2.5 15.3 0 18M12 3c-2.5 2.7-2.5 15.3 0 18"/>',
    "book": '<path d="M4 4.5A2.5 2.5 0 0 1 6.5 2H20v18H6.5A2.5 2.5 0 0 0 4 22z"/><path d="M4 17.5h16"/>',
    "building": '<path d="M4 21V5a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v16"/><path d="M16 9h2a2 2 0 0 1 2 2v10"/><path d="M8 7h4M8 11h4M8 15h4M2 21h20"/>',
    "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2 4.2 2 2 0 0 1 4 2h3a2 2 0 0 1 2 1.7c.1.9.3 1.8.6 2.6a2 2 0 0 1-.4 2.1L8 9.6a16 16 0 0 0 6 6l1.2-1.2a2 2 0 0 1 2.1-.4c.8.3 1.7.5 2.6.6A2 2 0 0 1 22 16.9z"/>',
    "download": '<path d="M12 3v12"/><path d="M7 11l5 5 5-5"/><path d="M4 21h16"/>',
    "chev-r": '<path d="M9 6l6 6-6 6"/>',
    "chev-l": '<path d="M15 6l-6 6 6 6"/>',
    "external": '<path d="M14 4h6v6"/><path d="M20 4l-8.5 8.5"/><path d="M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "list": '<path d="M8 6h13M8 12h13M8 18h13"/><circle cx="3.5" cy="6" r="1"/><circle cx="3.5" cy="12" r="1"/><circle cx="3.5" cy="18" r="1"/>',
    "chev-d": '<path d="M6 9l6 6 6-6"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>',
    "x": '<path d="M18 6L6 18M6 6l12 12"/>',
    "map-pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/>',
    "news": '<path d="M4 5a1 1 0 0 1 1-1h11a1 1 0 0 1 1 1v14H6a2 2 0 0 1-2-2z"/><path d="M17 9h2a1 1 0 0 1 1 1v7a2 2 0 0 1-2 2"/><path d="M8 8h5M8 12h5M8 16h3"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
    "mail": '<rect x="2.5" y="5" width="19" height="14" rx="2"/><path d="M3 6.5l9 6 9-6"/>',
    "printer": '<path d="M6 9V3h12v6"/><rect x="3" y="9" width="18" height="7" rx="2"/><path d="M6 14h12v7H6z"/>',
}

ARROW = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5M11 18l-6-6 6-6"/></svg>'

FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


# --------------------------------------------------------------------------
# locales
# --------------------------------------------------------------------------
LOCALE = "fa"          # flipped by main() while rendering each language

UI = {
    'fa': {
        'dir': 'rtl',
        'lang': 'fa-IR',
        'prefix': '',
        'other': 'en',
        'view': 'مشاهده',
        'view_all': 'مشاهده همه',
        'all_products': 'مشاهده همه محصولات',
        'other_items': 'سایر',
        'home': 'خانه',
        'products': 'محصولات',
        'brands': 'برندها',
        'news': 'اخبار و رویدادها',
        'search_ph': 'جستجوی دستگاه...',
        'search_aria': 'جستجو در محصولات',
        'clear': 'پاک کردن',
        'menu': 'منو',
        'skip': 'پرش به محتوای اصلی',
        'at_a_glance': 'در یک نگاه',
        'company': 'کمپانی',
        'maker_country': 'کشور سازنده',
        'category': 'دسته‌بندی',
        'website': 'وب‌سایت',
        'maker': 'کمپانی سازنده',
        'english_name': 'نام انگلیسی',
        'model': 'مدل',
        'tech_specs': 'مشخصات فنی',
        'devices': 'دستگاه',
        'sort_by': 'مرتب‌سازی بر اساس',
        'sort_default': 'پیش‌فرض',
        'sort_new': 'جدیدترین',
        'sort_old': 'قدیمی‌ترین',
        'sort_name': 'نام دستگاه',
        'sort_brand': 'کمپانی سازنده',
        'shortlist': 'لیست انتخاب',
        'add_shortlist': 'افزودن به لیست انتخاب',
        'print_table': 'چاپ جدول',
        'clear_list': 'پاک کردن لیست',
        'device': 'دستگاه',
        'catalog': 'کاتالوگ',
        'faq': 'سؤالات پرتکرار',
        'close': 'بستن',
        'not_found': 'صفحه پیدا نشد',
        'search_results': 'نتایج جستجو',
        'no_results': 'چیزی پیدا نشد. املای دیگری را امتحان کنید.',
        'see_all_for': 'دیدن همه نتایج برای',
        'enter_term': 'عبارتی وارد کنید',
        'results': 'نتیجه',
        'event_details': 'جزئیات رویداد',
        'event_type': 'نوع',
        'event_when': 'زمان',
        'event_where': 'مکان',
        'event_site': 'وب‌سایت رویداد',
        'back_news': 'بازگشت به اخبار',
        'other_events': 'رویدادهای دیگر',
        'prod_cats': 'دسته‌بندی محصولات',
        'makers': 'برند',
        'spec_note': 'این جدول نمونه‌ای از مشخصات مدل',
        'spec_note_end': ' است.',
        'page_word': 'صفحه',
        'pages_word': 'صفحه.',
        'cat_alt': 'کاتالوگ نوا اپتیک، صفحه',
        'slide_word': 'اسلاید',
        'slide_prev': 'اسلاید قبلی',
        'slide_next': 'اسلاید بعدی',
        'slider_label': 'معرفی محصولات',
        'd_products': 'فهرست کامل دستگاه‌های چشم‌پزشکی و بینایی‌سنجی از {n} برند نمونه، شامل فوندوس کمرا، لیزر، تونومتر، اتورفرکتومتر، اسلیت لمپ و یونیت چشم‌پزشکی.',
        'd_all': 'فهرست کامل {n} دستگاه چشم‌پزشکی و بینایی‌سنجی نوا اپتیک با امکان مرتب‌سازی.',
        'd_search': 'جستجو در میان تجهیزات چشم‌پزشکی و بینایی‌سنجی نوا اپتیک.',
        'rail_refraction': 'تجهیز کامل اتاق رفرکشن',
        'rail_refraction_sub': 'هر آنچه یک اتاق معاینه و بینایی‌سنجی لازم دارد',
        'rail_all': 'همه محصولات',
        'rail_related': 'دستگاه‌های مرتبط',
        'remove_shortlist': 'حذف از لیست انتخاب',
        'remove': 'حذف',
        'no_hits': 'نتیجه‌ای پیدا نشد',
        'locale_tag': 'fa-IR',
        'loc': 'fa',
        'event': 'رویداد',
        'sp_none_a': 'برای «',
        'sp_none_b': '» چیزی پیدا نشد. شاید املای دیگری را امتحان کنید، یا ',
        'sp_none_c': ' را ببینید.',
        'd_404': 'صفحه‌ای که دنبال آن بودید روی سایت نوا اپتیک وجود ندارد یا جابه‌جا شده است.',
        'about': 'درباره ما',
        'contact': 'تماس با ما',
        'portfolio': 'نسخهٔ نمایشی',
        'home_title': 'تجهیزات چشم\u200cپزشکی و بینایی\u200cسنجی',
        'd_catalog': 'دانلود کاتالوگ تجهیزات نوا اپتیک',
        'd_about': 'تیم نوا اپتیک برای طراحی، تجهیز و راه\u200cاندازی مطب\u200cهای چشم\u200cپزشکی و بینایی\u200cسنجی کنار شماست.',
        'd_contact': 'راه\u200cهای ارتباط با واحد فروش و پشتیبانی نوا اپتیک',
        'd_brands': 'معرفی {n} سازنده در کاتالوگ نمایشی تجهیزات چشم‌پزشکی.',
        'd_product': '{d}، ساخت {m}، {c}.',
        'rail_new': 'تجهیزات منتخب',
        'rail_new_sub': 'دستگاه‌های تشخیص و لیزر در کاتالوگ',
        'rail_all_sub': 'مرور دستگاه‌ها بر اساس نام و سازنده',
        'news_lead': 'گزارش کارگاه‌ها، نشست‌ها، نمایشگاه‌ها و معرفی محصولات نوا اپتیک',
        'brand_index': 'سازندگان تجهیزات',
        'by_maker': 'مرور بر اساس سازنده',
        'category_count': 'دستهٔ محصول',
        'country_count': 'کشور',
    },
    'en': {
        'dir': 'ltr',
        'lang': 'en',
        'prefix': '/en',
        'other': 'fa',
        'view': 'View',
        'view_all': 'View all',
        'all_products': 'View all products',
        'other_items': 'More',
        'home': 'Home',
        'products': 'Products',
        'brands': 'Brands',
        'news': 'News & Events',
        'search_ph': 'Search devices...',
        'search_aria': 'Search products',
        'clear': 'Clear',
        'menu': 'Menu',
        'skip': 'Skip to main content',
        'at_a_glance': 'At a glance',
        'company': 'Company',
        'maker_country': 'Country of manufacture',
        'category': 'Category',
        'website': 'Website',
        'maker': 'Manufacturer',
        'english_name': 'English name',
        'model': 'Model',
        'tech_specs': 'Technical specifications',
        'devices': 'devices',
        'sort_by': 'Sort by',
        'sort_default': 'Default',
        'sort_new': 'Newest',
        'sort_old': 'Oldest',
        'sort_name': 'Device name',
        'sort_brand': 'Manufacturer',
        'shortlist': 'Shortlist',
        'add_shortlist': 'Add to shortlist',
        'print_table': 'Print table',
        'clear_list': 'Clear list',
        'device': 'Device',
        'catalog': 'Catalogue',
        'faq': 'FAQ',
        'close': 'Close',
        'not_found': 'Page not found',
        'search_results': 'Search results',
        'no_results': 'Nothing found. Try a different spelling.',
        'see_all_for': 'See all results for',
        'enter_term': 'Type something to search',
        'results': 'results',
        'event_details': 'Event details',
        'event_type': 'Type',
        'event_when': 'When',
        'event_where': 'Where',
        'event_site': 'Event website',
        'back_news': 'Back to news',
        'other_events': 'Other events',
        'prod_cats': 'Product categories',
        'makers': 'Brands',
        'spec_note': "Illustrative specifications for model",
        'spec_note_end': '.',
        'page_word': 'Page',
        'pages_word': 'pages.',
        'cat_alt': 'Nova Optic catalogue, page',
        'slide_word': 'Slide',
        'slide_prev': 'Previous slide',
        'slide_next': 'Next slide',
        'slider_label': 'Product highlights',
        'd_products': 'The complete range of Nova Optic ophthalmic and optometry devices from {n} sample brands — fundus cameras, lasers, tonometers, autorefractors, slit lamps and ophthalmic units.',
        'd_all': 'All {n} Nova Optic ophthalmic and optometry devices in one sortable list.',
        'd_search': 'Search the Nova Optic range of ophthalmic and optometry equipment.',
        'rail_refraction': 'A complete refraction room',
        'rail_refraction_sub': 'Everything an examination and refraction room needs',
        'rail_all': 'All products',
        'rail_related': 'Related devices',
        'remove_shortlist': 'Remove from shortlist',
        'remove': 'Remove',
        'no_hits': 'No results',
        'locale_tag': 'en-GB',
        'loc': 'en',
        'event': 'Event',
        'sp_none_a': 'Nothing found for «',
        'sp_none_b': '». Try a different spelling, or browse ',
        'sp_none_c': '.',
        'd_404': 'The page you were looking for does not exist on the Nova Optic site, or it has moved.',
        'about': 'About us',
        'contact': 'Contact',
        'portfolio': 'Portfolio demo',
        'home_title': 'Ophthalmic and optometry equipment',
        'd_catalog': 'Download the Nova Optic equipment catalogue',
        'd_about': 'Meet the Nova Optic team and explore our approach to equipping eye care practices.',
        'd_contact': 'Contact our equipment and support teams.',
        'd_brands': 'Explore {n} manufacturers in the sample ophthalmic catalogue.',
        'd_product': '{d} by {m}, {c}.',
        'rail_new': 'Featured equipment',
        'rail_new_sub': 'Diagnostics and laser equipment in the catalogue',
        'rail_all_sub': 'Browse devices by name and manufacturer',
        'news_lead': 'Workshops, talks, exhibitions and product launches at Nova Optic.',
        'brand_index': 'Equipment manufacturers',
        'by_maker': 'Browse by manufacturer',
        'category_count': 'Categories',
        'country_count': 'Countries',
    },
}


def t(key):
    return UI[LOCALE][key]


def js(source):
    """The browser scripts are module constants, so they cannot see LOCALE the
    way the page templates can. They carry {{key}} placeholders instead, which
    are swapped for the current locale on the way out."""
    out = source
    for key, value in UI[LOCALE].items():
        if isinstance(value, str) and "{{" + key + "}}" in out:
            out = out.replace("{{" + key + "}}", value.replace("\\", "\\\\").replace("'", "\\'"))
    return out


def en():
    return LOCALE == "en"


def url(path):
    """Prefix a site-root path with the locale folder."""
    return UI[LOCALE]["prefix"] + path


def num(value):
    """Persian digits for the Persian site, plain digits for English."""
    return str(value) if en() else fa(value)


def brand_name():
    return site["name_en" if en() else "name_fa"]


def pick(obj, key):
    """Return the English variant when building the English site, else Persian."""
    if en():
        v = obj.get(key + "_en")
        if v:
            return v
    return obj.get(key, "")


def fa(value):
    """Persian numerals for anything a reader sees (never inside JSON-LD)."""
    return str(value).translate(FA_DIGITS)


def icon(name, size=22, stroke=1.6):
    path = ICONS.get(name, ICONS["optics"])
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="{stroke}" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">{path}</svg>'
    )


def slugify(text):
    s = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return re.sub(r"-{2,}", "-", s)


# ---- flatten products into first-class items with their own pages ----------
PRODUCTS = []
for _b in BRANDS:
    for _p in _b["products"]:
        PRODUCTS.append(
            {
                "idx": len(PRODUCTS),
                "year": _p.get("year"),
                "slug": f"{_b['slug']}-{slugify(_p['en'])}",
                "fa": _p["fa"],
                "en": _p["en"],
                "model": _p.get("model", ""),
                "specs": _p.get("specs", []),
                "description": _p.get("description", ""),
                "description_en": _p.get("description_en", ""),
                "brand": _b,
                "category": _b["category"],
            }
        )


def find_image(stem):
    for ext in (".jpg", ".jpeg", ".png", ".webp", ".avif", ".svg"):
        if (IMG_DIR / f"{stem}{ext}").exists():
            return f"/assets/img/{stem}{ext}"
    return None


def frame(stem, alt, extra="", eager=False):
    src = find_image(stem)
    cls = f"frame {extra}".strip()
    if src:
        return (
            f'<div class="{cls}"><img src="{src}" alt="{alt}" '
            f'loading="{"eager" if eager else "lazy"}" decoding="async"></div>'
        )
    return ""


def year_label(product):
    if not product.get("year"):
        return ""
    return local("ساخت ", "Made in ") + num(product["year"])


def search_index():
    """Serialize every searchable device, category, brand and news article."""
    data = [
        {
            "t": "product",
            "s": url(f"/product/{p['slug']}/"),
            "n": p["en"] if en() else p["fa"],
            "e": p["en"],
            "fa": p["fa"],
            "b": p["brand"]["name"],
            "a": " ".join(p["brand"].get("aliases", []) + [p["fa"], p["model"]]),
            "c": pick(category(p["category"]), "title"),
            "i": find_image(f"product-{p['slug']}") or "",
            "m": p.get("model", ""),
            "country": pick(p["brand"], "country"),
            "sp": [{"k": r.get("k_en") or r["k"], "v": r.get("v_en") or r["v"]}
                   if en() else {"k": r["k"], "v": r["v"]} for r in p.get("specs", [])],
            "r": f"product-{p['slug']}",
            "x": p["idx"],
            "year": p["year"],
            "yearLabel": year_label(p),
        }
        for p in PRODUCTS
    ]
    data += [
        {
            "t": "brand",
            "s": url(f"/brand/{b['slug']}/"),
            "n": b["name"],
            "e": b["name"],
            "b": pick(b, "country"),
            "a": " ".join(b.get("aliases", [])),
            "c": t("maker"),
            "i": find_image(f"brand-logo-{b['slug']}") or "",
            "r": f"brand-{b['slug']}",
            "x": 1000 + i,
        }
        for i, b in enumerate(BRANDS)
    ]
    data += [
        {
            "t": "category",
            "s": url(f"/category/{c['slug']}/"),
            "n": pick(c, "title"),
            "e": pick(c, "desc"),
            "b": "",
            "a": "",
            "c": t("category"),
            "i": find_image(f"cat-{c['slug']}") or "",
            "r": f"category-{c['slug']}",
            "x": 2000 + i,
        }
        for i, c in enumerate(CATEGORIES)
    ]
    data += [
        {
            "t": "news",
            "s": url(f"/news/{n['slug']}/"),
            "n": pick(n, "title"),
            "e": pick(n, "place"),
            "b": pick(n, "kind"),
            "a": "",
            "c": t("event"),
            "i": event_image(n) or "",
            "r": f"news-{n['slug']}",
            "x": 3000 + i,
        }
        for i, n in enumerate(NEWS)
    ]
    # Safe for the inline version in the offline preview too.
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")


def search_script():
    """Each language shares a cacheable search index across all its pages."""
    engine = (SRC / "search-engine.js").read_text("utf-8")
    box = js((SRC / "search-box.js").read_text("utf-8"))
    return f"{engine}\nwindow.NOVA = createSearch({search_index()}, '{LOCALE}');\n{box}"


def category(slug):
    return next(c for c in CATEGORIES if c["slug"] == slug)


def brands_in(slug):
    return [b for b in BRANDS if b["category"] == slug]


def products_in(slug):
    return [p for p in PRODUCTS if p["category"] == slug]


def countries():
    return sorted({b["country"] for b in BRANDS})


def mega_menu():
    links = "".join(
        f'<a class="mega__cat" href="{url("/category/" + c["slug"] + "/")}">'
        f'{icon(c["slug"], 20)}{pick(c, "title")}</a>'
        for c in CATEGORIES
    )
    return f"""<div class="mega">
<a class="mega__all" href="{url('/products/all/')}">{t('all_products')} {ARROW}</a>
<div class="mega__cols">{links}</div>
</div>"""


def nav_html(current):
    titles = site["nav_en"] if en() else [i["title"] for i in site["nav"]]
    out = []
    for item, title in zip(site["nav"], titles):
        href = url(item["url"])
        active = ' aria-current="page"' if href == current else ""
        if item.get("mega"):
            out.append(
                f'<span class="has-mega"><a href="{href}"{active}>'
                f'{icon(item["icon"], 18)}{title}{icon("chev-d", 15)}</a>'
                f"{mega_menu()}</span>"
            )
        else:
            out.append(f'<a href="{href}"{active}>{icon(item["icon"], 18)}{title}</a>')
    return "".join(out)


def search_box():
    return f"""<div class="search" id="header-search">
<div class="search__field">
{icon('search', 17)}
<input type="search" placeholder="{t('search_ph')}" aria-label="{t('search_aria')}" autocomplete="off">
<button class="search__clear" type="button" aria-label="{t('clear')}">{icon('x', 15)}</button>
</div>
<div class="search__panel" role="listbox"></div>
</div>"""


def lang_toggle(path):
    """An iOS-style switch. The knob sits on whichever language is active and
    the whole control is one link to the same page in the other language."""
    other = "fa" if en() else "en"
    target = ("" if other == "fa" else "/en") + path
    if not target:
        target = "/"
    return f"""<a class="lang" href="{target}" aria-label="{'نمایش به فارسی' if en() else 'Switch to English'}">
<span class="lang__side{'' if en() else ' is-on'}">فارسی</span>
<span class="lang__track" aria-hidden="true"><span class="lang__knob"></span></span>
<span class="lang__side{' is-on' if en() else ''}">English</span>
</a>"""


def local(fa_text, en_text):
    return en_text if en() else fa_text


def office(key):
    return pick(site["office"], key)


def header(current, bare_path="/"):
    return f"""<header class="site-header">
<div class="wrap site-header__inner">
<button type="button" class="nav-toggle" aria-label="{t('menu')}" aria-expanded="false" aria-controls="main-nav"><span></span></button>
{lang_toggle(bare_path)}
<nav class="nav" id="main-nav">{nav_html(current)}</nav>
<div class="header-tail">
<button type="button" class="search-toggle" aria-expanded="false" aria-label="{t('search_aria')}" aria-controls="header-search">{icon('search', 22)}</button>
{search_box()}
<a class="header-phone" aria-label="{t('contact')}" href="{url('/contact/')}">{icon('phone', 18)}<span dir="ltr">{office('phone')}</span></a>
<a class="logo" href="{url('/')}" aria-label="{brand_name()}">
<span class="wordmark" dir="ltr">Nova <b>Optic</b></span>
</a>
</div>
</div>
</header>"""


def footer():
    cats = "".join(
        f'<li><a href="{url("/category/" + c["slug"] + "/")}">{pick(c, "title")}</a></li>'
        for c in CATEGORIES
    )
    return f"""<footer class="site-footer">
<div class="wrap">
<div class="footer-grid">
<div>
<h4>{brand_name()}</h4>
<p>{pick(site, "description_fa") if not en() else site["description_en"]}</p>
<p><a class="foot-link" href="{url('/about/')}">{t('about')} {ARROW}</a></p>
</div>
<div>
<h4>{t('prod_cats')}</h4>
<ul>{cats}</ul>
</div>
<div>
<h4>{t('contact')}</h4>
<p>{office('address')}</p>
<p><bdi dir="ltr">{office('phone')}</bdi><br>{office('email')}<br>{office('hours')}</p>
<p><a class="foot-link" href="{url('/catalog/')}">{t('catalog')} {ARROW}</a></p>
<p><a class="foot-link" href="{url('/contact/')}">{t('contact')} {ARROW}</a></p>
</div>
</div>
<div class="footer-bottom">
<span>{local('این سایت نمونه‌کار است. برندها، مشخصات مدل‌ها، اطلاعات تماس و رویدادها فرضی‌اند و تصاویر برای نمایش چیدمان استفاده شده‌اند.', 'Portfolio demo. Brands, specifications, contact details and events are fictional. Graphics are illustrative.')}</span>
</div>
</div>
</footer>"""


def layout(*, title, description, path, body, jsonld=None, noindex=False, scripts=""):
    bare = path
    origin = site.get("public_origin", "").rstrip("/")
    canonical = origin + url(path)
    robots = "noindex, follow" if noindex else "index, follow, max-image-preview:large"
    blocks = ""
    for block in jsonld or []:
        blocks += (
            '<script type="application/ld+json">'
            + json.dumps(block, ensure_ascii=False)
            + "</script>"
        )
    return f"""<!DOCTYPE html>
<html lang="{t('lang')}" dir="{t('dir')}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{escape(description, quote=True)}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="fa-IR" href="{origin}{path}">
<link rel="alternate" hreflang="en" href="{origin}/en{path}">
<link rel="alternate" hreflang="x-default" href="{origin}{path}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#ffffff">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Nova Optic">
<meta property="og:title" content="{escape(title, quote=True)}">
<meta property="og:description" content="{escape(description, quote=True)}">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="{'en_US' if en() else 'fa_IR'}">
<meta name="twitter:card" content="summary">
<link rel="preload" href="/assets/vazirmatn-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/vazirmatn-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/styles.css">
<noscript><style>@media(max-width:1100px){{.site-header{{position:static}} .site-header .nav{{position:static;visibility:visible;opacity:1;pointer-events:auto}} .site-header__inner{{height:auto;flex-wrap:wrap}} .site-header :is(.nav-toggle,.search-toggle){{display:none}}}}</style></noscript>
{blocks}
</head>
<body>
<a class="skip-link" href="#main">{t('skip')}</a>
{header(url(path), bare)}
<main id="main">
{body}
</main>
{footer()}
<script src="/interactions.js" defer></script>
<script src="{url('/search.js')}"></script>
{js(scripts)}
</body>
</html>"""


# --------------------------------------------------------------------------
# components
# --------------------------------------------------------------------------

def slider():
    """Use localized HTML captions for photos without a built-in headline."""
    slides = ""
    slides_data = site["slides"]
    if en():
        slides_data = [dict(a, **b) for a, b in zip(site["slides"], site["slides_en"])]
    for sl in slides_data:
        src = find_image(sl["image"] + "-en") if en() else None
        noart = ""
        if not src:
            src = find_image(sl["image"])
            if en() or (src and src.endswith(".svg")) or sl["image"] in ("hero-optics", "hero-room"):
                noart = " slide--noart"
        bg = (
            f'<div class="slide__bg"><img src="{src}" alt="{sl["title"]}" decoding="async"></div>'
            if src
            else '<div class="slide__bg slide__bg--empty"></div>'
        )
        slides += f"""<a class="slide{noart}" href="{url(sl['url'])}" aria-label="{sl['title']}">
{bg}
<div class="slide__veil"></div>
<div class="slide__inner"><div class="slide__copy">
<span class="eyebrow">{sl['eyebrow']}</span>
<h2>{sl['title']}</h2>
<p>{sl['text']}</p>
<span class="btn btn--primary">{sl['cta']}</span>
</div></div>
</a>"""
    current = ' aria-current="true"'
    dots = "".join(
        f'<button type="button" aria-label="{t("slide_word")} {num(i + 1)}"'
        f'{current if i == 0 else ""}></button>'
        for i in range(len(site["slides"]))
    )
    return f"""<section class="slider" data-slider aria-label="{t('slider_label')}">
<div class="slider__track">{slides}</div>
<button class="slider__arrow slider__arrow--prev" data-step="-1" aria-label="{t('slide_prev')}">{icon('chev-r', 20, 2)}</button>
<button class="slider__arrow slider__arrow--next" data-step="1" aria-label="{t('slide_next')}">{icon('chev-l', 20, 2)}</button>
<div class="slider__dots">{dots}</div>
</section>"""


def trust_strip():
    items = [
        ("globe", num(len(BRANDS)), t("makers"),
         local("تجهیزات از اروپا، آسیا و آمریکا", "Equipment from Europe, Asia and the Americas")),
        ("clock", num(8), local("سال تجربه", "Years in business"),
         local("از سال ۱۳۹۷ در کنار مطب‌ها و کلینیک‌ها", "Equipping eye care practices since 2018")),
        ("book", num(10), local("سال پشتیبانی", "Years of support"),
         local("خدمات پس از فروش و بازدید دوره‌ای دستگاه‌ها", "After-sales service and regular equipment checks")),
        ("map-pin", num(len(countries())), t("country_count"),
         local("از جمله آلمان، ایتالیا، ژاپن و اسپانیا", "Including Germany, Italy, Japan and Spain")),
    ]
    cells = "".join(
        f"""<div class="stat" data-reveal style="--reveal-delay:{i * 80}ms">
<span class="stat__icon">{icon(ic, 20)}</span>
<div class="stat__num" data-count="{n}">{n}</div>
<div class="stat__title">{title}</div>
<div class="stat__label">{label}</div>
</div>"""
        for i, (ic, n, title, label) in enumerate(items)
    )
    return f"""<section class="section--tight stats-band"><div class="wrap">
<div class="stats">{cells}</div>
</div></section>"""


SORT_OPTIONS = [
    ("default", "sort_default"),
    ("newest", "sort_new"),
    ("oldest", "sort_old"),
    ("name", "sort_name"),
    ("brand", "sort_brand"),
]


def sortbar(count=None):
    opts = "".join(
        f'<button type="button" class="sortbar__opt" data-sort="{key}" '
        f'aria-pressed="{"true" if key == "default" else "false"}">{t(label)}</button>'
        for key, label in SORT_OPTIONS
    )
    options = "".join(f'<option value="{key}">{t(label)}</option>' for key, label in SORT_OPTIONS)
    return f"""<div class="sortbar">
<span class="sortbar__label">{t("sort_by")}</span>
<select aria-label="{t('sort_by')}">{options}</select>
<div class="sortbar__opts">{opts}</div>
</div>"""


def product_card(p):
    photo_class = "" if find_image("product-" + p["slug"]) else " p-card--text"
    return f"""<a class="p-card{photo_class}" href="{url("/product/" + p["slug"] + "/")}"
 data-name="{p['en'] if en() else p['fa']}" data-brand="{p['brand']['name']}" data-country="{p['brand']['country']}" data-year="{p['year'] or ''}" data-idx="{p['idx']}">
<div class="p-card__media">{frame(f"product-{p['slug']}", f"{p['en'] if en() else p['fa']} {p['brand']['name']}")}</div>
<div class="p-card__body">
<div class="device-meta"><span class="p-card__brand">{p['brand']['name']}</span>
<span class="device-year">{year_label(p)}</span></div>
<span class="p-card__name">{p['en'] if en() else p['fa']}</span>
{'' if en() else f'<span class="p-card__en">{p["en"]}</span>'}
<span class="p-card__foot"><span>{pick(p['brand'], 'country')}</span><span>{pick(category(p['category']), 'title')}</span></span>
</div>
</a>"""


def rail(title, subtitle, items, more_url=None, more_label="مشاهده همه", limit=4):
    shown = sorted(items, key=lambda p: not find_image("product-" + p["slug"]))[:limit]
    more = (
        f'<a class="row-head__link" href="{url(more_url)}">{more_label} {ARROW}</a>'
        if more_url
        else ""
    )
    return f"""<div class="row-head">
<div><h2>{title}</h2>{f"<p>{subtitle}</p>" if subtitle else ""}</div>
{more}
</div>
<div class="rail">{"".join(product_card(p) for p in shown)}</div>"""


def category_tiles():
    tiles = ""
    for _i, c in enumerate(CATEGORIES):
        src = find_image(f"cat-{c['slug']}")
        disc = (
            f'<div class="tile__disc"><img src="{src}" alt="{pick(c, "title")}" loading="lazy"></div>'
            if src
            else f'<div class="tile__disc tile__disc--empty">{icon(c["slug"], 34, 1.3)}</div>'
        )
        tiles += f"""<a class="tile" href="{url("/category/" + c["slug"] + "/")}" data-reveal style="--reveal-delay:{_i * 70}ms">
{disc}
<span class="tile__name">{pick(c, 'title')}</span>

</a>"""
    return f'<div class="tiles">{tiles}</div>'


def brand_marquee():
    """A continuous run of every brand - reads as breadth at a glance and needs
    no scrolling. Doubled so the loop is seamless."""
    cells = ""
    for i, b in enumerate(BRANDS + BRANDS):
        duplicate = ' tabindex="-1" aria-hidden="true"' if i >= len(BRANDS) else ""
        src = find_image(f"brand-logo-{b['slug']}")
        mark = (
            f'<div class="logo-cell__mark"><img src="{src}" alt="لوگوی {b["name"]}" loading="lazy"></div>'
            if src
            else f'<div class="logo-cell__mark"><span class="logo-cell__wordmark">{b["name"]}</span></div>'
        )
        cells += f"""<a class="logo-cell" href="{url("/brand/" + b["slug"] + "/")}"{duplicate}>
{mark}<span class="logo-cell__country">{pick(b, 'country')}</span></a>"""
    return f'<div class="marquee"><div class="marquee__track">{cells}</div></div>'


def brand_logo_grid(items=None):
    cells = ""
    for b in items or BRANDS:
        src = find_image(f"brand-logo-{b['slug']}")
        mark = (
            f'<div class="logo-cell__mark"><img src="{src}" alt="{b["name"]}" loading="lazy"></div>'
            if src
            else f'<div class="logo-cell__mark"><span class="logo-cell__wordmark">{b["name"]}</span></div>'
        )
        name_line = f'<span class="logo-cell__name">{b["name"]}</span>' if src else ""
        cells += f"""<a class="logo-cell" href="{url("/brand/" + b["slug"] + "/")}">
{mark}
{name_line}
<span class="logo-cell__country">{pick(b, 'country')}</span>
<span class="logo-cell__tip" role="tooltip">{pick(b, 'summary')}</span>
</a>"""
    return f'<div class="logo-grid">{cells}</div>'




KIND_TONE = {
    "معرفی محصول": "congress",
    "کارگاه": "seminar",
    "نشست": "symposium",
    "نمایشگاه": "expo",
}


def event_image(n):
    return find_image("news-" + n["slug"]) or (n.get("image") and find_image(n["image"]))


def event_photo(n, eager=False):
    src = event_image(n)
    if not src:
        return ""
    fit = " event-photo--device" if "/product-" in src else ""
    return f'<div class="event-photo{fit}"><img src="{src}" alt="{pick(n, "title")}" loading="{"eager" if eager else "lazy"}"></div>'


def news_card(n, level=3, featured=False):
    tone = KIND_TONE.get(n["kind"], "congress")
    excerpt = f'<p>{pick(n, "body")}</p>' if featured else ""
    return f"""<a class="card news-card{' news-feature' if featured else ''}" href="{url("/news/" + n["slug"] + "/")}">
{event_photo(n, eager=featured)}
<div class="card__body">
<span class="news-kind news-kind--{tone}">{pick(n, 'kind')}</span>
<h{level}>{pick(n, 'title')}</h{level}>
<div class="event-meta"><time datetime="{n['date']}">{icon("clock", 15)} {n["date_en" if en() else "date_fa"]}</time>
<span>{icon("map-pin", 15)} {pick(n, 'place')}</span></div>
{excerpt}
<span class="card__more">{local('مشاهدهٔ رویداد', 'View event')} {ARROW}</span>
</div></a>"""


def services():
    cards = "".join(
        f'<article class="card card--plain card--center"><div class="card__icon">{icon(item["icon"], 26)}</div>'
        f'<h3>{pick(item,"title")}</h3><p>{pick(item,"body")}</p></article>'
        for item in site["services"]
    )
    return f"""<section class="section section--surface"><div class="wrap" data-reveal>
<div class="row-head"><h2>{local('خدمات نوا اپتیک', 'Our services')}</h2>
<a class="row-head__link" href="{url('/contact/')}">{t('contact')} {ARROW}</a></div>
<div class="services">{cards}</div></div></section>"""


def page_home():
    newest = products_in("diagnostics")[:2] + products_in("laser")[:2]
    refraction = products_in("refraction")

    body = f"""{slider()}
{trust_strip()}

<section class="section--tight home-intro"><div class="wrap" data-reveal>
<div class="section-head section-head--center" style="max-width:none;margin-bottom:30px">
<span class="eyebrow">{local('Nova Optic · نوا اپتیک', 'Nova Optic')}</span>
<h1 style="font-size:clamp(1.5rem,1rem + 2.2vw,2.6rem)">{t('home_title')}</h1>
<p class="lead" style="margin-inline:auto;margin-top:1rem">{site['description_en' if en() else 'description_fa']}</p>
</div>
{category_tiles()}
</div></section>

<section class="section section--surface"><div class="wrap" data-reveal>
{rail(t("rail_new"), t("rail_new_sub"), newest, "/products/")}
</div></section>

<section class="section"><div class="wrap" data-reveal>
<div class="section-head section-head--center">
<span class="eyebrow">{t('brands')}</span>
<h2>{t('brand_index')}</h2>
<p>{num(len(BRANDS))} {t('makers')} {local('از', 'from')} {num(len(countries()))} {t('country_count')}</p>
</div>
{brand_marquee()}
<div class="btn-row" style="justify-content:center"><a class="btn btn--ghost" href="{url('/brands/')}">{local('مشاهدهٔ همهٔ برندها','View all brands')}</a></div>
</div></section>

<section class="section section--surface"><div class="wrap" data-reveal>
{rail(t("rail_refraction"), t("rail_refraction_sub"), refraction, "/category/refraction/")}
</div></section>

<section class="section"><div class="wrap" data-reveal>
<div class="section-head section-head--center">
<span class="eyebrow">{local('خدمات', 'Services')}</span>
<h2>{local('از انتخاب دستگاه تا پشتیبانی', 'From selection to support')}</h2>
</div>
<div class="services">{"".join(
    f'<div class="card card--plain card--center" data-reveal '
    f'style="--reveal-delay:{i * 90}ms">'
    f'<div class="card__icon">{icon(s["icon"], 24)}</div>'
    f'<h3>{pick(s, "title")}</h3><p>{pick(s, "body")}</p></div>'
    for i, s in enumerate(site["services"])
)}</div>
</div></section>

<section class="section band"><div class="wrap cta">
<span class="eyebrow">{local('مشاورهٔ خرید', 'Equipment selection')}</span>
<h2>{local('برای اتاق معاینه چه دستگاه‌هایی لازم دارید؟', 'What does your examination room need?')}</h2>
<p>{local('ابعاد اتاق و نوع معاینه را بنویسید تا از بین مدل‌های کاتالوگ، گزینه‌های مناسب را با هم بررسی کنیم.', 'Share your room dimensions and the examinations you perform so we can narrow down the options together.')}</p>
<p style="margin-top:1.4rem"><a href="{url('/contact/')}" style="color:var(--brand);font-weight:500">{t('contact')}</a></p>
</div></section>"""

    return layout(
        title=f"{brand_name()} | {t('home_title')}",
        description=site["description_en"] if en() else site["description_fa"],
        path="/", body=body,
    )


def page_products():
    rails = ""
    for i, c in enumerate(CATEGORIES):
        items = products_in(c["slug"])
        surface = " section--surface" if i % 2 == 0 else ""
        rails += f"""<section class="section{surface}"><div class="wrap" data-reveal>
{rail(pick(c, 'title'), pick(c, 'desc'), items, f"/category/{c['slug']}/")}
</div></section>"""

    body = f"""<div class="products-hero">{slider()}</div>
<section class="section section--tight products-intro"><div class="wrap" data-reveal>
<div class="section-head section-head--center">
<span class="eyebrow">دسته‌بندی</span>
<h1>دسته‌بندی بر اساس نوع دستگاه</h1>
<a class="row-head__link mobile-all" href="{url('/products/all/')}">{t('all_products')} {ARROW}</a>
</div>
{category_tiles()}
</div></section>

<section class="section"><div class="wrap" data-reveal>
{rail(t("rail_all"), t("rail_all_sub"), PRODUCTS, "/products/all/")}
</div></section>

<section class="section section--surface"><div class="wrap" data-reveal>
<div class="section-head section-head--center">
<span class="eyebrow">{t('brands')}</span>
<h2>{t('by_maker')}</h2>
<p>{local('برای آشنایی با هر سازنده و محصولاتش، نام آن را انتخاب کنید.', 'Select a manufacturer to explore its profile and devices.')}</p>
</div>
{brand_logo_grid()}
</div></section>

{rails}
"""

    items_ld = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": t("products"),
        "numberOfItems": len(PRODUCTS),
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i + 1,
                "name": f"{p['en'] if en() else p['fa']} {p['brand']['name']}",
                "url": url("/product/" + p["slug"] + "/"),
            }
            for i, p in enumerate(PRODUCTS)
        ],
    }
    return layout(
        title=f"{t('products')} | {brand_name()}",
        description=t("d_products").replace("{n}", str(num(len(BRANDS)))),
        path="/products/",
        body=body,
        jsonld=[items_ld],
    )


def page_all_products():
    cards = "".join(product_card(p) for p in PRODUCTS)
    body = f"""<section class="section section--tight"><div class="wrap">
<nav class="crumbs"><a href="{url('/')}">خانه</a><span>/</span><a href="{url('/products/')}">محصولات</a><span>/</span>همه محصولات</nav>
<div class="section-head section-head--center" style="margin-bottom:0">
<h1>همه محصولات</h1>
<p class="lead" style="margin-top:.9rem">{num(len(PRODUCTS))} {t('devices')} · {num(len(BRANDS))} {t('makers')}</p>
</div>
</div></section>
<section class="section--tight" style="padding-bottom:70px"><div class="wrap">
{sortbar(len(PRODUCTS))}
<div class="grid grid--4">{cards}</div>
</div></section>
"""
    ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": t("all_products"),
        "url": url("/products/all/"),
    }
    return layout(
        title="همه محصولات | نوا اپتیک",
        description=t("d_all").replace("{n}", str(num(len(PRODUCTS)))),
        path="/products/all/",
        body=body,
        jsonld=[ld],
    )


SEARCH_PAGE_SCRIPT = """<script>
(function () {
  var params = new URLSearchParams(location.search);
  var q = (params.get('q') || '').trim();
  var head = document.getElementById('sq');
  var grid = document.getElementById('results');
  var count = document.getElementById('rcount');
  var field = document.querySelector('.search input');
  if (field && q) {
    field.value = q;
    document.querySelector('.lang').search = location.search;
    field.closest('.search').classList.add('has-value');
  }
  head.textContent = q ? '\u00AB' + q + '\u00BB' : '\u2014';
  if (!q) { grid.innerHTML = ''; count.textContent = '{{enter_term}}'; return; }
  var hits = window.NOVA.search(q);
  count.textContent = hits.length ? hits.length.toLocaleString('{{locale_tag}}') + ' {{results}}' : '{{no_hits}}';
  if (!hits.length) {
    grid.innerHTML = '<p style="grid-column:1/-1;color:var(--ink-3)">' +
      '{{sp_none_a}}' + window.NOVA.esc(q) + '{{sp_none_b}}' +
      '<a style="color:var(--brand)" href="{{prefix}}/products/all/">{{rail_all}}</a>{{sp_none_c}}</p>';
    return;
  }
  grid.innerHTML = hits.map(function (d, rank) {
    var media = d.i
      ? '<div class="frame"><img src="' + d.i + '" alt="' + window.NOVA.esc(d.n) + '" loading="lazy"></div>'
      : '';
    return '<a class="p-card" href="' + d.s + '" data-name="' + window.NOVA.esc(d.n) +
      '" data-brand="' + window.NOVA.esc(d.b) + '" data-year="' + (d.year || '') + '" data-idx="' + rank + '">' + media +
      '<div class="p-card__body">' +
      '<div class="device-meta"><span class="p-card__brand">' + window.NOVA.esc(d.b) + '</span>' +
        '<span class="device-year">' + (d.yearLabel || '') + '</span></div>' +
      '<span class="p-card__name">' + window.NOVA.esc(d.n) + '</span>' +
      '<span class="p-card__en">' + window.NOVA.esc(d.e) + '</span>' +
      '<span class="p-card__foot"><span>' + window.NOVA.esc(d.c) + '</span></span>' +
      '</div></a>';
  }).join('');
})();
</script>"""


def page_search():
    body = f"""<section class="section section--tight"><div class="wrap">
<nav class="crumbs"><a href="{url('/')}">خانه</a><span>/</span>جستجو</nav>
<div class="section-head section-head--center" style="margin-bottom:0">
<span class="eyebrow">نتایج جستجو</span>
<h1>جستجو برای <span id="sq"></span></h1>
<p class="lead" style="margin-top:.6rem"><span id="rcount"></span></p>
</div>
</div></section>
<section class="section--tight" style="padding-bottom:70px"><div class="wrap">
""" + sortbar() + """
<div class="grid grid--4" id="results"></div>
</div></section>"""
    return layout(
        title=f"{t('search_results')} | {brand_name()}",
        description=t("d_search"),
        path="/search/",
        body=body,
        noindex=True,
        scripts=SEARCH_PAGE_SCRIPT,
    )


def page_brands_index():
    body = f"""<section class="section section--tight"><div class="wrap">
<nav class="crumbs"><a href="{url('/')}">خانه</a><span>/</span>برندها</nav>
<div class="section-head section-head--center" style="margin-bottom:0">
<span class="eyebrow">{t('brands')}</span>
<h1>{t('brand_index')}</h1>
<p class="lead" style="margin-top:.9rem">{num(len(BRANDS))} کمپانی سازنده از {num(len(countries()))} کشور. {local('برای آشنایی با هر سازنده و محصولاتش، نام آن را انتخاب کنید.', 'Select a manufacturer to explore its profile and devices.')}</p>
</div>
</div></section>
<section class="section--tight" style="padding-bottom:60px"><div class="wrap">{brand_logo_grid()}</div></section>
"""
    return layout(
        title=f"{t('brands')} | {brand_name()}",
        description=t("d_brands").replace("{n}", str(num(len(BRANDS)))),
        path="/brands/",
        body=body,
    )


def page_category(c):
    items = products_in(c["slug"])
    brands = brands_in(c["slug"])
    cards = "".join(product_card(p) for p in items)
    body = f"""<section class="section section--tight"><div class="wrap">
<nav class="crumbs"><a href="{url('/')}">خانه</a><span>/</span><a href="{url('/products/')}">محصولات</a><span>/</span>{pick(c, 'title')}</nav>
<div class="section-head section-head--center" style="margin-bottom:0">
<h1>{pick(c, 'title')}</h1>
<p class="lead" style="margin-top:.9rem">{pick(c, 'desc')} — {num(len(items))} {t('devices')} · {num(len(brands))} {t('makers')}</p>
</div>
</div></section>

<section class="section--tight" style="padding-bottom:70px"><div class="wrap">
{sortbar(len(items))}
<div class="grid grid--4">{cards}</div>
</div></section>

<section class="section section--surface"><div class="wrap">
<div class="section-head section-head--center"><h2>کمپانی‌های این دسته</h2></div>
{brand_logo_grid(brands)}
</div></section>
"""

    ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": pick(c, "title"),
        "url": url("/category/" + c["slug"] + "/"),
        "mainEntity": {
            "@type": "ItemList",
            "numberOfItems": len(items),
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": i + 1,
                    "name": f"{p['en'] if en() else p['fa']} {p['brand']['name']}",
                    "url": url("/product/" + p["slug"] + "/"),
                }
                for i, p in enumerate(items)
            ],
        },
    }
    return layout(
        title=f"{pick(c, 'title')} | {brand_name()}",
        description=f"{pick(c, 'desc')} — {num(len(items))} {t('devices')}, {num(len(brands))} {t('makers')}.",
        path=f"/category/{c['slug']}/",
        body=body,
        jsonld=[ld],
    )


def fact_rows(rows):
    return '<dl class="facts">' + "".join(
        f'<div><dt>{label}</dt><dd dir="auto">{value}</dd></div>'
        for label, value in rows
    ) + '</dl>'


def page_brand_products(b):
    items = [p for p in PRODUCTS if p["brand"] == b]
    title = local("محصولات " + b["name"], b["name"] + " products")
    body = f"""<section class="section--tight inner-page"><div class="wrap">
<nav class="crumbs"><a href="{url('/')}">{t('home')}</a><span>/</span>
<a href="{url('/brands/')}">{t('brands')}</a><span>/</span>
<a href="{url('/brand/' + b['slug'] + '/')}">{b['name']}</a><span>/</span>{t('products')}</nav>
<div class="section-head"><h1>{title}</h1></div>
{sortbar(len(items))}
<div class="brand-products">{"".join(product_card(item) for item in items)}</div>
</div></section>"""
    return layout(title=f"{title} | {brand_name()}", description=pick(b, "summary"),
                  path=f"/brand/{b['slug']}/products/", body=body)


def page_brand(b):
    c = category(b["category"])
    items = [p for p in PRODUCTS if p["brand"]["slug"] == b["slug"]]
    logo = find_image("brand-logo-" + b["slug"])
    mark = (
        f'<img src="{logo}" alt="{b["name"]}">'
        if logo else f'<span dir="ltr">{b["name"][:2].upper()}</span>'
    )
    category_url = url("/category/" + c["slug"] + "/")
    facts = [
        (local("کشور سازنده", "Country"), pick(b, "country")),
        (local("دسته‌بندی", "Category"), f'<a href="{category_url}">{pick(c, "title")}</a>'),
        (local("تعداد محصولات", "Products"), num(len(items))),
    ]
    if b.get("website"):
        facts.append((local("وب‌سایت", "Website"), f'<a href="{b["website"]}">{b["website"]}</a>'))
    description = "".join(f"<p>{text}</p>" for text in pick(b, "long") or [])
    body = f"""<section class="section--tight inner-page"><div class="wrap">
<nav class="crumbs"><a href="{url('/')}">{t('home')}</a><span>/</span><a href="{url('/brands/')}">{t('brands')}</a><span>/</span>{b['name']}</nav>
<div class="split feature-layout">
<div class="stack">
<div class="brand-heading">
<div class="brand-mark">{mark}</div>
<h1><bdi>{b['name']}</bdi></h1>
</div>
<p class="lead">{pick(b, 'summary')}</p>
{description}
<div class="brand-actions">
<a class="btn btn--primary" href="{url('/brand/' + b['slug'] + '/products/')}">
{local("مشاهدهٔ محصولات", "View")} <bdi>{b["name"]}</bdi>{local("", " products")} {ARROW}</a>
<a class="btn btn--ghost" href="{url('/contact/')}">{local("مشاورهٔ انتخاب دستگاه", "Equipment enquiry")}</a>
</div>
</div>
<aside class="aside-card">
<h2 class="aside-title">{local('در یک نگاه', 'At a glance')}</h2>
{fact_rows(facts)}
</aside>
</div></div></section>"""

    crumbs = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": t("home"), "item": url("/")},
            {"@type": "ListItem", "position": 2, "name": t("brands"), "item": url("/brands/")},
            {"@type": "ListItem", "position": 3, "name": b["name"]},
        ],
    }
    brand_ld = {
        "@context": "https://schema.org",
        "@type": "Brand",
        "name": b["name"],
        "description": pick(b, "summary"),
        "url": url("/brand/" + b["slug"] + "/"),
    }
    return layout(
        title=f"{b['name']} · {pick(b, 'country')} | {brand_name()}",
        description=(pick(b, "long")[0][:155] + " …") if isinstance(pick(b, "long"), list) else pick(b, "summary"),
        path=f"/brand/{b['slug']}/",
        body=body,
        jsonld=[crumbs, brand_ld],
    )


def compare_dialog():
    search = local('جستجو با نام دستگاه، مدل یا برند', 'Search by device, model or brand')
    return f"""<dialog class="comparison" aria-label="{local('مقایسه دستگاه‌ها', 'Compare devices')}">
<div class="comparison__header">
<h2>{icon('compare', 23)}{local('مقایسه دستگاه‌ها', 'Compare devices')}</h2>
<button class="compare-close" type="button" aria-label="{local('بستن', 'Close')}">{icon('x', 21)}</button>
</div>
<section class="compare-picker">
<div class="compare-source"><span>{local('مقایسه با', 'Compare with')}</span><strong dir="auto"></strong><bdi dir="ltr"></bdi></div>
<label class="compare-search">{icon('search', 20)}<input type="search" autocomplete="off" placeholder="{search}" aria-label="{search}"></label>
<div class="compare-options" role="group" aria-label="{local('انتخاب دستگاه دوم', 'Select a second device')}"></div>
<p class="compare-empty" role="status" hidden>{local('دستگاهی پیدا نشد. نام یا کد مدل دیگری را امتحان کنید.', 'No devices found. Try another name or model code.')}</p>
</section>
<section class="compare-result" hidden>
<div class="compare-tools">
<button type="button" class="compare-change">{icon('compare', 17)}{local('تغییر دستگاه', 'Change device')}</button>
<label><input type="checkbox">{local('فقط تفاوت‌ها', 'Differences only')}</label>
</div>
<div class="compare-scroll" tabindex="0">
<table aria-label="{t("tech_specs")}"><thead></thead><tbody></tbody></table>
<p class="compare-note">{local('مشخصات نمونه‌اند. خط تیره یعنی این ویژگی برای آن مدل ثبت نشده است.', 'Illustrative specifications. A dash means no value is listed for this model.')}</p>
</div>
</section>
</dialog>"""


def product_panel(p):
    rows = "".join(
        f'<div><dt>{escape(pick(row,"k"))}</dt><dd><bdi>{escape(pick(row,"v"))}</bdi></dd></div>'
        for row in p["specs"]
    )
    b = p["brand"]
    model = escape(p["model"])
    device = escape(f'{b["name"]} {p["model"]}')
    return f"""<aside class="device-panel">
<section class="device-specs">
<div class="device-panel__title"><h2>{icon("list", 21)}{t('tech_specs')}</h2>
<bdi class="device-code" dir="ltr">{model}</bdi></div>
<dl>
<div><dt>{local('سازنده', 'Manufacturer')}</dt>
<dd><a href="{url('/brand/' + b['slug'] + '/')}"><bdi>{b['name']}</bdi> {ARROW}</a></dd></div>
<div><dt>{local('کشور سازنده', 'Country')}</dt><dd>{pick(b,'country')}</dd></div>
<div><dt>{local('سال ساخت', 'Year of manufacture')}</dt><dd>{num(p['year'])}</dd></div>
{rows}</dl>
<p class="device-note">{local('مشخصات این مدل برای نمایش در نمونه‌کار ثبت شده‌اند.', 'Specifications are illustrative for this portfolio.')}</p>
</section>
<form class="enquiry device-enquiry" data-enquiry data-device="{device}" autocomplete="off">
<div class="device-panel__title"><h2>{icon("phone", 20)}{local('مشاورهٔ خرید', 'Equipment enquiry')}</h2><bdi dir="ltr">{device}</bdi></div>
<label>{local('سؤالتان دربارهٔ این مدل چیست؟', 'What would you like to know about this model?')}
<textarea required rows="2" maxlength="600" placeholder="{local('مثلاً چه لوازمی همراه این مدل است؟', 'Which accessories are included?')}"></textarea></label>
<div class="device-submit"><button class="btn btn--primary" type="submit">{local('پیش‌نمایش درخواست', 'Preview enquiry')} {ARROW}</button>
<span>{local('نمایشی است و ارسال نمی‌شود.', 'Demo only. Nothing is sent.')}</span></div>
<output aria-live="polite" dir="auto"></output>
</form>
</aside>"""


def page_product(p):
    b = p["brand"]
    c = category(p["category"])
    name = escape(p['en'] if en() else p['fa'])
    description = pick(p, "description") or pick(b, "summary")
    subtitle = f'{b["name"]} · {p["model"]}'
    if not en():
        subtitle = f'{p["en"]} · {subtitle}'
    body = f"""<section class="section section--tight device-page"><div class="wrap">
<nav class="crumbs"><a href="{url('/')}">خانه</a><span>/</span><a href="{url('/products/')}">محصولات</a><span>/</span><a href="{url("/category/" + c["slug"] + "/")}">{pick(c, 'title')}</a><span>/</span>{name}</nav>
<div class="product-detail">
<article class="device-intro">
<div class="device-heading">
<a class="chip" href="{url('/category/' + c['slug'] + '/')}">{pick(c,'title')}</a>
<button class="btn btn--ghost compare-open" type="button" data-compare="product-{p['slug']}" aria-haspopup="dialog">{icon("compare",20)}{local("مقایسه", "Compare")}</button>
</div>
<h1>{name}</h1>
<p class="device-subtitle"><bdi dir="ltr">{escape(subtitle)}</bdi></p>
{frame(f"product-{p['slug']}", f"{name} — {b['name']}", extra="frame--wide", eager=True)}
<h2>{local("معرفی محصول", "Overview")}</h2>
<p class="device-description">{escape(description)}</p>
</article>
{product_panel(p)}
</div>
</div></section>
"""

    related = [item for item in products_in(c["slug"]) if item["slug"] != p["slug"]]
    if related:
        body += f"""<section class="section section--surface"><div class="wrap">
{rail(t("rail_related"), "", related, "/category/" + c["slug"] + "/")}
</div></section>"""

    crumbs = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": t("home"), "item": url("/")},
            {"@type": "ListItem", "position": 2, "name": t("products"), "item": url("/products/")},
            {"@type": "ListItem", "position": 3, "name": pick(c, "title"), "item": url("/category/" + c["slug"] + "/")},
            {"@type": "ListItem", "position": 4, "name": p["en"] if en() else p["fa"]},
        ],
    }
    product_ld = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": f"{p['en'] if en() else p['fa']} {b['name']}",
        "alternateName": p["en"],
        "url": url("/product/" + p["slug"] + "/"),
        "category": pick(c, "title"),
        "description": description,
        "model": p["model"],
        "brand": {"@type": "Brand", "name": b["name"]},
        "manufacturer": {"@type": "Organization", "name": b["name"]},
        "countryOfOrigin": pick(b, "country"),
    }
    return layout(
        title=f"{p['en'] if en() else p['fa']} — {b['name']} | {brand_name()}",
        description=t("d_product").replace("{d}", p['en'] if en() else p['fa']).replace("{m}", b['name']).replace("{c}", pick(b, 'country')),
        path=f"/product/{p['slug']}/",
        body=body,
        jsonld=[crumbs, product_ld],
        scripts=compare_dialog() + '<script src="/comparison.js" defer></script>',
    )


def page_news():
    first = news_card(NEWS[0], level=2, featured=True) if NEWS else ""
    cards = "".join(news_card(n, level=2) for n in NEWS[1:])
    body = f"""<section class="section--tight inner-page"><div class="wrap">
<nav class="crumbs"><a href="{url('/')}">{t('home')}</a><span>/</span>{t("news")}</nav>
<h1>{t("news")}</h1>
{first}
<div class="event-grid">{cards}</div>
</div></section>"""
    ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": t("news"),
        "url": url("/news/"),
    }
    return layout(
        title=f"{t('news')} | {brand_name()}",
        description=t("news_lead"),
        path="/news/",
        body=body,
        jsonld=[ld],
    )


def page_news_item(n):
    others = [o for o in NEWS if o["slug"] != n["slug"]][:4]
    link = (
        f'<div class="contact-line"><span class="contact-line__k">وب‌سایت رویداد</span>'
        f'<span class="contact-line__v"><a href="{n["link"]}" target="_blank" rel="noopener" dir="ltr">{n["link"].replace("https://", "")}</a></span></div>'
        if n.get("link")
        else ""
    )
    body = f"""<section class="section section--tight"><div class="wrap">
<nav class="crumbs"><a href="{url('/')}">خانه</a><span>/</span><a href="{url('/news/')}">اخبار و رویدادها</a><span>/</span>{pick(n, 'kind')}</nav>
<div class="split feature-layout">
<div class="stack">
<h1>{pick(n, 'title')}</h1>
{event_photo(n, eager=True)}
<p>{pick(n, 'body')}</p>
<div class="btn-row"><a class="btn btn--ghost" href="{url('/news/')}">بازگشت به اخبار {ARROW}</a></div>
</div>
<aside class="aside-card">
<h2 class="aside-title">جزئیات رویداد</h2>
<div class="contact-line" style="margin-top:10px"><span class="contact-line__k">نوع</span><span class="contact-line__v">{pick(n, 'kind')}</span></div>
<div class="contact-line"><span class="contact-line__k">زمان</span><span class="contact-line__v">{n['date_en'] if en() else n['date_fa']}</span></div>
<div class="contact-line"><span class="contact-line__k">مکان</span><span class="contact-line__v">{pick(n, 'place')}</span></div>
{link}
</aside>
</div>
</div></section>

<section class="section section--surface"><div class="wrap">
<div class="row-head"><div><h2>رویدادهای دیگر</h2></div>
<a class="row-head__link" href="{url('/news/')}">مشاهده همه {ARROW}</a></div>
<div class="event-grid event-grid--related">{"".join(news_card(o) for o in others)}</div>
</div></section>"""
    ld = {
        "@context": "https://schema.org",
        "@type": "Event",
        "startDate": n["date"],
        "name": pick(n, "title"),
        "location": {"@type": "Place", "name": pick(n, "place")},
        "description": pick(n, "body"),
    }
    return layout(
        title=f"{pick(n, 'title')} | {brand_name()}",
        description=(pick(n, "body") or "")[:150],
        path=f"/news/{n['slug']}/",
        body=body,
        jsonld=[ld],
    )



def page_catalog():
    message = local("این دکمه برای نمایش است. فهرست دستگاه‌ها در بخش محصولات در دسترس است.", "This is a demo. Browse all equipment under Products.")
    body = f"""<section class="catalog-stage">
<img class="catalog-backdrop" src="{find_image('hero-room')}" alt="">
<div class="catalog-panel">
<span class="eyebrow" dir="ltr">Nova Optic</span>
<h1>{local('کاتالوگ تجهیزات', 'Equipment catalogue')}</h1>
<button type="button" class="btn btn--primary" data-catalogue="{message}">
{icon("download", 21)}{local("دانلود کاتالوگ", "Download catalogue")}</button>
<p role="status" hidden></p>
<a class="catalog-link" href="{url('/products/all/')}">{t('all_products')} {ARROW}</a>
</div></section>"""
    return layout(title=f"{t('catalog')} | {brand_name()}", description=t('d_catalog'), path="/catalog/", body=body)


def page_about():
    story = local(
        "نوا اپتیک را در سال ۱۳۹۷ با یک کارگاه کوچک سرویس تجهیزات بینایی‌سنجی آغاز کردیم. وقتی برای نصب دستگاه‌ها به مطب‌ها می‌رفتیم، بارها دیدیم که محل میز، فاصلهٔ صندلی و دسترسی به ابزارها چقدر روی کار روزانهٔ تیم تأثیر می‌گذارد.",
        "We started Nova Optic in 2018 as a small optometry equipment workshop. During installations, we saw how the position of a table, the space around a chair and the reach of an instrument shaped the daily work of a practice.",
    )
    approach = local(
        "امروز هر پروژه را با بررسی فضای مرکز شروع می‌کنیم. تیم ما برای یک مطب تک‌اتاقه یا یک درمانگاه چندبخشی، از انتخاب تجهیزات تا آموزش کارکنان در کنار شماست.",
        "Today, we start with a walkthrough of the space. From a single examination room to a busy clinic, our team helps select the equipment, coordinate installation and train staff.",
    )
    milestones = [
        (1397, 2018, "شروع کارگاه فنی", "Service workshop opened"),
        (1400, 2021, "تجهیز اولین درمانگاه", "First clinic installation"),
        (1403, 2024, "آغاز دوره‌های آموزش حضوری", "On-site training launched"),
    ]
    history = "".join(
        f'<div class="history__item"><div class="history__num">{year_en if en() else num(year)}</div>'
        f'<div class="history__label">{local(label, label_en)}</div></div>'
        for year, year_en, label, label_en in milestones
    )
    facts = [
        (local("نام", "Name"), brand_name()),
        (local("حوزهٔ فعالیت", "Field"), t("home_title")),
        (t("brands"), num(len(BRANDS))),
        (local("ساعت کاری", "Hours"), office("hours")),
        (local("نشانی", "Office"), office("address")),
        (local("تلفن", "Phone"), office("phone")),
        (local("ایمیل", "Email"), office("email")),
    ]
    body = f"""<section class="section--tight inner-page"><div class="wrap">
<nav class="crumbs"><a href="{url('/')}">{t('home')}</a><span>/</span>{t("about")}</nav>
<div class="split feature-layout">
<div class="stack">
<h1>{local("دربارهٔ نوا اپتیک", "About Nova Optic")}</h1>
<p class="lead">{approach}</p>
<img class="company-photo" src="{find_image('hero-room')}" alt="{local('طرح گرافیکی عدسی','Optical lens illustration')}">
<h2>{local("سابقهٔ ما", "Our history")}</h2>
<p>{story}</p>
<div class="history">{history}</div>
<h2>{local('پشتیبانی پس از نصب', 'After installation')}</h2>
<p>{local('هنگام تحویل، تیم مطب کار با دستگاه را تمرین می‌کند. برای هر دستگاه یک پروندهٔ سرویس تشکیل می‌دهیم و تاریخ بازدید بعدی را با مسئول مطب هماهنگ می‌کنیم.', 'During handover, staff practise using each instrument. We start a service log and agree on a date for the next visit with the practice manager.')}</p>
</div>
<aside class="aside-card">
<h2 class="aside-title">{local('نوا اپتیک در یک نگاه','Nova Optic at a glance')}</h2>
{fact_rows(facts)}
<a class="btn btn--primary" href="{url('/contact/')}">{t('contact')} {ARROW}</a>
</aside></div>
</div></section>{services()}{trust_strip()}"""
    return layout(title=f"{t('about')} | {brand_name()}", description=t("d_about"), path="/about/", body=body)


def page_contact():
    rows = [
        ("phone", local("تلفن دفتر", "Office phone"), office("phone")),
        ("mail", local("ایمیل", "Email"), office("email")),
        ("clock", local("ساعت کاری", "Office hours"), office("hours")),
        ("map-pin", local("نشانی", "Office"), office("address")),
    ]
    contacts = "".join(
        f'<div class="contact-line"><span class="contact-line__k">{icon(key, 17)} {label}</span>'
        f'<bdi class="contact-line__v" dir="{"ltr" if key in ("mail", "phone") else t("dir")}">{value}</bdi></div>'
        for key, label, value in rows
    )
    faq = "".join(
        f'<details class="faq__item"><summary>{pick(item,"q")}{icon("chev-d", 18)}</summary>'
        f'<div class="faq__answer"><p>{pick(item,"a")}</p></div></details>'
        for item in site["faq"]
    )
    body = f"""<section class="section--tight inner-page"><div class="wrap">
<nav class="crumbs"><a href="{url('/')}">{t('home')}</a><span>/</span>{t("contact")}</nav>
<div class="split feature-layout">
<div class="stack contact-office"><h1>{local("تماس با نوا اپتیک", "Contact Nova Optic")}</h1>
<p class="lead">{local('برای انتخاب دستگاه، مشاورهٔ تجهیز مطب یا هماهنگی بازدید فنی با ما در ارتباط باشید.', 'Get in touch for equipment advice, help planning your practice or a service visit.')}</p>
<div class="office-lines">{contacts}</div>
<aside class="aside-card">
<h2 class="aside-title">{local("پیش از تماس", "Before you call")}</h2>
<ul>
<li>{local("برای تجهیز مطب، ابعاد اتاق و تعداد مراجعه‌کنندگان روزانه را آماده کنید.", "For room planning, have the dimensions and daily patient count ready.")}</li>
<li>{local("برای سرویس، نام مدل و زمان آخرین بازدید را یادداشت کنید.", "For service, note the model and the date of the last visit.")}</li>
</ul>
</aside>
</div>
<form class="aside-card enquiry" data-enquiry autocomplete="off">
<h2 class="aside-title">{local('درخواست مشاوره', 'Equipment enquiry')}</h2>
<p>{local('این فرم نمایشی است و متن را فقط همین‌جا نشان می‌دهد.', 'This demo form previews your request on this page.')}</p>
<label>{local('موضوع درخواست', 'Enquiry type')}<select required>
<option>{local('انتخاب و خرید دستگاه', 'Equipment selection')}</option>
<option>{local('تجهیز اتاق معاینه', 'Room planning')}</option>
<option>{local('خدمات فنی', 'Technical support')}</option>
</select></label>
<label>{local('شرح درخواست', 'Details')}<textarea maxlength="600" rows="4" required placeholder="{local('مثلاً برای یک مطب دو اتاقه به دو یونیت نیاز داریم.', 'We need two examination units for a new practice.')}"></textarea></label>
<button class="btn btn--primary" type="submit">{local('پیش‌نمایش درخواست', 'Preview enquiry')}</button>
<output aria-live="polite"></output>
</form>
</div></div></section>
<section class="section section--surface"><div class="wrap">
<div class="section-head section-head--center"><h2>{t("faq")}</h2></div>
<div class="faq" data-faq>{faq}</div></div></section>"""
    return layout(title=f"{t('contact')} | {brand_name()}", description=t("d_contact"), path="/contact/", body=body)


def page_404():
    body = f"""<section class="section"><div class="wrap cta" style="max-width:52ch">
<h1>صفحه پیدا نشد</h1>
<p class="lead" style="margin-inline:auto">آدرسی که دنبالش بودید وجود ندارد یا جابه‌جا شده است.</p>
<div class="btn-row"><a class="btn btn--primary" href="{url('/')}">صفحه اصلی</a>
<a class="btn btn--ghost" href="{url('/products/')}">همه محصولات</a></div>
</div></section>"""
    return layout(
        title=f"{t('not_found')} | {brand_name()}",
        description=t("d_404"),
        path="/404.html",
        body=body,
        noindex=True,
    )


# --------------------------------------------------------------------------
# preview: every page in one self-contained file, with client-side routing
# --------------------------------------------------------------------------

PREVIEW_SCRIPT = """<script>
// One preview app per language. The factory is called once for Persian and once
// for English, each bound to its own root element and its own search index.
window.__NOVA_PREVIEW__ = function (appId, NOVA) {
  var app = document.getElementById(appId);
  var pendingQuery = '';
  var here = 'home';
  function show(route, query) {
    if (typeof query === 'string') {
      pendingQuery = query;
      app.querySelector('.search input').value = query;
    }
    var target = app.querySelector('#' + appId + '-pg-' + route) ? route : 'home';
    here = target;
    app.querySelectorAll('.pg').forEach(function (p) {
      p.hidden = p.id !== appId + '-pg-' + target;
    });
    app.querySelectorAll('.nav a[data-route]').forEach(function (a) {
      a.classList.toggle('is-active', a.dataset.route === target);
    });
    app.querySelector('.search__panel').classList.remove('is-open');
    window.scrollTo({top: 0, behavior: 'instant'});
    app.querySelector('.site-header').dispatchEvent(new Event('closepanels'));
    if (target === 'search') renderResults(pendingQuery);
  }

  function renderResults(q) {
    var pane = app.querySelector('#' + appId + '-pg-search');
    var head = pane.querySelector('#sq');
    var grid = pane.querySelector('#results');
    var count = pane.querySelector('#rcount');
    head.textContent = q ? '«' + q + '»' : '—';
    var hits = q ? NOVA.search(q) : [];
    count.textContent = !q ? '{{enter_term}}'
      : hits.length ? hits.length.toLocaleString('{{locale_tag}}') + ' {{results}}' : '{{no_hits}}';
    grid.innerHTML = hits.map(function (d, rank) {
      var media = d.i
        ? '<div class="frame"><img src="' + d.i + '" alt="" loading="lazy"></div>'
        : '';
      return '<a class="p-card" href="#" data-route="' + d.r +
        '" data-name="' + NOVA.esc(d.n) + '" data-brand="' + NOVA.esc(d.b) + '" data-year="' + (d.year || '') + '" data-idx="' + rank + '">' + media +
        '<div class="p-card__body">' +
        '<div class="device-meta"><span class="p-card__brand">' + NOVA.esc(d.b) + '</span>' +
        '<span class="device-year">' + (d.yearLabel || '') + '</span></div>' +
        '<span class="p-card__name">' + NOVA.esc(d.n) + '</span>' +
        '<span class="p-card__en">' + NOVA.esc(d.e) + '</span>' +
        '<span class="p-card__foot"><span>' + NOVA.esc(d.c) + '</span></span>' +
        '</div></a>';
    }).join('');
    pane.querySelectorAll('.sortbar__opt').forEach(function (b) {
      b.setAttribute('aria-pressed', b.dataset.sort === 'default');
    });
    pane.querySelector('.sortbar select').value = 'default';
    resolveImages(grid);
  }

  // the preview search box drives the router instead of a page load
  (function () {
    var box = app.querySelector('.search');
    if (!box) return;
    var input = box.querySelector('input');
    var panel = box.querySelector('.search__panel');
    var clear = box.querySelector('.search__clear');
    function draw() {
      var q = input.value.trim();
      box.classList.toggle('has-value', !!q);
      if (!q) { panel.classList.remove('is-open'); panel.innerHTML = ''; return; }
      var hits = NOVA.search(q).slice(0, 6);
      panel.innerHTML = hits.length
        ? hits.map(function (d) {
            return '<a class="search__hit" href="#" data-route="' + d.r + '">' +
              NOVA.thumb(d) + '<span class="search__hit-text">' +
              '<span class="search__hit-name">' + NOVA.esc(d.n) + '</span>' +
              '<span class="search__hit-meta">' + (d.b ? NOVA.esc(d.b) + ' · ' : '') + NOVA.esc(d.c) + '</span>' +
              '</span></a>';
          }).join('') + '<div class="search__foot">{{see_all_for}} «' + NOVA.esc(q) + '»</div>'
        : '<div class="search__empty">{{no_results}}</div>';
      resolveImages(panel);
      var foot = panel.querySelector('.search__foot');
      if (foot) foot.addEventListener('click', function () {
        pendingQuery = q; panel.classList.remove('is-open'); show('search');
      });
      panel.classList.add('is-open');
    }
    input.addEventListener('input', draw);
    input.addEventListener('focus', draw);
    clear.addEventListener('click', function () { input.value = ''; draw(); input.focus(); });
    input.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' && input.value.trim()) {
        e.preventDefault(); pendingQuery = input.value.trim();
        panel.classList.remove('is-open'); show('search');
      } else if (e.key === 'Escape') { panel.classList.remove('is-open'); }
    });
    app.addEventListener('click', function (e) {
      if (!box.contains(e.target)) panel.classList.remove('is-open');
    });
  })();

  app.addEventListener('click', function (e) {
    if (e.target.closest('[data-lang-switch]')) return;
    var a = e.target.closest('a[data-route]');
    if (!a) return;
    e.preventDefault();
    show(a.dataset.route);
  });
  show('home');
  return { show: show, route: function () { return here; }, query: function () { return pendingQuery; } };
};
</script>"""


# The two apps hold the same artwork, so the base64 lives once in a JSON blob and
# is stamped onto the placeholders instead of being duplicated into every <img>.
PREVIEW_IMAGE_SCRIPT = """<script>
function resolveImages(scope) {
  var store = window.__NOVA_IMG__ || {};
  (scope || document).querySelectorAll('img[data-isrc]').forEach(function (img) {
    var hit = store[img.dataset.isrc];
    if (hit) img.src = hit;
    img.removeAttribute('data-isrc');
  });
}
window.__NOVA_IMG__ = JSON.parse(document.getElementById('nova-images').textContent);
resolveImages(document);
</script>"""


PREVIEW_BOOT_SCRIPT = """<script>
(function () {
  var apps = {
    fa: { root: document.getElementById('nova-app-fa'), boot: window.__NOVA_PREVIEW_FA__ },
    en: { root: document.getElementById('nova-app-en'), boot: window.__NOVA_PREVIEW_EN__ }
  };
  function setLang(code, carry) {
    var other = code === 'fa' ? 'en' : 'fa';
    // the real site links the switch to the same path, so the preview follows
    // whatever page the outgoing language was showing
    if (carry && apps[other].boot && apps[code].boot) {
      apps[code].boot.show(apps[other].boot.route(), apps[other].boot.query());
    }
    document.title = code === 'fa' ? 'نوا اپتیک | نمونه‌کار طراحی وب' : 'Nova Optic | Portfolio demo';
    document.documentElement.lang = code;
    document.documentElement.dir = code === 'fa' ? 'rtl' : 'ltr';
    Object.keys(apps).forEach(function (k) {
      apps[k].root.hidden = k !== code;
    });
    try { localStorage.setItem('nova-preview-lang', code); } catch (e) {}
  }
  document.addEventListener('click', function (e) {
    var sw = e.target.closest('[data-lang-switch]');
    if (!sw) return;
    e.preventDefault();
    setLang(sw.dataset.langSwitch, true);
  });
  var saved = 'fa';
  try { saved = localStorage.getItem('nova-preview-lang') || 'fa'; } catch (e) {}
  setLang(saved === 'en' ? 'en' : 'fa');
})();
</script>"""


BLANK_PIXEL = "data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"


def _route_links(html):
    """Rewrite real site URLs into preview routes handled by the tiny router."""
    for p in PRODUCTS:
        html = html.replace(f'href="{url("/product/" + p["slug"] + "/")}"', f'href="#" data-route="product-{p["slug"]}"')
    for b in BRANDS:
        html = html.replace(f'href="{url("/brand/" + b["slug"] + "/products/")}"', f'href="#" data-route="brand-{b["slug"]}-products"')
        html = html.replace(f'href="{url("/brand/" + b["slug"] + "/")}"', f'href="#" data-route="brand-{b["slug"]}"')
    for c in CATEGORIES:
        html = html.replace(f'href="{url("/category/" + c["slug"] + "/")}"', f'href="#" data-route="category-{c["slug"]}"')
    for n in NEWS:
        html = html.replace(f'href="{url("/news/" + n["slug"] + "/")}"', f'href="#" data-route="news-{n["slug"]}"')
    for path, route in (("/products/all/", "products-all"), ("/products/", "products"),
                        ("/brands/", "brands"),
                        ("/catalog/", "catalog"), ("/news/", "news"),
                        ("/about/", "about"), ("/contact/", "contact"), ("/", "home")):
        html = html.replace(f'href="{url(path)}"', f'href="#" data-route="{route}"')
    return html


def site_css():
    return "\n".join((SRC / name).read_text("utf-8") for name in ("styles.css", "mobile.css", "product.css"))


def build_preview():
    """A single self-contained file holding both languages, so what the reviewer
    sees is the same markup the real site emits - not a hand-rolled copy of it."""
    global LOCALE
    keep_locale = LOCALE

    css = site_css()
    for weight in ("400", "500", "700"):
        raw = base64.b64encode((SRC / "assets" / f"vazirmatn-{weight}.woff2").read_bytes()).decode()
        css = css.replace(f"url('/assets/vazirmatn-{weight}.woff2')", f"url('data:font/woff2;base64,{raw}')")
    css += "\n.nova-app .pg[hidden]{display:none}\n.nova-app[hidden]{display:none}\n.nova-app{display:block}\n"

    images = {}
    if IMG_DIR.exists():
        for f in sorted(IMG_DIR.glob("*")):
            if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".avif", ".svg"):
                mime = {".jpg": "jpeg", ".svg": "svg+xml"}.get(f.suffix.lower(), f.suffix[1:])
                images[f"/assets/img/{f.name}"] = "data:image/%s;base64,%s" % (
                    mime, base64.b64encode(f.read_bytes()).decode()
                )
    def defer_images(html):
        """Swap every inlined asset for a token the boot script resolves, so the
        base64 is stored once instead of once per language."""
        for key in images:
            html = html.replace(f'src="{key}"', f'data-isrc="{key}" src="{BLANK_PIXEL}"')
        return html

    def one_app(loc):
        global LOCALE
        LOCALE = loc
        app_id = f"nova-app-{loc}"

        pages = {
            "home": page_home(),
            "products": page_products(),
            "products-all": page_all_products(),
            "search": page_search(),
            "brands": page_brands_index(),
            "catalog": page_catalog(),
            "news": page_news(),
            "about": page_about(),
            "contact": page_contact(),
        }
        for n in NEWS:
            pages[f"news-{n['slug']}"] = page_news_item(n)
        for c in CATEGORIES:
            pages[f"category-{c['slug']}"] = page_category(c)
        for b in BRANDS:
            pages[f"brand-{b['slug']}"] = page_brand(b)
            pages[f"brand-{b['slug']}-products"] = page_brand_products(b)
        for p in PRODUCTS:
            pages[f"product-{p['slug']}"] = page_product(p)

        panes = ""
        for key, html in pages.items():
            inner = html.split('<main id="main">', 1)[1].split("</main>", 1)[0]
            panes += f'<div class="pg" id="{app_id}-pg-{key}" hidden>{_route_links(inner)}</div>'

        head = header("", "/").replace('"header-search"', f'"{app_id}-search"')
        head = head.replace('id="main-nav"', f'id="{app_id}-nav"')
        head = head.replace('aria-controls="main-nav"', f'aria-controls="{app_id}-nav"')
        # the toggle drives the router here, so it cannot stay a plain link
        other = "fa" if loc == "en" else "en"
        head = re.sub(r'<a class="lang" href="[^"]*"',
                      f'<a class="lang" href="#" data-lang-switch="{other}"', head)

        head = _route_links(head)
        shell = (f'<div class="nova-app" id="{app_id}" dir="{t("dir")}" lang="{t("lang")}" hidden>'
                 f'{head}<main>{panes}</main>{_route_links(footer())}{compare_dialog()}</div>')

        index = search_index()
        preview = js(PREVIEW_SCRIPT)
        if loc == "en":
            shell = englishise(shell)
        preview = preview.replace("window.__NOVA_PREVIEW__ =",
                                  f"window.__NOVA_PREVIEW_{loc.upper()}__ =")
        return defer_images(shell), index, preview

    fa_shell, fa_index, fa_preview = one_app("fa")
    en_shell, en_index, en_preview = one_app("en")
    LOCALE = keep_locale

    return f"""<!doctype html>
<html lang="fa" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>نوا اپتیک | نمونه‌کار طراحی وب</title><style>{css}</style></head><body>
{fa_shell}
{en_shell}
<script id="font-license" type="text/plain">{(SRC / "assets" / "OFL.txt").read_text("utf-8")}</script>
<script id="nova-images" type="application/json">{json.dumps(images)}</script>
{PREVIEW_IMAGE_SCRIPT}
<script>
{(SRC / "search-engine.js").read_text("utf-8")}
window.NOVA = createSearch({fa_index}, 'fa');
window.NOVA_EN = createSearch({en_index}, 'en');
</script>
<script>{(SRC / "interactions.js").read_text("utf-8")}</script>
<script>{(SRC / "comparison.js").read_text("utf-8")}</script>
{fa_preview}
{en_preview}
<script>
window.__NOVA_PREVIEW_FA__ = window.__NOVA_PREVIEW_FA__('nova-app-fa', window.NOVA);
window.__NOVA_PREVIEW_EN__ = window.__NOVA_PREVIEW_EN__('nova-app-en', window.NOVA_EN);
</script>
{PREVIEW_BOOT_SCRIPT}</body></html>"""


# --------------------------------------------------------------------------
# build
# --------------------------------------------------------------------------

ARROW_RTL = 'd="M19 12H5M11 18l-6-6 6-6"'
ARROW_LTR = 'd="M5 12h14M13 6l6 6-6 6"'


def englishise(html):
    """Template copy lives inside f-strings, so the English build swaps the
    remaining Persian phrases here. Data-driven text is already handled by
    pick(); this only covers the fixed chrome and page copy."""
    parts = re.split(r"(<script\b.*?</script>)", html, flags=re.DOTALL)
    for i in range(0, len(parts), 2):
        chunk = parts[i]
        for fa_txt, en_txt in UI_EN_ORDERED:
            chunk = chunk.replace(fa_txt, en_txt)
        parts[i] = chunk.replace(ARROW_RTL, ARROW_LTR)
    return "".join(parts)


def write(rel, content):
    target = DIST / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, "utf-8")


def render_locale(loc):
    """Emit one whole language into dist/ (Persian at the root, English under /en)."""
    global LOCALE
    LOCALE = loc
    prefix = UI[loc]["prefix"].lstrip("/")
    base = (prefix + "/") if prefix else ""

    write(base + "search.js", search_script())
    paths = []

    def emit(rel, path, html):
        paths.append(url(path))
        write(base + rel, englishise(html) if loc == "en" else html)

    emit("index.html", "/", page_home())
    emit("products/index.html", "/products/", page_products())
    emit("products/all/index.html", "/products/all/", page_all_products())
    emit("brands/index.html", "/brands/", page_brands_index())
    emit("catalog/index.html", "/catalog/", page_catalog())
    emit("news/index.html", "/news/", page_news())
    for n in NEWS:
        emit(f"news/{n['slug']}/index.html", f"/news/{n['slug']}/", page_news_item(n))
    emit("about/index.html", "/about/", page_about())
    emit("contact/index.html", "/contact/", page_contact())
    for c in CATEGORIES:
        emit(f"category/{c['slug']}/index.html", f"/category/{c['slug']}/", page_category(c))
    for b in BRANDS:
        emit(f"brand/{b['slug']}/index.html", f"/brand/{b['slug']}/", page_brand(b))
        emit(f"brand/{b['slug']}/products/index.html", f"/brand/{b['slug']}/products/", page_brand_products(b))
    for p in PRODUCTS:
        emit(f"product/{p['slug']}/index.html", f"/product/{p['slug']}/", page_product(p))
    # Search and missing-page responses are excluded from indexing.
    _w = englishise if loc == "en" else (lambda h: h)
    write(base + "404.html", _w(page_404()))
    write(base + "search/index.html", _w(page_search()))
    return paths


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)

    paths = []
    for loc in ("fa", "en"):
        paths.extend(render_locale(loc))

    global LOCALE
    LOCALE = "fa"

    write("styles.css", site_css())
    for script in ("interactions.js", "comparison.js"):
        shutil.copy(SRC / script, DIST / script)
    shutil.copytree(SRC / "assets", DIST / "assets", ignore=shutil.ignore_patterns(".*"))

    robots = "User-agent: *\nAllow: /\n"
    origin = site.get("public_origin", "").rstrip("/")
    if origin:
        entries = "".join(f"<url><loc>{escape(origin + path)}</loc></url>" for path in paths)
        write("sitemap.xml", f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{entries}</urlset>')
        robots += f"Sitemap: {origin}/sitemap.xml\n"
    write("robots.txt", robots)

    preview = build_preview()
    for filename in ("preview.html", "nova-optic-preview.html"):
        (ROOT / filename).write_text(preview, "utf-8")

    groups = [
        ("بنرهای صفحهٔ اصلی", [(sl["image"], sl["title"]) for sl in site["slides"]]),
        ("۱. تصویر اختیاری دسته‌بندی‌ها", [(f"cat-{c['slug']}", c["title"]) for c in CATEGORIES]),
        ("۲. لوگوی سازندگان", [(f"brand-logo-{b['slug']}", b["name"]) for b in BRANDS]),
        ("۳. عکس محصولات",
         [(f"product-{p['slug']}", f"{p['fa']} ({p['brand']['name']})") for p in PRODUCTS]),
        ("۴. تصاویر رویداد", [
            (Path(event_image(n)).stem if event_image(n) else f"news-{n['slug']}", n["title"])
            for n in NEWS
        ]),
    ]
    lines, have, total = [], 0, 0
    for heading, entries_ in groups:
        entries_.sort(key=lambda entry: bool(find_image(entry[0])))
        lines.append(f"\n## {heading}\n")
        for stem, label in entries_:
            total += 1
            ok = find_image(stem)
            have += 1 if ok else 0
            filename = Path(ok).name if ok else f"{stem}.jpg"
            lines.append(f"[{'x' if ok else ' '}] {filename}   —  {label}")
    (ROOT / "images-needed.txt").write_text(
        f"چک‌لیست تصاویر سایت نوا اپتیک\n{have} از {total} تصویر موجود است.\n"
        f"{sum(not find_image('product-' + item['slug']) for item in PRODUCTS)} محصول بدون عکس اختصاصی در بخش ۳ با [ ] مشخص شده‌اند.\n"
        "فایل‌ها را در پوشه src/assets/img/ بگذارید و دوباره python3 build.py را اجرا کنید.\n"
        + "\n".join(lines) + "\n",
        "utf-8",
    )

    pages = len(list(DIST.rglob("*.html")))
    print(f"built {pages} pages in 2 languages ({len(PRODUCTS)} products, {len(BRANDS)} brands)")
    print(f"images: {have}/{total} present -> see images-needed.txt")
    print(f"preview -> {ROOT / 'preview.html'}")


if __name__ == "__main__":
    main()
