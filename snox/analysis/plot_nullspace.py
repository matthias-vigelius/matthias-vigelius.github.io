import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def load(path, skip=0):
    with open(path) as f:
        for _ in range(skip):
            f.readline()
        return [{k: float(v) for k, v in row.items()} for row in csv.DictReader(f)]

BLUE, ORANGE, GRID = "#2a78d6", "#eb6834", "#e3e2dd"
EQU_POISSON, EQU_CC = 1, 3
CC_ELECTRON, CC_HOLE = 1, 2

sv = load("data/oscillation/singular_values.csv")
sv_sorted = sorted(sv, key=lambda r: r["index"])
vals = [r["singular_value"] for r in sv_sorted]

fig, ax = plt.subplots(figsize=(7, 4.5))
ax.semilogy(range(len(vals)), sorted(vals), color=BLUE, linewidth=1.5, marker=".", markersize=3)
ax.set_xlabel("singular value rank (sorted ascending)")
ax.set_ylabel("singular value (log scale)")
ax.set_title("Row-scaled Jacobian singular value spectrum\n(first coupled Newton step)")
ax.grid(True, color=GRID, linewidth=0.8, which="both")
fig.tight_layout()
fig.savefig("singular_value_spectrum.png", dpi=150)
vals_sorted = sorted(vals)
print("smallest 5:", vals_sorted[:5])
print(f"ratio sv[1]/sv[0] = {vals_sorted[1]/vals_sorted[0]:.3e}")

def node_index(r):
    return r["iLayerTh"] * 100 + r["iVertex"]

def group(rows, equType, cctype=None):
    sel = [r for r in rows if r["equType"] == equType and (cctype is None or r["cctype"] == cctype)]
    sel.sort(key=node_index)
    return sel

rows = load("data/oscillation/nullvec_0.csv", skip=1)
groups = {
    "potential component": group(rows, EQU_POISSON),
    "electron density component": group(rows, EQU_CC, CC_ELECTRON),
    "hole density component": group(rows, EQU_CC, CC_HOLE),
}
fig2, axes = plt.subplots(3, 1, figsize=(8, 9))
for ax, (name, g) in zip(axes, groups.items()):
    x = list(range(len(g)))
    y = [r["component"] for r in g]
    ax.plot(x, y, color=ORANGE, linewidth=1.5)
    ax.set_title(name)
    ax.set_ylabel("null-vector component")
    ax.grid(True, color=GRID, linewidth=0.8)
axes[-1].set_xlabel("mesh node index (within layer, SnOx then PEDOT:PSS)")
fig2.suptitle("Near-null right singular vector (smallest singular value, ~9e-16)")
fig2.tight_layout()
fig2.savefig("nullvector_0.png", dpi=150)
print("saved singular_value_spectrum.png and nullvector_0.png")
