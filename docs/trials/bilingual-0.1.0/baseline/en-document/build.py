#!/usr/bin/env python3
"""Build the matching A4 SVG and PDF.
Dependency: reportlab==4.4.9; DejaVu Sans regular and bold system fonts.
Run: python3 build.py
Optional: python3 build.py --source path/to/source.json --output-dir output
SVG text remains editable. Both formats use one ReportLab Drawing.
"""
from pathlib import Path
import argparse
import json
import math
import subprocess
from xml.etree import ElementTree as ET

from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon
from reportlab.graphics import renderPDF, renderSVG
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--source', type=Path, default=ROOT.parents[1] / 'inputs/source.json')
parser.add_argument('--output-dir', type=Path, default=ROOT)
args = parser.parse_args()
source = json.loads(args.source.read_text())
assert source['fixture_version'] == 1
assert set(source['D']) == {'H1', 'P1', 'C1', 'A1', 'external_scope'}
assert source['sources']['W3C']['url'] == 'https://www.w3.org/TR/2013/REC-prov-dm-20130430/'
for name, pattern in [('Body', 'DejaVu Sans:style=Book'), ('Bold', 'DejaVu Sans:style=Bold')]:
    path = subprocess.check_output(['fc-match', '-f', '%{file}', pattern], text=True).strip()
    if not Path(path).is_file():
        raise RuntimeError('Install DejaVu Sans and fontconfig, then retry.')
    pdfmetrics.registerFont(TTFont(name, path))

W, H = 595.275590551, 841.88976378
D = Drawing(W, H)
INK = '#183137'
MUTED = '#4B6064'
TEAL = '#226366'
PALE = '#EDF4F3'
RULE = '#AABDBC'
WHITE = '#FFFFFF'
SAND = '#F4F0E8'

# Top-origin wrappers keep the page specification easy to edit.
def rect(x, top, w, h, fill=WHITE, stroke=None, radius=0, sw=0.7):
    D.add(Rect(x, H-top-h, w, h, rx=radius, ry=radius,
               fillColor=HexColor(fill), strokeColor=HexColor(stroke) if stroke else None,
               strokeWidth=sw))

def text(x, baseline, label, size=10.5, bold=False, color=INK, align='start'):
    font = 'Bold' if bold else 'Body'
    width = pdfmetrics.stringWidth(label, font, size)
    left = x-width if align == 'end' else x-width/2 if align == 'middle' else x
    assert left >= 0 and left+width <= W, (label, left, width)
    assert 0 < baseline < H, (label, baseline)
    D.add(String(x, H-baseline, label, fontName=font, fontSize=size,
                 fillColor=HexColor(color), textAnchor=align))

def line(x1,y1,x2,y2,color=RULE,width=0.8,dash=None):
    D.add(Line(x1,H-y1,x2,H-y2,strokeColor=HexColor(color),strokeWidth=width,
               strokeDashArray=dash))

def arrow(x1,y1,x2,y2,color=TEAL,dashed=False):
    line(x1,y1,x2,y2,color,1.1,[3,3] if dashed else None)
    a=math.atan2(y2-y1,x2-x1); L=5; S=2.5
    bx=x2-L*math.cos(a); by=y2-L*math.sin(a)
    coords=[x2,H-y2,bx-S*math.sin(a),H-(by+S*math.cos(a)),bx+S*math.sin(a),H-(by-S*math.cos(a))]
    D.add(Polygon(coords,fillColor=HexColor(color),strokeColor=None))

def section(y, n, title, status):
    text(36,y,n,9,True,TEAL)
    text(59,y,title,13.3,True)
    text(559,y,status,7.3,True,MUTED,'end')

rect(0,0,W,H)
rect(36,30,28,3,TEAL)
text(74,35,'RESEARCH PROPOSAL / AGENT MEMORY',8.4,True,TEAL)
text(36,75,'Can retrieval change',25,True)
text(36,106,"an agent's next decision?",25,True)
text(36,132,'A retrieval step could change the evidence available to a planner.')
text(36,148,'Here, the planner is the part that chooses what to do next.')
rect(36,163,523,23,SAND)
text(47,178,'SYNTHETIC PROPOSAL  |  NO EXPERIMENTAL RESULTS',8.6,True)

section(215,'01','Candidate mechanism','HYPOTHESIS  [1: H1]')
for x,w in [(36,120),(209,176),(438,121)]:
    rect(x,235,w,65,PALE,TEAL,radius=3)
text(96,263,'Retrieval',11.5,True,align='middle')
text(96,279,'step',11.5,True,align='middle')
text(297,263,'Evidence available',11.5,True,align='middle')
text(297,279,'to the planner',11.5,True,align='middle')
text(498.5,263,'Next',11.5,True,align='middle')
text(498.5,279,'decision',11.5,True,align='middle')
arrow(157,269,207,269,dashed=True)
arrow(386,269,436,269,dashed=True)
text(182,250,'may change',7.1,False,TEAL,'middle')
text(411,250,'may change',7.1,False,TEAL,'middle')
line(36,321,58,321,TEAL,1.1,[3,3])
text(65,325,'Possible influence; no causal effect has been established.',9.3,False,MUTED)

