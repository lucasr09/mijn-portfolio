"""Genereert public/CV_Lucas_Rensen.pdf.

Alleen standaard-Python: een minimale PDF-schrijver met het ingebedde
lettertype Carlito (zelfde als het oorspronkelijke LibreOffice-CV). Inhoud
aanpassen = de lijsten hieronder aanpassen en opnieuw draaien:

    python3 cv/make_cv.py
"""

import struct
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "public" / "CV_Lucas_Rensen.pdf"

# --------------------------------------------------------------------------
# Inhoud
# --------------------------------------------------------------------------

NAME = ["LUCAS", "RENSEN"]
TITLE = "JUNIOR DEVELOPER"

CONTACT = [
    "+31 6 33137293",
    "lucasrensen@outlook.com",
    "Broekdijk 2A",
    "6956 CD Spankeren",
    "lucasrensen.com",
]

LANGUAGES = [
    ("Nederlands", "Moedertaal"),
    ("Engels", "Mondeling en schriftelijk zeer goed"),
]

PROGRAMMING = [
    "C#",
    "JavaScript / React / Next.js",
    "Python",
    "Rust",
    "PHP / Laravel",
    "Angular",
    "Rocket",
    "Leptos",
]

SOFTWARE = [
    "Word, Excel, PowerPoint",
    "GitHub",
    "Adobe XD, InDesign",
    "SQL, SQLite",
]

STRENGTHS = [
    "Behulpzaam",
    "Rustig",
    "Doorzettingsvermogen",
    "Flexibiliteit",
    "Sociaal",
    "Creatief",
    "Zorgvuldig",
]

PROFILE = (
    "Junior developer met een afgeronde mbo 4-opleiding Software Development en "
    "praktijkervaring uit meerdere stages op het gebied van webontwikkeling en "
    "applicatiebeheer. Sinds november 2026 werk ik fulltime bij DartCounter, waar ik "
    "nieuwe features bouw en bugs oplos in de DartCounter-app met Laravel en Angular. "
    "Zorgvuldig, leergierig en breed inzetbaar dankzij ervaring met verschillende "
    "programmeertalen en een flexibele, sociale werkhouding."
)

# (functie, organisatie, periode, opsommingen)
EXPERIENCE = [
    ("Junior Developer (fulltime)", "DartCounter", "November 2026 – heden", [
        "Nieuwe features ontwikkelen voor de DartCounter-app",
        "Bugs opsporen en oplossen, zodat de app stabiel blijft voor spelers",
        "Werken aan zowel de backend (Laravel) als de frontend (Angular)",
    ]),
    ("Software Developer (stage)", "ProRail", "Februari 2026 – Juni 2026", [
        "Bijgedragen aan de ontwikkeling van de BTD-planner",
        "Gebruiksvriendelijkheid en systeemprestaties verbeterd",
    ]),
    ("Cafetariamedewerker", "Kolkie", "November 2025 – Maart 2026", []),
    ("Afwasser, kok en cafetariamedewerker", "Ardoer Camping De Jutberg",
     "Seizoenswerk: 2023, 2024, 2025 en 2026", []),
    ("Software Developer (stage)", "Coldenhove Papierfabriek", "Februari 2025 – Juli 2025", [
        "Bestaande applicaties verbeterd en doorontwikkeld",
        "Meegelopen met automatiseringsprojecten",
    ]),
    ("Software Developer (stage)", "ACTwebservice", "September 2023 – Februari 2024", [
        "Websites gebouwd in Duda",
        "Klantgesprekken gevoerd",
        "Databases ontworpen en opgezet",
    ]),
    ("Badmeester", "Ardoer Camping De Jutberg", "Juli 2021 – Augustus 2021", []),
]

EDUCATION = [
    ("MBO Software Developer", "roc a12 Astrum College, Velp",
     "2021 – 2026 · Diploma behaald op 7 juni 2026"),
    ("VMBO-TL", "Het Rhedens, Dieren",
     "2016 – 2021 · Diploma behaald op 10 juni 2021"),
]

# --------------------------------------------------------------------------
# Opmaak (punten; A4)
# --------------------------------------------------------------------------

W, H = 595.28, 841.89
SIDEBAR_W = 198
SB_X = 16
MAIN_X = 219
MAIN_W = W - MAIN_X - 24

