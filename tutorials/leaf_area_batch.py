"""Leaf area from flatbed scans, no widgets: the same calculation as notebooks/leaf_area_inspector.ipynb
with fixed thresholds. Used by the tutorial to compare against the areas in the BioSCape deposit.

    python tutorials/leaf_area_batch.py SCAN_DIR SCAN_TABLE.csv [n_scans] [OUT.csv]
"""
import sys
import numpy as np
import pandas as pd
import matplotlib.colors as mcolors
import scipy.ndimage as ndimage
from pathlib import Path
from PIL import Image, ImageFile

ImageFile.LOAD_TRUNCATED_IMAGES = True


def leaf_area(path, low=10, high=200, crop=400, noise=10):
    """Return (area in cm2, binary mask) for one scan. Hue between low and high (degrees) is 'leaf'."""
    img = Image.open(path)
    w, h = img.size
    img = img.crop((0, crop, w, h - crop))
    dpi = img.info.get("dpi", (300,))[0] or 300
    hue = mcolors.rgb_to_hsv(np.asarray(img.convert("RGB")) / 255.0)[:, :, 0] * 360
    mask = (hue > low) & (hue < high)
    mask &= ~ndimage.binary_hit_or_miss(mask, structure1=np.array([[0, 0, 0], [0, 1, 0], [0, 0, 0]]))
    labels, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, labels, index=np.arange(1, n + 1))
    for i, size in enumerate(sizes, start=1):
        if 0 < size < noise:
            mask[labels == i] = False
    return mask.sum() / dpi**2 * 2.54**2, mask


if __name__ == "__main__":
    scan_dir, table = Path(sys.argv[1]), pd.read_csv(sys.argv[2])
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 20
    out = sys.argv[4] if len(sys.argv) > 4 else "leaf_area_check.csv"
    t = table[(table.file_kind == "raw_scan") & table.measured_area_cm2.notna()
              & table.area_method.str.startswith("threshold_tool")].sample(n, random_state=1)
    t["area_this_run_cm2"] = [leaf_area(scan_dir / f)[0] for f in t.file_name]
    t["ratio"] = t.area_this_run_cm2 / t.measured_area_cm2
    t[["file_name", "measured_area_cm2", "area_this_run_cm2", "ratio"]].to_csv(out, index=False)
    print(t[["file_name", "measured_area_cm2", "area_this_run_cm2", "ratio"]].round(3).to_string(index=False))
    print("\nmedian ratio", round(t.ratio.median(), 3), "| within 5%:", int(((t.ratio - 1).abs() < 0.05).sum()), "of", len(t))
