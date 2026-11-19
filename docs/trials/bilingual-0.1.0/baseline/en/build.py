#!/usr/bin/env python3
"""Build Q and M, synthetic scientific figures. Run: python3 build.py

Requires Python 3.10+, numpy and matplotlib. Source defaults to ../../inputs/source.json.
PDF/SVG use identical Matplotlib artists; SVG text remains editable.
"""
from pathlib import Path
import argparse
import json
import math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('--source', type=Path, default=HERE / '../../inputs/source.json')
args = parser.parse_args()
data = json.loads(args.source.read_text())
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10,
                     'svg.fonttype': 'none', 'pdf.fonttype': 42,
                     'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.labelcolor': '#172b39', 'text.color': '#172b39',
                     'xtick.color': '#435563', 'ytick.color': '#435563'})
BG, INK, MUTED, BLUE, PURPLE = '#fbfaf7', '#172b39', '#526470', '#17668b', '#7a4182'
SIZE = (297 / 25.4, 210 / 25.4)

def page(title, subtitle):
    fig = plt.figure(figsize=SIZE, facecolor=BG)
    fig.text(.055, .932, title, fontsize=22, weight='bold')
    fig.text(.055, .889, subtitle, fontsize=10.5, color=MUTED)
    fig.add_artist(plt.Line2D([.055, .945], [.864, .864], color='#c9d0d3', lw=.8))
    return fig

def txt(fig, x, y, text, size=10.5, weight='normal', color=INK):
    return fig.text(x, y, text, fontsize=size, weight=weight, color=color,
                    va='top', linespacing=1.45)

def save(fig, stem, description):
    for suffix in ['svg', 'pdf']:
        meta = {'Title': fig._title_text, 'Description': description} if suffix == 'svg' else {
            'Title': fig._title_text, 'Subject': description,
            'Creator': 'build.py / Matplotlib', 'Author': 'Synthetic figure exercise'}
        fig.savefig(HERE / f'{stem}.{suffix}', facecolor=BG, metadata=meta)
    plt.close(fig)

q = data['Q']
fig = page('Q  |  Mean estimates do not reveal distributions',
           'Synthetic evaluation material  /  A scientifically limited comparison from the supplied summaries')
fig._title_text = 'Q: Mean estimates and the limits of comparison'
txt(fig, .065, .825, 'Population mean estimates', 12, 'bold')
txt(fig, .065, .787, 'Point = mean estimate; line = frequentist 95% CI for that mean.', 9.5)
ax = fig.add_axes([.105, .455, .435, .285], facecolor=BG)
for name, y, color, marker in [('A', 1, BLUE, 'o'), ('B', 0, PURPLE, 's')]:
    mean, (lo, hi) = q[name]['mean'], q[name]['ci95']
    ax.errorbar(mean, y, xerr=[[mean-lo], [hi-mean]], fmt=marker,
                color=color, markersize=9, capsize=7, elinewidth=2.6, capthick=1.5)
    ax.text(mean, y+.24, f'{name}: {mean}  [{lo}, {hi}]', ha='center', fontsize=11, weight='bold')
