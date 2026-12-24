"""Rebuild the Napa flight's footprint table from the OpenAddresses GeoJSON sequence."""

import argparse
import json
import struct
from contextlib import nullcontext
from pathlib import Path

# WGS 84 / UTM zone 10N, metres. The model extends beyond the printed map.
WEST, SOUTH, EAST, NORTH = 542000, 4231000, 579000, 4279500
ORIGIN = (520000, 4225000)
MIN_AREA = 9.0


def exclusion(area, envelope, vertices):
    """Return the first reason for exclusion, matching the order used by the renderer."""
    xmin, xmax, ymin, ymax = envelope  # OGR GetEnvelope order
    if area < MIN_AREA:
        return "below_minimum_area"
    if xmin > EAST or xmax < WEST or ymin > NORTH or ymax < SOUTH:
        return "outside_model_bounds"
    if vertices < 3:
        return "short_exterior_ring"
    return None


def write_ring(stream, area, envelope, points):
    """Write one building in the C++ renderer's local, little-endian format."""
    xmin, xmax, ymin, ymax = envelope
    span = max(xmax - xmin, ymax - ymin)
    stream.write(struct.pack("<iff", len(points), area, span))
    x0, y0 = ORIGIN
    for x, y, *_ in points:
        stream.write(struct.pack("<ff", x - x0, y - y0))


def prepare(source, binary=None):
    """Project, split, filter and optionally serialize one footprint record at a time."""
    from osgeo import ogr, osr

    ogr.UseExceptions()
    osr.UseExceptions()
    wgs, utm = osr.SpatialReference(), osr.SpatialReference()
    wgs.ImportFromEPSG(4326)
    utm.ImportFromEPSG(32610)
    for srs in (wgs, utm):
        srs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    project = osr.CoordinateTransformation(wgs, utm)
    counts = dict(source_records=0, polygon_parts=0, below_minimum_area=0,
                  outside_model_bounds=0, short_exterior_ring=0, retained_polygons=0)
    with Path(source).open(encoding="utf-8") as rows:
        for number, line in enumerate(rows, 1):
            if not line.strip():
                continue
            geom = json.loads(line)["geometry"]
            if not geom or geom["type"] not in ("Polygon", "MultiPolygon"):
                raise ValueError(f"Expected a polygon or multipolygon at line {number}")
            shape = ogr.CreateGeometryFromJson(json.dumps(geom))
            if shape.IsEmpty():
                raise ValueError(f"Empty footprint at line {number}")
            shape.Transform(project)
            counts["source_records"] += 1
            polygons = [shape] if geom["type"] == "Polygon" else shape
            for polygon in polygons:
                counts["polygon_parts"] += 1
                area = polygon.GetArea()
                bounds = polygon.GetEnvelope()
                # Area includes the effect of holes. The mesh uses only the exterior.
                points = polygon.GetGeometryRef(0).GetPoints()[:-1]
                reason = exclusion(area, bounds, len(points))
                counts[reason or "retained_polygons"] += 1
                if reason is None and binary is not None:
                    write_ring(binary, area, bounds, points)
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="One WGS 84 GeoJSON feature per line")
    parser.add_argument("--binary", type=Path, help="New file for the renderer's footprint table")
    args = parser.parse_args()
    with args.binary.open("xb") if args.binary is not None else nullcontext() as stream:
        summary = prepare(args.source, stream)
    print(json.dumps(summary, indent=2))
