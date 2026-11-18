"""Generador de la Memòria Final en format Word (.docx) per al projecte BiciTierra Market."""

from pathlib import Path
import pandas as pd
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

OUT_DOCX = Path("docs/Memoria_Final_BiciTierra.docx")
ASSETS_DIR = Path("evidencies/memoria_assets")
EVID_DIR = Path("evidencies")

# Paleta corporativa (inspirada en els exemples: blau fosc, blau mig, fons suaus)
C_NAVY = RGBColor(0x1F, 0x4E, 0x79)      # #1F4E79 - Títols principals i capçaleres de taula
C_BLUE = RGBColor(0x2E, 0x75, 0xB6)      # #2E75B6 - Subtítols i accents
C_HEADER = RGBColor(0x4A, 0x77, 0xB5)    # #4A77B5 - Text d'encapçalament superior dret
C_TEXT = RGBColor(0x1E, 0x29, 0x3B)      # #1E293B - Text principal fosc llegible
C_MUTED = RGBColor(0x59, 0x59, 0x59)     # #595959 - Peus de figura i peu de pàgina
C_TEAL = RGBColor(0x0D, 0x94, 0x88)      # #0D9488 - Accent secundari
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

HEX_NAVY = "1F4E79"
HEX_COVER_LEFT = "D6E4F0"
HEX_COVER_RIGHT = "F8FAFC"
HEX_COVER_BORDER = "B8CCE4"
HEX_ROW_ALT = "F2F6FA"
HEX_BORDER_LIGHT = "CBD5E1"
HEX_CALLOUT_BG = "F0F6FC"
HEX_CALLOUT_BORDER = "2E75B6"


def set_cell_shading(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=90, bottom=90, left=130, right=130):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_borders(cell, color=HEX_BORDER_LIGHT, sz="4"):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        b = OxmlElement(f"w:{side}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), sz)
        b.set(qn("w:space"), "0")
        b.set(qn("w:color"), color)
        tcBorders.append(b)
    tcPr.append(tcBorders)


def remove_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)


def set_table_fixed_layout(table, col_widths_cm):
    table.autofit = False
    tblPr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        for idx, width_cm in enumerate(col_widths_cm):
            cell = row.cells[idx]
            cell.width = Cm(width_cm)
            tcPr = cell._tc.get_or_add_tcPr()
            for existing in tcPr.findall(qn("w:tcW")):
                tcPr.remove(existing)
            tcW = OxmlElement("w:tcW")
            tcW.set(qn("w:w"), str(int(width_cm * 567)))
            tcW.set(qn("w:type"), "dxa")
            tcPr.append(tcW)


def add_field(paragraph, field_name, font_size=9.5, color=C_MUTED, bold=False):
    run = paragraph.add_run()
    run.font.name = "Calibri"
    run.font.size = Pt(font_size)
    run.font.color.rgb = color
    run.font.bold = bold
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> %s </w:instrText>' % (nsdecls("w"), field_name))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def setup_header_footer(section):
    section.different_first_page_header_footer = True

    # Capçalera interior (pàgines 2..N) — estil MemòriaCristianJMiguel.pdf
    header = section.header
    hp = header.paragraphs[0]
    hp.paragraph_format.space_before = Pt(0)
    hp.paragraph_format.space_after = Pt(0)
    tbl = header.add_table(rows=1, cols=2, width=Cm(16.6))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    remove_table_borders(tbl)

    # Eliminar el paràgraf buit inicial si no fa falta o deixar-lo compacte
    hp._element.getparent().remove(hp._element)

    c_left, c_right = tbl.rows[0].cells[0], tbl.rows[0].cells[1]
    c_left.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c_right.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    set_cell_margins(c_left, top=0, bottom=40, left=0, right=40)
    set_cell_margins(c_right, top=0, bottom=40, left=40, right=0)

    p_left = c_left.paragraphs[0]
    p_left.paragraph_format.space_before = Pt(0)
    p_left.paragraph_format.space_after = Pt(0)
    p_left.add_run().add_picture(str(ASSETS_DIR / "extracted-000.png"), width=Cm(5.8))

    p_right = c_right.paragraphs[0]
    p_right.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_right.paragraph_format.space_before = Pt(0)
    p_right.paragraph_format.space_after = Pt(0)
    r_title = p_right.add_run("BiciTierra Market: Anàlisi i Predicció Comercial")
    r_title.font.name = "Calibri"
    r_title.font.size = Pt(9.5)
    r_title.font.color.rgb = C_HEADER

    set_table_fixed_layout(tbl, [7.6, 9.0])

    # Peu de pàgina interior (pàgines 2..N) — estil MemòriaCristianJMiguel.pdf
    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fp.paragraph_format.space_before = Pt(2)
    fp.paragraph_format.space_after = Pt(0)
    r1 = fp.add_run("Pàgina ")
    r1.font.name = "Calibri"
    r1.font.size = Pt(9.5)
    r1.font.color.rgb = C_MUTED
    add_field(fp, "PAGE", font_size=9.5, color=C_MUTED)
    r2 = fp.add_run(" | ")
    r2.font.name = "Calibri"
    r2.font.size = Pt(9.5)
    r2.font.color.rgb = C_MUTED
    add_field(fp, "NUMPAGES", font_size=9.5, color=C_MUTED)


def add_h1(doc, text, page_break_before=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.page_break_before = page_break_before
    # Línia inferior subtil en blau sota H1 per a claredat estructural
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'<w:bottom w:val="single" w:sz="8" w:space="3" w:color="{HEX_COVER_BORDER}"/>'
        '</w:pBdr>'
    )
    pPr.append(pBdr)
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(14.5)
    r.font.bold = True
    r.font.color.rgb = C_NAVY
    return p


def add_h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(11.5)
    r.font.bold = True
    r.font.color.rgb = C_BLUE
    return p


def add_h3(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.2)
    r.font.bold = True
    r.font.color.rgb = C_NAVY
    return p


def add_body(doc, text, space_after=4.5, bold_prefix=None, italic=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Calibri"
        rb.font.size = Pt(10.0)
        rb.font.bold = True
        rb.font.color.rgb = C_NAVY
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.0)
    r.font.italic = italic
    r.font.color.rgb = C_TEXT
    return p


def add_bullet(doc, bold_prefix, text, space_after=2.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = Cm(0.65)
    p.paragraph_format.first_line_indent = Cm(-0.35)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.13

    r_dot = p.add_run("•  ")
    r_dot.font.name = "Calibri"
    r_dot.font.size = Pt(10.0)
    r_dot.font.bold = True
    r_dot.font.color.rgb = C_BLUE

    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Calibri"
        rb.font.size = Pt(10.0)
        rb.font.bold = True
        rb.font.color.rgb = C_TEXT

    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.0)
    r.font.color.rgb = C_TEXT
    return p


