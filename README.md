# Vehicle State Classification

Multi-label classification of vehicle door/hood states from rendered 3D views using MobileNetV3Large transfer learning.

## Results

| Metric | Value |
|--------|-------|
| Test Accuracy | 95.88% |
| AUC | 0.9936 |
| Hamming Loss | 0.0412 |
| Exact Match Ratio | 82.43% |

**Per-label F1 scores:**

| FL (Front-Left) | FR (Front-Right) | RL (Rear-Left) | RR (Rear-Right) | H (Hood) |
|:-:|:-:|:-:|:-:|:-:|
| 0.94 | 0.95 | 0.96 | 0.96 | 0.97 |

## Architecture

MobileNetV3Large (3.12M params) with a 5-unit sigmoid head. Input: 224×224 RGB. 40 unfrozen layers fine-tuned at LR=1e-5.

## Dataset

31,200 images generated with [car-3d-viewer](https://github.com/glenkusuma/car-3d-viewer) - 25 azimuth × 13 polar × 3 radii × 32 vehicle states. Occlusion-aware visibility detection (7-point raycasting) for accurate per-part labels.

## Requirements

- Python >= 3.11
- [uv](https://docs.astral.sh/uv/)
- [Bun](https://bun.sh/) (for car-3d-viewer submodule)
- NVIDIA GPU + CUDA drivers (optional, for GPU training)

## Quick Start (First-time Setup)

Clone the repository, initialize the submodule, and install dependencies:

```bash
# 1. Clone with submodule (or init later)
git clone --recurse-submodules https://github.com/glenkusuma/dl-tubes.git
cd dl-tubes

# If already cloned without --recurse-submodules:
# git submodule update --init --recursive

# 2. Install Python dependencies
uv sync

# 3. Generate .env and validate
uv run python scripts/setup_local.py
```

The `setup_local.py` script will create `.env` from `.env.example`, set `JUPYTER_PORT=8891`, generate a `JUPYTER_TOKEN`, run `uv sync` if not already done, and validate the environment.

## Setup

### CPU

```bash
uv run python scripts/setup_local.py
```

The script will:
- create `.env` from `.env.example` when missing
- set `JUPYTER_PORT=8891` and generate `JUPYTER_TOKEN`
- run `uv sync` (installs TensorFlow CPU + dependencies)
- validate the environment

### GPU (Linux + NVIDIA CUDA)

```bash
# 1. Install TensorFlow with GPU support
uv sync --extra gpu

# 2. Generate .env with CUDA library paths
uv run python scripts/generate_dotenv.py

# 3. Validate GPU detection
uv run --env-file .env python scripts/tf_gpu_check.py
```

This installs `tensorflow[and-cuda]` and generates an `.env` file with `LD_LIBRARY_PATH` pointing to the `site-packages/nvidia/**/lib` directories so the Jupyter kernel can find CUDA shared libraries.

## Start Jupyter

```bash
# CPU
uv run python scripts/start_jupyter_local.py

# GPU (loads .env for CUDA library paths)
uv run --env-file .env python scripts/start_jupyter_local.py
```

Open the printed URL (usually `http://localhost:8891/lab`).

## Notebooks

**`training.ipynb`** - Full training pipeline:
1. Loads the dataset CSV from `car-3d-viewer/dataset/full/`
2. Builds a stratified 70/20/10 train/val/test split
3. Trains MobileNetV3Large in two phases (feature extraction + fine-tuning)
4. Evaluates with per-label classification reports, confusion matrices, occlusion analysis
5. Saves model + metrics to `results/`

**`inference.ipynb`** - Live inference with embedded 3D viewer:
1. Loads the trained model
2. Starts the car-3d-viewer dev server (auto-installs deps via `bun install`)
3. Embeds the viewer in an IFrame with interactive OrbitControls
4. Captures frames via `postMessage` and predicts door/hood states

## 3D Model Attribution

The 3D model used to generate this dataset was created by **KOElkast1007** on Sketchfab under a **Free Standard (NoAI)** license. The model is **not** included in this repository or dataset. See `car-3d-viewer/config.yml.example` for full attribution details.

## Project Structure

```
dl-tubes/
├── .env.example
├── .gitignore
├── .gitmodules
├── README.md
├── pyproject.toml
├── uv.lock
├── car-3d-viewer/          # 3D viewer (git submodule)
├── training.ipynb          # Training pipeline notebook
├── inference.ipynb         # Live inference notebook
├── results/
│   ├── car_state_mobilenetv3_full.keras
│   ├── classification_report.txt
│   ├── config.json
│   ├── summary_full.json
│   ├── training_history.csv
│   ├── training_summary.csv
│   └── results/
│       ├── csv/
│       │   ├── confusion_matrix_full_32x32.csv
│       │   ├── confusion_matrix_full_top_errors.csv
│       │   ├── confusion_matrix_top_errors.csv
│       │   ├── misclassified_examples_details.csv
│       │   ├── occlusion_azimuth.csv
│       │   ├── occlusion_polar.csv
│       │   ├── occlusion_polar_vs_azimuth.csv
│       │   ├── occlusion_radius.csv
│       │   └── training_history_full.csv
│       └── images/
│           ├── confusion_matrix_full_states.png
│           ├── history_accuracy.png
│           ├── history_auc.png
│           ├── history_loss.png
│           ├── occlusion_azimuth.png
│           ├── occlusion_polar.png
│           ├── occlusion_polar_vs_azimuth.png
│           ├── occlusion_radius.png
│           └── misclassified/
│               └── ... (5 PNGs)
├── scripts/
│   ├── env_utils.py
│   ├── generate_dotenv.py
│   ├── setup_local.py
│   ├── start_jupyter_local.py
│   ├── tf_gpu_check.py
│   └── validate_env.py
└── docs/
    └── assignment.md
```
