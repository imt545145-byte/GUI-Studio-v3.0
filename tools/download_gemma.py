"""Download Gemma 4 12B weights from Kaggle for local inference or fine-tuning.

This downloads weights only. GUI Studio uses an OpenAI-compatible Gemma endpoint;
run a supported inference server after downloading and set NOVA_GEMMA_API_BASE.
"""
from pathlib import Path
import argparse
import os

MODEL_ID = "google/gemma-4/transformers/gemma-4-12b"


def main():
    parser = argparse.ArgumentParser(description="Download Gemma 4 12B from Kaggle")
    parser.add_argument("--output", default="", help="Optional destination directory")
    args = parser.parse_args()
    try:
        import kagglehub
    except ImportError as exc:
        raise SystemExit("ثبت kagglehub أولاً: python -m pip install kagglehub") from exc

    path = Path(kagglehub.model_download(MODEL_ID))
    if args.output:
        destination = Path(args.output).expanduser().resolve()
        destination.mkdir(parents=True, exist_ok=True)
        print(f"Kaggle cache path: {path}")
        print(f"Copy or link the model files into: {destination}")
    print(f"Path to model files: {path}")
    print("Next: start a Gemma-compatible inference server and set NOVA_GEMMA_API_BASE.")
    print("The GUI Studio app does not load raw Transformers weights directly.")


if __name__ == "__main__":
    main()
