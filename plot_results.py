"""Будує рисунки курсової роботи за results.json (matplotlib).
Запуск: python plot_results.py   -> fig_*.png
"""
import json
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.family": "DejaVu Serif", "font.size": 9, "axes.grid": True,
                     "grid.alpha": 0.3, "figure.dpi": 150})
MARK = {"First": ("o", "tab:red"), "Last": ("s", "tab:orange"), "Middle": ("^", "tab:green"),
        "Random": ("v", "tab:blue"), "Median-of-3": ("D", "tab:purple")}

data = json.load(open("results.json", encoding="utf-8"))
R = data["results"]


def series(data_name, strategy, scheme, key):
    rows = sorted((r for r in R if r["data"] == data_name and r["strategy"] == strategy
                   and r["scheme"] == scheme), key=lambda r: r["n"])
    return [r["n"] for r in rows], [r[key + "_mean"] if key + "_mean" in r else r[key] for r in rows]


def panel(ax, data_name, key, ylabel, refs):
    for s, (m, c) in MARK.items():
        ns, ys = series(data_name, s, "lomuto", key)
        if ns:
            ax.plot(ns, ys, marker=m, color=c, lw=1.2, ms=4, label=s)
    ns_all = sorted({r["n"] for r in R if r["scheme"] == "lomuto"})
    if refs:
        ax.plot(ns_all, [n * math.log2(n) for n in ns_all], "k--", lw=0.9, label="$n\\log_2 n$")
        ax.plot(ns_all, [n * n / 2 for n in ns_all], "k:", lw=0.9, label="$n^2/2$")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("n")
    ax.set_ylabel(ylabel)
    ax.set_title({"Random": "Випадкові дані", "Sorted": "Відсортовані дані",
                  "Reversed": "Зворотний порядок", "NearlySorted": "Майже відсортовані"}[data_name])


def fig_pair(key, ylabel, fname, refs):
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.1), sharey=False)
    panel(axes[0], "Random", key, ylabel, refs)
    panel(axes[1], "Sorted", key, ylabel, refs)
    h, l = axes[0].get_legend_handles_labels()
    h2, l2 = axes[1].get_legend_handles_labels()
    seen = dict(zip(l, h)); seen.update(dict(zip(l2, h2)))
    fig.legend(seen.values(), seen.keys(), loc="lower center", ncol=7, fontsize=7.5, frameon=False)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(fname, dpi=200)
    plt.close(fig)


fig_pair("comparisons", "Кількість порівнянь", "fig_3_1_comparisons.png", True)
fig_pair("time_ms", "Час, мс", "fig_3_2_time.png", False)
fig_pair("depth", "Максимальна глибина рекурсії", "fig_3_3_depth.png", False)

# Рис. 3.4: розподіл частки меншої частини розбиття, Middle проти Median-of-3 на зворотних даних
m3 = data["median3_reversed"]
fig, ax = plt.subplots(figsize=(4.8, 2.9))
labels = ["%d-%d%%" % (i * 10, i * 10 + 10) for i in range(10)]
w = 0.38
for k, (s, col) in enumerate((("Middle", "tab:green"), ("Median-of-3", "tab:purple"))):
    h = m3[s]["ratio_hist"]
    tot = sum(h) or 1
    ax.bar([i + (k - 0.5) * w for i in range(10)], [100 * x / tot for x in h], w, color=col, label=s)
ax.set_xticks(range(10)); ax.set_xticklabels(labels, rotation=45, ha="right", fontsize=7)
ax.set_xlabel("Частка меншої частини від розміру підмасиву")
ax.set_ylabel("Частка розбиттів, %")
ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig("fig_3_4_ratio.png", dpi=200); plt.close(fig)

# Рис. 3.5: однакові елементи - схеми Ломуто / Хоара / тристороння (Median-of-3)
fig, ax = plt.subplots(figsize=(4.8, 2.9))
for scheme, (m, c) in (("lomuto", ("o", "tab:red")), ("hoare", ("s", "tab:blue")), ("three-way", ("^", "tab:green"))):
    ns, ys = series("Equal", "Median-of-3", scheme, "comparisons")
    ax.plot(ns, ys, marker=m, color=c, label={"lomuto": "Ломуто", "hoare": "Хоара", "three-way": "тристороння"}[scheme], lw=1.2, ms=4)
ns_all = sorted({r["n"] for r in R if r["scheme"] == "hoare"})
ax.plot(ns_all, [n * math.log2(n) for n in ns_all], "k--", lw=0.9, label="$n\\log_2 n$")
ax.plot(ns_all, [n * n / 2 for n in ns_all], "k:", lw=0.9, label="$n^2/2$")
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("n"); ax.set_ylabel("Кількість порівнянь")
ax.legend(fontsize=7.5)
fig.tight_layout(); fig.savefig("fig_3_5_equal.png", dpi=200); plt.close(fig)
print("figures saved")
