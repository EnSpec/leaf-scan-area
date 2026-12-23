# leaf-scan-area

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25578079.svg)](https://doi.org/10.5281/zenodo.25578079)

Leaf area from flatbed-scanner images of fresh leaves laid on a red background. The area is the number of
"leaf" pixels converted to cm² with the scan's recorded resolution (DPI).

Two notebooks are kept together so that both the original method and the version used for the BioSCape
foliar-trait data can be cited:

| Notebook | What it is |
|---|---|
| `notebooks/original_zheng/leaf_area_zheng_original.ipynb` | The original script by Ting Zheng, unchanged apart from removing local paths and saved outputs. Processes a folder of scans with fixed thresholds and writes a mask image per scan and a results CSV. |
| `notebooks/leaf_area_inspector.ipynb` | Henry Frye's derived version. Same area calculation, plus an interactive loop: each scan is shown beside its binary mask with sliders for the thresholds; the user confirms or skips each image, and confirmed areas are written to a CSV. All BioSCape leaf areas were processed by one person (H. Frye) to limit variation between users. |

## Method

1. Read the scan (JPG) and its resolution (`dpi` in the image header; the inspector assumes 300 if it is missing).
2. Convert to HSV and keep pixels whose hue (0-360 degrees) lies between a low and a high threshold. With a red
   background and green leaves the defaults of the inspector are 10 and 200. Thresholds are chosen by eye
   per image.
3. Remove isolated single pixels and connected blobs smaller than a noise size (pixels).
4. area (cm²) = (mask pixels / DPI²) x 2.54².

The inspector crops 400 pixels from the top and bottom of each image before thresholding (the scanner
edge); the original does not crop unless asked to.

## Limits and known issues

- The area is the total of everything in the scan. The number of leaves per scan was not recorded in the BioSCape
  data, so it is not an area per leaf.
- Leaves with strong red pigmentation do not contrast with the background. These scans were skipped in the
  inspector and measured by hand in ImageJ.
- Thresholds are set by eye, so the result depends on the person running it.
- The version of the inspector used for the BioSCape areas did not save the binary masks (only the areas and a list of skipped images); that version is commit `1353696`, the initial import. The current inspector can save them: pass `mask_dir` to `inspect_images_with_sliders()` and each confirmed scan's mask is written there as a PNG, and the thresholds used are added to the results CSV. The original saves masks as JPG.
- The original script lists scans with `glob('*[!mask].jpg')`. That is a character class, not "does not end in
  mask": it skips any file whose name ends in a lowercase `m`, `a`, `s` or `k` before `.jpg`. The code is kept as
  written; use the inspector, or fix the pattern, if your file names can end in those letters.
- The original needs the DPI in the image header; the inspector falls back to 300.

## Running

```
pip install -r requirements.txt
jupyter lab
```

Open a notebook, point the path in the last code cell at a folder of `.jpg` scans, and run it. The inspector
needs `ipywidgets` and writes its CSV files (`confirmed_leaf_areas_small2024.csv` and
`skipped_images_small2024.csv`, names set in the notebook) to the working directory.

The inspector's sliders and buttons need ipywidgets 8 or newer (`requirements.txt` pins this). If the notebook shows
"Loading widget..." instead of the controls, the widget packages in the environment that runs JupyterLab are older
than the ones in the kernel's environment: upgrade them in the environment that launches JupyterLab
(`pip install -U "ipywidgets>=8" "jupyterlab_widgets>=3"`), restart JupyterLab, hard-refresh the browser tab and
restart the kernel. To save the binary masks, set `mask_dir` in the last cell; leave it as `None` to skip them.

## Provenance and credit

- The original method and code: Ting Zheng (University of Wisconsin-Madison, Townsend laboratory), lead author.
- Interactive inspector and the BioSCape processing: Henry Frye. The inspector was written from the original
  with the help of an AI coding assistant (Microsoft Copilot); all code was run and checked by H. Frye.
- Used for the leaf areas in the BioSCape foliar trait deposit (ORNL DAAC; DOI to be added).

## Tutorial

`tutorials/01_leaf_area_from_bioscape_scans.md` walks through the BioSCape leaf scans (images and scan table from
the foliar-trait deposit): locating a scan, viewing it beside its mask, and recomputing areas to compare with the
deposited values. `tutorials/leaf_area_batch.py` is the non-interactive version of the inspector's calculation.

## Citation and license

MIT license (see `LICENSE`). Cite this repository by its Zenodo DOI, [10.5281/zenodo.25578079](https://doi.org/10.5281/zenodo.25578079) (see `CITATION.cff`). The citation
lists Ting Zheng first, as the author of the original method and code, then Henry Frye.
