"""Cross-check one mark on a known linear axis using independent final readings."""

import argparse
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import json
import sys


def number(token):
    try:
        value = Decimal(token)
    except InvalidOperation as error:
        raise argparse.ArgumentTypeError("expected a decimal number") from error
    if not value.is_finite() or len(token) > 100 or abs(value.as_tuple().exponent) > 400:
        raise argparse.ArgumentTypeError("expected a finite decimal in range")
    return Fraction(value)


def measure(ticks, value, at, tolerance, readings):
    """Use exact fractions. The first two ticks bracket the mark, in either order."""
    if len(ticks) < 2:
        raise ValueError("two calibration ticks required")
    (x0, p0), (x1, p1) = ticks[:2]
    if x0 == x1 or p0 == p1:
        raise ValueError("the two ticks must differ in value and position")
    if tolerance < 0 or 2 * tolerance >= abs(p1 - p0):
        raise ValueError("tolerance must be nonnegative and below half the tick span")

    def position(x):
        return p0 + (x - x0) * (p1 - p0) / (x1 - x0)

    if any(abs(position(x) - p) > tolerance for x, p in ticks[2:]):
        raise ValueError("an additional tick disagrees with the calibration")
    if not min(x0, x1) <= value <= max(x0, x1):
        raise ValueError("use calibration ticks that bracket the reference value")
    expected = position(value)
    delta = at - expected
    return {"scope": "supplied_linear_measurements_only",
            "expected_position": str(expected), "position_minus_expected": str(delta),
            "within_tolerance": abs(delta) <= tolerance,
            "readings_match": [r == value for r in readings]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tick", type=number, nargs=2, action="append", required=True,
                        metavar=("VALUE", "POSITION"), help="repeat for at least two ticks")
    parser.add_argument("--value", type=number, required=True, help="independent reference value")
    parser.add_argument("--at", type=number, required=True, help="measured mark position")
    parser.add_argument("--tolerance", type=number, required=True, help="absolute position tolerance")
    parser.add_argument("--read", type=number, action="append", default=[],
                        help="optional exact numeric reading in the same units, repeatable")
    args = parser.parse_args()
    try:
        result = measure(args.tick, args.value, args.at, args.tolerance, args.read)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(result))
    return 0 if result["within_tolerance"] and all(result["readings_match"]) else 1


if __name__ == "__main__":
    sys.exit(main())
