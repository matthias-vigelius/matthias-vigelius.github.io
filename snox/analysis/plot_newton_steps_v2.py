import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors

def load(path):
    with open(path) as f:
        return [{k: float(v) for k, v in row.items()} for row in csv.DictReader(f)]

BLUE, ORANGE, GRID = "#2a78d6", "#eb6834", "#e3e2dd"

# --- Gummel -> Newton handoff (sane state) ---
rows = load("data/newton_steps_v2/gummel_handoff.csv")
x = [r["x_nm"] for r in rows]
psi = [r["potential"] for r in rows]
n = [r["n"] for r in rows]
p = [r["p"] for r in rows]
interface_x = max(r["x_nm"] for r in rows if r["layer"] == 0)

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7, 7), sharex=True)
ax1.plot(x, psi, color=BLUE, linewidth=2)
ax1.axvline(interface_x, color="#52514e", linewidth=1, linestyle="--")
ax1.set_ylabel("potential (V)")
ax1.set_title("Potential at Gummel -> Newton handoff (V=-2.369 bias point)")
ax1.grid(True, color=GRID, linewidth=0.8)

ax2.plot(x, n, color=BLUE, linewidth=2, label="electrons (n)")
ax2.plot(x, p, color=ORANGE, linewidth=2, label="holes (p)")
ax2.axvline(interface_x, color="#52514e", linewidth=1, linestyle="--")
ax2.set_yscale("log")
ax2.set_xlabel("position (nm)")
ax2.set_ylabel("density (scaled, dimensionless)")
ax2.set_title("Carrier densities at Gummel -> Newton handoff")
ax2.legend(frameon=False)
ax2.grid(True, color=GRID, linewidth=0.8)
fig.tight_layout()
fig.savefig("newton_steps_v2_handoff.png", dpi=150)

# --- First 6 Newton steps ---
NSTEPS = 6
steps = [load(f"data/newton_steps_v2/newton_step_{i}.csv") for i in range(NSTEPS)]
ramp = [mcolors.to_hex(c) for c in
        [mcolors.LinearSegmentedColormap.from_list("seq", ["#b7d4f4", "#0b3d7a"])(i / (NSTEPS - 1))
         for i in range(NSTEPS)]]

fig2, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(7.5, 11), sharex=True)
for i, rows in enumerate(steps):
    x = [r["x_nm"] for r in rows]
    ax1.plot(x, [r["potential"] for r in rows], color=ramp[i], linewidth=2, label=f"step {i+1}")
ax1.axvline(interface_x, color="#52514e", linewidth=1, linestyle="--")
ax1.set_ylabel("potential (V)")
ax1.set_title("Potential -- first Newton steps after handoff (jn_tilde fix in place)")
ax1.legend(frameon=False, ncol=3, fontsize=9)
ax1.grid(True, color=GRID, linewidth=0.8)

for i, rows in enumerate(steps):
    x = [r["x_nm"] for r in rows]
    ax2.plot(x, [max(r["n"], 1e-30) for r in rows], color=ramp[i], linewidth=2)
ax2.axvline(interface_x, color="#52514e", linewidth=1, linestyle="--")
ax2.set_yscale("log")
ax2.set_ylabel("electron density n (log, scaled)")
ax2.set_title("Electron density -- first Newton steps after handoff")
ax2.grid(True, color=GRID, linewidth=0.8)

for i, rows in enumerate(steps):
    x = [r["x_nm"] for r in rows]
    ax3.plot(x, [max(r["p"], 1e-30) for r in rows], color=ramp[i], linewidth=2)
ax3.axvline(interface_x, color="#52514e", linewidth=1, linestyle="--")
ax3.set_yscale("log")
ax3.set_xlabel("position (nm)")
ax3.set_ylabel("hole density p (log, scaled)")
ax3.set_title("Hole density -- first Newton steps after handoff")
ax3.grid(True, color=GRID, linewidth=0.8)
fig2.tight_layout()
fig2.savefig("newton_steps_v2_firststeps.png", dpi=150)

print("saved newton_steps_v2_handoff.png and newton_steps_v2_firststeps.png")
print("interface_x =", interface_x)
for i, rows in enumerate(steps):
    niface = max(r["n"] for r in rows if r["layer"] == 0)
    psi0 = next(r["potential"] for r in rows if r["layer"] == 0 and r["vertex"] == 0)
    print(f"step {i+1}: psi(x=0)={psi0:.3f} V, n_interface={niface:.4e}")
