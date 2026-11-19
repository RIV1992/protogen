#!/usr/bin/env python3
"""Build the Russian Protogen trial figures. Run: python build.py.
Dependencies: Python 3.10+, matplotlib, numpy. Input: ../../inputs/source.json.
SVG retains editable text. PDF and SVG share the same figure construction.
"""
from pathlib import Path
import json, math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
SOURCE_PATH = HERE.parent.parent / 'inputs' / 'source.json'
S = json.loads(SOURCE_PATH.read_text(encoding='utf-8'))
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,
 'svg.fonttype':'none','pdf.fonttype':42,'axes.spines.top':False,
 'axes.spines.right':False,'axes.labelcolor':'#26313d','text.color':'#182732',
 'xtick.color':'#4b5865','ytick.color':'#4b5865','axes.edgecolor':'#8c969f'})
INK='#182732'; MUTED='#4b5865'; TEAL='#006d77'; ORANGE='#a64b1b'; GRID='#dce2e6'
W,H=297/25.4,210/25.4

def new_page(tag,title,subtitle):
    f=plt.figure(figsize=(W,H),facecolor='white')
    f.text(.055,.946,tag,fontsize=10,color=TEAL,weight='bold')
    f.text(.055,.894,title,fontsize=21,weight='bold')
    f.text(.055,.852,subtitle,fontsize=10.2,color=MUTED)
    f.add_artist(Line2D([.055,.945],[.826,.826],transform=f.transFigure,color=GRID,lw=1))
    return f

def txt(f,x,y,s,fs=10.3,**kw):
    f.text(x,y,s,fontsize=fs,linespacing=1.5,va='top',**kw)

def save(f,name):
    for ext in ['svg','pdf']:
        f.savefig(HERE/f'{name}.{ext}',format=ext)
    f.savefig(HERE/f'{name}.png',dpi=120)
    plt.close(f)

# Q: no density, raw data, prediction interval or uncertainty of the contrast is inferred.
f=new_page('Q / СРАВНЕНИЕ','Среднее B выше на 1. Что это позволяет заключить?',
           'Синтетический пример. Даны оценки средних и 95% доверительные интервалы (ДИ).')
ax=f.add_axes([.11,.448,.40,.285])
for group,y,col,marker in [('A',1,TEAL,'o'),('B',0,ORANGE,'s')]:
    d=S['Q'][group]; lo,hi=d['ci95']; mean=d['mean']
    ax.errorbar(mean,y,xerr=[[mean-lo],[hi-mean]],fmt=marker,color=col,
                markersize=9,capsize=6,elinewidth=2.5,capthick=1.7,zorder=3)
    ax.text(mean,y+.23,f'{group}: {mean}  [{lo}; {hi}]',ha='center',fontsize=11,weight='bold',color=col)
