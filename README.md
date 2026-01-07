# AWS Biological Image Analysis Pipeline

## Overview
Event-driven AWS pipeline for automated biological image segmentation and quantitative
feature extraction. Microscopy images uploaded to Amazon S3 automatically trigger a
**Docker-containerized AWS Lambda function** that processes the image and stores derived
artifacts and measurements for downstream analysis.

This project demonstrates applied image processing, containerization with Docker, and
cloud-native data pipeline design for biological imaging workflows.

---

## Architecture
**Amazon S3 → AWS Lambda (Docker container) → Amazon S3**

- Input images are uploaded to an S3 `raw/` prefix
- S3 object creation events trigger an AWS Lambda function
- The Lambda function runs inside a **Docker container** built locally and stored in Amazon ECR
- The container executes the image analysis pipeline
- Outputs are written to an S3 `processed/` prefix
- Execution logs are captured in Amazon CloudWatch

---

## Pipeline Execution

### 1. Upload image to S3 (trigger)
![S3 raw input](images/s3_raw_input.png)

Uploading an image to the `raw/` folder automatically triggers the containerized analysis pipeline.

---

### 2. Lambda execution and logs
![Lambda pipeline logs](images/lambda_pipeline_logs.png)

CloudWatch logs show the full execution flow:
- Downloading the input image from S3
- Running segmentation and feature extraction inside the Docker container
- Uploading derived outputs back to S3
- Execution time and memory usage

---

### 3. Processed outputs in S3
![S3 processed outputs](images/s3_processed_outputs.png)

For each input image, the pipeline generates and stores multiple analysis artifacts.

---

## Example Analysis Outputs

### Stained Microscopy Image with Complex Cellular Morphology

#### Segmentation Mask
![Segmentation mask](examples/mask.png)

Binary mask generated using classical image processing techniques to identify
cellular structures.

---

#### Overlay Visualization
![Segmentation overlay](examples/overlay.png)

Segmentation contours overlaid on the original microscopy image for visual
quality control.

---

#### Extracted Quantitative Features (Preview)

| label | area | perimeter | centroid-0 | centroid-1 | eccentricity | mean_intensity |
|------:|-----:|----------:|-----------:|-----------:|-------------:|---------------:|
| 1 | 1064.0 | 158.56 | 8.68 | 150.36 | 0.95 | 221.17 |
| 2 | 221.0 | 55.66 | 6.05 | 187.68 | 0.62 | 219.81 |
| 3 | 206.0 | 53.90 | 6.06 | 204.72 | 0.50 | 218.77 |
| 4 | 6415.0 | 377.15 | 21.77 | 291.33 | 0.94 | 221.52 |

*Full feature table available in `examples/features.csv`.*

---

### Fluorescence Microscopy (DAPI-Stained Nuclei)

To validate the pipeline on an imaging modality well-suited for classical
segmentation, the analysis was also applied to fluorescence microscopy images
of DAPI-stained nuclei.

In this setting, nuclei exhibit high contrast against a dark background,
enabling robust object separation using global thresholding and watershed
segmentation.

#### Overlay Visualization
![DAPI nuclei overlay](examples/overlay-2.png)

#### Segmentation Mask
![DAPI nuclei mask](examples/mask-2.png)

Compared to stained microscopy images with non–nucleus-specific contrast,
this modality yields clean, object-level segmentation with one label per
nucleus and well-behaved quantitative measurements.

---

## Methods
- Grayscale conversion and noise reduction
- Global Otsu thresholding
- Watershed-based segmentation
- Morphological cleanup to remove small artifacts
- Per-object feature extraction including:
  - Area
  - Perimeter
  - Centroid coordinates
  - Shape eccentricity
  - Mean intensity

This classical computer vision approach provides a fast, interpretable baseline
commonly used in biological image analysis.

---

## Limitations and Notes on Biological Morphology
The classical segmentation approach used in this pipeline performs well for
round, high-contrast cellular structures, but does not fully resolve complex
internal morphologies such as the **multi-lobed nuclei of neutrophils** in
stained microscopy images with non–nucleus-specific contrast.

Neutrophil nuclei are darker, elongated, and internally connected structures
that violate the assumptions of global thresholding and distance-based
watershed segmentation. Accurately separating individual nuclear lobes typically
requires stain-aware processing, multi-stage segmentation, or learning-based
methods.

When applied to fluorescence microscopy with nucleus-specific staining (e.g.,
DAPI), the same pipeline yields substantially improved segmentation performance.

---

## AWS & Container Stack
- **Amazon S3** – image storage and event-driven triggers
- **AWS Lambda (container image)** – scalable serverless compute
- **Docker** – containerization of the analysis environment
- **Amazon ECR** – Docker container registry
- **AWS IAM** – least-privilege access control
- **Amazon CloudWatch** – logging and monitoring

---

## Design Notes
- Core image analysis logic is decoupled from AWS infrastructure code
- Docker enables reproducible environments and complex dependencies
  (OpenCV, scikit-image)
- The pipeline is designed to scale to batch processing and more advanced
  segmentation approaches

---

## Data / Image Attribution
The stained microscopy image used in this repository was sourced from the
NIH Common Fund 4D Nucleome (4DN) program highlight:
“Shapes of Cell Nuclei Determine Immune Cell Identity.”

Source:
https://commonfund.nih.gov/4DNucleome/highlights/shapes-cell-nuclei-determine-immune-cell-identity

Courtesy: NIH Common Fund / 4D Nucleome (4DN). No endorsement is implied.

---

## Potential Extensions
- Deep learning–based segmentation (e.g., U-Net, Cellpose, StarDist)
- Batch and multi-image processing
- Time-lapse image analysis and object tracking
- Integration with downstream statistical or machine learning workflows
