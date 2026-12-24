# Building the Napa Valley landscape

[Compare the map and the flight](https://csinga.github.io/projects/napa/#comparison) · [Open the video](https://csinga.github.io/media/napa-flight.mp4) · [Return to the NDVI study](../)

Near Yountville, the straight edge of a vineyard meets a road and a group of buildings. From farther away, that boundary can disappear inside a 30 m Landsat pixel. I built the 3D view to put those mixed pixels in context. Individual vines, vehicles and people are illustrative.

## Aligning the map with the terrain

1. I used the printed eastings and northings to register the [original map](https://csinga.github.io/media/napa.png) in WGS 84 / UTM zone 10N (EPSG:32610). I matched the five legend colors inside the map frame, excluding the inset and margins. The result recovers the class labels only. The continuous reflectance values cannot be recovered from the figure.
2. I filled small gaps left by printed lines from neighboring classes and estimated obscured patches for display. I resampled elevation to a 12.5 m grid, flattened the lake surfaces and calculated slope and shading. These display adjustments do not add observations or change the original classification.
3. I used the class pattern and slope to distribute simulated trees. Within mapped vineyard polygons, the longest boundary segment guided the direction of the rows. I used 1.68× vertical exaggeration for the terrain. The reconstruction does not contain measured tree heights or an airborne LiDAR point cloud.

## From county records to building geometry

The OpenAddresses extracts date to January 16, 2026. This is the processing date for the downloads. The source features span different dates, and the counts do not establish how many buildings were standing on that day.

| Stage | Count | Meaning |
| --- | ---: | --- |
| County footprint records | 67,555 | Source features, including 43 multipart records |
| Polygon parts | 67,598 | Each component can enter the model independently |
| Removed by area | 276 | Projected area below 9 m² |
| Removed by location | 12,393 | Bounding box entirely outside the scene after area filtering |
| Removed by ring length | 0 | Fewer than three exterior vertices |
| Retained polygons | 54,929 | Footprints supplied to the renderer |

I used a rectangular terrain extent from 542,000 to 579,000 m easting and 4,231,000 to 4,279,500 m northing. I kept polygons whose bounding boxes touch the edge. This extent includes background terrain beyond the original map. The count refers to polygon parts across that extent, including parts outside the flight path.

The C++ renderer placed each footprint on the terrain. It estimated heights using footprint area and location, with separate rules near downtown Napa. Roof shapes, façade details and building heights are visual estimates. One polygon does not always represent one building.

I processed the 51,031 parcel records separately. I combined narrow gaps between parcels with VINE Transit route geometry on a 2 m grid to infer street corridors. I approximated the Highway 29 alignment near Yountville and the river channel and crossings in Napa. These lines are unsuitable for routing or engineering measurements. The traffic and vineyard workers are animated examples.

## Reproduce the footprint count

The [preparation script](footprints.py) runs independently of the [synthetic NDVI example](../ndvi.py). It requires Python 3.11+ and the GDAL Python bindings with OGR and PROJ. I tested it with GDAL 3.10.3. The input file contains one GeoJSON feature per line, in longitude and latitude.

Run these commands from the repository root. The input is about 25 MB. The optional binary export requires a new output path.

```sh
mkdir -p local
curl -fL https://raw.githubusercontent.com/binhminh9527/Address_matching/bf0331926c273f92d5f87ec6253f4bc3e93628d6/ca/napa-buildings-county.geojson -o local/footprints.geojsonl
python3 reconstruction/footprints.py local/footprints.geojsonl > local/counts.json
diff -u reconstruction/counts.json local/counts.json
python3 -m unittest -v
```

An empty diff confirms the [record counts](counts.json). To export the table used for rendering, run the following command once with a fresh destination.

```sh
python3 reconstruction/footprints.py local/footprints.geojsonl --binary local/buildings.bin
```

Each little-endian record starts with a signed 32-bit vertex count and two 32-bit floats for area in m² and maximum bounding-box span in metres. A sequence of float32 coordinate pairs follows, relative to (520000, 4225000) m. The area calculation preserves holes. The mesh stores the exterior ring without its closing duplicate. I checked this export byte for byte against the footprint table used in the flight.

The script reproduces footprint preparation. The finished film also depends on terrain, vineyard and road modeling, a C++ renderer and video compositing. Those stages are documented here and are outside the script.

## Data sources

- [Landsat 8 NDVI](https://www.usgs.gov/landsat-missions/landsat-normalized-difference-vegetation-index) and [USGS 3D Elevation Program](https://www.usgs.gov/3d-elevation-program) for the satellite index and terrain.
- [Napa County layers registered with OpenAddresses](https://github.com/openaddresses/openaddresses/blob/de5dca46d933f5ff86728bb9b887572b9daf6bda/sources/us/ca/napa.json). The archived [building metadata](https://github.com/binhminh9527/Address_matching/blob/bf0331926c273f92d5f87ec6253f4bc3e93628d6/ca/napa-buildings-county.geojson.meta) and [parcel metadata](https://github.com/binhminh9527/Address_matching/blob/bf0331926c273f92d5f87ec6253f4bc3e93628d6/ca/napa-parcels-county.geojson.meta) record the processing dates and source counts. [Parcel data](https://raw.githubusercontent.com/binhminh9527/Address_matching/bf0331926c273f92d5f87ec6253f4bc3e93628d6/ca/napa-parcels-county.geojson)
- Vineyard boundaries © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). [VINE Transit](https://vinetransit.com/) route geometry via BlinkTag.
