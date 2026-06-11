# Scientific Calculator

Simple Python scientific calculator with a safe expression evaluator, a CLI REPL, and a small Tkinter GUI.


Usage
- CLI: `python cli.py`
- GUI: `python gui.py`

Features
- Arithmetic, powers (`^` or `**`), unary operators
- Math functions: `sin`, `cos`, `tan`, inverse trig, hyperbolic functions
- Modes: `DEG`, `RAD`, `GRAD` (affects trig input/output)
- Factorial (`fact(n)`), permutations (`perm`), combinations (`comb`)
- Percent (`%`), `ans` for last answer, memory store/recall
- Complex numbers (`complex(1,2)`) and `Fraction`
- Optional: matrix and dot product if `numpy` installed

Additional Features
- Matrix and linear algebra: `matrix()` helper and `solve` (uses `numpy` when available)
- Equation solvers: `quad a b c` (quadratic roots), `solve` for linear systems
- Persistence: save/load memory and history with `save`/`load` commands or GUI buttons
- Packaging: create a standalone app with `pyinstaller --onefile cli.py` or `gui.py`

Web UI
- A colorful web frontend is available in `web/index.html` with `web/style.css` and `web/app.js`.
- Open `web/index.html` in your browser to use the web calculator. It's a static client-side UI that supports modes (DEG/RAD/GRAD), history, memory, and common functions.

GitHub Pages (Live link)

If you push this repository to GitHub `main`, the site will be published automatically by the workflow at:

https://neerajrajput02511-ctrl.github.io/Scientific-calculator/

The workflow file `.github/workflows/deploy_pages.yml` copies `web/` into a Pages artifact and deploys it on every push to `main`.

Pages status: ![Pages Deploy](https://github.com/neerajrajput02511-ctrl/Scientific-calculator/actions/workflows/deploy_pages.yml/badge.svg)


Run tests

```bash
python -m unittest discover -v
```

Install optional dependencies:

```powershell
pip install -r requirements.txt
```