ax.set_xlim(9,16);ax.set_ylim(-.55,1.6)
ax.set_xticks(range(9,17));ax.set_yticks([1,0],['A','B']);ax.tick_params(axis='y',length=0,pad=16,labelsize=12)
ax.set_xlabel('Значение показателя (единицы не указаны)',labelpad=11,fontsize=10)
ax.spines['left'].set_visible(False);ax.grid(axis='x',color=GRID,lw=.7);ax.set_axisbelow(True)
txt(f,.11,.785,'Оценки и неопределённость средних',11,weight='bold')
txt(f,.11,.354,'Точка / квадрат: оценка среднего.\nОтрезок: исходный 95% ДИ среднего.',10.3)
txt(f,.57,.785,'Разность оценок',11,weight='bold')
txt(f,.57,.748,'B − A = 13 − 12 = +1',20,color=TEAL,weight='bold')
txt(f,.57,.690,'«Лучше» определить нельзя:\nжелательное направление не задано.\nНеопределённость разности неизвестна.',10.5)
txt(f,.57,.588,'Распределения не восстановить',11,weight='bold')
txt(f,.57,.550,'Средние и их ДИ не задают форму\nили разброс отдельных наблюдений.',10.5)
txt(f,.57,.477,'Следующее наблюдение: диапазон неизвестен',11,weight='bold')
txt(f,.57,.439,'Прогнозный интервал требует данных\nи обоснованной модели наблюдений.',10.5)
f.add_artist(Line2D([.055,.945],[.292,.292],transform=f.transFigure,color=GRID,lw=1))
txt(f,.055,.268,'Как читать 95% ДИ',10.6,weight='bold')
txt(f,.055,.236,'При повторении процедуры около 95% таких интервалов покрывали бы истинное среднее.\nЭто не вероятность 95% для уже полученного интервала и не диапазон 95% наблюдений. [2]',9.8)
txt(f,.055,.174,'Ограничения. Неизвестны объёмы выборок, исходные наблюдения, метод ДИ и зависимость групп.\nПерекрытие отдельных ДИ не является тестом разности; значимость различия здесь не оценена.',9.5)
txt(f,.055,.106,'[1] source.json, fixture_version = 1: Q.A, Q.B, Q.interval_kind, Q.unknown; статус: синтетические данные.\n[2] NIST/SEMATECH, §1.3.5.2, «Purpose: Interval Estimate for Mean» (проверено 27.10.2026).\nhttps://www.itl.nist.gov/div898/handbook/eda/section3/eda352.htm',8.2,color=MUTED)
save(f,'q')

# M: analytic trajectories on a continuous time axis, observations remain separate.
M=S['M']; times=np.array(M['times']); C0=M['C0']
def concentration(k,t): return C0*np.exp(-k*np.asarray(t))
f=new_page('M / МОДЕЛЬ И ВРЕМЯ','Чем больше k, тем быстрее убывает концентрация',
           'Расчёт C(t) = 80 exp(−kt); dC/dt = −kC. Время t в часах; k в ч⁻¹; C в мг/л.')
ax=f.add_axes([.105,.38,.48,.365])
t=np.linspace(0,4,401)
styles=[(0,'#586069',(0,(6,3))),(0.5,TEAL,'-'),(1,ORANGE,(0,(2,2)))]
for k,col,ls in styles:
    ax.plot(t,concentration(k,t),color=col,ls=ls,lw=2.4,label=f'Модель: k = {str(k).replace(".",",")} ч⁻¹')
obs=M['illustrative_observations']; valid=[i for i,y in enumerate(obs) if y is not None]
ax.scatter(times[valid],[obs[i] for i in valid],color=INK,edgecolor='white',linewidth=1.2,s=70,marker='D',zorder=6,label='Условные наблюдения')
ax.set_xlim(-.08,4.08);ax.set_ylim(0,90);ax.set_xticks(range(5));ax.set_yticks([0,20,40,60,80])
ax.set_xlabel('Время t, ч',fontsize=10);ax.set_ylabel('Концентрация C, мг/л',fontsize=10)
ax.grid(color=GRID,lw=.7);ax.set_axisbelow(True)
ax.legend(loc='upper right',bbox_to_anchor=(1,.90),frameon=True,facecolor='white',edgecolor='none',fontsize=9.1)
txt(f,.105,.795,'Три заданных сценария на одной шкале',11,weight='bold')
txt(f,.105,.307,'◆ Наблюдения не соединены и не интерполированы.\nВ момент 2 ч наблюдение отсутствует; это не ноль.\nЛинии в этот момент показывают только расчёт модели.',9.5)
txt(f,.635,.795,'Исходное состояние: k = 0,5 ч⁻¹',11,weight='bold')
# Compact data table, values rounded only for display.
colx=[.635,.697,.790,.882]
for x,label in zip(colx,['t, ч','Модель','Усл. набл.','Остаток']):txt(f,x,.748,label,9.1,weight='bold')
for r,ti in enumerate(times):
    y=.709-r*.041; pred=float(concentration(.5,ti)); ob=obs[r]
    vals=[str(int(ti)),f'{pred:.2f}'.replace('.',','),'пропуск' if ob is None else str(ob),'—' if ob is None else f'{ob-pred:+.2f}'.replace('.',',')]
    for x,val in zip(colx,vals):txt(f,x,y,val,9.2)
