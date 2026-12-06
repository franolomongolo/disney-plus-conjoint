"""Run the whole analysis and write outputs/results.xlsx + outputs/summary.md.

    python -P scripts/run_all.py                         # uses the data file in config.toml
    python -P scripts/run_all.py data/<responses>.csv    # or another export
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from conjoint.report import main  # noqa: E402

if __name__ == "__main__":
    main(*sys.argv[1:2])