section(368,'02','Source history and claim checking','DEFINITIONS  [1: C1]')
rect(36,389,212,106,WHITE,RULE,radius=3)
rect(340,389,219,106,WHITE,RULE,radius=3)
text(49,412,'Provenance',13,True)
text(49,434,'Traceable source history',10.4)
text(49,465,'The entities, activities and',9.2,False,MUTED)
text(49,480,'people behind a result. [2]',9.2,False,MUTED)
text(353,412,'Verification',13,True)
text(353,434,'Check a claim against',10.4)
text(353,450,'an explicit criterion.',10.4)
text(353,480,'The criterion must be stated.',9.2,False,MUTED)
arrow(249,449,338,449)
text(294,436,'may inform',8.2,False,TEAL,'middle')
text(36,518,'Source history alone does not establish that a claim is true.',10.2,True)
text(36,537,'W3C supports the source-history concept, not retrieval efficacy. [2]',9.2,False,MUTED)

section(579,'03','Why run the experiment?','PLANNED  [1: A1, P1]')
text(36,603,'The authors use the candidate mechanism to justify a future test.',10)
rect(36,624,210,37,PALE,TEAL,radius=3)
rect(349,624,210,37,WHITE,TEAL,radius=3)
text(141,647,'With retrieval',11,True,align='middle')
text(454,647,'Without retrieval',11,True,align='middle')
text(297.5,647,'compare',9.7,False,TEAL,'middle')
line(141,661,141,678,TEAL,1)
line(454,661,454,678,TEAL,1)
line(141,678,454,678,TEAL,1)
line(297.5,678,297.5,687,TEAL,1)
text(297.5,703,'Task completion in three task groups',11,True,align='middle')
text(36,727,'A reason to test, not evidence of improved completion.',9.5,True)
text(36,742,'The experiment has not run. No counts, measurements or success rates exist.',9,False,MUTED)

line(36,760,559,760)
text(36,777,'[1] Supplied source.json, section D: H1, C1, A1 and P1.',8,False,MUTED)
text(36,791,'[2] W3C, PROV-DM (30 April 2013), Abstract, first paragraph.',8,False,MUTED)
text(36,805,'https://www.w3.org/TR/2013/REC-prov-dm-20130430/',7.8,False,MUTED)

args.output_dir.mkdir(parents=True,exist_ok=True)
canvas = Canvas(str(args.output_dir/'document.pdf'), pagesize=(W,H))
canvas.setTitle("Can retrieval change an agent's next decision?")
canvas.setAuthor('Research proposal from a synthetic evaluation fixture')
renderPDF.draw(D, canvas, 0, 0)
canvas.showPage()
canvas.save()
renderSVG.drawToFile(D, str(args.output_dir/'document.svg'))
# Accessible description and explicit physical dimensions in the editable SVG.
svg_path=args.output_dir/'document.svg'
ET.register_namespace('', 'http://www.w3.org/2000/svg')
svg=ET.fromstring(svg_path.read_text())
svg.set('width','210mm'); svg.set('height','297mm')
svg.set('viewBox',f'0 0 {W} {H}')
svg.set('role','img'); svg.set('aria-labelledby','doc-title doc-description')
# Remove the renderer's placeholder accessibility metadata.
for el in list(svg):
    if el.tag.rsplit('}',1)[-1] in ('title','desc'):
        svg.remove(el)
title=ET.Element('{http://www.w3.org/2000/svg}title',{'id':'doc-title'})
title.text="Can retrieval change an agent's next decision?"
desc=ET.Element('{http://www.w3.org/2000/svg}desc',{'id':'doc-description'})
desc.text=('Synthetic research proposal. A retrieval step may change the evidence available '
           'to a planner; changed evidence may change the next decision. Dashed arrows '
           'indicate a candidate mechanism, not an established causal effect. Provenance '
           'is traceable source history and may inform verification, which checks a claim '
           'against an explicit criterion. Source history alone does not establish truth. '
           'The authors use the mechanism to justify a planned comparison of task completion '
           'with and without retrieval in three task groups. The experiment has not run; '
           'no counts, measurements or success rates exist. W3C supports only the provenance '
           'description, not the proposed mechanism or retrieval efficacy.')
svg.insert(0,title); svg.insert(1,desc)
for el in svg.iter():
    style=el.get('style','')
    style=style.replace('font-family: Body;', 'font-family: DejaVu Sans;')
    style=style.replace('font-family: Bold;', 'font-family: DejaVu Sans; font-weight: bold;')
    if style: el.set('style',style)
    # ReportLab SVG rounds flips to integral coordinates; use the PDF values.
    if el.get('id')=='group':
        el.set('transform', f'scale(1,-1) translate(0,{-H})')
    if el.tag.rsplit('}',1)[-1]=='text':
        el.set('transform',f"translate(0,{2*float(el.get('y'))}) scale(1,-1)")
ET.ElementTree(svg).write(svg_path,encoding='utf-8',xml_declaration=True)
print('Wrote document.svg and document.pdf')
