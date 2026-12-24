# Vegetation across Napa Valley

Napa County, California · Landsat 8 · 3D terrain reconstruction

A vineyard near Yountville and an oak woodland on a hillside can both appear dark green on my map. Both fall in the class that begins at NDVI 0.5. In the 3D flight, look for the straight edges of vineyard blocks on the valley floor and the bands of trees that follow the slopes.

[Explore the map and 3D flight](https://csinga.github.io/projects/napa/#comparison) · [Open the original map](https://csinga.github.io/media/napa.png) · [Watch the silent flight](https://csinga.github.io/media/napa-flight.mp4)

<table>
<tr><th>Landsat 8 classification</th><th>3D reconstruction</th></tr>
<tr>
<td width="68%"><a href="https://csinga.github.io/media/napa.png"><img src="https://csinga.github.io/previews/napa.jpg" alt="Five vegetation index classes, a false-color Landsat inset and a scale bar for Napa Valley"></a></td>
<td width="32%"><a href="https://csinga.github.io/projects/napa/#comparison"><img src="https://csinga.github.io/previews/napa-flight.jpg" alt="Open a flight over Napa, Yountville, the surrounding vineyards and Lake Berryessa"></a></td>
</tr>
</table>

## Reading the map

Napa County created its [Agricultural Preserve in 1968](https://www.napacounty.gov/DocumentCenter/View/22130/GSP_Section-3_Water-Resource-Land-Use-Monitoring-Management-Programs?bidId=#page=10) as towns expanded. At the edge of a vineyard, a single 30 × 30 m Landsat pixel can include vines, a cover crop, exposed soil and a road. That mix matters when interpreting a low value.

I calculated the [Normalized Difference Vegetation Index](https://www.usgs.gov/landsat-missions/landsat-normalized-difference-vegetation-index) from scaled Landsat 8 Collection 2 Level-2 surface reflectance. Band 5 measures near-infrared reflectance and Band 4 measures red reflectance.

**NDVI = (Band 5 − Band 4) / (Band 5 + Band 4)**

| NDVI interval | Class on this map |
| --- | --- |
| −1.0 to below −0.1 | Water |
| −0.1 to below 0.1 | Barren or fallow |
| 0.1 to below 0.3 | Sparse vegetation |
| 0.3 to below 0.5 | Moderate vegetation |
| 0.5 to 1.0 inclusive | Dense vegetation |

The false-color inset shows the scene behind the classification. The thresholds describe this map. Irrigation, season, shadows and the proportion of soil within a pixel can all affect the result.

## From the map to a 3D landscape

I aligned the five classes from the published map with USGS elevation data using Python and GDAL. The reconstruction uses WGS 84 / UTM zone 10N (EPSG:32610), a 12.5 m terrain grid and 1.68× vertical exaggeration. The satellite data retain their 30 m resolution.

OpenAddresses created the Napa County extracts on January 16, 2026. They contain 67,555 building footprint records and 51,031 parcel records. Individual features can predate the extract. After splitting multipart footprints and filtering by size and location, I used 54,929 polygons for the buildings in the C++ model.

The model combines mapped geometry with estimated heights, street alignments and vine rows. Greenness and slope guide simulated tree cover. Traffic and the three vineyard workers illustrate activity. The scene contains no LiDAR measurements of canopy height.

[Read the reconstruction methods and data sources](reconstruction/) · [Reproduce the footprint selection](reconstruction/footprints.py) · [Check the counts](reconstruction/counts.json)

## What I would check in the field

In one Napa vineyard, [Johnson (2003)](https://ntrs.nasa.gov/citations/20030054505) compared high-resolution satellite NDVI with leaf area measurements at six sites on four dates. The regression explained 92% of the variation in leaf area index within that study. Applying it to other crops or to these 30 m pixels would require local calibration.

[Napa County’s water year 2023 report, section 6.9.1.3](https://www.napacounty.gov/DocumentCenter/View/31841/2023-Napa-County-Annual-Groundwater-Monitoring-Report?bidId=#page=143) tracked NDVI and the Normalized Difference Moisture Index at two oak sites near Yountville. Both indices declined in 2020 and 2021 and partially recovered in 2023.

My map captures a single scene. To prioritize field visits, I would compare similar blocks at the same growth stage over several seasons. Where greenness stays low, I would check soil moisture, canopy condition and the amount of bare ground before attributing the difference to water stress.

## Run the NDVI example

The Python 3.11+ example uses the standard library and six synthetic cells. Each class occurs once and the sixth cell has a zero denominator. Its results describe only the sample. The [building workflow](reconstruction/#reproduce-the-footprint-count) uses the archived county data separately.

```sh
python3 ndvi.py
python3 ndvi.py example.json -o report.json
python3 -m unittest -v
```

Supply aligned grids of scaled red and near-infrared reflectance and a clear-sky mask. The example skips cloudy cells, missing inputs and zero denominators, assigns exact thresholds to the class that starts there, and converts cell counts to hectares.

[Sample input](example.json) · [Example output](result.json) · [NDVI implementation](ndvi.py) · [NDVI tests](test_ndvi.py) · [Footprint tests](test_footprints.py)

Vineyard boundaries © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). [Full data credits](reconstruction/#data-sources)

Author · Cedric Singa
