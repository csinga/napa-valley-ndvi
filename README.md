# Vegetation across Napa Valley

California, USA · Landsat 8

Near-infrared reflectance separates patches of dense vegetation from sparsely covered land and water.

I mapped five NDVI classes from Landsat 8, keeping the original breakpoints at −0.1, 0.1, 0.3 and 0.5. The false-color inset shows the scene behind the classification. Greenness depends on season, irrigation and cover type, so a single image cannot diagnose plant health.

[![Napa vegetation classes and false-color Landsat inset](https://csinga.github.io/previews/napa.jpg)](https://csinga.github.io/media/napa.png)

[Portfolio study](https://csinga.github.io/projects/napa/) · [Plate 1](https://csinga.github.io/media/napa.png)

## Reproducible example

The map above comes from my portfolio. I wrote the Python example below with synthetic inputs to make the method inspectable. Its output describes the sample only.

Each of the five vegetation classes occurs once. The sixth cell has a zero denominator and remains unclassified.

## Run the example

The example uses only the Python 3.11+ standard library. Run these commands from the repository root.

```sh
python ndvi.py
python ndvi.py example.json -o report.json
python -m unittest -v
```

[Sample input](example.json) · [Example output](result.json) · [Implementation](ndvi.py) · [Tests](test_ndvi.py)

## How it works

Enter aligned grids of scaled red and near-infrared surface reflectance plus a binary clear-sky mask. Compute (NIR − red) / (NIR + red). Mask clouds, nulls and zero denominators. At a breakpoint, assign the pixel to the class starting at that value. Convert cell counts to hectares.

## Interpretation and limits

Use surface reflectance, with sensor scaling and offsets already applied. The classes are those on the portfolio map. Field validation is needed before drawing conclusions about crop stress or surface water.

Author · Cedric Singa
