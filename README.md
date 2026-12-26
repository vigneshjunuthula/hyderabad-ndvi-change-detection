# Hyderabad Urban & Vegetation Change Detection (2020 vs 2025)

Multi-temporal **NDVI Change Detection** & GeoAI analytics pipeline built in Python using **ESA Copernicus Sentinel-2 L2A** satellite imagery (March 2020 vs. March 2025) over **Hyderabad, India**.

![Hyderabad NDVI Change Detection Dashboard](hyderabad_ndvi_dark_pro.png)

## Key Findings (March 2020 → March 2025)
| Metric | Value | Threshold / Notes |
| :--- | :--- | :--- |
| **Mean ΔNDVI** | **+0.0001** | Nearly balanced city-wide vegetation signal |
| **Vegetation Loss / Urban Pressure** | **15.11%** | `ΔNDVI < -0.1` (Localized urban/land-cover & water shifts) |
| **Stable Urban / Vegetation** | **68.55%** | `-0.1 ≤ ΔNDVI ≤ +0.1` |
| **Vegetation Gain / Recovery** | **16.33%** | `ΔNDVI > +0.1` |

*CRS: WGS 84 (EPSG:4326) | Bands: Sentinel-2 B04 (Red) & B08 (NIR)*

## Methodology
1. **Data Acquisition:** Downloaded cloud-filtered Sentinel-2 L2A Red (`B04`) and Near-Infrared (`B08`) GeoTIFF bands via Copernicus Browser for **March 2020** and **March 2025**.
2. **NDVI Computation:** Calculated Normalized Difference Vegetation Index using NumPy & Rasterio:
   $$\text{NDVI} = \frac{\text{NIR (B08)} - \text{Red (B04)}}{\text{NIR (B08)} + \text{Red (B04)}}$$
3. **Change Detection & Classification:** Subtracted 2020 from 2025 (`ΔNDVI = NDVI_2025 - NDVI_2020`) and applied a `±0.1` threshold mask to classify Loss, Stable, and Gain pixels.
4. **Visualization & Analytics:** Built a custom dark-mode 2×3 scientific dashboard in Matplotlib featuring spatial NDVI maps (Viridis), diverging anomaly map (RdBu), classified change mask, transition bar chart, and spectral density histograms.

## Tech Stack
- **Python 3** (`rasterio`, `numpy`, `matplotlib`)
- **Satellite Data:** ESA Copernicus Sentinel-2 L2A
- **GIS / Remote Sensing:** Multi-temporal NDVI, Anomaly Mapping, GeoTIFF processing

## Author
**Vignesh Junuthula** — B.Tech AIML | Aspiring Geospatial / GeoAI Analyst
