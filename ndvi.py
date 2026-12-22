"""Vegetation across Napa Valley."""

from collections import Counter, defaultdict
from math import isfinite


def cells(data, *names):
    """Yield row, column and aligned values. Null values are preserved."""
    layers = [data[name] for name in names]
    rows = len(layers[0])
    cols = len(layers[0][0]) if rows else 0
    if not cols or any(len(a) != rows or any(len(r) != cols for r in a) for a in layers):
        raise ValueError("Expected nonempty rectangular grids of equal size")
    for r in range(rows):
        for c in range(cols):
            yield r, c, tuple(a[r][c] for a in layers)


def hectares(data):
    size = data["cell_m"]
    if not isfinite(size) or size <= 0:
        raise ValueError("Provide the positive cell width in metres")
    return size ** 2 / 10000


from bisect import bisect_right

LABELS = ["water","barren or fallow","sparse","moderate","dense"]


def classify(red, nir):
    if not 0<=red<=1 or not 0<=nir<=1:
        raise ValueError("Expected scaled reflectance")
    if red + nir == 0:
        return None
    index = round((nir-red)/(nir+red),10)
    return LABELS[bisect_right([-0.1,0.1,0.3,0.5],index)]


def analyze(data):
    size = hectares(data)
    classes = Counter()
    raster = []
    for r,c,(red,nir,clear) in cells(data,"red","nir","clear"):
        if c==0:
            raster.append([])
        if clear not in (0,1,None):
            raise ValueError("Invalid clear mask")
        k = classify(red,nir) if clear and None not in (red,nir) else None
        raster[-1].append(k)
        classes[k] += 1
    return dict(classes=raster,masked=classes[None], area_ha={k:classes[k]*size for k in LABELS})

def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", default=Path(__file__).with_name("example.json"))
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        report = analyze(payload)
        output = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
        if args.output:
            args.output.write_text(output + "\n", encoding="utf-8")
        else:
            print(output)
    except (ValueError, KeyError, TypeError, OSError, IndexError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
