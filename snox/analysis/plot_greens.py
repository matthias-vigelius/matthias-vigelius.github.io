import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def load(path):
    with open(path) as f:
        return [{k: float(v) for k, v in row.items()} for row in csv.DictReader(f)]

BLUE, ORANGE, GRID = "#2a78d6", "#eb6834", "#e3e2dd"
EQU_POISSON, EQU_CC = 1, 3
CC_ELECTRON, CC_HOLE = 1, 2

def node_index(r):
    return r["iLayerTh"] * 100 + r["iVertex"]

def group(rows, equType, cctype=None):
    sel = [r for r in rows if r["equType"] == equType and (cctype is None or r["cctype"] == cctype)]
    sel.sort(key=node_index)
    return sel

sources = {
    "poisson_left": "Unit source: Poisson eq. at left boundary (x=0)",
    "electron_interface": "Unit source: electron-continuity eq. at SnOx/PEDOT:PSS interface",
}

for tag, title in sources.items():
    rows = load(f"data/oscillation/greens_{tag}.csv")
    groups = {
        "potential response": group(rows, EQU_POISSON),
        "electron density response": group(rows, EQU_CC, CC_ELECTRON),
        "hole density response": group(rows, EQU_CC, CC_HOLE),
    }
    fig, axes = plt.subplots(3, 1, figsize=(8, 9), sharex=False)
    for ax, (name, g) in zip(axes, groups.items()):
        x = list(range(len(g)))
        y = [r["response"] for r in g]
        ax.plot(x, y, color=BLUE, linewidth=1.5)
        ax.set_title(name)
        ax.set_ylabel("Green's function value")
        ax.grid(True, color=GRID, linewidth=0.8)
    axes[-1].set_xlabel("mesh node index (within layer, SnOx then PEDOT:PSS)")
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(f"greens_{tag}.png", dpi=150)
    print(f"saved greens_{tag}.png")
    for name, g in groups.items():
        ymax = max(abs(r["response"]) for r in g)
        print(f"  {name}: max|response|={ymax:.4e}")