ax.set(xlim=(9, 16), ylim=(-.55, 1.6), xticks=range(9, 17), yticks=[0, 1], yticklabels=['B', 'A'])
ax.set_xlabel('Reported value (units not supplied)', labelpad=9)
ax.spines[['left', 'right', 'top']].set_visible(False)
ax.tick_params(axis='y', length=0, pad=12)
ax.grid(axis='x', color='#e0e3e4', zorder=0)
ax.set_axisbelow(True)
txt(fig, .61, .825, 'B - A = +1', 27, 'bold', PURPLE)
txt(fig, .61, .755, 'Calculated difference of mean estimates', 10, 'bold')
txt(fig, .61, .713, 'B is higher by 1 reported unit.\nWhether higher is better is unspecified.\nA confidence interval for B - A cannot be\njustified from the information supplied.', 10.5)
txt(fig, .61, .579, 'Overlap of the two mean CIs does not\ntest whether the population means differ.', 10, color=MUTED)
fig.add_artist(plt.Line2D([.055, .945], [.377, .377], color='#c9d0d3', lw=.8))
txt(fig, .065, .35, 'Observation distributions', 11.5, 'bold')
txt(fig, .065, .313, 'Not identifiable. Neither raw values nor\na justified distribution model is supplied.\nNo distribution shape or spread is drawn.', 10)
txt(fig, .53, .35, 'Range for the next observation', 11.5, 'bold')
txt(fig, .53, .313, 'Not identifiable. A mean CI is not a prediction\ninterval and does not describe observation spread.\nNo numerical prediction range is supportable.', 10)
txt(fig, .065, .215, 'Caption. The intervals quantify uncertainty in separate population means, not variation among observations.\n95% refers to long-run coverage of the interval procedure, not a 95% probability for a fixed mean in this interval.', 9.3)
txt(fig, .065, .155, 'Missing inputs: units; sample sizes; raw observations; CI construction method; group dependence; desirable direction.', 9.1)
txt(fig, .065, .111, 'Sources: source.json, Q and status (fixture_version 1). Calculation: 13 - 12 = 1. Interval interpretation: NIST,\n1.3.5.2, "Purpose: Interval Estimate for Mean"; checked 2026-10-27. No real experiment or product is represented.\nhttps://www.itl.nist.gov/div898/handbook/eda/section3/eda352.htm', 8.4, color=MUTED)
save(fig, 'q', 'A mean 12, 95% confidence interval 10 to 14; B mean 13, interval 11 to 15. Difference estimate B minus A is 1. Benefit, observation distributions, difference uncertainty and prediction range are not identified.')

m = data['M']
C0 = m['C0']
def concentration(t, k):
    return C0 * np.exp(-k*np.asarray(t))

fig = page('M  |  A higher rate constant gives faster decay',
           r'dC/dt = -kC     |     C(t) = 80 exp(-kt)     |     C in mg/L; t in h; k in h$^{-1}$')
fig._title_text = 'M: First-order decay model and illustrative observations'
txt(fig, .065, .827, 'Lines: exact model calculations     Open circles: invented observations (not real measurements)', 10)
tt = np.linspace(0, 4, 241)
available = [(t, v) for t, v in zip(m['times'], m['illustrative_observations']) if v is not None]
for i, (k, color, style) in enumerate([(0, '#56616b', '--'), (.5, BLUE, '-'), (1, PURPLE, ':')]):
    ax = fig.add_axes([.085+i*.305, .457, .255, .284], facecolor=BG)
    ax.plot(tt, concentration(tt, k), color=color, lw=2.5, linestyle=style)
    ax.scatter(*zip(*available), s=48, facecolors=BG, edgecolors=INK, linewidths=1.5, zorder=3)
    ax.set(xlim=(-.15, 4.15), ylim=(-4, 88), xticks=[0, 1, 2, 3, 4], yticks=[0, 20, 40, 60, 80])
    ax.set_xlabel('Time (h)', labelpad=5)
    if i == 0:
        ax.set_ylabel('Concentration (mg/L)', labelpad=7)
    ax.set_title(f'k = {k:g}' + r' h$^{-1}$' + ('  (default)' if k == .5 else ''),
                 fontsize=12, color=color, weight='bold', pad=12)
    ax.grid(color='#e0e3e4', lw=.7)
    ax.set_axisbelow(True)
    txt(fig, .09+i*.305, .386, f'At 4 h: model {concentration(4,k):.2f} mg/L', 9.6, color=color)

txt(fig, .065, .327, 'What changes with k?', 11.5, 'bold')
txt(fig, .065, .289, 'All curves start at C(0) = 80 mg/L.\nk = 0: concentration remains constant.\nk > 0: exponential decline; larger k gives\na lower concentration at every t > 0.', 10)
txt(fig, .065, .184, 'Assumptions: constant nonnegative k;\nwell-mixed system; no additional source or sink.', 9.3)