def add_callout(doc, title, text):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.rows[0].cells[0]
    set_cell_shading(cell, HEX_CALLOUT_BG)
    set_cell_margins(cell, top=100, bottom=100, left=160, right=140)
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{HEX_COVER_BORDER}"/>'
        f'<w:left w:val="single" w:sz="18" w:space="0" w:color="{HEX_CALLOUT_BORDER}"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{HEX_COVER_BORDER}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{HEX_COVER_BORDER}"/>'
        '</w:tcBorders>'
    )
    tcPr.append(tcBorders)
    set_table_fixed_layout(tbl, [16.5])
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.13
    rt = p.add_run(title + " ")
    rt.font.name = "Calibri"
    rt.font.size = Pt(9.8)
    rt.font.bold = True
    rt.font.color.rgb = C_NAVY
    rb = p.add_run(text)
    rb.font.name = "Calibri"
    rb.font.size = Pt(9.6)
    rb.font.color.rgb = C_TEXT
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def add_styled_table(doc, headers, rows, col_widths_cm, font_size=8.6, align_cols=None, highlight_rows=None, cell_pad=(55, 55, 85, 85)):
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    highlight_rows = highlight_rows or set()
    ptop, pbot, pleft, pright = cell_pad

    # Capçalera
    hdr_row = tbl.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    for j, h in enumerate(headers):
        c = hdr_row.cells[j]
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(c, HEX_NAVY)
        set_cell_margins(c, top=ptop + 15, bottom=pbot + 15, left=pleft, right=pright)
        set_cell_borders(c, color=HEX_NAVY, sz="4")
        p = c.paragraphs[0]
        p.alignment = align_cols[j] if align_cols else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(str(h))
        r.font.name = "Calibri"
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    # Files de dades
    for i, row_data in enumerate(rows):
        row = tbl.rows[i + 1]
        is_hl = i in highlight_rows
        bg = "DCEAF7" if is_hl else (HEX_ROW_ALT if i % 2 == 1 else "FFFFFF")
        for j, val in enumerate(row_data):
            c = row.cells[j]
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_shading(c, bg)
            set_cell_margins(c, top=ptop, bottom=pbot, left=pleft, right=pright)
            set_cell_borders(c, color=HEX_BORDER_LIGHT, sz="4")
            p = c.paragraphs[0]
            p.alignment = align_cols[j] if align_cols else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.08
            r = p.add_run(str(val))
            r.font.name = "Calibri"
            r.font.size = Pt(font_size)
            r.font.bold = is_hl or (j == 0 and len(headers) <= 4)
            r.font.color.rgb = C_NAVY if is_hl else C_TEXT

    set_table_fixed_layout(tbl, col_widths_cm)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    return tbl


def add_figure(doc, img_path, caption, width_cm=15.0):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(6)
    rc = p_cap.add_run(caption)
    rc.font.name = "Calibri"
    rc.font.size = Pt(8.6)
    rc.font.italic = True
    rc.font.color.rgb = C_MUTED