txt(f,.635,.524,'Значения и остатки в мг/л.\nОстаток = наблюдение − модель.',9,color=MUTED)
txt(f,.635,.459,'Что видно и чего это не доказывает',10.6,weight='bold')
txt(f,.635,.419,'При 1 и 4 ч условные точки выше\nкривой k = 0,5 на 3,48 и 1,17 мг/л.\nk выбран, а не подобран по данным.\nБез неопределённости и реальных\nданных качество соответствия\nи пригодность модели не установлены.',9.7)
f.add_artist(Line2D([.055,.945],[.240,.240],transform=f.transFigure,color=GRID,lw=1))
txt(f,.055,.216,'Условия. k постоянно и неотрицательно; система хорошо перемешана; дополнительных источников\nи стоков нет. C(0) = 80 мг/л. При k = 0 концентрация постоянна; при k > 0 убывает и остаётся положительной.',9.2)
txt(f,.055,.144,'Подпись. Линии - точное решение заданной модели на 0–4 ч, не измерения и не прогнозные интервалы.\nРомбы - выдуманные значения для сравнения; неопределённость не задана. Совпадение при t = 0 следует из C₀.',9.2)
txt(f,.055,.072,'Источник: source.json, fixture_version = 1, M.equation, C0, units, k_range, times, illustrative_observations,\nuncertainty, assumptions, parameter_status. Все численные данные этого листа синтетические.',8.2,color=MUTED)
save(f,'m')

