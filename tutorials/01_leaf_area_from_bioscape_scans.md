# Tutorial 1: leaf area from the BioSCape leaf scans

This tutorial uses the flatbed scans of fresh leaves that ship with the BioSCape foliar-trait deposit (ORNL DAAC;
DOI to be added). You will find a scan, look at it beside its leaf mask, and recompute areas to compare with the
deposited values.

## 1. Get the scans and the scan table

From the deposit, download

- `bioscape_capetraits_leaf_scans/` (1,337 files: 1,287 `.jpg` scans and 50 ImageJ ROI `.zip` files), and
- `bioscape_capetraits_foliar_leaf_scan_table_V1.csv`, one row per file.

(Until the deposit is published, ask the BioSCape data contact for the draft files.) Set up Python:

```
git clone https://github.com/EnSpec/leaf-scan-area
cd leaf-scan-area
pip install -r requirements.txt
```

## 2. Read the scan table

```python
import pandas as pd
t = pd.read_csv("bioscape_capetraits_foliar_leaf_scan_table_V1.csv")
t.columns.tolist()
t.area_method.value_counts()
```

Useful columns: `file_name`, `sample_id` (the individual the scan belongs to), `wfo_taxon`, `measured_area_cm2`,
`area_method` (the threshold tool in this repository, or ImageJ by hand), `dpi_recorded`, `scan_status`. Rows with
`file_kind` `roi_zip` are ImageJ outlines, not scans.

Pick the scans measured with the threshold tool, for one genus:

```python
sel = t[(t.file_kind == "raw_scan") & t.area_method.str.startswith("threshold_tool")
        & t.wfo_taxon.str.startswith("Protea", na=False)]
sel[["file_name", "wfo_taxon", "measured_area_cm2"]].head()
```

## 3. Look at one scan and its mask

```python
import sys; sys.path.insert(0, "tutorials")
from pathlib import Path
import matplotlib.pyplot as plt
from PIL import Image
from leaf_area_batch import leaf_area

scans = Path("bioscape_capetraits_leaf_scans")
row = sel.iloc[0]
area, mask = leaf_area(scans / row.file_name)          # default hue window 10-200 degrees
fig, ax = plt.subplots(1, 2, figsize=(10, 6))
ax[0].imshow(Image.open(scans / row.file_name)); ax[0].set_title(row.file_name)
ax[1].imshow(mask, cmap="gray"); ax[1].set_title(f"mask: {area:.2f} cm2 (deposit: {row.measured_area_cm2:.2f})")
for a in ax: a.axis("off")
plt.show()
```

The calculation: hue between the low and high threshold counts as leaf (red background sits outside the window),
isolated pixels and specks under the noise size are removed, and area = mask pixels / DPI^2 x 2.54^2. The scan is
cropped by 400 pixels at the top and bottom first (scanner edge).

## 4. Recompute areas and compare with the deposit

```
python tutorials/leaf_area_batch.py bioscape_capetraits_leaf_scans \
       bioscape_capetraits_foliar_leaf_scan_table_V1.csv 20 check.csv
```

Add a folder name as a fifth argument (`... 20 check.csv my_masks`) to also save each scan's binary mask there as a PNG.

This recomputes 20 random threshold-tool scans with the default thresholds. On the draft deposit the median ratio to
the deposited area was 0.96, and 11 of 20 scans agreed within 5% (the rest differ by up to 22%). That is expected:
in the BioSCape processing the thresholds were set by eye for each image with the interactive inspector
(`notebooks/leaf_area_inspector.ipynb`), so a fixed window only matches where the default suited the scan. To
reproduce a deposited value for a scan that disagrees, open it in the inspector and adjust the sliders.

## 5. Things to know

- The area is the total of all leaf material in the scan, not per leaf; the number of leaves per scan was not recorded.
- Scans of strongly red leaves have no contrast with the background and were outlined by hand in ImageJ
  (`area_method` says so; the outlines are the `.zip` files). The threshold tool does not reproduce those.
- `dpi_recorded` is 300 for almost all scans; a few are 600.
