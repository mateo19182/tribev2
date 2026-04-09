#!/usr/bin/env python3
"""Run TRIBE v2 predictions from a single text, audio, or video input."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import dotenv
import numpy as np

dotenv.load_dotenv()

TEXT_SUFFIXES = {".txt"}
AUDIO_SUFFIXES = {".wav", ".mp3", ".flac", ".ogg"}
VIDEO_SUFFIXES = {".mp4", ".avi", ".mkv", ".mov", ".webm"}
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif", ".tif", ".tiff"}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Predict fMRI-like brain responses with TRIBE v2."
    )
    parser.add_argument("--input", required=True, help="Path to input file.")
    parser.add_argument(
        "--checkpoint",
        default="facebook/tribev2",
        help="Local checkpoint directory or Hugging Face repo id.",
    )
    parser.add_argument(
        "--checkpoint-name",
        default="best.ckpt",
        help="Checkpoint filename inside checkpoint directory/repo.",
    )
    parser.add_argument(
        "--cache-folder",
        default="./cache",
        help="Feature/cache directory used by TRIBE.",
    )
    parser.add_argument(
        "--device",
        default="auto",
        choices=["auto", "cpu", "cuda"],
        help="Inference device.",
    )
    parser.add_argument(
        "--out",
        default=None,
        help="Output .npy path for predictions. Defaults to <input_stem>.preds.npy.",
    )
    parser.add_argument(
        "--hf-cache-dir",
        default=None,
        help=(
            "Optional Hugging Face cache directory. If set, model files are "
            "downloaded there on first use and reused from there on later runs."
        ),
    )
    return parser.parse_args()


def _detect_modality(input_path: Path) -> str:
    suffix = input_path.suffix.lower()
    if suffix in TEXT_SUFFIXES:
        return "text"
    if suffix in AUDIO_SUFFIXES:
        return "audio"
    if suffix in VIDEO_SUFFIXES:
        return "video"
    if suffix in IMAGE_SUFFIXES:
        raise ValueError(
            "Image inputs are not supported. TRIBE v2 inference API expects text, "
            "audio, or video files."
        )
    raise ValueError(
        "Unsupported input type. Expected one of: "
        f"text={sorted(TEXT_SUFFIXES)}, "
        f"audio={sorted(AUDIO_SUFFIXES)}, "
        f"video={sorted(VIDEO_SUFFIXES)}."
    )


def _events_kwargs(modality: str, input_path: Path) -> dict[str, str]:
    path_value = str(input_path)
    if modality == "text":
        return {"text_path": path_value}
    if modality == "audio":
        return {"audio_path": path_value}
    if modality == "video":
        return {"video_path": path_value}
    raise ValueError(f"Unexpected modality: {modality}")


def _default_out_path(input_path: Path) -> Path:
    return input_path.with_name(f"{input_path.stem}.preds.npy")


def _metadata_path(preds_out: Path) -> Path:
    return preds_out.with_suffix(".json")


def _get_hf_token() -> str:
    token = os.environ.get("HUGGINGFACE_HUB_TOKEN") or os.environ.get("HF_TOKEN")
    if not token:
        raise EnvironmentError(
            "Missing Hugging Face token. Set HUGGINGFACE_HUB_TOKEN (or HF_TOKEN) "
            "before running this script."
        )
    return token


def main() -> int:
    args = _parse_args()
    input_path = Path(args.input)
    if not input_path.is_file():
        raise FileNotFoundError(f"Input file does not exist: {input_path}")

    modality = _detect_modality(input_path)
    preds_out = Path(args.out) if args.out is not None else _default_out_path(input_path)
    preds_out.parent.mkdir(parents=True, exist_ok=True)
    hf_token = _get_hf_token()
    if args.hf_cache_dir is not None:
        hf_cache_dir = Path(args.hf_cache_dir)
        hf_cache_dir.mkdir(parents=True, exist_ok=True)
        os.environ["HF_HOME"] = str(hf_cache_dir)
        os.environ["HUGGINGFACE_HUB_CACHE"] = str(hf_cache_dir)
    os.environ["HUGGINGFACE_HUB_TOKEN"] = hf_token

    # Lazy import allows --help and validation errors to run before heavy deps.
    from tribev2 import TribeModel

    model = TribeModel.from_pretrained(
        args.checkpoint,
        checkpoint_name=args.checkpoint_name,
        cache_folder=args.cache_folder,
        device=args.device,
    )

    events = model.get_events_dataframe(**_events_kwargs(modality, input_path))
    preds, segments = model.predict(events=events)

    np.save(preds_out, preds)

    metadata = {
        "input_path": str(input_path.resolve()),
        "modality": modality,
        "predictions_path": str(preds_out.resolve()),
        "predictions_shape": list(preds.shape),
        "segment_count": len(segments),
        "checkpoint": args.checkpoint,
        "checkpoint_name": args.checkpoint_name,
        "cache_folder": str(Path(args.cache_folder)),
        "hf_cache_dir": str(Path(args.hf_cache_dir)) if args.hf_cache_dir else None,
        "device": args.device,
    }
    metadata_out = _metadata_path(preds_out)
    metadata_out.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")

    print(f"Input: {metadata['input_path']}")
    print(f"Modality: {modality}")
    print(f"Predictions shape: {tuple(preds.shape)}")
    print(f"Predictions saved: {preds_out}")
    print(f"Metadata saved: {metadata_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
