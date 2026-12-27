"""Compare all three configured models from the command line."""

import argparse
import json
import time

from config import MODEL_IDS
from model import generate_response


def call_all_models(message: str) -> bool:
    success = True
    for model_name in MODEL_IDS:
        started = time.perf_counter()
        try:
            result = generate_response(model_name, message)
            print(f"\n{model_name} ({time.perf_counter() - started:.2f}s)")
            print(json.dumps(result, indent=2, ensure_ascii=False))
        except Exception as error:
            success = False
            print(f"\n{model_name} failed ({type(error).__name__}). Check configuration.")
    return success


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--message", default="My delivery is late. What can I do?")
    raise SystemExit(0 if call_all_models(parser.parse_args().message) else 1)