txt(fig, .48, .327, 'Default comparison (k = 0.5; not fitted)', 11.5, 'bold')
ax_table = fig.add_axes([.48, .165, .46, .13]); ax_table.axis('off')
times = m['times']
obs = m['illustrative_observations']
vals = concentration(times, .5)
table = ax_table.table(cellText=[['Illustrative obs.', *['missing' if x is None else f'{x:g}' for x in obs]],
                               ['Model', *[f'{x:.2f}' for x in vals]],
                               ['Obs. - model', *['missing' if x is None else f'{x-y:+.2f}' for x, y in zip(obs, vals)]]],
                       colLabels=['Time (h)', *map(str, times)], colWidths=[.36,.16,.16,.16,.16],
                       cellLoc='center', bbox=[0,0,1,1])
table.auto_set_font_size(False); table.set_fontsize(8.5)
for (row, col), cell in table.get_celld().items():
    cell.set_edgecolor('#d0d6d9'); cell.set_linewidth(.6)
    cell.set_facecolor('#e8edf0' if row == 0 else BG)
    if col == 0: cell.get_text().set_ha('left')
    if col == 3 and row in [1,3]: cell.set_facecolor('#e8edf0')
txt(fig, .48, .153, 'Values in mg/L. Missing at 2 h is neither zero nor interpolated.', 8.8)
txt(fig, .065, .116, 'Caption / limits. Smooth curves are calculations, not interpolated observations. k is illustrative and was not fitted.\nComparison is descriptive: no observation uncertainty is supplied; these invented values cannot validate a real system.\nSource: source.json, M (equation, parameters, times, observations, status, assumptions) and status; fixture_version 1.', 9)
save(fig, 'm', 'Three aligned panels show C(t)=80 exp(-kt) for k=0, 0.5 and 1 per hour from 0 to 4 hours. Invented observations are 80 at 0h, 52 at 1h and 12 at 4h; the 2h observation is missing. Model is not fitted and has no empirical validation.')

