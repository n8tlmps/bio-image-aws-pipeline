import os
import cv2
import numpy as np
import pandas as pd
from skimage import measure, morphology, segmentation
from skimage.filters import threshold_otsu
from scipy import ndimage as ndi


def run_pipeline(input_path: str, output_dir: str):
    os.makedirs(output_dir, exist_ok=True)

    # ---- Load + preprocess ----
    img = cv2.imread(input_path, cv2.IMREAD_UNCHANGED)
    if img is None:
        raise FileNotFoundError(f"Could not read {input_path}")

    if img.ndim == 3:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    else:
        gray = img.copy()

    gray_blur = cv2.GaussianBlur(gray, (5, 5), 0)

    # ---- Segmentation ----
    t = threshold_otsu(gray_blur)
    binary = gray_blur > t

    binary = morphology.remove_small_objects(binary, min_size=80)
    binary = morphology.remove_small_holes(binary, area_threshold=80)

    distance = ndi.distance_transform_edt(binary)
    local_maxi = morphology.local_maxima(distance)
    markers = measure.label(local_maxi)
    labels = segmentation.watershed(-distance, markers, mask=binary)

    # ---- Features ----
    props = measure.regionprops_table(
        labels,
        intensity_image=gray,
        properties=(
            "label",
            "area",
            "perimeter",
            "centroid",
            "eccentricity",
            "mean_intensity",
        ),
    )
    df = pd.DataFrame(props)
    df.to_csv(os.path.join(output_dir, "features.csv"), index=False)

    # ---- Save mask + overlay ----
    mask = (labels > 0).astype(np.uint8) * 255
    cv2.imwrite(os.path.join(output_dir, "mask.png"), mask)

    overlay = img.copy()
    if overlay.ndim == 2:
        overlay = cv2.cvtColor(overlay, cv2.COLOR_GRAY2BGR)

    contours, _ = cv2.findContours(
        mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )
    cv2.drawContours(overlay, contours, -1, (0, 255, 0), 2)

    cv2.imwrite(os.path.join(output_dir, "overlay.png"), overlay)

    return True
