"""One 960 × 540 point layout for editable slides, the PDF and HTML previews."""
from html import escape
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / 'presentations'
slides = json.loads((HERE/'slides.json').read_text())
ink, ivory, mint, green = '123837', 'FAF8F1', 'BEE897', '14675D'
orange, faint, grey = 'AA4F23', 'DCECE5', '475D58'


def layout(n):
    s = slides[n-1]
    dark = s.get('theme') == 'dark'
    bg, fg, accent, sub = (ink, ivory, mint, 'C3D9D1') if dark else (ivory, ink, green, grey)
    blocks = []

    def rect(x, y, w, h, color):
        blocks.append((x, y, w, h, color, '', 0, False))

    def text(x, y, w, label, size, color=fg, bold=False):
        blocks.append((x, y, w, size * 1.26, color, label, size, bold))

    rect(54, 37, 24, 13, accent)
    text(90, 34, 730, s['label'].upper(), 15, accent, True)
    text(843, 34, 70, f'{n:02} / 08', 15, sub, True)
    text(54, 79, 858, s['title'], 36 if len(s['title']) < 39 else 33, fg, True)
    rect(54, 148, 852, 1, sub)
    if s['kind'] == 'hero':
        text(54, 202, 852, s['lead'], 48, accent, True)
        text(54, 283, 852, s['detail'], 25)
    elif s['kind'] == 'pair':
        for i, (label, heading, explanation) in enumerate(s['items']):
            x = 54 + 438*i
            rect(x, 182, 414, 187, faint if not i else 'F3E6D9')
            text(x+19, 201, 380, label.upper(), 15, green if not i else '874216', True)
            text(x+19, 239, 380, heading, 29, fg, True)
            for j, line in enumerate(explanation.replace('for other work.', '\nfor other work.')
                                     .replace('on fresh synthetic', '\non fresh synthetic').splitlines()):
                text(x+19, 295 + 24*j, 380, line.strip(), 19)
    elif s['kind'] == 'rows':
        for i, (label, value) in enumerate(s['items']):
            y = 182 + 71*i
            text(54, y, 195, label, 21, accent, True)
            text(259, y-3, 647, value, 24, fg, True)
            if i < 2:
                rect(54, y+48, 852, 1, sub)
    elif s['kind'] == 'bars':
        repair = s['repair']
        for i, (label, minutes) in enumerate([('Templates',120),('Assisted',90)]):
            y = 197 + i*87
            text(54, y+10, 139, label, 20, fg, True)
            rect(201, y, 4.5*minutes, 48, green)
            text(215, y+10, 120, str(minutes), 21, ivory, True)
            if i and repair:
                rect(606, y, 144, 48, orange)
                text(616, y+12, 130, '+32 repairs', 18, ivory, True)
            text(770, y+9, 135, f'{minutes + i*repair} min', 23, fg, True)
        text(201, 350, 680, 'Same twelve cases  /  Zero baseline  /  Staff effort', 16, sub)
    text(54, 412, 852, s['take'], 22, accent, True)
    rect(54, 469, 852, 1, sub)
    text(54, 489, 855, 'SYNTHETIC EXERCISE     /     Learning Center     •     Research practice kit v1     •     12 paired enquiries', 14, sub)
    return bg, blocks


def preview(n):
    bg, blocks = layout(n)
    s = slides[n-1]
    parts = [f'<div class="frame" role="img" aria-label="{escape(s["title"] + ". " + s["description"])}" style="background:#{bg}">']
    for x, y, w, h, color, label, size, bold in blocks:
        rule = f'left:{x/9.6:.4f}%;top:{y/5.4:.4f}%;width:{w/9.6:.4f}%;height:{h/5.4:.4f}%;'
        rule += f'color:#{color};font-size:{size/9.6:.4f}cqw;font-weight:{700 if bold else 400}' if label else f'background:#{color}'
        parts.append(f'<span style="{rule}">{escape(label)}</span>')
    return ''.join(parts) + '</div>'


def export():
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.util import Pt
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE
    from reportlab import rl_config
    rl_config.useA85 = False
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.pdfbase.pdfmetrics import stringWidth
    import io
    from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    for style in ('Bold', 'Regular'):
        stem = 'AtkinsonHyperlegible-' + style
        pdfmetrics.registerFont(TTFont(stem, str(OUT / 'kit' / (stem + '.ttf'))))

    pdf = Canvas(str(OUT/'kit/briefing.pdf'), pagesize=(960,540), invariant=1)
    pdf.setTitle('Keep customer replies offline · Synthetic committee briefing')
    pdf.setAuthor('Learning Center')
    deck = Presentation()
    deck.slide_width, deck.slide_height = Pt(960), Pt(540)
    deck.core_properties.title = 'Keep customer replies offline'
    deck.core_properties.author = 'Learning Center'
    for n, slide in enumerate(slides, 1):
        bg, blocks = layout(n)
        pg = deck.slides.add_slide(deck.slide_layouts[5])
        pg.background.fill.solid()
        pg.background.fill.fore_color.rgb = RGBColor.from_string(bg)
        pdf.setFillColor('#'+bg)
        pdf.rect(0, 0, 960, 540, fill=1, stroke=0)
        for x, y, w, h, color, label, size, bold in blocks:
            rgb = RGBColor.from_string(color)
            pdf.setFillColor('#'+color)
            box = Pt(x), Pt(y), Pt(w), Pt(h)
            if not label:
                pdf.rect(x, 540-y-h, w, h, fill=1, stroke=0)
                shape = pg.shapes.add_shape(MSO_SHAPE.RECTANGLE, *box)
                shape.fill.solid()
                shape.fill.fore_color.rgb = rgb
                shape.line.fill.background()
                shape.shadow.inherit = False
                continue
            face = 'AtkinsonHyperlegible-Bold' if bold else 'AtkinsonHyperlegible-Regular'
            assert stringWidth(label, face, size) <= w - 2, (n, label)
            pdf.setFont(face, size)
            pdf.drawString(x, 540-y-size*.95, label)
            if label == slide['title']:
                shape = pg.shapes.title
                shape.left, shape.top, shape.width, shape.height = box
            else:
                shape = pg.shapes.add_textbox(*box)
            shape.name = label[:60]
            tf = shape.text_frame
            tf.margin_top = tf.margin_bottom = tf.margin_left = tf.margin_right = 0
            tf.vertical_anchor, tf.auto_size, tf.word_wrap = MSO_ANCHOR.MIDDLE, MSO_AUTO_SIZE.NONE, False
            p = tf.paragraphs[0]
            p.alignment = 1
            p.space_before = p.space_after = Pt(0)
            p.text = label
            p.font.name, p.font.size, p.font.bold = 'Atkinson Hyperlegible', Pt(size), bold
            p.font.color.rgb = rgb
        pg.notes_slide.notes_text_frame.text = (
            (str(slide['time']) + ' seconds' if 'time' in slide else 'Backup only') +
            '\n\n' + slide['notes'] + '\n\nVisual description\n' + slide['description'])
        pdf.showPage()
    pdf.save()
    buf = io.BytesIO()
    deck.save(buf)
    with ZipFile(buf) as src, ZipFile(OUT/'kit/briefing.pptx','w') as dest:
        for name in src.namelist():
            dest.writestr(ZipInfo(name), src.read(name), ZIP_DEFLATED)


if __name__ == '__main__':
    export()
