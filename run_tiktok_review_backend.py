from pathlib import Path
import importlib.util


MODULE_PATH = Path(__file__).resolve().parent / "tiktok-review-site" / "review_backend.py"
SPEC = importlib.util.spec_from_file_location("review_backend", MODULE_PATH)
module = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(module)


if __name__ == "__main__":
    module.main()
