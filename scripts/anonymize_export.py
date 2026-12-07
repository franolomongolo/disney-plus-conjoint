"""Turn a raw Google Forms export into the anonymised file the analysis reads.

    python -P scripts/anonymize_export.py data/raw/<date>_responses-raw.csv data/<date>_responses.csv

Drops the timestamp column (whatever language the form exports it in) and any column that holds e-mail
addresses. Then point `[data] responses` in config.toml to the new file and rerun scripts/run_all.py.
Raw exports live in data/raw/, which git ignores: never commit them.
"""
import sys

import pandas as pd

TIMESTAMP_NAMES = {"timestamp", "marca temporal", "horodateur", "zeitstempel"}


def main(src, dst):
    raw = pd.read_csv(src, dtype=str)
    drop = [c for c in raw.columns if c.strip().lower() in TIMESTAMP_NAMES]
    drop += [c for c in raw.columns if c not in drop and raw[c].str.contains(r"@[\w-]+\.\w", na=False).any()]
    out = raw.drop(columns=drop)
    out.to_csv(dst, index=False)
    print(f"{len(out)} responses, {out.shape[1]} columns -> {dst}  (dropped: {drop or 'nothing'})")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