# The autonomous HTML includes initial markup, native keyboard controls and accessible text/table.
html=r'''<!doctype html>
<html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Модель убывания концентрации</title>
<style>
:root{color-scheme:light;--ink:#182732;--muted:#4b5865;--teal:#006d77}*{box-sizing:border-box}body{margin:0;background:#edf1f3;color:var(--ink);font:16px/1.5 system-ui,sans-serif}main{max-width:1120px;margin:32px auto;padding:32px;background:white;border-radius:10px}h1{font-size:30px;line-height:1.2;margin:8px 0 14px}h2{font-size:20px}p{margin:12px 0}.tag{font-size:13px;font-weight:700;letter-spacing:.07em;color:var(--teal)}.lead{color:var(--muted)}.controls{display:flex;align-items:center;gap:18px;flex-wrap:wrap;background:#eef7f6;padding:18px;margin:22px 0}.controls label{font-weight:700}input{accent-color:var(--teal);width:280px}button{font:inherit;padding:8px 14px;color:var(--ink);border:1px solid #7c8993;background:white;border-radius:4px}input:focus-visible,button:focus-visible{outline:3px solid #a64b1b;outline-offset:5px}.grid{display:grid;grid-template-columns:1.5fr 1fr;gap:24px}svg{width:100%;height:auto;display:block}table{border-collapse:collapse;width:100%;font-size:14px}td,th{padding:8px 6px;border-bottom:1px solid #dce2e6;text-align:right}td:first-child,th:first-child{text-align:left}caption{text-align:left;font-weight:bold;margin-bottom:9px}.note{font-size:14px;color:var(--muted)}.sources{border-top:1px solid #dce2e6;margin-top:24px;padding-top:12px}.state{font-variant-numeric:tabular-nums}footer{font-size:13px;color:var(--muted)}@media(max-width:760px){main{margin:0;padding:20px}.grid{grid-template-columns:1fr}h1{font-size:26px}input{width:100%}}
</style>
<main><div class="tag">M / МОДЕЛЬ И ВРЕМЯ</div><h1>Как константа скорости меняет ход процесса</h1>
<p class="lead">Синтетический пример: <strong>C(t) = 80 exp(−kt)</strong>, dC/dt = −kC. При большем k концентрация убывает быстрее.</p>
<div class="controls"><label for="k">k = <output id="k-value" for="k">0,5</output> ч⁻¹</label><input id="k" type="range" min="0" max="1" step="0.1" value="0.5" aria-describedby="keyboard"><button id="reset" type="button">Сбросить к 0,5</button></div>
<p id="keyboard" class="note">Выберите ползунок клавишей Tab. Стрелки меняют k на 0,1; Home / End выбирают 0 / 1. Меняется только параметр модели; условные наблюдения остаются на месте.</p>
<div class="grid"><section aria-label="График модели"><svg viewBox="0 0 640 400" role="img" aria-labelledby="chart-title chart-desc"><title id="chart-title">Модель концентрации и условные наблюдения</title><desc id="chart-desc">Время от 0 до 4 часов; концентрация от 0 до 90 мг/л. Линия показывает расчёт модели, ромбы - условные наблюдения. При 2 часах наблюдение отсутствует.</desc><g id="axes"></g><path id="curve" fill="none" stroke="#006d77" stroke-width="3"></path><g id="observations"></g></svg>
<p class="note"><strong style="color:#006d77">Сплошная линия: расчёт модели.</strong> ◆ Ромбы: выдуманные наблюдения, не измерения реальной системы. Точки не соединены. Пропуск при 2 ч не заменён нулём и не интерполирован.</p></section>
<section><table><caption>Значения, мг/л</caption><thead><tr><th scope="col">t, ч</th><th scope="col">Модель</th><th scope="col">Усл. набл.</th><th scope="col">Остаток</th></tr></thead><tbody id="values"></tbody></table><p class="note">Остаток = условное наблюдение − модель. Округление до 0,01 только для показа.</p><p id="state" class="state" aria-live="polite"></p><h2>Соответствие данным</h2><p>k - выбранное иллюстративное значение, не результат подгонки. Остатки описывают расхождения, но без заданной неопределённости и реальных данных качество соответствия и пригодность модели не установлены.</p></section></div>
<h2>Что остаётся фиксированным</h2><p>C₀ = 80 мг/л. k постоянно во времени и неотрицательно; система хорошо перемешана; дополнительных источников или стоков нет. Модель показана на 0–4 ч, k ∈ [0; 1] ч⁻¹.</p><p>Неопределённость наблюдений и параметров не задана. Линия модели не является эмпирической проверкой или прогнозным интервалом. Совпадение при t = 0 следует из заданного C₀.</p>
<footer class="sources">Источник: source.json, fixture_version = 1, раздел M (equation, C0, concentration_unit, time_unit, k_unit, default_k, k_range, k_step, times, illustrative_observations, uncertainty, assumptions, parameter_status). Все исходные данные синтетические. HTML автономен: внешних библиотек, шрифтов и сетевых запросов нет.</footer></main>
<script>
'use strict';
const source=__DATA__;
const ns='http://www.w3.org/2000/svg';
const axes=document.getElementById('axes'), observations=document.getElementById('observations');
const input=document.getElementById('k'), output=document.getElementById('k-value');
const px=t=>64+t*132, py=c=>330-c*3.2;
function element(type,attrs,text,parent){const e=document.createElementNS(ns,type);for(const[k,v]of Object.entries(attrs))e.setAttribute(k,v);if(text!==undefined)e.textContent=text;parent.append(e);return e;}
for(let c=0;c<=80;c+=20){element('line',{x1:64,x2:592,y1:py(c),y2:py(c),stroke:'#dce2e6'},undefined,axes);element('text',{x:52,y:py(c)+5,'text-anchor':'end',fill:'#4b5865','font-size':14},c,axes);}
for(let t=0;t<=4;t++){element('line',{x1:px(t),x2:px(t),y1:42,y2:330,stroke:'#dce2e6'},undefined,axes);element('text',{x:px(t),y:354,'text-anchor':'middle',fill:'#4b5865','font-size':14},t,axes);}
element('text',{x:64,y:23,fill:'#182732','font-size':16},'Концентрация C, мг/л',axes);
element('text',{x:330,y:389,'text-anchor':'middle',fill:'#182732','font-size':16},'Время t, ч',axes);
source.times.forEach((t,i)=>{const c=source.illustrative_observations[i];if(c===null)return;const x=px(t),y=py(c);element('path',{d:`M ${x} ${y-6} L ${x+6} ${y} L ${x} ${y+6} L ${x-6} ${y} Z`,fill:'#182732',stroke:'white','stroke-width':1},undefined,observations);});
const fmt=(n,d=2)=>n.toFixed(d).replace('.',',');
function update(){const k=Number(input.value);output.textContent=fmt(k,1);input.setAttribute('aria-valuetext',`${fmt(k,1)} обратных часов`);let path='';for(let i=0;i<=400;i++){const t=i/100,c=source.C0*Math.exp(-k*t);path+=(i?'L':'M')+px(t).toFixed(3)+' '+py(c).toFixed(3)+' ';}document.getElementById('curve').setAttribute('d',path);
document.getElementById('values').replaceChildren();source.times.forEach((t,i)=>{const prediction=source.C0*Math.exp(-k*t),ob=source.illustrative_observations[i];const row=document.createElement('tr');[t,fmt(prediction),ob===null?'пропуск':String(ob),ob===null?'—':(ob-prediction>=0?'+':'')+fmt(ob-prediction)].forEach(v=>{const cell=document.createElement('td');cell.textContent=v;row.append(cell)});document.getElementById('values').append(row)});
document.getElementById('state').textContent=k===0?'При k = 0 концентрация остаётся равной 80 мг/л.':`При k = ${fmt(k,1)} ч⁻¹ концентрация убывает от 80 до ${fmt(source.C0*Math.exp(-k*4))} мг/л за 4 ч.`;
document.getElementById('chart-desc').textContent=`Модель при k = ${fmt(k,1)} ч⁻¹. Время 0–4 ч, концентрация 0–90 мг/л. При 4 ч расчёт равен ${fmt(source.C0*Math.exp(-k*4))} мг/л. Условные наблюдения: 0 ч - 80, 1 ч - 52, 2 ч - пропуск, 4 ч - 12 мг/л.`;
}
input.addEventListener('input',update);document.getElementById('reset').addEventListener('click',()=>{input.value='0.5';update()});update();
</script></html>'''
(HERE/'m.html').write_text(html.replace('__DATA__',json.dumps(M,ensure_ascii=False)),encoding='utf-8')

