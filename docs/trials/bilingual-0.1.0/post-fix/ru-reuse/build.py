#!/usr/bin/env python3
"""Проверить повторно используемую модель и построить SVG/PDF A4."""
from pathlib import Path
from decimal import Decimal, localcontext
import hashlib
import importlib.util
import json
import math
import platform

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pypdf import PdfReader

from model import concentration

HERE = Path(__file__).resolve().parent
INPUTS = HERE.parents[1] / "inputs"


def load_original():
    spec = importlib.util.spec_from_file_location("supplied_model", INPUTS / "supplied_model.py")
    original = importlib.util.module_from_spec(spec)
    # Avoid creating __pycache__ beside the immutable supplied input.
    exec(compile((INPUTS / "supplied_model.py").read_text(), str(spec.origin), "exec"), original.__dict__)
    return original


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate(source):
    original = load_original()
    assert source["M"]["C0"] == 80
    assert source["M"]["time_unit"] == "h"
    assert source["M"]["k_unit"] == "h^-1"
    assert source["M"]["concentration_unit"] == "mg/L"
    ts = np.linspace(0, 4, 401)
    ks = np.linspace(0, 1, 11)
    max_exact_error = 0.0
    max_ode_residual = 0.0
    for k in ks:
        assert concentration(0, k) == 80
        ys = [concentration(float(t), float(k)) for t in ts]
        assert all(0 <= c <= 80 for c in ys)
        assert all(a >= b for a, b in zip(ys, ys[1:]))
        for t in (0, 1, 2, 4):
            with localcontext() as ctx:
                ctx.prec = 50
                exact = float(Decimal(80) * (-Decimal(str(float(k))) * Decimal(t)).exp())
            err = abs(concentration(t, k) - exact)
            max_exact_error = max(max_exact_error, err)
            assert err < 3e-14
        for t in (0.5, 1, 2, 3.5):
            h = 1e-5
            derivative = (concentration(t + h, k) - concentration(t - h, k)) / (2 * h)
            residual = abs(derivative + k * concentration(t, k))
            max_ode_residual = max(max_ode_residual, residual)
            assert residual < 1e-8
    assert all(concentration(float(t), 0) == 80 for t in ts)
    assert all(concentration(2, a) > concentration(2, b) for a, b in zip(ks, ks[1:]))
    assert concentration(4, 1) < concentration(4, 0)
    # The unmodified input fails the k=0 invariant and ignores k.
    assert original.concentration(4, 0) != 80
    assert original.concentration(4, 0) == original.concentration(4, 1)
    # Preserve behavior for the originally hard-coded default k=0.5.
    assert all(original.concentration(float(t), .5) == concentration(float(t), .5) for t in ts)
    return {
        "status": "passed",
        "grid": {"t_h": [0, 4], "t_count": 401, "k_count": 11, "k_range_per_h": [0, 1]},
        "original_defect": {"C_4_k0": original.concentration(4, 0), "C_4_k1": original.concentration(4, 1)},
        "maximum_absolute_error_vs_decimal_mg_per_L": max_exact_error,
        "maximum_ODE_residual_mg_per_L_per_h": max_ode_residual,
        "checks": ["C(0,k)=80", "C(t,0)=80", "0<=C<=80", "nonincreasing with t", "decreasing with k for t=2", "50-digit Decimal reference", "finite-difference ODE residual", "k=0.5 legacy behavior preserved", "source dimensions and units"],
        "control_points": [{"t_h": t, "k0_mg_per_L": concentration(t, 0), "k1_mg_per_L": concentration(t, 1)} for t in (0, 1, 2, 4)],
        "not_applicable": ["ODE solver convergence: closed-form solution used", "random seed: deterministic calculation", "interactive controls: static figure"],
        "empirical_validation": False,
    }