def add_dual_figures(doc, img1, cap1, img2, cap2, width_cm=7.9):
    tbl = doc.add_table(rows=2, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    remove_table_borders(tbl)
    for idx, (img_path, cap) in enumerate([(img1, cap1), (img2, cap2)]):
        c_img = tbl.rows[0].cells[idx]
        c_cap = tbl.rows[1].cells[idx]
        set_cell_margins(c_img, top=30, bottom=20, left=40, right=40)
        set_cell_margins(c_cap, top=0, bottom=40, left=40, right=40)
        p1 = c_img.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p1.paragraph_format.space_before = Pt(0)
        p1.paragraph_format.space_after = Pt(0)
        p1.paragraph_format.keep_with_next = True
        p1.add_run().add_picture(str(img_path), width=Cm(width_cm))

        p2 = c_cap.paragraphs[0]
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p2.paragraph_format.space_before = Pt(0)
        p2.paragraph_format.space_after = Pt(0)
        r2 = p2.add_run(cap)
        r2.font.name = "Calibri"
        r2.font.size = Pt(8.2)
        r2.font.italic = True
        r2.font.color.rgb = C_MUTED

    set_table_fixed_layout(tbl, [8.25, 8.25])
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def build_cover(doc):
    # Imatge personalitzada en gran format (inspirada en Projecte Nikko)
    p_cov = doc.add_paragraph()
    p_cov.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cov.paragraph_format.space_before = Pt(2)
    p_cov.paragraph_format.space_after = Pt(14)
    p_cov.add_run().add_picture(str(ASSETS_DIR / "portada_bicitierra.png"), width=Cm(16.4))

    # Taula de metadades de portada (estil Memoria CineRec.pdf, sense fila de Tutor)
    meta_rows = [
        ("Autors", "Jonathan David Signes Falcó / Manuel Padilla Pi"),
        ("Cicle", "Curs d'Especialització en Intel·ligència Artificial i Big Data"),
        ("Centre", "IES Jaume II El Just (Tavernes de la Valldigna)"),
        ("Curs", "2026 — 2027"),
        ("Datasets", "sales_history.csv (1.188 files) · customers.csv (2.000 clients) · sales_forecast_input.csv (18 sèries)"),
        ("Repositori", "https://github.com/jonimax11000/equip_bicitierra"),
        ("Data lliurament", "Novembre 2026"),
    ]
    tbl = doc.add_table(rows=len(meta_rows), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    for i, (k, v) in enumerate(meta_rows):
        c_k, c_v = tbl.rows[i].cells[0], tbl.rows[i].cells[1]
        c_k.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        c_v.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(c_k, HEX_COVER_LEFT)
        set_cell_shading(c_v, "FFFFFF" if i % 2 == 0 else HEX_COVER_RIGHT)
        set_cell_margins(c_k, top=95, bottom=95, left=140, right=120)
        set_cell_margins(c_v, top=95, bottom=95, left=140, right=140)
        set_cell_borders(c_k, color=HEX_COVER_BORDER, sz="6")
        set_cell_borders(c_v, color=HEX_COVER_BORDER, sz="6")

        pk = c_k.paragraphs[0]
        pk.paragraph_format.space_before = Pt(0)
        pk.paragraph_format.space_after = Pt(0)
        rk = pk.add_run(k)
        rk.font.name = "Calibri"
        rk.font.size = Pt(10.0)
        rk.font.bold = True
        rk.font.color.rgb = C_NAVY

        pv = c_v.paragraphs[0]
        pv.paragraph_format.space_before = Pt(0)
        pv.paragraph_format.space_after = Pt(0)
        rv = pv.add_run(v)
        rv.font.name = "Calibri"
        rv.font.size = Pt(10.0)
        rv.font.color.rgb = C_TEXT

    set_table_fixed_layout(tbl, [3.3, 13.1])
    doc.add_page_break()


def build_index(doc):
    # Índex estil memoriaFrank_Noelia_Ainhoa_Alejandro.pdf
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(4)
    p_title.paragraph_format.space_after = Pt(12)
    rt = p_title.add_run("ÍNDEX:")
    rt.font.name = "Calibri"
    rt.font.size = Pt(17)
    rt.font.bold = True
    rt.font.color.rgb = C_NAVY

    index_tree = [
        ("1. INTRODUCCIÓ I RESUM EXECUTIU", [
            "1.1. Resum executiu del projecte",
            "1.2. Preguntes de negoci, objectius i hipòtesis inicials (CP1)",
            "1.3. Tecnologies, eines i estructura del repositori",
        ]),
        ("2. DADES, QUALITAT I FLUX DE TREBALL", [
            "2.1. Fonts de dades i independència entre vendes i clients",
            "2.2. Auditoria de qualitat, tractament de nuls i censura per estoc",
            "2.3. Separació temporal estricta i prevenció de fuga de dades (Data Leakage)",
        ]),
        ("3. MODELATGE PREDICTIU DE VENDES", [
            "3.1. Creació de retards (lag_1, lag_12) i models de referència (Baselines)",
            "3.2. Experimentació amb scikit-learn: subconjunts de variables i regularització",
            "3.3. Comparativa de les 9 famílies (182 models globals i 12 segmentats)",
            "3.4. Elecció del model canònic i transparència sobre el test de 2026",
        ]),
        ("4. SEGMENTACIÓ DE CLIENTS I ACCIONS COMERCIALS", [
            "4.1. Selecció de variables RFM, exclusió de redundàncies i escalat",
            "4.2. Determinació de k=4, estabilitat (ARI) i contrast amb DBSCAN",
            "4.3. Els quatre perfils de clients i el principi de Pareto",
            "4.4. Dos perfils en detall i la seua acció comercial: VIPs i Ocasionals",
        ]),
        ("5. PROVES FINALS EN TEST 2026, EXPLICABILITAT I PREVISIÓ DE JULIOL", [
            "5.1. Avaluació única sobre el test reservat (Gener–Juny 2026) i explicabilitat (SHAP i LIME)",
            "5.2. Anàlisi de dos casos d'error en la prova de 2026",
            "5.3. Previsió per a juliol de 2026 i recomanacions operatives d'estoc i campanya",
            "5.4. Dashboard executiu en Power BI",
        ]),
        ("6. LÍMITS DEL PROJECTE I PROPOSTES DE MILLORA", [
            "6.1. Limitacions metodològiques i de les dades",
            "6.2. Línies de millora i treball futur",
        ]),
        ("7. REPARTIMENT DEL TREBALL I AUTOAVALUACIÓ DE L'EQUIP", [
            "7.1. Repartiment del treball, coordinació i dificultats resoltes",
            "7.2. Autoavaluació de l'equip",
        ]),
    ]

    for sec_title, subs in index_tree:
        ps = doc.add_paragraph()
        ps.paragraph_format.space_before = Pt(7)
        ps.paragraph_format.space_after = Pt(2)
        ps.paragraph_format.keep_with_next = True
        rs = ps.add_run(sec_title)
        rs.font.name = "Calibri"
        rs.font.size = Pt(11.2)
        rs.font.bold = True
        rs.font.color.rgb = C_NAVY

        for sub in subs:
            psub = doc.add_paragraph()
            psub.paragraph_format.left_indent = Cm(0.9)
            psub.paragraph_format.space_before = Pt(0)
            psub.paragraph_format.space_after = Pt(2.2)
            r_circ = psub.add_run("○  ")
            r_circ.font.name = "Calibri"
            r_circ.font.size = Pt(10.0)
            r_circ.font.color.rgb = C_BLUE
            r_sub = psub.add_run(sub)
            r_sub.font.name = "Calibri"
            r_sub.font.size = Pt(10.2)
            r_sub.font.color.rgb = C_TEXT

    doc.add_page_break()


def build_section_1(doc):
    add_h1(doc, "1. INTRODUCCIÓ I RESUM EXECUTIU")

    add_h2(doc, "1.1. Resum executiu del projecte")
    add_body(
        doc,
        "BiciTierra Market combina botiga física i comerç electrònic, i necessita planificar l'estoc mensual "
        "i orientar les campanyes comercials amb criteri quantitatiu. Al llarg de sis setmanes de treball hem "
        "construït: (a) un sistema de previsió mensual de sales_units per canal, línia de producte i regió, i "
        "(b) una segmentació de 2.000 clients amb perfils diferenciats i accions comercials mesurables."
    )
    add_bullet(
        doc, "Predicció: ",
        "el model Ridge(alpha=100) redueix l'error en el test reservat de 2026 un 24% respecte al mateix mes "
        "de l'any anterior (seasonal_lag12) i un 40% respecte a la mitjana històrica (group_mean), amb un MAE "
        "de 16,14 unitats i un WAPE del 13,53%."
    )
    add_bullet(
        doc, "Segmentació: ",
        "identifiquem 4 perfils operatius de clients (VIPs recurrents, ocasionals estables, freqüents amb alta "
        "devolució i inactius). Els VIPs representen el 31,9% dels clients i generen el 66,4% de la facturació."
    )
    add_bullet(
        doc, "Valor per al negoci: ",
        "una previsió orientativa per a juliol de 2026 (2.398 bicicletes previstes amb censura d'estoc) "
        "acompanyada d'alertes de ruptura, propostes de moviment d'estoc entre regions, un pla comercial per "
        "perfil i un dashboard executiu en Power BI. La previsió és orientativa: l'error típic és de ±16 "
        "bicicletes per sèrie i mes."
    )

    add_h2(doc, "1.2. Preguntes de negoci, objectius i hipòtesis inicials (CP1)")
    add_body(
        doc,
        "Abans de modelar vam definir en la fitxa CP1 (docs/CP1.md) les preguntes clau de negoci i les "
        "dues hipòtesis inicials que guien tot el projecte:"
    )
    add_bullet(
        doc, "Pregunta principal: ",
        "podem predir quantes bicicletes (sales_units) vendrem cada mes per canal, línia i regió amb prou "
        "fiabilitat per planificar les comandes abans que comence el mes i reduir tant les ruptures d'estoc "
        "(stockout) com el sobrestoc?"
    )
    add_bullet(
        doc, "Pregunta secundària: ",
        "com varia la demanda segons l'estacionalitat i el canal, i quins perfils de client existixen per "
        "orientar campanyes de fidelització, venda creuada o reactivació?"
    )
    add_bullet(
        doc, "Hipòtesi 1 (Estacionalitat diferenciada): ",
        "les bicis de muntanya i urbanes tenen pics pronunciats a primavera i estiu (març–juliol) i cauen a "
        "l'hivern, mentre que les elèctriques mantenen una demanda més estable i creixent (+4,7% anual en validació)."
    )
    add_bullet(
        doc, "Hipòtesi 2 (Censura per estoc): ",
        "en mesos de campanya forta o estiu, quan s'esgota l'inventari (stockout = 1), la venda registrada "
        "queda tallada per stock_units i és inferior a la demanda real latent."
    )

    add_h2(doc, "1.3. Tecnologies, eines i estructura del repositori")
    add_styled_table(
        doc,
        headers=["Categoria", "Tecnologia / Eina", "Rol al projecte BiciTierra Market"],
        rows=[
            ["Llenguatge i dades", "Python 3.13, pandas, numpy", "Neteja, validació de continuïtat, càlcul de retards i taules derivades."],
            ["Modelatge i ML", "scikit-learn (Pipeline, Ridge, Lasso, RF, GB, SVR, K-Means, DBSCAN)", "Entrenament sense fuga de dades (182 models globals, 12 segmentats i clustering)."],
            ["Explicabilitat (XAI)", "SHAP (LinearExplainer) i LIME", "Interpretació global i local dels factors del model Ridge en test 2026."],
            ["Visualització i BI", "matplotlib, seaborn i Power BI web", "Evidències gràfiques per setmana i informe executiu de 2 pàgines (.pbix)."],
            ["Control i documentació", "Git, GitHub, Jupyter Notebooks, Markdown", "Branques per setmana, pull requests, quaderns reproduïbles i fitxes CP1–CP3."],
        ],
        col_widths_cm=[3.4, 5.2, 7.9],
        font_size=8.3,
        cell_pad=(32, 32, 80, 80),
    )
    p_repo = add_body(
        doc,
        "El repositori s'organitza en data/originals/ (CSV sense modificar), data/derived/ (taules netes, "
        "comparatives i prediccions), notebooks/ (de 01_EDA_equipo.ipynb fins a 05_visualitzacio_xai_i_previsio.ipynb), "
        "evidencies/ (gràfics PNG i el fitxer Power BI) i docs/ (fitxes CP1–CP3, decisions.md i aquesta memòria)."
    )
    p_repo.alignment = WD_ALIGN_PARAGRAPH.LEFT
    add_figure(
        doc,
        ASSETS_DIR / "diagrama_arquitectura_pipeline.png",
        "Il·lustració 1. Arquitectura general del flux de dades i dues branques independents de BiciTierra Market.",
        width_cm=14.0,
    )


def build_section_2(doc):
    add_h1(doc, "2. DADES, QUALITAT I FLUX DE TREBALL")

    add_h2(doc, "2.1. Fonts de dades i independència entre vendes i clients")
    add_bullet(
        doc, "sales_history.csv: ",
        "1.188 files corresponents a 18 sèries mensuals completes (2 canals × 3 línies de producte × 3 regions) "
        "al llarg de 66 mesos seguits, des de gener de 2021 fins a juny de 2026, sense duplicats de clau."
    )
    add_bullet(
        doc, "customers.csv: ",
        "fotografia estàtica a data 30-06-2026 de 2.000 clients amb mètriques RFM, devolucions, canal preferit, "
        "antiguitat i interés en servei de taller."
    )
    add_bullet(
        doc, "sales_forecast_input.csv: ",
        "les 18 combinacions de juliol de 2026 amb les variables conegudes abans d'iniciar el mes (estoc inicial, "
        "pressupost de màrqueting, descompte planificat, preu i campanya)."
    )
    add_callout(
        doc, "Regla d'independència:",
        "customers.csv i sales_history.csv són mostres sintètiques independents i no tenen cap clau transaccional "
        "comuna. Per aquest motiu està estrictament prohibit fer join fila a fila entre ambdues taules o esperar "
        "que la despesa agregada dels clients sume la facturació de vendes."
    )

    add_h2(doc, "2.2. Auditoria de qualitat, tractament de nuls i censura per estoc")
    add_body(
        doc,
        "Durant l'EDA (Setmana 1) i la preparació reproduïble (Setmana 2) vam detectar quatre incidències de "
        "qualitat i vam aplicar decisions explícites de negoci documentades a docs/CP2.md i docs/decisions.md:"
    )
    add_styled_table(
        doc,
        headers=["Incidència detectada", "Taula / Columnes", "Decisió aplicada", "Justificació de negoci"],
        rows=[
            ["Buits en descomptes (24 i 12 nuls)", "avg_discount, planned_discount", "Conservar NaN / no posar 0", "Nul ≠ zero: absència de dada no implica descompte del 0%."],
            ["Buits en màrqueting i sessions (12 i 18)", "marketing_budget, spend, sessions", "Imputar mediana només amb train", "Evitar inventar xifres o introduir fuga des de validació."],
            ["30 nuls en despesa anual de clients", "customers.annual_spend", "Reconstruir avg_order_value × orders", "Coincidència exacta al cèntim; recuperació del 100% sense invenció."],
            ["15 files amb stockout=0 i estoc final 0", "closing_stock_units, stockout", "Corregir a nivell lògic en EDA", "Si l'estoc final és 0, hi ha hagut ruptura d'estoc."],
        ],
        col_widths_cm=[3.8, 3.8, 4.1, 4.8],
        font_size=8.2,
        cell_pad=(42, 42, 80, 80),
    )
    add_dual_figures(
        doc,
        EVID_DIR / "s1_estacionalitat_producte.png",
        "Il·lustració 2. Estacionalitat marcada a primavera/estiu per línia de producte.",
        EVID_DIR / "s1_ruptures_estoc.png",
        "Il·lustració 3. Censura per estoc: les vendes queden limitades per l'inventari disponible.",
        width_cm=7.5,
    )

    add_h2(doc, "2.3. Separació temporal estricta i prevenció de fuga de dades (Data Leakage)")
    add_body(
        doc,
        "Per evitar qualsevol barreja aleatòria de files, les particions es defineixen per blocs cronològics "
        "tancats i totes les transformacions (retards lag_1 i lag_12 dins de cada sèrie, estandardització "
        "StandardScaler, imputació per mediana i one-hot encoding de categòriques) s'aprenen exclusivament amb "
        "el conjunt d'entrenament (2022–2024):"
    )
    add_styled_table(
        doc,
        headers=["Partició", "Període", "Files", "Ús al projecte"],
        rows=[
            ["Base històrica inicial", "2021-01 a 2021-12", "216", "Proporciona el retard lag_12 per a 2022; exclosa com a files d'entrenament."],
            ["Entrenament (Train)", "2022-01 a 2024-12", "648", "Ajust d'imputadors, escalats, pesos del model Ridge i baselines."],
            ["Validació (Val)", "2025-01 a 2025-12", "216", "Comparativa justa de 124 baselines, 182 models globals i 12 segmentats."],
            ["Test reservat (Holdout)", "2026-01 a 2026-06", "108", "Executat una sola vegada el 21-10 amb el model congelat."],
            ["Previsió operativa", "2026-07 (1 mes)", "18", "Generació d'estimacions de vendes i alertes d'estoc per a juliol."],
        ],
        col_widths_cm=[3.5, 3.0, 1.4, 8.6],
        font_size=8.2,
        align_cols=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
        cell_pad=(38, 38, 80, 80),
    )
    add_body(
        doc,
        "Respecte als predictors, només s'admeten variables conegudes abans de començar el mes (channel, "
        "product_line, region, month, days_in_month, stock_units, marketing_budget, planned_discount, "
        "list_price, campaign, lag_1 i lag_12). S'exclouen taxativament les variables de tancament de mes "
        "(revenue, website_sessions, marketing_spend, avg_discount, closing_stock_units i stockout). Com es "
        "mostra a la Il·lustració 5 (s2_grafic12_fuga_dades_stockout.png), introduir stockout del mateix mes "
        "constitueix una fuga de dades que invalida l'ús operatiu del model."
    )
    add_dual_figures(
        doc,
        ASSETS_DIR / "diagrama_particions_antifuga.png",
        "Il·lustració 4. Esquema de particions temporals i tall de predictors admesos vs exclosos.",
        EVID_DIR / "s2_grafic12_fuga_dades_stockout.png",
        "Il·lustració 5. Demostració de l'efecte de fuga de dades en incloure stockout (Setmana 2).",
        width_cm=7.9,
    )


def build_section_3(doc):
    add_h1(doc, "3. MODELATGE PREDICTIU DE VENDES")

    add_h2(doc, "3.1. Creació de retards (lag_1, lag_12) i models de referència (Baselines)")
    add_body(
        doc,
        "Després d'ordenar estrictament per (channel, product_line, region, month) i verificar la continuïtat "
        "dels 66 mesos en les 18 sèries, es van calcular lag_1 (mes anterior) i lag_12 (mateix mes de l'any "
        "anterior) dins de cada sèrie. A la Setmana 2 (CP2) es van avaluar en validació 2025 les dues "
        "referències base (group_mean: MAE 18,75, WAPE 18,06%; seasonal_lag12: MAE 17,40, WAPE 16,77%) i una "
        "exploració sistemàtica de 124 combinacions de variables i finestres temporals. Vam descobrir que excloure "
        "l'any atípic 2021, incorporar el mes del calendari, aplicar la taxa de creixement anual de producte "
        "(+4,7% en elèctriques) i imposar el límit físic d'estoc min(pred, stock_units) reduïa l'error del "
        "baseline fins a un MAE de 14,19 unitats (WAPE 13,68%)."
    )

    add_h2(doc, "3.2. Experimentació amb scikit-learn: subconjunts de variables i regularització")
    add_body(
        doc,
        "A la Setmana 3 (notebooks/03_modelatge_sklearn.ipynb) vam ampliar l'anàlisi amb Pipeline de scikit-learn "
        "(SimpleImputer per mediana + StandardScaler + estimador, ajustats només sobre 2022–2024). Vam provar "
        "5 subconjunts de predictors admesos (S1_numeriques, S2_onehot, S3_cicl_inter amb harmònics sin/cos del "
        "mes i interaccions per línia de producte, S4_enginyeria_negoci i S5_top_correlacio) i vam comprovar que "
        "One-Hot Encoding supera LabelEncoder en més d'1,5 bicicletes de MAE perquè evita ordres ficticis entre "
        "regions o campanyes."
    )
    add_body(
        doc,
        "En ajustar arbres de decisió (DecisionTreeRegressor amb max_leaf_nodes entre 2 i 150) vam reproduir la "
        "corba en U entre subajust (<10 fulles, MAE >18) i sobreajust (>35 fulles, MAE 16,57), amb òptim en 20 "
        "fulles (MAE 15,48). En canvi, els models lineals regularitzats (Ridge, Lasso, ElasticNet) aprofiten la "
        "relació contínua i additiva amb lag_1 i lag_12 sense sobreajustar-se en mostres de 648 files."
    )
    add_figure(
        doc,
        EVID_DIR / "s3_grafic2_corba_overfitting_arbre.png",
        "Il·lustració 6. Corba d'underfitting i overfitting en arbres de decisió segons max_leaf_nodes (validació 2025).",
        width_cm=15.0,
    )

    add_h2(doc, "3.3. Comparativa de les 9 famílies (182 models globals i 12 segmentats)")
    add_body(
        doc,
        "En total es van avaluar 182 configuracions globals i 12 models segmentats per canal o producte sobre les "
        "mateixes 216 files de validació de 2025. La taula següent resumeix els resultats representatius:"
    )
    add_styled_table(
        doc,
        headers=["Família / Estratègia", "Millor configuració", "Subconjunt", "MAE", "WAPE (%)", "RMSE", "R²"],
        rows=[
            ["Referència 1", "group_mean", "Sèrie (3 vars)", "18,75", "18,06%", "24,81", "0,719"],
            ["Referència 2", "seasonal_lag12", "Retard 12m", "17,40", "16,77%", "23,12", "0,756"],
            ["Decision Tree", "DecisionTree (max_leaf_nodes=20)", "S3_cicl_inter", "15,48", "14,91%", "20,84", "0,802"],
            ["Baseline S2", "5 vars + creixement + límit estoc", "CP2", "14,19", "13,68%", "19,45", "0,828"],
            ["Random Forest", "RandomForest (500 arbres)", "S3_cicl_inter", "12,82", "12,35%", "17,60", "0,858"],
            ["Gradient Boosting", "GradientBoosting (lr=0,03, n=200, d=3)", "S3_cicl_inter", "12,54", "12,08%", "17,68", "0,857"],
            ["Lasso (L1)", "Lasso (alpha=0,5) (18 vars actives)", "S3_cicl_inter", "12,44", "11,98%", "16,73", "0,872"],
            ["Ridge Oficial (L2)", "ridge_100 (Model global canònic)", "S3_cicl_inter", "12,05", "11,61%", "16,49", "0,875"],
            ["ElasticNet (L1+L2)", "ElasticNet (alpha=0,5, l1=0,5)", "S3_cicl_inter", "11,94", "11,51%", "16,60", "0,874"],
            ["Polinòmica Reg.", "Poly Grau 2 + Ridge(alpha=100)", "S5_top_corr", "11,74", "11,31%", "16,10", "0,881"],
            ["SVR / Lineal Av.", "SVR (linear, C=10) / Ridge", "S4_enginyeria", "11,63", "11,20%", "15,95", "0,883"],
            ["★ Ridge Segmentat", "3 Models Ridge(alpha=10) per producte", "S3_cicl_inter", "11,36", "10,95%", "15,82", "0,885"],
        ],
        col_widths_cm=[2.5, 5.9, 2.2, 1.2, 1.6, 1.4, 1.7],
        font_size=7.6,
        align_cols=[
            WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT,
        ],
        highlight_rows={7},
        cell_pad=(35, 35, 50, 50),
    )
    add_figure(
        doc,
        EVID_DIR / "s3_grafic1_comparativa_models.png",
        "Il·lustració 7. Comparativa de rendiment de models sobre validació 2025: ridge_100 supera les referències i arbres.",
        width_cm=15.0,
    )

    add_h2(doc, "3.4. Elecció del model canònic i transparència sobre el test de 2026")
    add_body(
        doc,
        "Vam elegir ridge_100 (validació: MAE 12,05, WAPE 11,61%) com a model canònic del flux principal. Els "
        "models lineals regularitzats superen els arbres perquè la relació amb lag_1 i lag_12 és contínua i "
        "additiva, amb un estalvi estimat de més de 460 bicicletes mal assignades a l'any respecte a seasonal_lag12. "
        "El Ridge segmentat per producte era millor en validació (MAE 11,36), però vam mantindre el global com a "
        "model canònic per consistència amb la plantilla de la Setmana 5 i vam deixar el segmentat com a troballa "
        "avançada. Aquesta elecció es va fer abans de mirar el test."
    )
    add_callout(
        doc, "Transparència sobre el test 2026:",
        "El test de gener–juny de 2026 es va executar una sola vegada, el 21-10. El model es va triar només amb "
        "dades fins a 2025 (entrenament 2022–2024 i validació 2025) i no es va reentrenar ni canviar després de "
        "veure el test. La comparació amb el segmentat en test (16,36 contra 16,14) és posterior i només confirma "
        "l'elecció; no la va decidir."
    )


def build_section_4(doc):
    add_h1(doc, "4. SEGMENTACIÓ DE CLIENTS I ACCIONS COMERCIALS")

    add_h2(doc, "4.1. Selecció de variables RFM, exclusió de redundàncies i escalat")
    add_body(
        doc,
        "Sobre els 2.000 registres de customers.csv es van seleccionar 5 variables RFM i de comportament: recència "
        "(days_since_last_order), freqüència (orders_last_12m), despesa anual (annual_spend, amb els 30 nuls "
        "recuperats exactament com avg_order_value × orders_last_12m), taxa de devolucions (returns_ratio) i "
        "antiguitat (tenure_months). Es van excloure customer_id i snapshot_date (data fixa 2026-06-30), així "
        "com avg_order_value dins de la geometria per no comptar dues vegades el factor econòmic. Totes les "
        "variables es van estandarditzar amb StandardScaler perquè annual_spend (fins a 13.968 €) no dominara "
        "les distàncies euclidianes."
    )

    add_h2(doc, "4.2. Determinació de k=4, estabilitat (ARI) i contrast amb DBSCAN")
    add_body(
        doc,
        "Es va avaluar K-Means per a k de 2 a 7. Triem k=4 pel colze clar d'inèrcia (-30,1% respecte a k=2), "
        "una silueta mitjana de 0,247 i una separació comercialment útil que no mescla els clients d'alta "
        "devolució (cosa que ocorria amb k=3). L'estabilitat entre 5 llavors aleatòries és gairebé perfecta "
        "(Adjusted Rand Index ARI entre 0,9932 i 0,9949). En paral·lel, DBSCAN (eps=0,9, min_samples=8) va "
        "identificar 171 clients atípics (8,6%) com a soroll, concentrats en despeses extremes (>8.000 €) o "
        "devolucions totals."
    )
    add_styled_table(
        doc,
        headers=["k", "Inèrcia (WCSS)", "Silueta mitjana", "Diagnòstic de negoci"],
        rows=[
            ["2", "7.862,0", "0,212", "Divisió massa grollera (actius vs poc actius)."],
            ["3", "6.549,3", "0,249", "Barreja compradors d'alta devolució amb clients ordinaris."],
            ["4", "5.494,4", "0,247", "Òptim triat: colze clar (-30,1% inèrcia) i 4 perfils accionables."],
            ["5", "4.628,7", "0,243", "Subdivisió redundant dins de la base estàndard."],
            ["6", "3.993,4", "0,259", "Fragmenta artificialment el grup de VIPs."],
        ],
        col_widths_cm=[1.5, 3.0, 2.8, 9.2],
        font_size=8.5,
        align_cols=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.LEFT],
        highlight_rows={2},
    )
    add_dual_figures(
        doc,
        EVID_DIR / "s4_grafic1_colze_i_silueta.png",
        "Il·lustració 8. Mètode del colze i coeficient de silueta per a la selecció de k=4.",
        EVID_DIR / "s4_grafic2_pca_clusters_2d.png",
        "Il·lustració 9. Projecció PCA 2D dels 4 clústers (54,8% de variància explicada).",
        width_cm=7.9,
    )

    add_h2(doc, "4.3. Els quatre perfils de clients i el principi de Pareto")
    add_styled_table(
        doc,
        headers=["Perfil (k=4)", "Clients", "% Cli.", "% Fact.", "Desp. mitj.", "Com.", "Tiquet", "Recència", "Devol.", "Acció principal"],
        rows=[
            ["VIPs recurrents", "637", "31,9%", "66,4%", "2.880 €", "8,45", "391 €", "38,5 d", "5,0%", "Programa Club VIP"],
            ["Ocasionals estables", "807", "40,4%", "20,4%", "698 €", "3,63", "200 €", "51,7 d", "0,0%", "Venda creuada d'accessoris"],
            ["Freqüents alta dev.", "319", "16,0%", "7,9%", "686 €", "4,87", "148 €", "56,2 d", "30,0%", "Guia de talles i assessoria"],
            ["Inactius", "237", "11,8%", "5,3%", "616 €", "2,65", "220 €", "248,4 d", "2,0%", "Recuperació amb revisió gratuïta"],
        ],
        col_widths_cm=[3.0, 1.05, 1.05, 1.15, 1.4, 0.95, 1.05, 1.35, 1.0, 4.5],
        font_size=7.4,
        align_cols=[
            WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.LEFT,
        ],
        highlight_rows={0},
        cell_pad=(38, 38, 38, 38),
    )
    add_body(
        doc,
        "Lectura honesta: la silueta és modesta (0,247), de manera que els perfils són orientatius i útils per a "
        "decidir campanyes, no fronteres netes absolutes entre clients."
    )
    add_figure(
        doc,
        EVID_DIR / "s4_grafic5_pareto_facturacio.png",
        "Il·lustració 10. Concentració de la facturació: el 31,9% de clients VIPs genera el 66,4% dels ingressos.",
        width_cm=14.6,
    )

    add_h2(doc, "4.4. Dos perfils en detall i la seua acció comercial: VIPs i Ocasionals")
    add_bullet(
        doc, "VIPs Recurrents d'Alt Valor: ",
        "són el 31,9% dels clients i el 66,4% de la facturació. Gasten 2.880 € l'any, fan 8,45 comandes i van "
        "comprar fa 38 dies de mitjana."
    )
    add_bullet(
        doc, "Ocasionals Estables de Tiquet Mitjà: ",
        "són el 40,4% dels clients i el 20,4% de la facturació. Gasten 698 € l'any, fan 3,63 comandes i van "
        "comprar fa 52 dies de mitjana."
    )
    add_bullet(
        doc, "Què tenen en comú: ",
        "l'edat (44 i 43 anys), l'antiguitat (61 i 62 mesos) i unes devolucions baixes. Es diferencien en el "
        "volum: despesa, tiquet mitjà (391 € davant de 200 €) i comandes l'any."
    )
    add_body(
        doc,
        "Fidelitzar-los amb un programa de club amb revisió anual gratuïta i novetats elèctriques abans que "
        "ningú. KPI: retenció per damunt del 92% anual.",
        bold_prefix="Acció per als VIPs. "
    )
    add_body(
        doc,
        "Apujar-los la freqüència amb correus periòdics, venda creuada d'accessoris i descompte creixent a "
        "partir de la quarta comanda. KPI: passar de 3,6 a 4,5 comandes l'any.",
        bold_prefix="Acció per als Ocasionals. "
    )
    add_body(
        doc,
        "Provar l'acció en un grup xicotet i veure si mou el KPI. A més, hi ha clients a la frontera entre "
        "perfils: la segmentació no és l'única possible.",
        bold_prefix="Què hauria de comprovar l'empresa abans d'aplicar-ho. "
    )


def build_section_5(doc):
    add_h1(doc, "5. PROVES FINALS EN TEST 2026, EXPLICABILITAT I PREVISIÓ DE JULIOL")

    add_h2(doc, "5.1. Avaluació única sobre el test reservat (Gener–Juny 2026) i explicabilitat (SHAP i LIME)")
    add_body(
        doc,
        "En avaluar una única vegada el model congelat ridge_100 sobre les 108 files de gener–juny de 2026, "
        "s'obté un MAE de 16,14 unitats, un WAPE del 13,53% i un R² de 0,834 (en validació 2025: 12,05, 11,61% "
        "i 0,875). Tot i el repunt moderat de l'error per l'augment del nivell de vendes en 2026 (+14,8% sobre "
        "2025, generant un biaix d'infrapredicció de +14,3 bicis), el model supera àmpliament seasonal_lag12 "
        "(MAE 21,24, WAPE 17,81%) i group_mean (MAE 26,93, WAPE 22,58%)."
    )
    add_styled_table(
        doc,
        headers=["Model avaluat en Test 2026 (108 files)", "MAE (unitats)", "WAPE (%)", "RMSE", "R²"],
        rows=[
            ["1. Referència: group_mean (mitjana de grup)", "26,93", "22,58%", "35,67", "0,542"],
            ["2. Referència: seasonal_lag12 (mateix mes any passat)", "21,24", "17,81%", "28,38", "0,710"],
            ["3. Ridge Segmentat per Producte (referència avançada)", "16,36", "13,72%", "21,53", "0,833"],
            ["4. Model Oficial Global: ridge_100 (S3_cicl_inter)", "16,14", "13,53%", "21,48", "0,834"],
        ],
        col_widths_cm=[8.5, 2.2, 2.0, 1.9, 1.9],
        font_size=8.6,
        align_cols=[
            WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT,
        ],
        highlight_rows={3},
    )
    add_body(
        doc,
        "Pel que fa a l'explicabilitat (notebooks/05_visualitzacio_xai_i_previsio.ipynb), SHAP (LinearExplainer) "
        "destaca com a factors principals stock_units (importància mitjana 11,87), lag_1 (6,06) i lag_12 (5,71). "
        "LIME presenta una fidelitat local moderada (~0,46). Cal recordar que totes dues tècniques són lectures "
        "de com decideix el model i no demostren relacions causals."
    )
    add_dual_figures(
        doc,
        EVID_DIR / "s5_grafic2_test_2026_vs_referencies.png",
        "Il·lustració 11. Rendiment de ridge_100 davant les referències en Test 2026.",
        EVID_DIR / "s5_grafic5_shap_importancia_global.png",
        "Il·lustració 12. Importància global de variables segons SHAP sobre el model congelat.",
        width_cm=7.9,
    )

    add_h2(doc, "5.2. Anàlisi de dos casos d'error en la prova de 2026")
    add_body(
        doc,
        "En la prova de gener–juny de 2026 el model ridge_100 té un MAE de 16,14 bicicletes i un WAPE de 13,53%, "
        "pitjor que en la validació de 2025 (MAE 12,05 i WAPE 11,61%). Hem mirat dos dels deu pitjors errors "
        "(s5_avaluacio_test_2026.csv, ordenat per abs_error):"
    )
    add_body(
        doc,
        "Es van vendre 328 bicicletes i el model en va predir 230. L'estoc era de 356 i stockout és 0, però les "
        "vendes van arribar al 92% de l'estoc: no hi ha rotura, però quasi. Aquest mes hi havia campanya de "
        "primavera. lag_1 (març) era 230 i lag_12 (abril de 2025) era 234, així que els dos retards apuntaven a "
        "unes 230 bicicletes i la realitat va ser un 43% més alta. La predicció (229,9) va quedar pràcticament "
        "igual que lag_1. Un salt d'aquest tamany no es podia veure amb la informació que tenia el model abans "
        "del mes.",
        bold_prefix="Cas 1 · ecommerce | urban | metro, abril de 2026 (error de 98 unitats). "
    )
    add_body(
        doc,
        "Es van vendre 158 bicicletes i el model en va predir 115. L'estoc era de 161 i stockout és 0: les vendes "
        "es van quedar a 3 unitats de l'estoc, sense arribar a la rotura. No hi havia campanya. lag_1 (gener) era "
        "107 i lag_12 (febrer de 2025) era 127, tots dos per davall de les 158 vendes reals. El model va predir "
        "115, entre els dos retards, i la demanda va pujar per damunt d'ambdós.",
        bold_prefix="Cas 2 · ecommerce | mountain | metro, febrer de 2026 (error de 43 unitats). "
    )
    add_body(
        doc,
        "metro i urban es repeteixen en els deu pitjors errors: 7 dels 10 són de metro i 7 de urban, quan cadascun "
        "representa un terç de les files. L'error mitjà de metro és 21,7 unitats, davant de 13,6 de coast i 13,1 "
        "de inland. En els dos casos stockout és 0, així que l'estoc no va limitar les vendes: la demanda va ser "
        "realment alta i el model es va quedar curt. També en els dos casos la predicció queda per davall de les "
        "vendes i prop dels retards (230 i 234 en abril; 107 i 127 en febrer), com si el model seguira el que "
        "havia passat abans i no captara la pujada del mes.",
        bold_prefix="Què tenen en comú. "
    )
    add_body(
        doc,
        "El model aprén relacions entre variables, no causes, i les dades són sintètiques; per això no podem "
        "afirmar que la campanya de primavera ni un estoc ajustat siguen la raó real d'aquests errors, només "
        "que són coherents amb el que veiem.",
        bold_prefix="Límit. "
    )

    add_h2(doc, "5.3. Previsió per a juliol de 2026 i recomanacions operatives d'estoc i campanya")
    p_jul = add_body(
        doc,
        "Per a juliol de 2026 (sales_forecast_input.csv, detall i confiança a notebooks/05_prova_final_i_previsio.ipynb "
        "i notebooks/05_visualitzacio_xai_i_previsio.ipynb) es preveuen 2.398 bicis de vendes efectives (demanda "
        "estimada de 2.438 unitats davant un estoc global de 2.951). La previsió de juliol (18 sèries) és una "
        "previsió i no un resultat: no hi ha venda real de juliol i no podem calcular cap mètrica per a eixe mes. "
        "Les dues recomanacions següents es basen en s5_previsio_juliol_2026.csv i en els errors observats en "
        "validació 2025 i prova 2026:"
    )
    p_jul.alignment = WD_ALIGN_PARAGRAPH.LEFT

    # Taula resum de sèries en ruptura o alerta crítica a juliol 2026
    add_styled_table(
        doc,
        headers=["Sèrie (canal | línia | regió)", "Estoc inicial", "Demanda est.", "Previsió venda", "Tensió estoc", "Situació operativa"],
        rows=[
            ["store | electric | inland", "45", "57,2", "45", "127,1%", "Ruptura segura (falten ~12)"],
            ["store | mountain | metro", "108", "134,0", "108", "124,1%", "Ruptura segura (falten ~26)"],
            ["store | urban | inland", "112", "113,5", "112", "101,3%", "Ruptura segura (falta 1,5)"],
            ["store | mountain | coast", "136", "135,3", "135", "99,5%", "Alerta crítica (>= 90%)"],
            ["ecommerce | urban | inland", "159", "154,4", "154", "97,1%", "Alerta crítica (>= 90%)"],
            ["ecommerce | mountain | inland", "117", "108,3", "108", "92,6%", "Alerta crítica (>= 90%)"],
            ["ecommerce | electric | metro", "181", "106,4", "106", "58,8%", "Sobrestoc clar (+75 de marge)"],
        ],
        col_widths_cm=[4.8, 1.8, 2.0, 2.1, 1.9, 3.9],
        font_size=8.1,
        align_cols=[
            WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.LEFT,
        ],
        highlight_rows={0, 1, 2},
    )
    add_figure(
        doc,
        EVID_DIR / "s5_grafic8_previsio_juliol_2026_estoc.png",
        "Il·lustració 13. Demanda prevista en juliol 2026 davant estoc disponible per sèrie (ruptures i sobrestoc).",
        width_cm=15.0,
    )

    add_h3(doc, "Recomanació d'estoc")
    add_body(
        doc,
        "Hi ha 3 sèries amb ruptura segura (demanda per damunt de l'estoc) i 3 en alerta crítica. Proposem "
        "actuar primer sobre dues:"
    )
    add_bullet(
        doc, "store | electric | inland: ",
        "45 unitats d'estoc davant d'una demanda prevista de 57,2. Cal moure estoc d'una altra regió cap a eixa "
        "botiga abans de juliol."
    )
    add_bullet(
        doc, "ecommerce | mountain | inland: ",
        "117 d'estoc davant de 108,3 de demanda (92,6%). Com és el canal en línia, no una botiga, caldria reforçar "
        "l'estoc disponible per a la venda en línia d'eixa regió des d'una altra regió."
    )
    add_body(
        doc,
        "Els moviments d'estoc han de ser de la mateixa línia de producte, perquè una falta de muntanya no es "
        "cobreix amb bicicletes urbanes. Segons el marge (estoc menys demanda prevista):"
    )
    add_bullet(doc, "store | electric | inland (falten uns 12): ", "moure estoc elèctric de ecommerce | electric | metro, que té uns 75 de marge.")
    add_bullet(doc, "store | mountain | metro (falten uns 26): ", "moure estoc de muntanya de ecommerce | mountain | metro o ecommerce | mountain | coast, amb uns 52 i 51 de marge.")
    add_bullet(doc, "store | urban | inland (falta 1,5): ", "cobrir-ho amb store | urban | coast, que té uns 65 de marge.")
    add_bullet(doc, "Sèries ecommerce d'inland en alerta (mountain i urban): ", "tenen poc marge; reforçar-les amb les de coast i metro de la mateixa línia.")
    add_body(
        doc,
        "Abans de moure res, l'empresa hauria de comprovar que es pot traslladar estoc entre el canal en línia i "
        "la botiga, i quant costa i quant tarda. Proposem també avisar abans: en comptes d'esperar al 90% de tensió, "
        "posar l'alerta a partir del 85%. El motiu és que el model fa un error mitjà d'unes 16 bicicletes (WAPE "
        "del 13,5%) i en la prova de 2026 es va quedar curt de mitjana en 14 unitats; amb eixe marge, una sèrie al "
        "90% pot acabar en ruptura. Amb el 85% entrarien quatre sèries més: store | mountain | inland (85,7%), "
        "store | electric | metro (86,4%), ecommerce | electric | coast (87,5%) i ecommerce | electric | inland "
        "(88,0%). Confiança: mitjana. Les sèries en ruptura segura (per exemple, 127% en store | electric | inland) "
        "són fiables encara que el model s'equivoque; les que estan prop del 90–100% depenen de l'error del model."
    )

    add_h3(doc, "Recomanació de campanya")
    add_body(
        doc,
        "En la prova de 2026 l'error amb campanya de primavera va ser de 26,1 unitats, quasi el doble que sense "
        "campanya (14,7), i el model va predir per davall de les vendes reals (+26,1 de mitjana amb campanya i "
        "+12,6 sense). En la validació de 2025, les 10 files amb campanya d'estiu també es van quedar curtes "
        "(+10,6 de mitjana). En juliol hi ha campanya d'estiu en 16 de les 18 sèries. Proposem dues accions:"
    )
    add_bullet(
        doc, "Prudència amb la previsió: ",
        "en les sèries amb campanya, tractar la previsió com un mínim i no com una xifra segura, i baixar "
        "l'alerta d'estoc fins al 80% durant l'estiu si no es fa res més."
    )
    add_bullet(
        doc, "Registrar l'efecte de la campanya: ",
        "anotar les vendes extra de cada campanya perquè el model puga aprendre quant empenta de debò. Ara només "
        "sap que hi ha campanya, no quant."
    )
    add_body(
        doc,
        "Confiança: mitjana-baixa en els mesos amb campanya, perquè l'error es quasi duplica. A més, la prova de "
        "2026 va de gener a juny i no té cap mes d'estiu, així que no podem comprovar com de bo és el model en "
        "juliol. El model sí ha vist estius en l'entrenament (2022–2024) i en la validació de 2025, però la "
        "tendència a quedar-se curt en campanya fa pensar que també ho farà en juliol. Això és una sospita basada "
        "en pocs casos, no una prova. Com en tot aquest projecte, les dades són sintètiques i les relacions que "
        "aprén el model no són causes."
    )

    add_h2(doc, "5.4. Dashboard executiu en Power BI")
    add_body(
        doc,
        "El dashboard (evidencies/BiciTierra_Informe.pbix i captures s6_* a evidencies/) està fet en Power BI web "
        "i té dues pàgines. Cada visual respon a una pregunta clara de negoci:"
    )
    add_bullet(
        doc, "Pàgina 1 · Vendes i previsió: ",
        "mostra les unitats totals venudes, la previsió per a juliol de 2026, els ingressos i com es reparteixen "
        "les unitats entre els canals. Què mostra: el canal en línia ven més que la botiga (65.309 unitats davant "
        "de 53.781 en tot l'històric). Decisió que permet: prioritzar l'ecommerce per davant de store, matisant-ho "
        "amb la pàgina 2, perquè les sèries amb més risc de ruptura són sobretot de botiga."
    )
    add_bullet(
        doc, "Pàgina 2 · Clients, productes i risc d'estoc: ",
        "mostra els perfils de clients (Ocasionals Estables són el 40,4% dels clients, però els VIPs amb el 31,9% "
        "fan el 66,4% de la facturació), els ingressos per línia de producte (la línia elèctrica fa 35,2 milions "
        "d'€ en l'històric, per damunt de muntanya, 25,5, i urbana, 22,9, encara que en unitats la que més ven "
        "és la urbana: 56.430 davant de 24.551 d'elèctriques) i el risc d'estoc de juliol per sèrie (concentrat "
        "sobretot a store i a la regió inland). Decisió que permet: saber on moure estoc abans de juliol."
    )
    add_dual_figures(
        doc,
        EVID_DIR / "s6_pagina_1_power_bi.png",
        "Il·lustració 14. Dashboard Power BI · Pàgina 1 (Vendes històriques, canals i previsió de juliol).",
        EVID_DIR / "s6_pagina_2_power_bi.png",
        "Il·lustració 15. Dashboard Power BI · Pàgina 2 (Perfils de clients, ingressos per línia i risc d'estoc).",
        width_cm=7.9,
    )


def build_section_6(doc):
    add_h1(doc, "6. LÍMITS DEL PROJECTE I PROPOSTES DE MILLORA")

    add_h2(doc, "6.1. Limitacions metodològiques i de les dades")
    add_bullet(
        doc, "Dades sintètiques i mostres separades: ",
        "els fitxers són sintètics i no hi ha clau comuna per unir clients i vendes fila a fila, així que no es "
        "pot atribuir quina part de la previsió mensual correspon a cada segment de client."
    )
    add_bullet(
        doc, "Censura per estoc (venda ≠ demanda): ",
        "quan stockout = 1, la venda observada queda truncada per stock_units i amaga la demanda latent real."
    )
    add_bullet(
        doc, "Infrapredicció en 2026 i en campanyes: ",
        "en no reentrenar amb 2025, el model no capta del tot el nivell més alt de vendes de 2026 ni la força de "
        "les campanyes. A més, en juliol quasi totes les sèries tenen campanya (16 de 18), fet que dificulta "
        "aïllar-ne l'efecte, i amb només 18 sèries les tendències (ruptures a store, alertes a inland) són "
        "pistes i no proves definitives."
    )
    add_bullet(
        doc, "Interpretació de XAI i clústers: ",
        "SHAP i LIME expliquen les relacions apreses pel model però no demostren causalitat; igualment, la "
        "segmentació no és única i la silueta és moderada (0,247), i no hi ha vendes reals de juliol per validar."
    )

    add_h2(doc, "6.2. Línies de millora i treball futur")
    add_bullet(doc, "Reentrenament i tendència: ", "reentrenar periòdicament el model incorporant 2025–2026 i afegir un terme explícit de tendència o nivell recent.")
    add_bullet(doc, "Modelatge de demanda no censurada: ", "tractar explícitament els mesos amb ruptura d'estoc (models de regressió censurada) per estimar demanda real i no només vendes truncades.")
    add_bullet(doc, "Incertesa i intensitat promocional: ", "incorporar intervals de predicció per sèrie i registrar quantitativament la inversió o impacte esperat de cada campanya.")
    add_bullet(doc, "Validació transaccional real: ", "en un entorn productiu, vincular vendes i ID de client per validar els 4 perfils RFM i mesurar el retorn real de les proves pilot.")


def build_section_7(doc):
    add_h1(doc, "7. REPARTIMENT DEL TREBALL I AUTOAVALUACIÓ DE L'EQUIP")

    add_h2(doc, "7.1. Repartiment del treball, coordinació i dificultats resoltes")
    add_body(
        doc,
        "Cada membre va assumir la seua part i no hi va haver treball realment conjunt. El repartiment per "
        "setmanes (Jonathan / Manuel) és orientatiu: S1 100/0, S2 80/20, S3 80/20, S4 80/20, S5 30/70, S6 10/90."
    )
    add_styled_table(
        doc,
        headers=["Membre de l'equip", "Responsabilitats principals per setmanes (S1–S6)"],
        rows=[
            [
                "Jonathan David Signes Falcó",
                "Va muntar el repositori i les dades (S1), la baseline (S2), la graella de 182 models globals i 12 "
                "de segmentats (S3), la segmentació amb K-Means i DBSCAN (S4) i el test de 2026 amb SHAP, LIME i la "
                "previsió de juliol (S5)."
            ],
            [
                "Manuel Padilla Pi",
                "Va explicar el model Ridge i va fer l'anàlisi dels pitjors errors de validació (S3), els casos "
                "fronterers dels perfils (S4), l'anàlisi de dos casos d'error i les recomanacions d'estoc i campanya "
                "(S5), i l'Excel i el dashboard de Power BI, les conclusions de la memòria i el README (S6)."
            ],
        ],
        col_widths_cm=[4.5, 12.0],
        font_size=8.6,
    )
    add_figure(
        doc,
        ASSETS_DIR / "diagrama_gantt_repartiment.png",
        "Il·lustració 16. Cronograma de les 6 setmanes (CP1–CP4) i repartiment orientatiu de dedicació.",
        width_cm=15.4,
    )
    add_bullet(
        doc, "Decisions compartides: ",
        "no hi va haver decisions de contingut preses en conjunt: cadascú va decidir dins de la seua part. El que "
        "més vam parlar va ser la memòria, alguns pull requests i com generar la memòria en PDF."
    )
    add_bullet(
        doc, "Coordinació: ",
        "ens vam coordinar per WhatsApp. A partir de la S3 vam treballar amb una branca per setmana i un pull "
        "request cada vegada que s'ajuntava una setmana amb main. La branca de la S3 la va crear Manuel per no "
        "tocar main. El Kanban el va usar Manuel com a mètode propi; Jonathan no el va utilitzar."
    )
    add_bullet(
        doc, "Dificultats resoltes: ",
        "(1) Jonathan no sabia fins on ampliar els models i ho va decidir ell mateix; (2) Manuel va tenir un "
        "retard amb Power BI web, però va acabar fent tot el dashboard; (3) ens vam adaptar tard a les branques "
        "i al Kanban, i això va frenar el treball perquè el pla d'integrar cada setmana no es va complir al principi."
    )

    add_h2(doc, "7.2. Autoavaluació de l'equip")
    add_bullet(
        doc, "Qui ha assumit cada part: ",
        "tots dos una mica de tot, repartits per a no pisar-nos. Manuel va fer més anàlisi, visualització i "
        "documentació; Jonathan, la resta (dades, modelatge i segmentació)."
    )
    add_bullet(
        doc, "Millor decisió i evidència que la sustenta: ",
        "predir sales_units i admetre només informació coneguda abans del mes, excloent ingressos, sessions web, "
        "estoc final i stockout. L'evidència és docs/decisions.md i el gràfic s2_grafic12_fuga_dades_stockout.png, "
        "que mostra la fuga de dades si s'hi afegeixen."
    )
    add_bullet(
        doc, "Problema més costós i com s'ha resolt: ",
        "optimitzar els models seguint els passos teòrics del projecte. Es va resoldre provant una graella "
        "àmplia (182 models globals i 12 de segmentats) i triant amb la validació de 2025."
    )
    add_bullet(
        doc, "Què canviaríem: ",
        "l'organització: vam tardar a adaptar-nos al Kanban i a les branques, i això va frenar el treball. Hi "
        "hauria hagut menys retards amb un pla d'integració setmanal des del principi."
    )
    add_bullet(
        doc, "Autonomia i suport: ",
        "autonomia total en tots dos, amb tasques repartides per a no pisar-nos. El suport principal va ser la "
        "IA: Jonathan, per a generar més gràfics; Manuel, per a organitzar-se, guiar-se i Power BI."
    )
    add_styled_table(
        doc,
        headers=["Membre", "Principal aportació", "Aspecte a reforçar"],
        rows=[
            [
                "Manuel Padilla Pi",
                "La documentació i els gràfics de Power BI.",
                "Participar més en la creació dels models i veure més les dades al principi."
            ],
            [
                "Jonathan David Signes Falcó",
                "La força en models (un dia que Manuel no hi era es va centrar ell).",
                "Repartir millor el treball; es va centrar molt en els models i els va acabar sol quan es podria haver dividit."
            ],
        ],
        col_widths_cm=[4.2, 5.8, 6.5],
        font_size=8.6,
    )


def main():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)
    section.header_distance = Cm(0.9)
    section.footer_distance = Cm(1.0)

    # Estil base
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.0)
    normal.font.color.rgb = C_TEXT

    setup_header_footer(section)

    build_cover(doc)
    build_index(doc)
    build_section_1(doc)
    build_section_2(doc)
    build_section_3(doc)
    build_section_4(doc)
    build_section_5(doc)
    build_section_6(doc)
    build_section_7(doc)

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT_DOCX)
    print(f"Document Word generat correctament: {OUT_DOCX}")


if __name__ == "__main__":
    main()
