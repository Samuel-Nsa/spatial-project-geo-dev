# Rural Market Accessibility Analysis: Obafemi Owode LGA

Spatial evaluation of geographic access to formal market nodes across rural settlements in Obafemi Owode Local Government Area, Ogun State, Nigeria.

![Rural Market Accessibility Map](./week-04/Obafemi_Owode_5km_Analysis.png)

## Key Finding & Research Answer

**Research Question:** What proportion of rural settlements in Obafemi Owode LGA are located more than 5 kilometers from an established marketplace?

> **Answer:** Out of **1,066 total rural settlements** in Obafemi Owode LGA, **588 settlements (55.2%)** are located more than 5 kilometers from a recognized marketplace. Only **478 settlements (44.8%)** fall within the standard 5km accessibility buffer, revealing a significant spatial disparity in market access—particularly across the southern region of the LGA.

---

## Project Structure & Deliverables

* 📁 **[Week 1: Project Brief & Datasets](./week-01/)** — Study scope, core research questions, and source links for all spatial layers.
* 📁 **[Week 2: Data Notes & Download Metadata](./week-02/)** — Raw data inventories, attribute notes, and coordinate reference logs.
* 📁 **[Week 3: Data Preparation & Quality Checks](./week-03/data-preparation.md)** — Reprojection to EPSG:32631 (UTM Zone 31N), spatial clipping, and quality control validations.
* 📁 **[Week 4: Analysis & Integration Summary](./week-04/month-1-summary.md)** — Buffer operations, point-in-polygon calculations, map visualization, and summary documentation.

---

## Methodology Summary

1. **CRS Standardisation:** Reprojected vector layers to `EPSG:32631` (UTM Zone 31N) for distance calculations in meters.
2. **Buffer & Dissolve:** Applied a 5,000m buffer around market nodes and dissolved overlapping geometries to establish a continuous 5km service zone.
3. **Point-in-Polygon Extraction:** Ran *Count Points in Polygon* against the 1,066 settlement points to extract exact counts of accessible vs. unserved communities.

---

## 💻 Phase 2: Development Environment & Early Python (Month 02)

### Project Structure & Deliverables
- 📁 **[Week 5: hello.py](./hello.py)** — Set up Python, VS Code and the terminal. `hello.py` runs.
- 📁 **[Week 6: check.py](./check.py)** — Set up the project with `uv` and added pandas. `check.py` prints the pandas version.
- 📁 **[Week 7: analyse.py](./analyse.py)** — Reads `wards.csv`, converts each area and classifies each ward.
- 📁 **[Week 8: inspect_data.py](./inspect_data.py)** — Summarises `area_km2` and `population` in `mydata.csv`.
- 📁 **[Week 9: summary.py](./summary.py)** — Summarises multiple number columns (`area_km2` and `population`) in `mydata.csv` using refactored modular functions.

## 💻 Phase 3: Geospatial Python and Automation (Month 03)

### Project Structure & Deliverables
* 📁 **[Week 10: GeoPandas & Spatial Joins](./month-03/week-10/)** — Loaded, checked, joined and mapped custom `obafemi_owode_settlement` layer in code.
- 📁 **[Week 11: CRS & Spatial Operations](./month-03/week-11/)** — Reprojected to EPSG: 32631 and measured settlement areas and market accessibility.
* 📁 **[Week 12: Rasters](./month-03/week-12/)** — Computed NDVI for Obafemi-Owode LGA and summarised it per settlement/ward.
- 📁 **[Week 13: Batch Processing and Automation](./month-03/week-13/)** — Automated folder-wide CSV-to-GeoPackage conversion with error-resilient batch loops, logging, run summaries, and standardised column renaming in code while keeping raw files untouched; `my_batch.py` processes Obafemi-Owode market CSVs (`X`/`Y` coordinates in `EPSG:32631` into GeoPackages) for every file in a folder and logs each run.
- 📁 **[Week 14: Pipeline](./month-03/week-14/)** — One command builds market reach, elevation, and NDVI indicators for Obafemi-Owode LGA.

> **Month 3 reflection:** Separating reusable spatial helper functions (`ward_tools.py`) from project configuration and execution stages (`pipeline.py`) finally clicked this month, making it easy to debug geometry mismatches without rewriting analysis logic. Handling edge cases across real datasets—such as converting point settlements into an analytical polygon grid and guarding zonal statistics at raster tile boundaries—still requires careful checking. Overall, the pipeline shows a clear spatial divide in Obafemi-Owode LGA: strong 5 km market coverage along the southwestern expressway corridor and major town clusters, contrasted with large underserved rural stretches in the central and northern interior.

"Built as part of GeoDev Lab Africa (Cohort One)