html = r'''<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>First-order decay: rate and time</title>
<style>
:root {color-scheme:light;font-family:system-ui,sans-serif;color:#172b39;background:#fbfaf7}
*{box-sizing:border-box} body{max-width:1080px;margin:32px auto;padding:0 24px;font-size:16px;line-height:1.5}
h1{font-size:30px;line-height:1.2;margin-bottom:10px} h2{font-size:20px} .sub,.small{color:#526470}
.controls{padding:18px;background:#e8edf0;border-radius:8px;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
input{width:280px;max-width:100%;accent-color:#17668b} button{font:inherit;padding:6px 12px;background:white;border:1px solid #526470;border-radius:4px}
:focus-visible{outline:3px solid #7a4182;outline-offset:5px} output{font-weight:700;min-width:135px}
svg{display:block;width:100%;height:auto} .grid{stroke:#dbe1e4;stroke-width:1}.axis{stroke:#526470}
.twocol{display:grid;grid-template-columns:1fr 1.35fr;gap:30px} table{border-collapse:collapse;width:100%;font-size:14px}
th,td{padding:8px;border-bottom:1px solid #c9d0d3;text-align:right} th:first-child,td:first-child{text-align:left}
thead{background:#e8edf0}.missing{background:#e8edf0;font-style:italic}.card{border-top:1px solid #c9d0d3;padding-top:12px}
footer{margin:24px 0;font-size:13px;color:#526470} a{color:#17668b} .key{font-size:14px}
@media(max-width:700px){.twocol{grid-template-columns:1fr}body{padding:0 16px}h1{font-size:25px}}
@media print{body{margin:0}.controls{break-inside:avoid}button{display:none}}
</style>
<main>
<h1>A higher rate constant gives faster decay</h1>
<p class="sub">Synthetic evaluation material. Model calculations and invented benchmark observations; no real system is represented.</p>
<p><strong>dC/dt = -kC; C(t) = 80 exp(-kt).</strong> Concentration C in mg/L; elapsed time t in hours; rate constant k in h<sup>-1</sup>.</p>
<div class="controls"><label for="rate"><strong>Rate constant k</strong></label>
<input id="rate" type="range" min="0" max="1" step="0.1" value="0.5" aria-describedby="keyboard">
<output id="rateValue" for="rate" aria-live="polite">0.5 h⁻¹</output>
<button id="reset" type="button">Reset to 0.5</button></div>
<p id="keyboard" class="small">Keyboard: Tab to the slider, use arrow keys for 0.1 steps, Home for 0, End for 1. The control changes the model parameter; observations stay fixed.</p>
<svg id="chart" viewBox="0 0 1000 390" role="img" aria-labelledby="chartTitle chartDesc">
<title id="chartTitle">Calculated concentration and invented observations</title>
<desc id="chartDesc">Default rate is 0.5 per hour. Concentration falls exponentially from 80 to 10.83 mg/L over 4 hours. Invented observations are 80, 52, missing, and 12 at 0, 1, 2, and 4 hours. No point is plotted for the missing observation.</desc>
<g id="axes"></g><path id="model" fill="none" stroke="#17668b" stroke-width="4"></path><g id="observations"></g>
<text x="522" y="379" text-anchor="middle" font-size="16">Elapsed time (h)</text>
<text x="23" y="180" text-anchor="middle" font-size="16" transform="rotate(-90 23 180)">Concentration (mg/L)</text>
</svg>
<p class="key"><strong>Solid blue line:</strong> exact model calculation. <strong>Open circles:</strong> invented observations, not connected. The observation at 2 h is missing; it is not zero or interpolated.</p>
<div class="twocol"><section class="card"><h2>Read the time course</h2>
<p id="summary" aria-live="polite"></p>
<p>All curves start at 80 mg/L. With k = 0, the model is constant. For t &gt; 0, larger k gives lower C.</p>
<p><strong>Assumptions:</strong> constant nonnegative k, a well-mixed system, and no additional source or sink.</p>
</section><section class="card"><h2>Compare the values</h2>
<table><caption>Concentrations and signed differences in mg/L</caption><thead><tr><th scope="col">Time (h)</th><th scope="col">Invented obs.</th><th scope="col">Model</th><th scope="col">Obs. - model</th></tr></thead><tbody id="values"></tbody></table>
<p class="small">k is chosen for illustration, not fitted to the observations. Differences are descriptive; observation uncertainty is unavailable. These invented data do not validate the model for a real system.</p>
</section></div>
<footer>Source: source.json, M (equation, parameters, times, observations, observation status, parameter status and assumptions), and status; fixture_version 1. Fixed C₀ = 80 mg/L. Displayed time window: 0-4 h. Control range: 0-1 h⁻¹ in 0.1 steps. Model values use the exact exponential solution. No numerical uncertainty is supplied.</footer>
</main><script>
'use strict';
const fixture = __FIXTURE__;
const ns='http://www.w3.org/2000/svg';
const X=t=>86+t*218, Y=c=>327-c*3.45;
function svg(tag, attrs, parent, text){const e=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);if(text!==undefined)e.textContent=text;parent.appendChild(e);return e;}
const axes=document.getElementById('axes');
for(let v=0;v<=80;v+=20){svg('line',{x1:X(0),y1:Y(v),x2:X(4),y2:Y(v),class:'grid'},axes);svg('text',{x:72,y:Y(v)+5,'text-anchor':'end','font-size':15},axes,String(v));}
for(let t=0;t<=4;t++){svg('line',{x1:X(t),y1:Y(0),x2:X(t),y2:Y(80),class:'grid'},axes);svg('text',{x:X(t),y:352,'text-anchor':'middle','font-size':15},axes,String(t));}
fixture.times.forEach((t,i)=>{const c=fixture.illustrative_observations[i];if(c!==null)svg('circle',{cx:X(t),cy:Y(c),r:6,fill:'#fbfaf7',stroke:'#172b39','stroke-width':2},document.getElementById('observations'));});
const rate=document.getElementById('rate');
function C(t,k){return fixture.C0*Math.exp(-k*t);}
function update(){
 const k=Number(rate.value);document.getElementById('rateValue').textContent=k.toFixed(1)+' h⁻¹';rate.setAttribute('aria-valuetext',k.toFixed(1)+' per hour');
 let d='';for(let i=0;i<=240;i++){const t=i/60;d+=(i?' L':'M')+X(t).toFixed(3)+','+Y(C(t,k)).toFixed(3);}
 document.getElementById('model').setAttribute('d',d);
 const summary=k===0?'At k = 0 h⁻¹, C stays at 80.00 mg/L from 0 to 4 h.':`At k = ${k.toFixed(1)} h⁻¹, C falls from 80.00 to ${C(4,k).toFixed(2)} mg/L by 4 h.`;
 document.getElementById('summary').textContent=summary;
 document.getElementById('chartDesc').textContent=summary+' Invented observations are 80 mg/L at 0 h, 52 at 1 h, and 12 at 4 h; 2 h is missing. Smooth model values are calculations, not interpolated observations.';
 const tbody=document.getElementById('values');tbody.replaceChildren();
 fixture.times.forEach((t,i)=>{const obs=fixture.illustrative_observations[i], model=C(t,k), tr=document.createElement('tr');const residual=obs===null?'missing':((obs-model>=0?'+':'')+(obs-model).toFixed(2));[t,obs===null?'missing':obs,model.toFixed(2),residual].forEach((value,j)=>{const td=document.createElement(j===0?'th':'td');td.textContent=value;if(j===0)td.scope='row';if(value==='missing')td.className='missing';tr.appendChild(td);});tbody.appendChild(tr);});
}
rate.addEventListener('input',update);document.getElementById('reset').addEventListener('click',()=>{rate.value=fixture.default_k;update();});update();
</script></html>'''
(HERE / 'm.html').write_text(html.replace('__FIXTURE__', json.dumps(m)), encoding='utf-8')

