import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def load(path):
    with open(path) as f:
        f.readline()  # skip "# targetCurrent=... V=..." comment line
        return [{k: float(v) for k, v in row.items()} for row in csv.DictReader(f)]

BLUE, ORANGE, GRID = "#2a78d6", "#eb6834", "#e3e2dd"

EQU_POISSON = 1
EQU_CC = 3
CC_ELECTRON = 1
CC_HOLE = 2

def node_index(r):
    return r["iLayerTh"] * 100 + r["iVertex"]

def group(rows, equType, cctype=None):
    sel = [r for r in rows if r["equType"] == equType and (cctype is None or r["cctype"] == cctype)]
    sel.sort(key=node_index)
    return sel

for step in [0, 1, 2]:
    rows = load(f"data/oscillation/rowscaled_step_{step}.csv")

    groups = {
        "potential (Poisson)": group(rows, EQU_POISSON),
        "electron density": group(rows, EQU_CC, CC_ELECTRON),
        "hole density": group(rows, EQU_CC, CC_HOLE),
    }

    fig, axes = plt.subplots(3, 2, figsize=(11, 9))
    for i, (name, g) in enumerate(groups.items()):
        x = list(range(len(g)))
        rhs = [r["rhs_rowscaled"] for r in g]
        # row-scale factor P_i = rhs_rowscaled / (-f_raw); guard against f_raw == 0
        delta_scaled = [r["delta_raw"] * (r["rhs_rowscaled"] / -r["f_raw"]) if r["f_raw"] != 0 else 0.0 for r in g]

        ax_rhs, ax_delta = axes[i]
        ax_rhs.plot(x, rhs, color=BLUE, linewidth=1.5)
        ax_rhs.set_title(f"{name}: row-scaled RHS  (P_i * (-F_i))")
        ax_rhs.set_ylabel("value")
        ax_rhs.grid(True, color=GRID, linewidth=0.8)

        ax_delta.plot(x, delta_scaled, color=ORANGE, linewidth=1.5)
        ax_delta.set_title(f"{name}: row-scaled delta  (P_i * dx_i)")
        ax_delta.grid(True, color=GRID, linewidth=0.8)

    for ax in axes[-1]:
        ax.set_xlabel("mesh node index (within layer, SnOx then PEDOT:PSS)")
    fig.suptitle(f"Newton step {step} (row-scaled view)")
    fig.tight_layout()
    fig.savefig(f"rowscaled_step_{step}.png", dpi=150)
    print(f"saved rowscaled_step_{step}.png")

    # print a few headline numbers
    for name, g in groups.items():
        rhs_max = max(abs(r["rhs_rowscaled"]) for r in g)
        delta_max = max(abs(r["delta_raw"]) for r in g)
        print(f"  {name}: max|rhs_rowscaled|={rhs_max:.3e}  max|delta_raw|={delta_max:.3e}")
