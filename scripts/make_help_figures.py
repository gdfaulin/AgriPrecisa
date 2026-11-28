"""
Draws the figures of the Help of the "DTM and plant height" wizard (2.4.0), one set per
language, into agriprecisa/help/<lang>/. They are schematic drawings, not real data.
Needs matplotlib (only to regenerate the figures; the plugin uses the PNG files).
Usage: python scripts/make_help_figures.py
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "agriprecisa", "help")
GREEN, SOIL, BROWN, RED, GREY = "#2e7d32", "#c8b08a", "#8d5524", "#d32f2f", "#9e9e9e"

T = {
    "pt": {
        "click": "clique", "rows": "linhas de plantio (vista de cima)",
        "spacing": "14,0 m ÷ 4 entrelinhas = 3,5 m de espaçamento",
        "dsm": "MDS (topo das plantas e solo)", "dtm": "MDT (prévia)",
        "window": "janela = 1,5 × 3,5 m = 5,25 m", "height_axis": "altura (m)", "dist": "distância (m)",
        "opening": "superfície de abertura", "tol": "tolerância 0,25 m", "soil": "solo", "plant": "planta",
        "hprof": "altura = MDS − MDT", "thr": "altura mínima 0,30 m", "weed": "mato 0,20 m: fica como solo",
        "mask1": "máscara = 1 (planta)", "mask0": "máscara = 0 (solo)",
    },
    "en": {
        "click": "click", "rows": "crop rows (top view)",
        "spacing": "14.0 m ÷ 4 inter-rows = 3.5 m row spacing",
        "dsm": "DSM (plant tops and soil)", "dtm": "DTM (preview)",
        "window": "window = 1.5 × 3.5 m = 5.25 m", "height_axis": "height (m)", "dist": "distance (m)",
        "opening": "opening surface", "tol": "tolerance 0.25 m", "soil": "soil", "plant": "plant",
        "hprof": "height = DSM − DTM", "thr": "minimum height 0.30 m", "weed": "weed 0.20 m: stays soil",
        "mask1": "mask = 1 (plant)", "mask0": "mask = 0 (soil)",
    },
    "es": {
        "click": "clic", "rows": "líneas de cultivo (vista superior)",
        "spacing": "14,0 m ÷ 4 entrelíneas = 3,5 m de espaciamiento",
        "dsm": "MDS (copas y suelo)", "dtm": "MDT (vista previa)",
        "window": "ventana = 1,5 × 3,5 m = 5,25 m", "height_axis": "altura (m)", "dist": "distancia (m)",
        "opening": "superficie de apertura", "tol": "tolerancia 0,25 m", "soil": "suelo", "plant": "planta",
        "hprof": "altura = MDS − MDT", "thr": "altura mínima 0,30 m", "weed": "maleza 0,20 m: queda como suelo",
        "mask1": "máscara = 1 (planta)", "mask0": "máscara = 0 (suelo)",
    },
}

SPACING = 3.5
X = np.linspace(0, 17.5, 1400)
TERRAIN = 600 + 0.06 * X + 0.15 * np.sin(X / 4.0)


def crowns(x, height=2.2, half_width=1.0):
    """Plant height of rows centred at 1.75 + k * 3.5 m (parabolic crowns)."""
    d = np.abs(((x - 1.75 + SPACING / 2) % SPACING) - SPACING / 2)
    return np.where(d < half_width, height * np.sqrt(np.clip(1 - (d / half_width) ** 2, 0, 1)), 0.0)


def save(fig, lang, name):
    folder = os.path.join(OUT, lang)
    os.makedirs(folder, exist_ok=True)
    fig.savefig(os.path.join(folder, name), dpi=100)
    plt.close(fig)


def fig_spacing(t, lang):
    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    for k in range(6):
        ax.add_patch(plt.Rectangle((0.6 + k * SPACING - 0.6, 0), 1.2, 6, color=GREEN, alpha=0.75))
    ax.set_facecolor(SOIL)
    a, b = (0.6, 3.0), (0.6 + 4 * SPACING, 3.0)
    ax.plot([a[0], b[0]], [a[1], b[1]], color=RED, lw=2)
    ax.plot(*zip(a, b), "o", color=RED, ms=7)
    ax.annotate(t["click"] + " 1", a, (a[0] + 0.3, 4.9), color="white", fontsize=9,
                arrowprops=dict(arrowstyle="->", color="white"))
    ax.annotate(t["click"] + " 2", b, (b[0] - 2.4, 4.9), color="white", fontsize=9,
                arrowprops=dict(arrowstyle="->", color="white"))
    ax.text(7.6, 1.0, t["spacing"], ha="center", fontsize=10, color="black",
            bbox=dict(fc="white", ec="none", alpha=0.85))
    ax.set_xlim(-0.6, 18.4)
    ax.set_ylim(0, 6)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(t["rows"], fontsize=10)
    fig.tight_layout()
    save(fig, lang, "mdt_fig_spacing.png")


def fig_window(t, lang):
    dsm = TERRAIN + crowns(X)
    fig, ax = plt.subplots(figsize=(6.2, 2.8))
    ax.fill_between(X, TERRAIN - 1, TERRAIN, color=SOIL)
    ax.plot(X, dsm, color=GREEN, lw=2, label=t["dsm"])
    ax.plot(X, TERRAIN, color=BROWN, lw=2, ls="--", label=t["dtm"])
    w0, w1 = 6.3, 6.3 + 1.5 * SPACING
    y = 603.6
    ax.annotate("", (w0, y), (w1, y), arrowprops=dict(arrowstyle="<->", color=RED, lw=1.5))
    ax.axvline(w0, color=RED, lw=0.8, ls=":")
    ax.axvline(w1, color=RED, lw=0.8, ls=":")
    ax.text((w0 + w1) / 2, y + 0.15, t["window"], ha="center", color=RED, fontsize=9)
    ax.set_ylim(599.6, 604.3)
    ax.set_xlabel(t["dist"], fontsize=9)
    ax.set_ylabel(t["height_axis"], fontsize=9)
    ax.legend(loc="lower right", fontsize=8)
    ax.tick_params(labelsize=8)
    fig.tight_layout()
    save(fig, lang, "mdt_fig_window.png")


def fig_tolerance(t, lang):
    rng = np.random.default_rng(3)
    x = np.linspace(0, 7, 90)
    opening = 600 + 0.05 * x
    soil = opening + np.abs(rng.normal(0, 0.09, x.size))
    plant = (np.abs(((x - 1.75 + SPACING / 2) % SPACING) - SPACING / 2) < 0.8)
    z = np.where(plant, opening + 0.6 + rng.uniform(0, 1.2, x.size), soil)
    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    ax.fill_between(x, opening, opening + 0.25, color=SOIL, alpha=0.6, label=t["tol"])
    ax.plot(x, opening, color=BROWN, lw=1.5, label=t["opening"])
    is_soil = z <= opening + 0.25
    ax.plot(x[is_soil], z[is_soil], "o", color=BROWN, ms=4, label=t["soil"])
    ax.plot(x[~is_soil], z[~is_soil], "^", color=GREEN, ms=5, label=t["plant"])
    ax.set_xlabel(t["dist"], fontsize=9)
    ax.set_ylabel(t["height_axis"], fontsize=9)
    ax.tick_params(labelsize=8)
    ax.legend(loc="upper left", fontsize=8, ncol=2)
    ax.set_ylim(599.8, 602.4)
    fig.tight_layout()
    save(fig, lang, "mdt_fig_tolerance.png")


def fig_height(t, lang):
    h = crowns(X)
    weed = 10.5
    h = h + np.where(np.abs(X - weed) < 0.25, 0.2 * (1 - ((X - weed) / 0.25) ** 2), 0.0)
    thr = 0.30
    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    ax.fill_between(X, 0, h, where=h >= thr, color=GREEN, alpha=0.7, label=t["mask1"])
    ax.fill_between(X, 0, h, where=h < thr, color=GREY, alpha=0.7, label=t["mask0"])
    ax.plot(X, h, color="black", lw=1, label=t["hprof"])
    ax.axhline(thr, color=RED, lw=1.5, ls="--", label=t["thr"])
    ax.annotate(t["weed"], (weed, 0.2), (weed, 1.3), fontsize=9, ha="center",
                arrowprops=dict(arrowstyle="->"), bbox=dict(fc="white", ec=GREY, alpha=0.95))
    ax.set_xlabel(t["dist"], fontsize=9)
    ax.set_ylabel(t["height_axis"], fontsize=9)
    ax.tick_params(labelsize=8)
    ax.set_ylim(0, 3.0)
    ax.legend(loc="upper center", fontsize=7, ncol=4)
    fig.tight_layout()
    save(fig, lang, "mdt_fig_height.png")


if __name__ == "__main__":
    for lang, texts in T.items():
        for draw in (fig_spacing, fig_window, fig_tolerance, fig_height):
            draw(texts, lang)
    print("Figures written to", OUT)