def draw(source):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                         "svg.fonttype": "none", "pdf.fonttype": 42,
                         "axes.unicode_minus": False})
    fig = plt.figure(figsize=(297 / 25.4, 210 / 25.4), facecolor="white")
    fig.text(.07, .91, "Как k меняет концентрацию", fontsize=23, weight="bold", color="#162939")
    fig.text(.07, .865, "Условный расчёт на интервале 0-4 ч  ·  C₀ = 80 мг/л", fontsize=13, color="#435260")
    ax = fig.add_axes([.085, .28, .585, .49])
    ts = np.linspace(0, 4, 401)
    ax.plot(ts, [concentration(float(t), 0) for t in ts], color="#31485C", lw=2.6,
            linestyle=(0, (6, 3)), label="k = 0 ч⁻¹")
    ax.plot(ts, [concentration(float(t), 1) for t in ts], color="#007F83", lw=2.6, label="k = 1 ч⁻¹")
    ax.set(xlim=(0, 4), ylim=(0, 90), xticks=[0, 1, 2, 3, 4], yticks=[0, 20, 40, 60, 80],
           xlabel="Время t, ч", ylabel="Концентрация C, мг/л")
    ax.grid(axis="y", color="#DEE4E8", linewidth=.7)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["bottom", "left"]].set_color("#73808A")
    ax.tick_params(colors="#334653")
    ax.legend(loc="upper right", bbox_to_anchor=(.99, .88), frameon=False, fontsize=12)
    ax.annotate("80 мг/л", xy=(4, 80), xytext=(-8, 9), textcoords="offset points", ha="right", color="#31485C", fontsize=11)
    ax.annotate("1,47 мг/л", xy=(4, concentration(4, 1)), xytext=(-8, 13), textcoords="offset points", ha="right", color="#007F83", fontsize=11)
    fig.text(.725, .748, "Модель", fontsize=14, weight="bold", color="#162939")
    fig.text(.725, .703, "dC/dt = −kC", fontsize=15, color="#162939")
    fig.text(.725, .658, "C(t) = 80 exp(−kt)", fontsize=14, color="#162939")
    fig.text(.725, .593, "При t = 4 ч", fontsize=13, weight="bold", color="#162939")
    fig.text(.725, .549, "k = 0: 80 мг/л", fontsize=12, color="#31485C")
    fig.text(.725, .506, "k = 1: 1,47 мг/л", fontsize=12, color="#007F83")
    fig.text(.725, .455, "При k = 0 концентрация\nостаётся постоянной.\nПри k = 1 она убывает\nпо экспоненте.", fontsize=11, linespacing=1.45, color="#334653", va="top")
    fig.text(.07, .185, "Условия: постоянное k ≥ 0; хорошо перемешанная система;", fontsize=11, color="#334653")
    fig.text(.07, .154, "без дополнительных источников и стоков. k задано, а не оценено по данным.", fontsize=11, color="#334653")
    fig.text(.07, .107, "Линии показывают расчёт. Эмпирическая валидация не проводилась; неопределённость не задана.", fontsize=10, color="#435260")
    fig.text(.07, .075, "Источник: source.json, раздел M. Реализация: отдельное исправление supplied_model.py (параметр k).", fontsize=9, color="#435260")
    fig.savefig(HERE / "figure.svg")
    fig.savefig(HERE / "figure.pdf", metadata={"Title": "Как k меняет концентрацию", "Subject": "Условная модель; source.json, M", "Author": "Protogen"})
    plt.close(fig)
    # Accessible title and description for the SVG, independent of color.
    svg = (HERE / "figure.svg").read_text()
    i = svg.index(">", svg.index("<svg"))
    svg = svg[:i] + ' role="img" aria-labelledby="fig-title fig-desc"' + svg[i:]
    i = svg.index(">", svg.index("<svg")) + 1
    desc = '<title id="fig-title">Как k меняет концентрацию</title><desc id="fig-desc">Условный расчёт C(t)=80 exp(-kt). Общие оси: время от 0 до 4 часов и концентрация от 0 до 90 мг/л. Пунктирная линия k=0 остаётся на уровне 80 мг/л. Сплошная линия k=1 убывает от 80 до 1,465 мг/л. Это результаты модели, не измерения. k постоянно; система хорошо перемешана, без дополнительных источников и стоков. Неопределённость не задана; эмпирическая валидация не проводилась.</desc>'
    (HERE / "figure.svg").write_text(svg[:i] + desc + svg[i:])


def main():
    before = {name: sha(INPUTS / name) for name in ("source.json", "supplied_model.py")}
    source = json.loads((INPUTS / "source.json").read_text())
    checks = validate(source)
    draw(source)
    reader = PdfReader(HERE / "figure.pdf")
    assert len(reader.pages) == 1
    width, height = float(reader.pages[0].mediabox.width), float(reader.pages[0].mediabox.height)
    assert abs(width - 297 / 25.4 * 72) < .01
    assert abs(height - 210 / 25.4 * 72) < .01
    after = {name: sha(INPUTS / name) for name in before}
    assert before == after
    checks["input_sha256"] = after
    checks["pdf"] = {"pages": 1, "width_pt": width, "height_pt": height, "format": "A4 landscape"}
    checks["dependencies"] = {"python": platform.python_version(), "matplotlib": matplotlib.__version__, "numpy": np.__version__}
    (HERE / "checks.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(checks, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