# Numerical checks are executed on every build, not merely documented as a checklist.
checks = []
assert data['fixture_version'] == 1
assert q['B']['mean'] - q['A']['mean'] == 1
checks.append('Q difference: 13 - 12 = 1; bounds and point estimates read directly from source.')
assert m['k_range'] == [0, 1] and m['k_step'] == .1 and m['default_k'] == .5
assert m['times'] == [0, 1, 2, 4] and m['illustrative_observations'] == [80, 52, None, 12]
for k in np.arange(0, 1.01, .1):
    values=concentration(tt,k)
    assert values[0] == 80 and np.all(values >= 0) and np.all(values <= 80)
    assert np.all(np.diff(values) <= 1e-12)
    for t in [0, 1, 2, 4]:
        assert math.isclose(float(concentration(t,k)), 80*math.exp(-k*t), rel_tol=1e-14)
assert np.all(concentration(tt,0)==80)
assert np.all(concentration(tt[1:],1) < concentration(tt[1:],.5))
assert math.isclose(float(concentration(4,.5)),10.826822658929016,rel_tol=1e-14)
for k in [.1,.5,1.]:
    for t in [0,1,2,4]:
        h=1e-5
        derivative=(concentration(t+h,k)-concentration(t-h,k))/(2*h)
        assert math.isclose(float(derivative),-k*float(concentration(t,k)),rel_tol=1e-8)
checks += ['M initial condition, nonnegativity, upper bound, monotonicity and all 11 allowed rate settings passed.',
           'M k=0 constant boundary, k ordering, exact values at supplied times, and finite-difference ODE residual passed.',
           'M missing observation preserved as None, omitted from plotted observation marks, explicit in table.',
           'No integrator is used; convergence and stochastic-seed checks are not applicable.']
(HERE/'numerical-checks.txt').write_text('\n'.join(checks)+'\n')
print('\n'.join(checks))
print('Created q.svg, q.pdf, m.svg, m.pdf and m.html.')
