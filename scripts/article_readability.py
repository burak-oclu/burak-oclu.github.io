"""Article-only reading layout and accessible, server-rendered contents."""
import re
import unicodedata
from urllib.parse import quote

READING_CSS = """
.bo-main.bo-reading{max-width:47rem}
.bo-reading .bo-page-title{padding-bottom:1.2rem;margin-bottom:1.3rem}
.bo-reading .bo-page-title h1{font-size:clamp(2.375rem,4vw,2.5rem);line-height:1.18;letter-spacing:-.035em}
.bo-reading .bo-page-title p{font-size:1.125rem;line-height:1.6}
.bo-reading .bo-insight{max-width:none;font-size:1.125rem;line-height:1.78}
.bo-reading .bo-insight p{font-size:inherit;line-height:inherit;margin:0 0 1.1em}
.bo-reading .bo-insight h2,.bo-reading .bo-insight h3,.bo-reading .bo-insight h4{color:var(--ink);line-height:1.35;letter-spacing:-.015em;scroll-margin-top:12px;margin:2em 0 .65em;text-wrap:pretty}
.bo-reading .bo-insight h2{font-size:1.5625rem;font-weight:700}
.bo-reading .bo-insight h3{font-size:1.5rem;font-weight:680}
.bo-reading .bo-insight h4{font-size:1.125rem;font-weight:680}
.bo-reading .bo-insight .bo-note,.bo-reading .bo-insight figcaption,.bo-reading .bo-insight small,.bo-reading .bo-insight .bo-references{font-size:.9375rem;line-height:1.65;color:var(--muted)}
.bo-reading .bo-insight ul,.bo-reading .bo-insight ol{padding-inline-start:1.4em;margin:0 0 1.1em}
.bo-reading .bo-insight li+li{margin-top:.35em}
.bo-reading .bo-insight a{overflow-wrap:anywhere;text-decoration:underline;text-underline-offset:.16em}
.bo-reading .bo-insight blockquote{margin:1.5em 0;padding:.3em 0 .3em 1em;border-inline-start:3px solid var(--line)}
.bo-reading .bo-insight pre{overflow:auto;max-width:100%}
.bo-reading .bo-article-toc{margin:1.25rem 0 1.65rem;border:1px solid var(--line);border-radius:10px;background:var(--surface);font-size:.94rem;line-height:1.5}
.bo-reading .bo-article-toc summary{cursor:pointer;padding:.7rem 1rem;color:var(--ink);font-weight:650;font-size:.875rem;list-style-position:inside}
.bo-reading .bo-toc-count{font-weight:400;color:var(--muted);font-size:.875rem;margin-inline-start:.6rem}
.bo-reading .bo-article-toc nav{padding:0 1rem .85rem}
.bo-reading .bo-article-toc ul{list-style:none;margin:0;padding:0}
.bo-reading .bo-article-toc li{margin:0}
.bo-reading .bo-article-toc a{display:block;padding:.4rem 0;color:var(--link);text-decoration:none}
.bo-reading .bo-article-toc a:hover{text-decoration:underline}
.bo-reading .bo-article-toc li[data-level="3"]{padding-inline-start:1rem}
.bo-reading .bo-article-toc li[data-level="4"]{padding-inline-start:2rem}
.bo-reading .bo-article-toc a:focus-visible,.bo-reading .bo-article-toc summary:focus-visible{outline:2px solid var(--ring);outline-offset:2px;border-radius:4px}
@media(max-width:600px){
.bo-main.bo-reading{padding-inline:20px}
.bo-reading .bo-page-title h1{font-size:clamp(1.9rem,6vw,2.375rem)}
.bo-reading .bo-article-toc a{padding:.65rem 0}
}
@media print{.bo-reading .bo-article-toc{display:none}.bo-main.bo-reading{max-width:none}.bo-reading .bo-insight{font-size:11pt;line-height:1.55}}
"""

def article_headings(section):
    return [
        h for h in section.select("h2, h3, h4")
        if h.get_text(" ", strip=True)
        and not h.find_parent(["nav", "aside", "footer"])
        and not h.find_parent(class_="bo-related")
        and not h.has_attr("hidden")
        and not h.find_parent(attrs={"hidden": True})
    ]

def anchor_base(label):
    normalized = unicodedata.normalize("NFKD", label.casefold().replace("ı", "i"))
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    return "section-" + (re.sub(r"[^a-z0-9]+", "-", ascii_text).strip("-") or "heading")

def apply_article_readability(doc, lang):
    section = doc.select_one("main .bo-insight")
    if section is None:
        return
    main = section.find_parent("main")
    if doc.select_one("#bo-reading-css") is not None:
        return
    main["class"] = list(main.get("class", [])) + ["bo-reading"]
    style = doc.new_tag("style", id="bo-reading-css")
    style.string = READING_CSS
    doc.head.append(style)
    headings = article_headings(section)
    # Style the bibliography without changing its headings, links or HTML order.
    reference_labels = {
        "references", "references and further reading", "sources",
        "kaynakça", "kaynaklar", "kaynaklar ve ileri okumalar",
    }
    for heading in headings:
        if heading.get_text(" ", strip=True).casefold() not in reference_labels:
            continue
        for sibling in heading.find_next_siblings():
            if sibling.name in ("h2", "h3", "h4"):
                break
            if sibling.name in ("ul", "ol", "p"):
                sibling["class"] = list(sibling.get("class", [])) + ["bo-references"]
    if len(headings) < 2:
        return
    used = {node["id"] for node in doc.select("[id]")}
    details = doc.new_tag("details", attrs={"class": "bo-article-toc"})
    summary = doc.new_tag("summary")
    summary.append("Bu yazıda" if lang == "tr" else "In this article")
    count = doc.new_tag("span", attrs={"class": "bo-toc-count"})
    count.string = f"{len(headings)} bölüm" if lang == "tr" else f"{len(headings)} sections"
    summary.append(count)
    details.append(summary)
    nav = doc.new_tag("nav", attrs={"aria-label": "İçindekiler" if lang == "tr" else "Article contents"})
    listing = doc.new_tag("ul")
    for heading in headings:
        label = heading.get_text(" ", strip=True)
        identifier = heading.get("id")
        if not identifier or len(doc.find_all(id=identifier)) > 1:
            base = anchor_base(label)
            identifier = base
            serial = 2
            while identifier in used:
                identifier = f"{base}-{serial}"
                serial += 1
            heading["id"] = identifier
            used.add(identifier)
        item = doc.new_tag("li", attrs={"data-level": heading.name[1]})
        link = doc.new_tag("a", href="#" + quote(identifier, safe="-_.~"))
        link.string = label
        item.append(link)
        listing.append(item)
    nav.append(listing)
    details.append(nav)
    cover = section.select_one(".bo-article-cover")
    if cover is not None:
        cover.insert_after(details)
    else:
        note = section.select_one(".bo-note")
        if note is not None:
            note.insert_after(details)
        else:
            section.insert(0, details)
