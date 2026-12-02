"""Build the public academic CV from verified profile information."""
import sys
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, KeepTogether

target = Path(sys.argv[1])
target.parent.mkdir(parents=True, exist_ok=True)
navy = colors.HexColor('#142438')
muted = colors.HexColor('#486581')
gold = colors.HexColor('#86704C')
base = dict(fontName='Helvetica', textColor=navy, fontSize=10.4, leading=15, spaceAfter=5)
styles = {
    'name': ParagraphStyle('name', fontName='Helvetica-Bold', fontSize=25, leading=30, textColor=navy, spaceAfter=8),
    'role': ParagraphStyle('role', **{**base, 'fontName':'Helvetica-Bold','fontSize':12,'leading':16}),
    'sub': ParagraphStyle('sub', **{**base,'textColor':muted,'fontSize':9,'leading':13}),
    'heading': ParagraphStyle('heading', **{**base,'fontName':'Helvetica-Bold','fontSize':12.5,'leading':17,'textColor':gold,'spaceBefore':13,'spaceAfter':7}),
    'body': ParagraphStyle('body', **base)
}
story = []
def p(text, style='body'):
    story.append(Paragraph(text, styles[style]))
def section(title, rows):
    p(title, 'heading')
    for row in rows:
        p(row)
p('Dr Dr Burak Öçlü', 'name')
p('Lecturer in Business and Digital Marketing', 'role')
p('Technological University Dublin, Ireland', 'sub')
p('<link href="https://www.burak.ie/">www.burak.ie</link>  |  <link href="mailto:burak.oclu@tudublin.ie">burak.oclu@tudublin.ie</link>  |  <link href="https://orcid.org/0000-0001-6010-1442">ORCID</link>', 'sub')
section('Academic appointments', [
    '<b>Technological University Dublin, Ireland</b> — Lecturer, Jan 2025–present.',
    '<b>Technological University of the Shannon, Ireland</b> — Lecturer in Marketing, Sep 2024–Jan 2025.',
    '<b>Atlantic Technological University, Ireland</b> — Lecturer in BIS, Sep 2024–Jan 2025.',
    '<b>University of Galway, Ireland</b> — Teaching Support Staff, Sep 2021–Jan 2025.',
    '<b>Istanbul Kültür University, Türkiye</b> — Lecturer, Apr 2019–Sep 2021.',
    '<b>Izmir University, Türkiye</b> — Research Assistant, Business Administration, Sep 2013–Aug 2016.'
])
section('Education', [
    '<b>University of Galway, Ireland</b> — Doctoral research in Business Information Systems, Sep 2021–Oct 2026; viva completed 30 October 2026.',
    '<b>Dokuz Eylül University, Türkiye</b> — PhD in Marketing, 2015–2022.',
    '<b>Istanbul University, Türkiye</b> — MSc in Supply Chain Management, 2011–2015.',
    '<b>University of Applied Sciences Worms, Germany</b> — Erasmus exchange, 2009–2010.',
    '<b>Marmara University, Türkiye</b> — Bachelor of Business Administration, 2006–2010.'
])
section('Research interests and methods', [
    'Digital marketing, business information systems, videoconferencing fatigue, consumer behaviour, user experience and neuromarketing.',
    'Quantitative analysis, experimental design, systematic literature reviews and behavioural research methods.'
])
section('Selected publications', [
    'Öçlü, B. (2025). Breaking the Silence: Encouraging Engagement with Written Responses via Whiteboard. TU Dublin. <link href="https://doi.org/10.21427/hgwa-je71">DOI</link>.',
    'Öçlü, B., Riedl, R., Whelan, E., &amp; Acton, T. (2024). Combating Videoconference Fatigue: A Pilot Study on the Effects of Video Layouts. Springer. <link href="https://doi.org/10.1007/978-3-031-58396-4_27">DOI</link>.',
    'Öçlü, B. (2022). A Research on the Relationship Between Digital Marketing Activities and the Sharing Economy. Doctoral thesis. <link href="https://tezara.org/theses/747968">Record</link>.'
])
section('Teaching', ['Global Business; Online Selling and Sales Management; Quantitative Methods; Data and the Digital; Business IT and Introduction to Data Analysis; Trends in Cultures and Societies.'])
p('Selected academic CV. For the extended bibliography and further profile information, visit <link href="https://www.burak.ie/publications/">www.burak.ie/publications/</link>.', 'sub')

def footer(canvas, doc):
    w,h=A4
    canvas.setStrokeColor(colors.HexColor('#DBE2E9'))
    canvas.line(18*mm, 15*mm, w-18*mm, 15*mm)
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(muted)
    canvas.drawString(18*mm, 10*mm, 'Burak Öçlü | Selected academic CV')
    canvas.drawRightString(w-18*mm, 10*mm, str(doc.page))

doc=SimpleDocTemplate(str(target), pagesize=A4, rightMargin=18*mm, leftMargin=18*mm, topMargin=16*mm, bottomMargin=20*mm, title='Dr Dr Burak Oclu - Academic CV', author='Burak Oclu')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
