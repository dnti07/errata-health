"""Typeset the release handbook from the checked-in articles, catalogue and fixtures."""

from __future__ import annotations

import hashlib
import html
import io
import json
import re
import sys
from collections import Counter
from pathlib import Path

from fontTools.ttLib import TTFont as SourceFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs"
ASSET = ROOT / "frontend/public/assets"
OUTPUT = DOC / "ERRATA_HEALTH_MASTER_BLUEPRINT.pdf"
MANIFEST = DOC / "blueprint-source.json"
CHAPTERS = [
    ("Executive overview", "product/executive"),
    ("Research foundation", "research/evidence"),
    ("Product vision and strategy", "research/strategy"),
    ("Problem, scope and terminology", "product/alignment"),
    ("Clinical and operational workflows", "clinical-workflows/workflows"),
    ("Role briefs and measures", "product/roles"),
    ("Requirements catalogue", "@catalogue"),
    ("Verification engine", "research/verification"),
    ("AI architecture and safeguards", "architecture/pipeline"),
    ("Data and interoperability", "architecture/interoperability"),
    ("Security, privacy and safety", "security/governance"),
    ("Regulatory considerations", "security/regulatory"),
    ("Design system", "product/design@start"),
    ("Interface specifications", "product/design@end"),
    ("Technical architecture", "decisions/001-platform"),
    ("Database and API design", "api/endpoints"),
    ("Engineering implementation", "architecture/implementation"),
    ("Evaluation methodology", "research/evaluation"),
    ("Testing and release evidence", "engineering-tests"),
    ("Deployment and recovery", "deployment/runbook"),
    ("Roadmap and investment", "product/roadmap"),
    ("Risk register and open questions", "security/risks"),
    ("References and source notes", "@sources"),
    ("Appendix A · Interview demonstration", "product/discussion"),
    ("Appendix B · Delivery record", "PROGRESS"),
]
TITLE = "ERRATA HEALTH"
SUBTITLE = "The Architecture, Research and Engineering Blueprint"
W, H = A4
LEFT = 44
BAND = W - 2 * LEFT
RIGHT = W - LEFT
BORDER = H - 65
INK = "#2A1719"
WINE = "#4F0E1B"
GOLD = "#E1BD81"
DEEP = "#1B060A"
LITE = "#FFFCF6"
MUTED = "#685753"
PAPER = "#FFFDF9"
SHADE = "#F6F1E9"
LINE = "#D8CEC1"
COPPER = "#885023"
GREEN = "#215945"
LINK = re.compile(r"\[([^\]\n]+)\]\(([^)]+)\)")
CATALOGUE = json.loads((DOC / "product/catalogue.json").read_text(encoding="utf8"))
SCORES = json.loads(
    (ROOT / "services/verification/benchmarks/development.json").read_text(encoding="utf8")
)
SOURCES = {}


def chapter_text(path):
    base, _, part = path.partition("@")
    if not base:
        return ""
    all_text = (DOC / (base + ".md")).read_text(encoding="utf8")
    if part:
        first, last = all_text.split("## Screen specifications")
        return first if part == "start" else last
    return all_text


def source_manifest():
    files = [
        Path(__file__).resolve(),
        DOC / "product/catalogue.json",
        ROOT / "services/verification/benchmarks/development.json",
        ASSET / "heart.webp",
    ]
    files.extend(ASSET.glob("*.woff2"))
    files.extend((DOC / "media").glob("*.jpg"))
    files.extend(
        DOC / (path.partition("@")[0] + ".md")
        for _, path in CHAPTERS
        if not path.startswith("@")
    )
    return {
        p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(set(files))
    }


def fonts():
    for name, font in (
        ("Body", "text"),
        ("Bold", "bold"),
        ("Display", "display"),
        ("Italic", "italic"),
    ):
        buf = io.BytesIO()
        data = SourceFont(str(ASSET / (font + ".woff2")))
        data.flavor = None
        data.save(buf)
        buf.seek(0)
        pdfmetrics.registerFont(TTFont(name, buf))
    pdfmetrics.registerFontFamily(
        "Body", normal="Body", bold="Bold", italic="Body", boldItalic="Bold"
    )


def source_index():
    for num, (_, path) in enumerate(CHAPTERS, 1):
        for line in chapter_text(path).splitlines():
            for label, url in LINK.findall(line):
                if not url.startswith("https://"):
                    continue
                author = re.match(r"^\[STUDY: ([^\]]+)\]", line)
                label = (author.group(1) + " · " if author else "") + label
                if url not in SOURCES:
                    SOURCES[url] = (len(SOURCES) + 1, label, num)


