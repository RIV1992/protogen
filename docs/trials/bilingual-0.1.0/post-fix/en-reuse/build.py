"""Build the A4 vector figure and execute the documented model checks.

Run: python build.py
Dependency: reportlab==4.4.9 (Python 3.12 used for the recorded run).
Optional source location: python build.py --source /path/to/source.json
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import xml.etree.ElementTree as ET

from reportlab.graphics import renderPDF, renderSVG
from reportlab.graphics.shapes import Drawing, Line, Path as DrawPath, Rect, String
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from model import concentration

HERE = Path(__file__).resolve().parent
INK = HexColor('#172C3D')
MUTED = HexColor('#516371')
GRID = HexColor('#DCE3E7')
BLUE = HexColor('#174E78')
ORANGE = HexColor('#A54411')
WHITE = HexColor('#FFFFFF')


def check_model(source_path):
    m = json.loads(source_path.read_text())['M']
    assert m['C0'] == 80
    assert m['equation'] == 'dC/dt = -k*C; C(t)=C0*exp(-k*t)'
    assert (m['concentration_unit'], m['time_unit'], m['k_unit']) == ('mg/L', 'h', 'h^-1')
    assert m['k_range'] == [0, 1]
    assert m['times'] == [0, 1, 2, 4]
    supplied_path = source_path.with_name('supplied_model.py')
    before_hash = hashlib.sha256(supplied_path.read_bytes()).hexdigest()
    original_namespace = {}
    exec(compile(supplied_path.read_text(), str(supplied_path), 'exec'), original_namespace)
    original_concentration = original_namespace['concentration']
    old_at_one = [original_concentration(1, k) for k in (0, 1)]
    assert old_at_one[0] == old_at_one[1]
    assert not math.isclose(old_at_one[0], 80)

    # Independent numerical anchors; tolerances are tighter than displayed rounding.
    anchors = {0: 80.0, 1: 29.430355293715387, 2: 10.826822658929016, 4: 1.4652511110987343}
    for t, expected in anchors.items():
        assert math.isclose(concentration(t, 1), expected, rel_tol=1e-13)
        assert concentration(t, 0) == 80
    for i in range(11):
        k = i / 10
        assert concentration(0, k) == 80
        values = [concentration(j / 40, k) for j in range(161)]
        assert all(0 < value <= 80 for value in values)
        assert all(b <= a for a, b in zip(values, values[1:]))
    assert all(concentration(4, i / 10) > concentration(4, (i + 1) / 10) for i in range(10))
    assert concentration(1, 0) > concentration(1, 1)
    for t in (0, 1, 2, 4):
        assert concentration(t, 0.5) == original_concentration(t, 0.5)
    residuals = []
    for k in (0, 0.5, 1):
        for t in (0.5, 1, 2, 4):
            h = 1e-5
            derivative = (concentration(t + h, k) - concentration(t - h, k)) / (2 * h)
            residual = abs(derivative + k * concentration(t, k))
            residuals.append(residual)
            assert residual < 1e-7
    # Export uses straight segments of exact values. Bound the interpolation error
    # by h^2 max|C''| / 8 over 0 <= k <= 1, 0 <= t <= 4.
    interpolation_error_bound = (0.025 ** 2) * 80 / 8
    assert interpolation_error_bound < 0.007
    assert before_hash == hashlib.sha256(supplied_path.read_bytes()).hexdigest()
    return {
        'status': 'passed; computational verification, not experimental validation',
        'original_sha256': before_hash,
        'source_sha256': hashlib.sha256(source_path.read_bytes()).hexdigest(),
        'original_outputs_t1_k0_k1': old_at_one,
        'original_defect': 'k is ignored; 0.5 is hard-coded in the exponent',
        'checks': ['source equation, units and parameter range', 'initial condition',
                   'k=0 boundary conservation', 'k=1 numerical anchors',
                   'positive, nonincreasing concentration for all 11 source k values',
                   'strict parameter sensitivity at t=4', 'default k=0.5 preserved',
                   'finite-difference ODE residual', 'supplied source hash unchanged'],
        'max_absolute_ode_residual_mg_per_L_per_h': max(residuals),
        'line_segment_interpolation_error_bound_mg_per_L': interpolation_error_bound,
        'rows': [{'t_h': t, 'k0_mg_per_L': concentration(t, 0),
                  'k1_mg_per_L': concentration(t, 1)} for t in m['times']],
    }


def make_figure():
    # Embed the fonts in PDF to avoid unreliable built-in-font substitution.
    font_dir = Path(os.environ.get('PROTOGEN_FONT_DIR', '/usr/share/fonts/truetype/dejavu'))
    pdfmetrics.registerFont(TTFont('DejaVuSans', str(font_dir / 'DejaVuSans.ttf')))
    pdfmetrics.registerFont(TTFont('DejaVuSans-Bold', str(font_dir / 'DejaVuSans-Bold.ttf')))
    width, height = landscape(A4)
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, fillColor=WHITE, strokeColor=None))

    def text(x, y, value, size=10, color=INK, bold=False, anchor='start'):
        d.add(String(x, y, value, fontName='DejaVuSans-Bold' if bold else 'DejaVuSans',
                     fontSize=size, fillColor=color, textAnchor=anchor))

    def line(x1, y1, x2, y2, color=GRID, thickness=0.7, dash=None):
        d.add(Line(x1, y1, x2, y2, strokeColor=color, strokeWidth=thickness,
                   strokeDashArray=dash))

    text(40, 550, 'How the loss rate changes concentration', 23, bold=True)
    text(40, 528, 'Two illustrative model scenarios over 0-4 h; the starting concentration is fixed at 80 mg/L.', 11, MUTED)

    x0, y0, pw, ph = 65, 183, 480, 295
    tx = lambda t: x0 + pw * t / 4
    cy = lambda c: y0 + ph * c / 90
    text(x0, 493, 'Concentration C (mg/L)', 11, bold=True)
    for value in (0, 20, 40, 60, 80):
        line(x0, cy(value), x0 + pw, cy(value))
        text(x0 - 12, cy(value) - 3.5, str(value), 10, MUTED, anchor='end')
    for t in range(5):
        line(tx(t), y0, tx(t), y0 - 5, MUTED)
        text(tx(t), y0 - 20, str(t), 10, MUTED, anchor='middle')
    line(x0, y0, x0 + pw, y0, MUTED, 1)
    line(x0, y0, x0, y0 + ph, MUTED, 1)
    text(x0 + pw / 2, y0 - 43, 'Elapsed time t (h)', 11, bold=True, anchor='middle')

    for k, color, dash in ((0, BLUE, [7, 4]), (1, ORANGE, None)):
        path = DrawPath(strokeColor=color, fillColor=None, strokeWidth=2.4,
                        strokeDashArray=dash)
        for j in range(161):
            t = j / 40
            if j == 0:
                path.moveTo(tx(t), cy(concentration(t, k)))
            else:
                path.lineTo(tx(t), cy(concentration(t, k)))
        d.add(path)
    text(342, 457, 'k = 0 h^-1: no loss', 11, BLUE, bold=True)
    text(273, 261, 'k = 1 h^-1: exponential decline', 11, ORANGE, bold=True)

    # A compact adjacent table retains precise readings without cluttering the plot.
    rx = 591
    text(rx, 488, 'Calculated concentrations', 13, bold=True)
    text(rx, 470, 'mg/L; rounded to two decimal places', 9.5, MUTED)
    text(rx, 442, 't (h)', 10, bold=True)
    text(707, 442, 'k = 0', 10, BLUE, bold=True, anchor='end')
    text(793, 442, 'k = 1', 10, ORANGE, bold=True, anchor='end')
    line(rx, 431, 795, 431)
    for i, t in enumerate((0, 1, 2, 4)):
        y = 409 - i * 29
        text(rx, y, str(t), 11)
        text(707, y, f'{concentration(t, 0):.2f}', 11, BLUE, anchor='end')
        text(793, y, f'{concentration(t, 1):.2f}', 11, ORANGE, anchor='end')
    line(rx, 307, 795, 307)
    text(rx, 282, 'At 4 h', 11, bold=True)
    text(rx, 262, 'k = 0 retains 100% of C(0).', 10.5)
    text(rx, 244, 'k = 1 retains about 1.83%.', 10.5)
    text(rx, 215, 'Chosen scenarios; no fitted parameters.', 9.5, MUTED)
    text(rx, 198, 'No uncertainty interval is supplied.', 9.5, MUTED)

    line(40, 119, 801, 119, GRID, 1)
    text(40, 99, 'MODEL', 9, MUTED, bold=True)
    text(109, 99, 'dC/dt = -k C;   C(t) = 80 exp(-k t).   The exponent k t is dimensionless.', 10)
    text(40, 80, 'ASSUMPTIONS', 9, MUTED, bold=True)
    text(127, 80, 'Constant nonnegative k; well-mixed system; no additional source or sink.', 10)
    text(40, 57, 'Synthetic illustrative calculations, not measurements or experimental validation.', 10, bold=True)
    text(40, 39, 'Source: source.json, section M. Supplied implementation corrected separately in model.py; see notes.md.', 9, MUTED)
    return d


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=HERE.parents[1] / 'inputs' / 'source.json')
    args = parser.parse_args()
    results = check_model(args.source.resolve())
    drawing = make_figure()
    renderSVG.drawToFile(drawing, str(HERE / 'figure.svg'))
    # Add an accessible source-level title and description to the editable SVG.
    svg_path = HERE / 'figure.svg'
    svg = svg_path.read_text()
    svg = svg.replace('font-family: DejaVuSans-Bold', "font-family: 'DejaVu Sans'; font-weight: bold")
    svg = svg.replace('font-family: DejaVuSans', "font-family: 'DejaVu Sans'")
    root_end = svg.index('>', svg.index('<svg')) + 1
    description = ('Line plot of calculated concentration over elapsed time from 0 to 4 hours. '
                   'The blue dashed k=0 line stays at 80 mg/L. The orange solid k=1 line decreases '
                   'from 80 to 1.47 mg/L. Both use C(t)=80 exp(-k t), with k in inverse hours. '
                   'The table lists values at 0, 1, 2 and 4 hours. These are synthetic illustrative '
                   'calculations, not measurements or experimental validation. Constant nonnegative '
                   'k, a well-mixed system, and no additional source or sink are assumed.')
    svg = svg[:root_end] + '\n<title>Loss-rate comparison for an exponential concentration model</title>\n<desc>' + description + '</desc>\n' + svg[root_end:]
    svg_path.write_text(svg)
    ET.parse(svg_path)
    renderPDF.drawToFile(drawing, str(HERE / 'figure.pdf'), title='Illustrative loss-rate comparison',
                         author='Protogen task output')
    (HERE / 'checks.json').write_text(json.dumps(results, indent=2) + '\n')
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