C_SIDEBAR = (0x2B, 0x2F, 0x3A)
C_WHITE = (0xFF, 0xFF, 0xFF)
C_SB_TEXT = (0xE4, 0xE7, 0xEC)
C_SB_MUTED = (0xA9, 0xB1, 0xBE)
C_SB_ACCENT = (0x5B, 0x9B, 0xD0)
C_ACCENT = (0x3A, 0x6D, 0x95)
C_TEXT = (0x2B, 0x2F, 0x3A)
C_MUTED = (0x70, 0x76, 0x80)
C_RULE = (0xD5, 0xD9, 0xDF)


# --------------------------------------------------------------------------
# TrueType inlezen (alleen wat nodig is voor breedtes en de descriptor)
# --------------------------------------------------------------------------

class TTF:
    def __init__(self, path, pdf_name):
        self.name = pdf_name
        self.data = path.read_bytes()
        d = self.data
        tables = {}
        for i in range(struct.unpack(">H", d[4:6])[0]):
            tag, _, off, length = struct.unpack(">4sIII", d[12 + 16 * i: 28 + 16 * i])
            tables[tag.decode("latin-1")] = (off, length)

        head = tables["head"][0]
        self.upem = struct.unpack(">H", d[head + 18: head + 20])[0]
        self.bbox = struct.unpack(">hhhh", d[head + 36: head + 44])

        hhea = tables["hhea"][0]
        self.ascent, self.descent = struct.unpack(">hh", d[hhea + 4: hhea + 8])
        n_hmetrics = struct.unpack(">H", d[hhea + 34: hhea + 36])[0]

        hmtx = tables["hmtx"][0]
        self.advances = [
            struct.unpack(">H", d[hmtx + 4 * i: hmtx + 4 * i + 2])[0]
            for i in range(n_hmetrics)
        ]

        post = tables["post"][0]
        self.italic_angle = struct.unpack(">i", d[post + 4: post + 8])[0] / 65536

        self.cmap = self._read_cmap(tables["cmap"][0])

    def _read_cmap(self, base):
        d = self.data
        n = struct.unpack(">H", d[base + 2: base + 4])[0]
        for i in range(n):
            pid, eid, off = struct.unpack(">HHI", d[base + 4 + 8 * i: base + 12 + 8 * i])
            sub = base + off
            if pid == 3 and eid == 1 and struct.unpack(">H", d[sub: sub + 2])[0] == 4:
                return self._read_format4(sub)
        raise ValueError("geen Unicode cmap gevonden")

    def _read_format4(self, sub):
        d = self.data
        segx2 = struct.unpack(">H", d[sub + 6: sub + 8])[0]
        seg = segx2 // 2
        ends = struct.unpack(f">{seg}H", d[sub + 14: sub + 14 + segx2])
        starts_off = sub + 16 + segx2
        starts = struct.unpack(f">{seg}H", d[starts_off: starts_off + segx2])
        deltas = struct.unpack(f">{seg}h", d[starts_off + segx2: starts_off + 2 * segx2])
        ro_off = starts_off + 2 * segx2
        range_offsets = struct.unpack(f">{seg}H", d[ro_off: ro_off + segx2])
        cmap = {}
        for i in range(seg):
            for c in range(starts[i], ends[i] + 1):
                if c == 0xFFFF:
                    continue
                if range_offsets[i] == 0:
                    g = (c + deltas[i]) & 0xFFFF
                else:
                    addr = ro_off + 2 * i + range_offsets[i] + 2 * (c - starts[i])
                    g = struct.unpack(">H", d[addr: addr + 2])[0]
                    if g:
                        g = (g + deltas[i]) & 0xFFFF
                cmap[c] = g
        return cmap

    def char_width(self, ch):
        g = self.cmap.get(ord(ch), 0)
        adv = self.advances[min(g, len(self.advances) - 1)]
        return adv * 1000 / self.upem

    def width(self, text, size, spacing=0.0):
        return sum(self.char_width(c) for c in text) * size / 1000 + spacing * len(text)


FONTS = {
    "R": TTF(HERE / "fonts" / "Carlito-Regular.ttf", "Carlito"),
    "B": TTF(HERE / "fonts" / "Carlito-Bold.ttf", "Carlito-Bold"),
    "I": TTF(HERE / "fonts" / "Carlito-Italic.ttf", "Carlito-Italic"),
}


