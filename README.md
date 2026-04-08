# TRIBE v2 Prediction CLI

Minimal script to run TRIBE v2 predictions from one input file.

## Setup with uv

```bash
uv sync
```

## Required environment variables

- `HUGGINGFACE_HUB_TOKEN` (or `HF_TOKEN`): token used to download `facebook/tribev2` from Hugging Face.

Optional:

- `HF_HOME`: Hugging Face cache root (if you prefer setting cache globally via env).

Copy `.env.example` to `.env` (or export variables in your shell) before running.

## Script

- `scripts/predict.py`

## Usage

```bash
uv run python scripts/predict.py --input path/to/input.txt
```

Optional arguments:

- `--checkpoint` (default: `facebook/tribev2`)
- `--checkpoint-name` (default: `best.ckpt`)
- `--cache-folder` (default: `./cache`)
- `--hf-cache-dir` (optional explicit Hugging Face cache directory)
- `--device` (`auto`, `cpu`, or `cuda`)
- `--out` (output `.npy` path)

## Cache behavior (first run vs later runs)

- On first use, checkpoint files are downloaded from Hugging Face.
- On subsequent runs, already-downloaded files are reused from cache.
- Use `--hf-cache-dir` if you want cache files in a project-local path.

### Text example

```bash
uv run python scripts/predict.py --input "./examples/sample.txt" --hf-cache-dir "./cache/hf"
```

### Audio example

```bash
uv run python scripts/predict.py --input "./examples/sample.mp3" --hf-cache-dir "./cache/hf"
```

### Video example

```bash
uv run python scripts/predict.py --input "./examples/sample.mp4" --hf-cache-dir "./cache/hf"
```

## Outputs

For each run the script writes:

- Predictions array as `.npy`
- Metadata JSON with modality, shape, checkpoint, and output path

## Limitation

Image files are intentionally rejected. TRIBE v2 inference expects text, audio, or video inputs.
