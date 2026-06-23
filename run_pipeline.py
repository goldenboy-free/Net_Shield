#!/usr/bin/env python
"""
run_pipeline.py
───────────────
Convenience script to run the full NetShield-ML pipeline in one go:
    Preprocess → Train → Evaluate

Usage:
    python run_pipeline.py
    python run_pipeline.py --skip-preprocess
    python run_pipeline.py --skip-train
"""

import argparse


def main():
    parser = argparse.ArgumentParser(description="NetShield-ML Pipeline Runner")
    parser.add_argument("--skip-preprocess", action="store_true",
                        help="Skip preprocessing (use existing processed CSVs).")
    parser.add_argument("--skip-train", action="store_true",
                        help="Skip training (use existing model artefact).")
    args = parser.parse_args()

    print("=" * 50)
    print("  NetShield-ML · Full Pipeline")
    print("=" * 50)

    if not args.skip_preprocess:
        print("\n[Step 1/3] Preprocessing ...")
        from src.preprocess import preprocess
        preprocess()
    else:
        print("\n[Step 1/3] Preprocessing skipped.")

    if not args.skip_train:
        print("\n[Step 2/3] Training ...")
        from src.train import train
        train()
    else:
        print("\n[Step 2/3] Training skipped.")

    print("\n[Step 3/3] Evaluating ...")
    from src.evaluate import evaluate
    evaluate()

    print("\n" + "=" * 50)
    print("  Pipeline complete.")
    print("=" * 50)


if __name__ == "__main__":
    main()
