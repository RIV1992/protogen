#!/usr/bin/env python3
"""Repair recorded SVG exports without regenerating figures or changing the baseline.

Checks the exact recorded inputs against repair_inputs.json before writing.
Adds source-based native SVG descriptions and ARIA references. Preserves the EN M
legend's spaces with xml:space. Matching PDFs are copied byte-for-byte.
Python standard library only. Run: python scripts/repair_trial_exports.py
This is an export repair, not fresh LLM validation or accessibility conformance.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
TRIAL = ROOT / "docs/trials/bilingual-0.1.0"
SVG = "http://www.w3.org/2000/svg"
LEGEND = "Lines: exact model calculations     Open circles: invented observations (not real measurements)"


def summaries(source, language):
    """Describe the recorded v1 data, not a newly calculated visual result."""
    if source["fixture_version"] != 1:
        raise ValueError("This repair is scoped to the recorded fixture_version 1 exports")
    q, m = source["Q"], source["M"]
    a, b = q["A"], q["B"]
    difference = b["mean"] - a["mean"]
    intervals = (f"A = {a['mean']:g}, 95% CI [{a['ci95'][0]:g}, {a['ci95'][1]:g}]; "
                 f"B = {b['mean']:g}, 95% CI [{b['ci95'][0]:g}, {b['ci95'][1]:g}]. ")
    states = [m["k_range"][0], m["default_k"], m["k_range"][1]]
    rates = ", ".join(f"{value:g}" for value in states)
    observations = "; ".join(
        f"t = {time:g} h: " + ("missing" if value is None else f"{value:g} mg/L")
        for time, value in zip(m["times"], m["illustrative_observations"])
    )
    if language == "en":
        return {
            "q": ("Mean estimates and limits of comparison",
                  "Synthetic fixture, not real experimental findings. " + intervals +
                  f"These are frequentist confidence intervals for population means. B minus A = {difference:+g} "
                  "is the difference of mean estimates, not an established benefit. Desirable direction, "
                  "observation distributions, uncertainty of the difference and a prediction interval for "
                  "the next observation are not identified. Units, sample sizes, raw values, CI construction "
                  "method and group dependence are not supplied. Source: source.json, Q and status."),
            "m": ("First-order decay model and invented observations",
                  f"Calculated solution C(t) = {m['C0']:g} exp(-kt), concentration in mg/L and time in h. "
                  f"The figure compares k = {rates} h^-1; default k = {m['default_k']:g}. "
                  f"All curves start at {m['C0']:g} mg/L. At k = 0 concentration stays constant; for positive time, "
                  "larger k produces lower concentration. Invented observations: " + observations + ". "
                  "Missing is not zero or interpolated. k is chosen, not fitted; observation uncertainty "
                  "is not supplied, and descriptive agreement cannot validate a real system. Assumptions: "
                  "constant nonnegative k, a well-mixed system, and no additional source or sink. "
                  "Source: source.json, M and status."),
        }
    if language == "ru":
        return {
            "q": ("Оценки средних и границы сравнения",
                  "Синтетический пример, не результаты реального эксперимента. " +
                  intervals.replace("95% CI", "95% ДИ") +
                  "Показаны частотные доверительные интервалы для средних генеральных совокупностей. "
                  f"Разность оценок средних B минус A = {difference:+g}; это не установленное преимущество. "
                  "Желательное направление изменения, распределения наблюдений, неопределённость разности "
                  "и прогнозный интервал для следующего наблюдения не определены. Единицы, объёмы выборок, "
                  "исходные значения, метод построения ДИ и зависимость групп не заданы. "
                  "Источник: source.json, Q и status."),
            "m": ("Модель экспоненциального убывания и вымышленные наблюдения",
                  f"Расчётное решение C(t) = {m['C0']:g} exp(-kt), концентрация в мг/л, время в часах. "
                  f"Сравниваются k = {rates} ч^-1; исходное значение k = {m['default_k']:g}. "
                  f"Все кривые начинаются с {m['C0']:g} мг/л. При k = 0 концентрация постоянна; при положительном "
                  "времени большее k даёт меньшую концентрацию. Вымышленные наблюдения: " +
                  observations.replace(" h:", " ч:").replace("mg/L", "мг/л").replace("missing", "пропуск") +
                  ". Пропуск не заменён нулём или интерполяцией. k выбран для иллюстрации, не подогнан; "
                  "неопределённость наблюдений не задана. Описательное совпадение не подтверждает модель "
                  "для реальной системы. Предположения: постоянное неотрицательное k, хорошо перемешанная "
                  "система, отсутствие дополнительных источников и стоков. Источник: source.json, M и status."),
        }
    raise ValueError(f"Unsupported language: {language}")


def repair_svg(raw, language, figure, title, description):
    """Make surgical text insertions so all existing drawing markup is retained."""
    root = ET.fromstring(raw)
    if root.tag != f"{{{SVG}}}svg":
        raise ValueError("Expected an SVG root")
    if root.find(f"{{{SVG}}}desc") is not None or any(
        key in root.attrib for key in ["role", "aria-labelledby", "aria-describedby"]
    ):
        raise ValueError("Expected an unrepaired recorded export")
    identifier = f"{language}-{figure}"
    attributes = (f' role="img" aria-labelledby="{identifier}-title" '
                  f'aria-describedby="{identifier}-desc" xml:lang="{language}"')
    raw, count = re.subn(r"(<svg\b[^>]*)(>)", lambda m: m[1] + attributes + m[2], raw, count=1)
    if count != 1:
        raise ValueError("Expected exactly one SVG opening element")
    # Native titles are direct root children in the recorded Matplotlib exports.
    raw, removed = re.subn(r"\n <title>[^<]*</title>", "", raw)
    if removed != len(root.findall(f"{{{SVG}}}title")):
        raise ValueError("Unexpected title layout; refusing to rewrite drawing markup")
    metadata = (f'\n <title id="{identifier}-title">{escape(title)}</title>'
                f'\n <desc id="{identifier}-desc">{escape(description)}</desc>')
    raw = re.sub(r"(<svg\b[^>]*>)", lambda m: m[1] + metadata, raw, count=1)
    if (language, figure) == ("en", "m"):
        pattern = r"(<text\b[^>]*)(>" + re.escape(LEGEND) + r"</text>)"
        raw, count = re.subn(pattern, lambda m: m[1] + ' xml:space="preserve"' + m[2], raw)
        if count != 1:
            raise ValueError("Expected exactly one recorded EN M legend")
    ET.fromstring(raw)
    return raw


def repair_exports(trial=TRIAL, output=None):
    trial = Path(trial).resolve()
    baseline = trial / "baseline"
    output = (Path(output) if output is not None else trial / "post-fix/exports").resolve()
    if output == baseline or baseline in output.parents:
        raise ValueError("Output must not overwrite the immutable baseline")

    # The descriptions are specific to these drawings. Read each input once
    # and keep the checked bytes, including the PDFs, until the repair is ready.
    pins = json.loads(Path(__file__).with_name("repair_inputs.json").read_text(encoding="utf-8"))

    def checked(relative):
        path = trial / relative
        if path.resolve() != path or not path.is_file():
            raise ValueError(f"{relative}: refusing a missing or linked input")
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != pins[relative]:
            raise ValueError(f"{relative}: differs from the recorded trial. Review the changed inputs.")
        return raw

    source = json.loads(checked("inputs/source.json"))
    manifest = {
        "method": "Repair of recorded SVG exports; not fresh LLM validation or screen-reader conformance.",
        "source_sha256": pins["inputs/source.json"],
        "pdf_byte_matches": {},
    }
    prepared = {}
    for language in ["en", "ru"]:
        for figure, (title, description) in summaries(source, language).items():
            svg = f"{language}/{figure}.svg"
            raw = checked(f"baseline/{svg}").decode("utf-8")
            prepared[svg] = repair_svg(raw, language, figure, title, description).encode("utf-8")
            pdf = f"{language}/{figure}.pdf"
            prepared[pdf] = checked(f"baseline/{pdf}")
            manifest["pdf_byte_matches"][pdf] = {
                "identical": True,
                "sha256": pins[f"baseline/{pdf}"],
            }
    prepared["manifest.json"] = (json.dumps(manifest, indent=2) + "\n").encode("utf-8")

    for relative in prepared:
        target = output / relative
        if target.resolve() != target or (target.exists() and target.stat().st_nlink > 1):
            raise ValueError(f"{relative}: refusing to overwrite a linked destination")
    for relative, data in prepared.items():
        target = output / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        if target.read_bytes() != data:
            raise ValueError(f"Export byte mismatch: {relative}")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trial-dir", type=Path, default=TRIAL)
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    output = repair_exports(args.trial_dir, args.output_dir)
    print(f"Repaired 4 SVG exports and copied 4 byte-identical PDFs to {output}")


if __name__ == "__main__":
    main()