def mark(s):
    s = html.escape(s.replace("′", "’"), quote=False)

    def inline(m):
        label, url = m.groups()
        if not url.startswith("https://"):
            return "<b>" + label + "</b>"
        num = SOURCES[html.unescape(url)][0]
        return f'<link href="{url}" color="{COPPER}"><b>{label}</b><super>{num}</super></link>'

    s = LINK.sub(inline, s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`([^`]+)`", r"<b>\1</b>", s)
    s = re.sub(
        r"^\[(PAPER|BRIEF|STUDY[^\]]*|STANDARD|ASSUMPTION|UNVERIFIED)\]",
        lambda m: f'<font size="8" color="{COPPER}"><b>{m.group(1)}</b></font>  ',
        s,
    )
    return s


def compose(value, w, font="Body", size=10.3, leading=14.4, color=INK):
    style = ParagraphStyle(
        "text",
        fontName=font,
        fontSize=size,
        leading=leading,
        textColor=HexColor(color),
        spaceAfter=0,
        spaceBefore=0,
        splitLongWords=True,
        allowOrphans=False,
    )
    p = Paragraph(mark(value), style)
    height = p.wrap(w, H * 2)[1]
    return p, height


class Book:
    def __init__(self, target, contents=None):
        self.c = Canvas(target, pagesize=A4, invariant=1, pageCompression=1)
        self.c.setTitle(TITLE + " | " + SUBTITLE)
        self.c.setAuthor("Mohammad Hammad Faridi")
        self.c.setSubject("Synthetic research edition · 14 December 2026")
        self.contents = contents
        self.pages = []
        self.number = 0
        self.ch = 0
        self.cursor = 0
        self.last = []
        self.title = ""

    def box(self, x, y, width, height, color):
        self.c.setFillColor(HexColor(color))
        self.c.rect(x, H - y - height, width, height, fill=1, stroke=0)

    def text(
        self, x, y, s, font="Body", size=10, color=INK, align="left", tracking=0, limit=None
    ):
        s = s.replace("′", "’")

        def width():
            return pdfmetrics.stringWidth(s, font, size) + max(0, len(s) - 1) * tracking

        if limit and width() > limit:
            size *= (limit - max(0, len(s) - 1) * tracking) / pdfmetrics.stringWidth(
                s, font, size
            )
        if align == "right":
            x -= width()
        if align == "center":
            x -= width() / 2
        if x < -0.1 or x + width() > W + 0.2:
            raise ValueError((self.number, s, x, width()))
        self.c.saveState()
        obj = self.c.beginText(x, H - y)
        obj.setFillColor(HexColor(color))
        obj.setFont(font, size)
        obj.setCharSpace(tracking)
        obj.textOut(s)
        self.c.drawText(obj)
        self.c.restoreState()

    def label(self, x, y, value, color=COPPER):
        self.text(x, y, value.upper(), "Bold", 8.1, color, tracking=1.28, limit=BAND)

    def paragraph(self, p, x, top, h):
        p.drawOn(self.c, x, H - top - h)

    def image(self, path, x, top, width):
        art = ImageReader(str(path))
        a, b = art.getSize()
        height = width * b / a
        self.c.drawImage(art, x, H - top - height, width, height, mask="auto")
        return height

    def finish(self):
        if self.number:
            if self.number > 2 and self.cursor > BORDER + 14:
                raise ValueError(("Overflow", self.number, self.cursor))
            self.last.append([self.number, self.ch, round(self.cursor)])
            self.c.showPage()

    def page(self, opening=False):
        self.finish()
        self.number += 1
        self.box(0, 0, W, H, PAPER)
        self.cursor = 66
        if self.number == 1:
            return
        self.text(LEFT, 35, "ERRATA  HEALTH", "Bold", 8.4, WINE, tracking=1.65)
        self.text(
            RIGHT,
            35,
            ("INDEX" if not self.ch else f"{self.ch:02}    /    {self.title.upper()}"),
            "Bold",
            8,
            MUTED,
            "right",
            0.55,
            330,
        )
        self.box(LEFT, 46, BAND, 0.6, LINE)
        self.box(LEFT, H - 48, BAND, 0.6, LINE)
        self.text(
            LEFT,
            H - 29,
            "SYNTHETIC RESEARCH EDITION     /     0.2.0",
            "Bold",
            7.8,
            MUTED,
            tracking=0.75,
        )
        self.text(RIGHT, H - 26, str(self.number).zfill(3), "Display", 15, WINE, "right")
        if self.ch:
            self.c.linkRect(
                "Return to contents", "index", (LEFT, H - 47, LEFT + 126, H - 20), thickness=0
            )
        if opening:
            self.c.bookmarkPage(f"c{self.ch}")
            self.c.addOutlineEntry(self.title, f"c{self.ch}", level=0)
            self.pages.append(self.number)
            self.text(LEFT, 90, str(self.ch).zfill(2), "Italic", 22, COPPER)
            self.box(LEFT + 37, 69, 0.75, 25, GOLD)
            self.text(LEFT + 52, 91, self.title, "Display", 29, WINE, limit=BAND - 52)
            self.cursor = 112

    def room(self, h):
        if self.cursor + h > BORDER:
            self.page()

    def cover(self):
        self.page()
        self.box(0, 0, W, H, DEEP)
        self.label(LEFT, 51, "Research edition   /   14 December 2026", GOLD)
        self.text(RIGHT, 51, "VOL. 01", "Bold", 8.5, GOLD, "right", 1.7)
        self.box(LEFT, 66, BAND, 0.6, "#895847")
        self.text(LEFT, 151, TITLE, "Display", 60, LITE, tracking=0.6, limit=BAND)
        self.text(LEFT, 196, "The Architecture, Research", "Italic", 25.5, GOLD)
        self.text(LEFT, 229, "and Engineering Blueprint", "Italic", 25.5, GOLD)
        self.image(ASSET / "heart.webp", 0, 270, W)
        self.box(LEFT, 597, BAND, 0.6, "#895847")
        self.text(LEFT, 638, "When a draft sounds right,", "Display", 23, LITE)
        self.text(LEFT, 669, "what does it take to check it?", "Display", 23, LITE)
        self.label(LEFT, 738, "Original research", GOLD)
        self.text(LEFT, 763, "Mohammad Hammad Faridi", "Body", 14, LITE)
        self.text(RIGHT, 759, "ERRATA HEALTH    /    0.2.0", "Bold", 8, GOLD, "right", 0.85)
        self.text(
            LEFT, 802, "Fictional records only. No clinical use.", "Body", 9.5, "#DEC7BD"
        )

    def index(self):
        self.page()
        self.c.bookmarkPage("index")
        self.c.addOutlineEntry("Contents", "index", level=0)
        self.text(LEFT, 95, "Contents", "Display", 35, WINE)
        self.text(RIGHT, 93, "Select a chapter to open it.", "Body", 10, MUTED, "right")
        for i, (title, _) in enumerate(CHAPTERS, 1):
            y = 131 + (i - 1) * 24.75
            self.box(LEFT, y + 6, BAND, 0.45, LINE)
            self.text(LEFT, y, str(i).zfill(2), "Bold", 8.8, COPPER)
            self.text(LEFT + 35, y, title, "Body", 11.2, INK)
            self.text(
                RIGHT,
                y,
                str(self.contents[i - 1] if self.contents else 0).zfill(3),
                "Bold",
                10,
                WINE,
                "right",
            )
            self.c.linkRect(title, f"c{i}", (LEFT, H - y - 5, RIGHT, H - y + 14), thickness=0)
        self.text(
            LEFT,
            764,
            "Select the Errata Health header on any chapter page to return here.",
            "Body",
            9,
            MUTED,
        )

    def section(self, title, sub=False, reserve=55):
        font, size, lead = ("Bold", 11.8, 15.8) if sub else ("Display", 19, 24)
        p, h = compose(title, BAND, font, size, lead, WINE)
        self.room(15 + h + reserve)
        self.cursor += 7
        self.paragraph(p, LEFT, self.cursor, h)
        self.cursor += h + 7

    def body(self, s):
        bullet = s.startswith("- ")
        if bullet:
            s = s[2:]
        offset = 15 if bullet else 0
        p, h = compose(
            s,
            BAND - offset,
            size=10.05 if self.ch in (8, 10, 16, 19) else 10.3,
            leading=13.8 if self.ch in (8, 10, 16, 19) else 14.4,
        )
        self.room(h)
        if bullet:
            self.box(LEFT + 1, self.cursor + 6, 4.4, 1.4, COPPER)
        self.paragraph(p, LEFT + offset, self.cursor, h)
        self.cursor += h + 8

    def table(self, lines):
        data = [[c.strip() for c in line.strip().strip("|").split("|")] for line in lines]
        data = [row for row in data if not all(re.fullmatch("[: -]+", z) for z in row)]
        cols = len(data[0])
        fractions = {
            2: [0.29, 0.71],
            3: [0.25, 0.365, 0.385],
            4: [0.20, 0.24, 0.29, 0.27],
            5: [0.20] * 5,
        }[cols]
        if data[0][0] in ("Method and path", "Requirement"):
            fractions = [0.31, 0.29, 0.40]
        if data[0][0] == "Requirement":
            fractions = [0.19, 0.43, 0.38]
        if data[0][0] == "Method":
            fractions = [0.46, 0.14, 0.13, 0.27]
        if data[0][0] == "Statement group":
            fractions = [0.47, 0.25, 0.28]
        if data[0][0] == "Week":
            fractions = [0.11, 0.43, 0.46]
        if data[0][0] == "Phase":
            fractions = [0.10, 0.43, 0.47]
        if data[0][0] == "Suite":
            fractions = [0.30, 0.14, 0.56]
        padding = {10: 9, 16: 7, 19: 8}.get(self.ch, 11)
        widths = [BAND * v for v in fractions]

        def prepare(row, head):
            if len(row) != cols:
                raise ValueError((self.ch, row))
            cells = [
                compose(
                    value,
                    width - 14,
                    "Bold" if head or i == 0 else "Body",
                    8.85 if not head else 8.6,
                    11.6,
                    LITE if head else WINE if i == 0 else INK,
                )
                for i, (value, width) in enumerate(zip(row, widths))
            ]
            return cells, max(h for p, h in cells) + padding

        def draw(row, j):
            cells, height = row
            self.box(
                LEFT,
                self.cursor,
                BAND,
                height,
                WINE if j == 0 else (SHADE if j % 2 else PAPER),
            )
            x = LEFT
            for (p, h), w in zip(cells, widths):
                self.paragraph(p, x + 7, self.cursor + padding / 2, h)
                x += w
            self.cursor += height
            if j:
                self.box(LEFT, self.cursor, BAND, 0.35, LINE)

        head = prepare(data[0], True)
        rows = [prepare(r, False) for r in data[1:]]
        for j, row in enumerate(rows, 1):
            if j == 1 or self.cursor + row[1] > BORDER:
                self.room(head[1] + row[1])
                draw(head, 0)
            draw(row, j)
        self.cursor += 11

    def article(self, s):
        lines = [
            line.strip()
            for line in s.splitlines()
            if line.strip() and not line.startswith("# ")
        ]
        i = 0
        while i < len(lines):
            line = lines[i]
            i += 1
            if line.startswith("##"):
                reserve = 114 if i < len(lines) and lines[i].startswith("|") else 60
                if i < len(lines) and not lines[i].startswith(("|", "#")):
                    reserve = compose(lines[i], BAND - 15)[1] + 12
                self.section(line.lstrip("# "), line.startswith("###"), reserve)
            elif line.startswith("|"):
                table = [line]
                while i < len(lines) and lines[i].startswith("|"):
                    table.append(lines[i])
                    i += 1
                self.table(table)
            else:
                self.body(line)

    def catalogue(self):
        count = Counter(r["status"] for r in CATALOGUE)
        assert sum(count.values()) == 168
        for start in range(0, len(CATALOGUE), 6):
            if start:
                self.page()
            self.label(
                LEFT,
                self.cursor + 10,
                f"Records   {start + 1:03} – {start + 6:03}   /   {len(CATALOGUE)}",
            )
            self.text(
                RIGHT,
                self.cursor + 10,
                "P0   Required for activation     P1   Next     P2   Later",
                "Body",
                8.5,
                MUTED,
                "right",
            )
            self.cursor += 25
            slot = (BORDER - self.cursor) / 6
            for row in CATALOGUE[start : start + 6]:
                y = self.cursor
                self.box(LEFT, y, BAND, 0.6, LINE)
                self.text(LEFT, y + 20, row["id"], "Bold", 12, WINE)
                self.text(LEFT + 62, y + 20, row["priority"], "Bold", 9, COPPER)
                p, h = compose(row["role"], 96, "Body", 9, 11.7, MUTED)
                self.paragraph(p, LEFT, y + 28, h)
                color = (
                    GREEN
                    if row["status"] == "implemented"
                    else COPPER
                    if row["status"] == "partial"
                    else MUTED
                )
                self.text(LEFT, y + 72, row["status"].upper(), "Bold", 8, color, tracking=0.7)
                yy = y + 10
                for field, label in (
                    ("requirement", ""),
                    ("rationale", "Why"),
                    ("test", "Check"),
                    ("risk", "Risk"),
                ):
                    value = row[field]
                    lead = 13.1 if not label else 11.8
                    p, h = compose(
                        (f"**{label}**   " if label else "") + value,
                        BAND - 103,
                        "Body" if label else "Bold",
                        9.25 if label else 10.2,
                        lead,
                        INK if field != "risk" else MUTED,
                    )
                    self.paragraph(p, LEFT + 103, yy, h)
                    yy += h + (3 if not label else 2)
                if yy > y + slot:
                    raise ValueError((row["id"], yy - y, slot))
                self.cursor += slot

    def chart(self):
        self.room(150)
        x, y = LEFT, self.cursor
        self.box(x, y, BAND, 136, SHADE)
        self.label(x + 14, y + 19, "Development set   /   48 statements")
        self.text(
            RIGHT - 15,
            y + 19,
            "Annotated turn     ·     Lines shown",
            "Bold",
            8.6,
            WINE,
            "right",
        )
        for i, (key, title) in enumerate(
            [
                ("overlap", "Word overlap"),
                ("tfidf", "TF-IDF"),
                ("bm25", "BM25"),
                ("top_two", "Two links"),
                ("context", "With context"),
            ]
        ):
            yy = y + 38 + 17 * i
            row = SCORES["retrieval"][key]
            self.text(x + 14, yy, title, "Bold", 9.3, WINE)
            self.box(x + 110, yy - 7, 235, 6.8, LINE)
            self.box(
                x + 110,
                yy - 7,
                235 * row["hits"] / 48,
                6.8,
                GREEN if key == "context" else WINE,
            )
            self.text(RIGHT - 105, yy, f"{row['hits']} / 48", "Bold", 9.2, INK, "right")
            self.text(RIGHT - 15, yy, str(row["lines"]), "Bold", 9.2, INK, "right")
        self.text(
            x + 14,
            y + 126,
            "A hit includes the reference turn. The methods offer different amounts of text.",
            "Body",
            8.4,
            MUTED,
        )
        self.cursor += 148

    def diagram(self, names, caption):
        self.room(98)
        x, y = LEFT, self.cursor
        ww = (BAND - 3 * 18) / 4
        for i, (title, detail) in enumerate(names):
            self.box(x, y, ww, 49, WINE if i == 3 else SHADE)
            self.text(
                x + ww / 2,
                y + 20,
                title,
                "Bold",
                10.3,
                LITE if i == 3 else WINE,
                "center",
                limit=ww - 12,
            )
            self.text(
                x + ww / 2,
                y + 35,
                detail,
                "Body",
                8.6,
                GOLD if i == 3 else MUTED,
                "center",
                limit=ww - 10,
            )
            if i < 3:
                z = x + ww + 3
                self.box(z, y + 24, 11, 0.8, COPPER)
                self.c.setStrokeColor(HexColor(COPPER))
                self.c.setLineWidth(0.8)
                for delta in [-3, 3]:
                    self.c.line(z + 7, H - y - 24.4 + delta, z + 11, H - y - 24.4)
            x += ww + 18
        p, h = compose(caption, BAND, "Body", 9.1, 12, MUTED)
        self.paragraph(p, LEFT, y + 56, h)
        self.cursor += 65 + h

    def plates(self):
        self.label(LEFT, self.cursor + 10, "Desktop   /   Clinician")
        self.cursor += 21
        self.cursor += self.image(DOC / "media/desk.jpg", LEFT, self.cursor, BAND) + 10
        self.body(
            "**Figure 1**   The reviewer flags statement 1 before revealing the suggestion. Both the request and the qualifying answer are highlighted, with the surrounding conversation still available."
        )
        self.section("How to inspect this example")
        self.body(
            "Choose Clinician and C05. Flag the first statement, then choose Check sources. Editing the sentence clears its previous confirmation. A signed summary stays out of the patient workspace until every gate has passed."
        )
        self.page()
        self.label(LEFT, self.cursor + 10, "Mobile   /   Entry and patient report")
        y = self.cursor + 24
        width = (BAND - 22) / 2
        for i, name in enumerate(["mobile", "report"]):
            h = self.image(DOC / ("media/" + name + ".jpg"), LEFT + i * (width + 22), y, width)
        self.cursor += h + 35
        self.body(
            "**Figure 2**   The entry screen introduces the research. The report view distinguishes an order awaiting release from a released value. Both screens use the same type and colour system. The measurements are fictional."
        )
        self.page()

    def references(self):
        self.body(
            "Numbers beside links identify the sources below. Each entry links to the cited page. Chapter numbers identify the first use. The register includes research, official material, product descriptions and author identifiers. Inclusion gives no endorsement or regulatory determination."
        )
        for url, (num, label, chapter) in SOURCES.items():
            short = url.removeprefix("https://")
            a, ha = compose(label, BAND - 125, "Bold", 10, 13, WINE)
            b, hb = compose(short, BAND - 43, "Body", 8.4, 10.6, MUTED)
            height = ha + hb + 21
            self.room(height)
            y = self.cursor
            self.box(LEFT, y, BAND, 0.4, LINE)
            self.text(LEFT, y + 17, str(num).zfill(2), "Bold", 10, COPPER)
            self.text(RIGHT, y + 17, f"CH. {chapter:02}", "Bold", 8.2, MUTED, "right", 0.65)
            self.paragraph(a, LEFT + 33, y + 7, ha)
            self.paragraph(b, LEFT + 33, y + 11 + ha, hb)
            self.c.linkURL(url, (LEFT, H - y - height, RIGHT, H - y), relative=0, thickness=0)
            self.cursor += height

    def generate(self):
        self.cover()
        self.index()
        for n, (title, file) in enumerate(CHAPTERS, 1):
            self.ch = n
            self.title = title
            self.page(opening=True)
            if n == 1:
                self.diagram(
                    [
                        ("Read", "Full conversation"),
                        ("Decide", "Individual claim"),
                        ("Sign", "Human review"),
                        ("Question", "Linked addendum"),
                    ],
                    "One statement through the review and correction process. Only the signed version reaches the patient.",
                )
            if file == "@catalogue":
                self.catalogue()
                continue
            if file == "@sources":
                self.references()
                continue
            if n == 5:
                self.diagram(
                    [
                        ("Ordered", "Report R01"),
                        ("Received", "Record status"),
                        ("Verified", "Hold for review"),
                        ("Released", "Patient can read"),
                    ],
                    "The urgent example requires a separate clinician acknowledgement between verification and release.",
                )
            if n == 8:
                self.chart()
            if n == 14:
                self.plates()
            if n == 15:
                self.diagram(
                    [
                        ("Browser", "React and CSS"),
                        ("Application", "FastAPI and roles"),
                        ("Domain", "Review and cues"),
                        ("Local store", "SQLite and audit"),
                    ],
                    "The research workstation uses one Python process. External integrations are disconnected.",
                )
            if n == 18:
                self.diagram(
                    [
                        ("Freeze", "Unseen cases"),
                        ("Annotate", "Two readers"),
                        ("Compare", "Plain and linked"),
                        ("Decide", "Errors and time"),
                    ],
                    "Proposed study sequence. No participant evidence has been collected.",
                )
            self.article(chapter_text(file))
        self.finish()
        self.c.save()
        return self.pages


def main():
    sources = source_manifest()
    if "--check" in sys.argv:
        old = json.loads(MANIFEST.read_text(encoding="utf8"))
        if (
            old["inputs"] != sources
            or old["pdf_sha256"] != hashlib.sha256(OUTPUT.read_bytes()).hexdigest()
        ):
            raise SystemExit("Handbook source changed. Regenerate and inspect the PDF.")
        print("Blueprint source and output digests match.")
        return
    fonts()
    source_index()
    indexes = Book(io.BytesIO()).generate()
    target = io.BytesIO()
    final = Book(target, indexes)
    if final.generate() != indexes:
        raise RuntimeError("Unstable pagination")
    pdf = target.getvalue()
    OUTPUT.write_bytes(pdf)
    record = {
        "inputs": sources,
        "pdf_sha256": hashlib.sha256(pdf).hexdigest(),
        "pages": final.number,
        "references": len(SOURCES),
        "chapter_pages": indexes,
    }
    MANIFEST.write_text(json.dumps(record, indent=2) + "\n", encoding="utf8")
    print(final.number, "pages", len(SOURCES), "sources")
    print("Short endings", [(n, ch, y) for n, ch, y in final.last if n > 2 and y < 290])


if __name__ == "__main__":
    main()
