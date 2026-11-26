"""Generate the example PGF plots used for the subfigure example (Results chapter).

Usage (from the repository root):
    python plots/make_example_plots.py

Requires matplotlib and a LaTeX installation (matplotlib uses LaTeX to
measure text when exporting PGF).
"""

from pathlib import Path

import matplotlib

matplotlib.use("pgf")  # set backend BEFORE importing pyplot
import matplotlib.pyplot as plt
import numpy as np

OUT_DIR = Path(__file__).resolve().parent

# Let LaTeX typeset all text with the document's fonts.
plt.rcParams.update(
    {
        "pgf.texsystem": "pdflatex",
        "pgf.rcfonts": False,
        "font.family": "serif",
        "font.size": 9,
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)

FIGSIZE = (3.0, 2.3)  # inches; two plots side by side fit the text width
BLUE = (0, 0.3457, 0.6543)  # rwthblue0 from main.tex
CYAN = (0, 0.69411, 0.6745)  # fhcyan from main.tex

# --- (a) training and validation loss ----------------------------------------
rng = np.random.default_rng(42)
epochs = np.arange(1, 21)
train = 1.6 * np.exp(-epochs / 5) + 0.15 + rng.normal(0, 0.015, epochs.size)
val = 1.5 * np.exp(-epochs / 6) + 0.30 + rng.normal(0, 0.02, epochs.size)

fig, ax = plt.subplots(figsize=FIGSIZE)
ax.plot(epochs, train, color=BLUE, label="Training")
ax.plot(epochs, val, color=CYAN, linestyle="--", label="Validation")
ax.set_xlabel("Epoch")
ax.set_ylabel("Loss")
ax.set_xticks([1, 5, 10, 15, 20])
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(OUT_DIR / "example_loss.pgf")
plt.close(fig)

# --- (b) F1 score per class ---------------------------------------------------
classes = ["A", "B", "C", "D"]
baseline = [0.71, 0.68, 0.77, 0.72]
proposed = [0.86, 0.84, 0.90, 0.88]
x = np.arange(len(classes))
width = 0.38

fig, ax = plt.subplots(figsize=FIGSIZE)
ax.bar(x - width / 2, baseline, width, color=CYAN, label="Baseline")
ax.bar(x + width / 2, proposed, width, color=BLUE, label="Proposed")
ax.set_xticks(x, classes)
ax.set_xlabel("Class")
ax.set_ylabel("F1 score")
ax.set_ylim(0, 1.2)
ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
ax.legend(frameon=False, loc="upper center", ncols=2)
fig.tight_layout()
fig.savefig(OUT_DIR / "example_f1.pgf")
plt.close(fig)
