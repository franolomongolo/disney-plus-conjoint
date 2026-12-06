"""Run every notebook top to bottom and save its outputs (tables, prints, charts) inside the .ipynb,
so GitHub shows the results without anyone having to run anything.

    python -P scripts/execute_notebooks.py                 # all notebooks
    python -P scripts/execute_notebooks.py 02_ad_tier      # only the ones whose name contains this

A lightweight stand-in for `jupyter nbconvert --execute` that needs no Jupyter install.
Cells run in order in one namespace, with the notebooks/ folder as working directory.
"""
import ast
import base64
import contextlib
import io
import json
import os
import sys
import traceback
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

NB_DIR = Path(__file__).resolve().parents[1] / "notebooks"


def rich(value):
    data = {"text/plain": [repr(value)]}
    if hasattr(value, "_repr_html_"):
        html = value._repr_html_()
        if html:
            data["text/html"] = [html]
    return data


def run_cell(code, ns, count):
    outputs, buf = [], io.StringIO()
    tree = ast.parse(code)
    last = tree.body.pop() if tree.body and isinstance(tree.body[-1], ast.Expr) else None
    with contextlib.redirect_stdout(buf):
        exec(compile(tree, "<cell>", "exec"), ns)
        value = eval(compile(ast.Expression(last.value), "<cell>", "eval"), ns) if last else None
    if buf.getvalue():
        outputs.append({"name": "stdout", "output_type": "stream", "text": buf.getvalue().splitlines(True)})
    for num in plt.get_fignums():
        png = io.BytesIO()
        plt.figure(num).savefig(png, format="png", dpi=150, bbox_inches="tight")
        outputs.append({"output_type": "display_data", "metadata": {},
                        "data": {"image/png": base64.b64encode(png.getvalue()).decode(), "text/plain": ["<Figure>"]}})
    plt.close("all")
    if value is not None and last is not None:
        outputs.append({"output_type": "execute_result", "execution_count": count, "metadata": {}, "data": rich(value)})
    return outputs


def execute(path):
    nb = json.loads(path.read_text(encoding="utf-8"))
    ns, count = {"__name__": "__main__"}, 0
    cwd = os.getcwd()
    os.chdir(path.parent)
    try:
        for cell in nb["cells"]:
            if cell["cell_type"] != "code":
                continue
            count += 1
            code = "".join(cell["source"])
            try:
                cell["outputs"] = run_cell(code, ns, count)
            except Exception:
                cell["outputs"] = [{"output_type": "error", "ename": "Error", "evalue": "see traceback",
                                    "traceback": traceback.format_exc().splitlines()}]
                raise
            finally:
                cell["execution_count"] = count
    finally:
        os.chdir(cwd)
        path.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    pattern = sys.argv[1] if len(sys.argv) > 1 else ""
    for nb_path in sorted(NB_DIR.glob("*.ipynb")):
        if pattern in nb_path.stem:
            print("running", nb_path.name, flush=True)
            execute(nb_path)
    print("done")