# Executed numeric checks: analytic boundary conditions and pointwise checks.
checks={}
checks['C0_all_k']=all(math.isclose(float(concentration(k,0)),80,abs_tol=1e-12) for k in np.linspace(0,1,11))
checks['k0_constant']=bool(np.all(concentration(0,t)==80))
checks['positive_bounded']=all(bool(np.all((concentration(k,t)>0)&(concentration(k,t)<=80))) for k in np.linspace(0,1,11))
checks['monotone_time']=all(bool(np.all(np.diff(concentration(k,t))<=1e-12)) for k in np.linspace(0,1,11))
checks['monotone_k']=all(bool(np.all(np.diff(concentration(np.linspace(0,1,11),ti))<=1e-12)) for ti in [0,1,2,4])
checks['specific_values']=all(math.isclose(float(concentration(.5,ti)),expected,abs_tol=1e-10) for ti,expected in [(1,48.52245277701067),(2,29.430355293715387),(4,10.826822658929016)])
checks['source_gap_preserved']=obs[2] is None and times.tolist()==[0,1,2,4]
checks['Q_difference']=S['Q']['B']['mean']-S['Q']['A']['mean']==1
assert all(checks.values()),checks
(HERE/'numeric-checks.json').write_text(json.dumps(checks,indent=2)+'\n',encoding='utf-8')
print('Created q.svg, q.pdf, m.svg, m.pdf, m.html and previews. Numeric checks passed.')