# --------------------------------------------------------------------------
# Tekenen
# --------------------------------------------------------------------------

ops = []


def rgb(c):
    return " ".join(f"{v / 255:.3f}" for v in c)


def pdf_string(text):
    out = []
    for b in text.encode("cp1252"):
        ch = chr(b)
        if ch in "\\()":
            out.append("\\" + ch)
        elif 32 <= b < 127:
            out.append(ch)
        else:
            out.append(f"\\{b:03o}")
    return "(" + "".join(out) + ")"


def text(x, y, s, font="R", size=9.0, color=C_TEXT, spacing=0.0):
    """Tekst met de basislijn op y (gemeten vanaf de bovenkant)."""
    # Tc hoort bij de grafische staat en blijft na ET gelden, dus altijd zetten.
    ops.append(
        f"BT /F{font} {size:.2f} Tf {spacing:.2f} Tc {rgb(color)} rg "
        f"1 0 0 1 {x:.2f} {H - y:.2f} Tm {pdf_string(s)} Tj ET"
    )
    return x + FONTS[font].width(s, size, spacing)


def rect(x, y, w, h, color):
    ops.append(f"{rgb(color)} rg {x:.2f} {H - y - h:.2f} {w:.2f} {h:.2f} re f")


def hline(x, y, w, color, width=0.6):
    ops.append(f"{rgb(color)} RG {width:.2f} w {x:.2f} {H - y:.2f} m {x + w:.2f} {H - y:.2f} l S")


def dot(x, y, r, color):
    k = 0.5523 * r
    cy = H - y
    ops.append(
        f"{rgb(color)} rg {x + r:.2f} {cy:.2f} m "
        f"{x + r:.2f} {cy + k:.2f} {x + k:.2f} {cy + r:.2f} {x:.2f} {cy + r:.2f} c "
        f"{x - k:.2f} {cy + r:.2f} {x - r:.2f} {cy + k:.2f} {x - r:.2f} {cy:.2f} c "
        f"{x - r:.2f} {cy - k:.2f} {x - k:.2f} {cy - r:.2f} {x:.2f} {cy - r:.2f} c "
        f"{x + k:.2f} {cy - r:.2f} {x + r:.2f} {cy - k:.2f} {x + r:.2f} {cy:.2f} c f"
    )


def wrap(s, font, size, max_w):
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if FONTS[font].width(trial, size) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------- Zijbalk ----------

rect(0, 0, SIDEBAR_W, H, C_SIDEBAR)

y = 44
for part in NAME:
    text(SB_X, y, part, "B", 15.5, C_WHITE)
    y += 19
text(SB_X, y - 1, TITLE, "B", 7.8, C_SB_ACCENT, spacing=0.6)
y += 26

SB_INNER = SIDEBAR_W - 2 * SB_X


def sb_heading(label, y):
    text(SB_X, y, label, "B", 8.4, C_WHITE, spacing=1.1)
    hline(SB_X, y + 5, SB_INNER, C_SB_ACCENT, 0.7)
    return y + 19


def sb_list(items, y, dashed=False):
    for item in items:
        x = SB_X
        if dashed:
            x = text(SB_X + 8, y, "– ", "R", 8.4, C_SB_ACCENT)
        text(x, y, item, "R", 8.4, C_SB_TEXT)
        y += 13.6
    return y + 9


y = sb_heading("CONTACT", y)
y = sb_list(CONTACT, y)

y = sb_heading("TALEN", y)
for lang, level in LANGUAGES:
    text(SB_X, y, lang, "B", 8.4, C_WHITE)
    text(SB_X, y + 12, level, "R", 8.4, C_SB_MUTED)
    y += 28
y += 4

y = sb_heading("PROGRAMMEERTALEN", y)
y = sb_list(PROGRAMMING, y, dashed=True)

y = sb_heading("SOFTWARE", y)
y = sb_list(SOFTWARE, y, dashed=True)

y = sb_heading("STERKE PUNTEN", y)
y = sb_list(STRENGTHS, y, dashed=True)
sidebar_bottom = y

# ---------- Hoofdkolom ----------


def main_heading(label, y):
    text(MAIN_X, y, label, "B", 10.2, C_ACCENT, spacing=1.2)
    hline(MAIN_X, y + 6, MAIN_W, C_RULE, 0.7)
    return y + 22


