"""Turns the structured result into a Markdown preview and a one-page PDF."""
import re
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, SimpleDocTemplate

TITLES = {"overview": "1. Company Overview", "products": "2. Products and Services",
          "customers": "3. Target Customers"}


def blocks(r):
    """Return (kind, text, url) rows with citations numbered in order of use."""
    order = {}

    def cite(ids):
        return "".join(f" [{order.setdefault(int(i), len(order) + 1)}]" for i in ids)

    out = [("title", "BUSINESS RESEARCH BRIEF", None),
           ("text", f"Company: {r['company']}  |  Research date: {r['date']}", None)]
    for key, title in TITLES.items():
        out.append(("head", title, None))
        out += [("item", f"{c['text']} ({c['status']}){cite(c['sources'])}", None)
                for c in r[key]] or [("item", "Not verified.", None)]
    out.append(("head", "4. Online Presence", None))
    out += [("item", f"{n}: {p['status']}{cite(p['sources'])}", p["url"])
            for n, p in r["presence"].items()] or [("item", "Not verified.", None)]
    out.append(("head", "5. Three Growth Opportunities (recommendations, not facts)", None))
    out += [("item", f"{g['idea']}: {g['rationale']} Assumes: {g['assumption']}"
             f"{cite(g['sources'])}", None) for g in r["growth"]]
    out.append(("head", "6. Verification and Information Gaps", None))
    out += [("item", g, None) for g in r["gaps"]]
    out.append(("item", "Quotes were matched to source text; this does not prove a claim "
                "is true. Check important facts before relying on them.", None))
    out.append(("head", "7. References and Sources", None))
    for sid, n in list(order.items()):
        s = r["sources"].get(sid) or r["sources"][str(sid)]
        note = " (search snippet only)" if s["snippet_only"] else ""
        out.append(("ref", f"[{n}] {s['title'][:70]}{note}", s["url"]))
    return out


def markdown(r):
    def safe(t):  # web content must not be interpreted as Markdown
        return re.sub(r"([\\`*_\[\]<>#$~|!])", r"\\\1", " ".join(t.split()))

    fmt = {"title": "## {}", "head": "#### {}", "item": "- {}", "ref": "- {}", "text": "{}"}
    lines = []
    for kind, text, url in blocks(r):
        line = fmt[kind].format(safe(text))
        if url and url.startswith(("http://", "https://")):
            line += f" <{url.replace('>', '%3E').replace(' ', '%20')}>"
        lines.append(line)
    return "\n\n".join(lines)


def pdf(r):
    """Shrink the type until the brief fits one A4 page where possible."""
    rows = blocks(r)
    for size in (9.5, 9, 8.5, 8, 7.5, 7, 6.5):
        base = ParagraphStyle("b", fontName="Helvetica", fontSize=size, leading=size * 1.22)
        styles = {
            "title": ParagraphStyle("t", base, fontName="Helvetica-Bold",
                                    fontSize=size + 6, leading=size + 10),
            "head": ParagraphStyle("h", base, fontName="Helvetica-Bold",
                                   spaceBefore=size * .6, textColor="#17456b"),
            "item": ParagraphStyle("i", base, leftIndent=9, bulletIndent=0),
            "ref": ParagraphStyle("r", base, fontSize=size - 1, leading=size),
            "text": base}
        story = []
        for kind, text, url in rows:
            body = escape(text.encode("cp1252", "replace").decode("cp1252"))
            if url and url.startswith(("http://", "https://")):
                link = escape(url, {'"': "&quot;"})
                shown = escape(url if len(url) <= 90 else url[:87] + "...")
                body += f' <a href="{link}" color="blue">{shown}</a>'
            story.append(Paragraph(body, styles[kind],
                                   bulletText="•" if kind == "item" else None))
        buf = BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=36, rightMargin=36,
                                topMargin=30, bottomMargin=30,
                                title=f"Business Research Brief: {r['company']}")
        doc.build(story)
        if doc.page == 1:
            break
    return buf.getvalue()
