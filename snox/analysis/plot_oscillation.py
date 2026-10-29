import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

frames = {
    "iter 1597 (norm(F)=1.54e-5)": "data/oscillation/iter_1597.csv",
    "iter 1600 (norm(F)=1.54e-5)": "data/oscillation/iter_1600.csv",
    "iter 1700 (norm(F)=3.35e-4)": "data/oscillation/iter_1700.csv",
    "iter 1749 (norm(F)=1.54e-5)": "data/oscillation/iter_1749.csv",
}

data = {}
for label, path in frames.items():
    arr = np.genfromtxt(path, delimiter=",", skip_header=2, names=["layer", "vertex", "x_nm", "potential", "n", "p"])
    arr["x_nm"] = arr["x_nm"] * 1e9  # raw column is in meters
    data[label] = arr

fig, axes = plt.subplots(3, 1, figsize=(8, 10), sharex=True)
styles = ["-", "--", ":", "-."]
widths = [4, 3, 2, 1]

for (label, arr), style, lw in zip(data.items(), styles, widths):
    axes[0].plot(arr["x_nm"], arr["potential"], style, label=label, linewidth=lw)
    axes[1].semilogy(arr["x_nm"], np.maximum(arr["n"], 1e-55), style, label=label, linewidth=lw)
    axes[2].semilogy(arr["x_nm"], np.maximum(arr["p"], 1e-55), style, label=label, linewidth=lw)

for ax in axes:
    ax.axvline(45, color="gray", linestyle=":", alpha=0.6)
    ax.legend(fontsize=7)
    ax.grid(alpha=0.3)
axes[0].set_ylabel("potential (V, unscaled)")
axes[1].set_ylabel("electron density n/n0\n(dimensionless, scaled)")
axes[2].set_ylabel("hole density p/n0\n(dimensionless, scaled)")
axes[2].set_xlabel("x (nm)  [SnOx: 0-45nm, PEDOT:PSS: 45-65nm]")
axes[0].set_title("State at 4 points spanning the norm(F) 'oscillation' (iters 1597-1749)\n"
                   "All four curves overlap exactly -- the physical state is frozen, not oscillating")
fig.tight_layout()
fig.savefig("oscillation_full_device.png", dpi=150)

# Zoom on the SnOx/PEDOT:PSS interface (x=45nm) where n, p blow up
fig2, axes2 = plt.subplots(2, 1, figsize=(8, 7), sharex=True)
for (label, arr), style, lw in zip(data.items(), styles, widths):
    mask = (arr["x_nm"] > 35) & (arr["x_nm"] < 55)
    axes2[0].semilogy(arr["x_nm"][mask], np.maximum(arr["n"][mask], 1e-55), style, label=label, linewidth=lw)
    axes2[1].semilogy(arr["x_nm"][mask], np.maximum(arr["p"][mask], 1e-55), style, label=label, linewidth=lw)
for ax in axes2:
    ax.axvline(45, color="gray", linestyle=":", alpha=0.6)
    ax.legend(fontsize=7)
    ax.grid(alpha=0.3)
axes2[0].set_ylabel("electron density n/n0 (scaled)")
axes2[1].set_ylabel("hole density p/n0 (scaled)")
axes2[1].set_xlabel("x (nm)")
axes2[0].set_title("Zoom at SnOx/PEDOT:PSS interface (x=45nm): n, p spike to ~1.5e15 (scaled)\n"
                    "vs. O(0.001-1) everywhere else -- a numerical blow-up, not a physical density")
fig2.tight_layout()
fig2.savefig("oscillation_interface_zoom.png", dpi=150)

print("wrote oscillation_full_device.png and oscillation_interface_zoom.png")
for label, arr in data.items():
    idx = np.where((arr["x_nm"] > 44) & (arr["x_nm"] < 46))[0]
    print(label)
    for i in idx:
        print("  layer", int(arr["layer"][i]), "vertex", int(arr["vertex"][i]), "x=", arr["x_nm"][i],
              "n=", arr["n"][i], "p=", arr["p"][i])
    print("  n,p at x=0:", arr["n"][0], arr["p"][0])