def entry(role, org, dates, bullets, y):
    x = text(MAIN_X, y, role, "B", 9.2, C_TEXT)
    x = text(x + 5, y, "|", "R", 9.2, C_MUTED)
    text(x + 5, y, org, "R", 9.2, C_MUTED)
    y += 12
    text(MAIN_X, y, dates, "I", 8.0, C_MUTED)
    y += 14
    for b in bullets:
        dot(MAIN_X + 11, y - 2.6, 1.6, C_ACCENT)
        text(MAIN_X + 19, y, b, "R", 8.8, C_TEXT)
        y += 12.6
    return y + (9 if bullets else 6)


y = 47
y = main_heading("PROFIEL", y)
for line in wrap(PROFILE, "R", 9.0, MAIN_W):
    text(MAIN_X, y, line, "R", 9.0, C_TEXT)
    y += 12.4
y += 14

y = main_heading("WERKERVARING", y)
for role, org, dates, bullets in EXPERIENCE:
    y = entry(role, org, dates, bullets, y)
y += 8

y = main_heading("OPLEIDING", y)
for role, org, dates in EDUCATION:
    y = entry(role, org, dates, [], y)
main_bottom = y


# --------------------------------------------------------------------------
# PDF wegschrijven
# --------------------------------------------------------------------------

def build_pdf():
    objects = []

    def add(body):
        objects.append(body)
        return len(objects)

    def stream(raw, extra=""):
        comp = zlib.compress(raw, 9)
        return (
            f"<< /Length {len(comp)} /Filter /FlateDecode {extra}>>\nstream\n".encode()
            + comp + b"\nendstream"
        )

    font_refs = {}
    for key, f in FONTS.items():
        file_id = add(stream(f.data, f"/Length1 {len(f.data)} "))
        flags = 32 | (64 if f.italic_angle else 0)
        sc = 1000 / f.upem
        bbox = " ".join(str(round(v * sc)) for v in f.bbox)
        desc_id = add(
            f"<< /Type /FontDescriptor /FontName /{f.name} /Flags {flags} "
            f"/FontBBox [{bbox}] /ItalicAngle {f.italic_angle:.1f} "
            f"/Ascent {round(f.ascent * sc)} /Descent {round(f.descent * sc)} "
            f"/CapHeight {round(f.ascent * sc * 0.7)} /StemV 80 "
            f"/FontFile2 {file_id} 0 R >>".encode()
        )
        widths = []
        for code in range(32, 256):
            try:
                ch = bytes([code]).decode("cp1252")
                widths.append(str(round(f.char_width(ch))))
            except UnicodeDecodeError:
                widths.append("0")
        font_refs[key] = add(
            f"<< /Type /Font /Subtype /TrueType /BaseFont /{f.name} "
            f"/FirstChar 32 /LastChar 255 /Widths [{' '.join(widths)}] "
            f"/Encoding /WinAnsiEncoding /FontDescriptor {desc_id} 0 R >>".encode()
        )

    content_id = add(stream("\n".join(ops).encode("latin-1")))
    fonts = " ".join(f"/F{k} {v} 0 R" for k, v in font_refs.items())
    pages_id = len(objects) + 2
    page_id = add(
        f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 {W} {H}] "
        f"/Resources << /Font << {fonts} >> >> /Contents {content_id} 0 R >>".encode()
    )
    add(f"<< /Type /Pages /Kids [{page_id} 0 R] /Count 1 >>".encode())
    info_id = add(b"<< /Title (CV Lucas Rensen) /Author (Lucas Rensen) >>")
    catalog_id = add(f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode())

    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for i, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    for off in offsets:
        out += f"{off:010d} 00000 n \n".encode()
    out += (
        f"trailer\n<< /Size {len(objects) + 1} /Root {catalog_id} 0 R "
        f"/Info {info_id} 0 R >>\nstartxref\n{xref}\n%%EOF\n"
    ).encode()
    return bytes(out)


if __name__ == "__main__":
    if max(sidebar_bottom, main_bottom) > H - 20:
        raise SystemExit(
            f"Past niet op één pagina (zijbalk {sidebar_bottom:.0f}, hoofd {main_bottom:.0f})"
        )
    OUT.write_bytes(build_pdf())
    print(f"{OUT} geschreven (zijbalk tot {sidebar_bottom:.0f}pt, hoofd tot {main_bottom:.0f}pt)")
