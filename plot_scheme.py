"""Рис. 2.1: схема алгоритму сортування з підмінною стратегією вибору опорного елемента."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon

plt.rcParams.update({"font.family": "DejaVu Serif", "font.size": 8.5})
fig, ax = plt.subplots(figsize=(6.2, 6.6))
ax.set_xlim(0, 10); ax.set_ylim(0, 13.2); ax.axis("off")


def box(x, y, w, h, text, rounded=True):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=%s" % (0.35 if rounded else 0.0),
                                fc="white", ec="black", lw=1))
    ax.text(x, y, text, ha="center", va="center")


def diamond(x, y, w, h, text):
    ax.add_patch(Polygon([(x, y + h / 2), (x + w / 2, y), (x, y - h / 2), (x - w / 2, y)], fc="white", ec="black", lw=1))
    ax.text(x, y, text, ha="center", va="center")


def arrow(x1, y1, x2, y2, label=None, lx=0.15, ly=0.1):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", lw=1))
    if label:
        ax.text((x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly, label, fontsize=8)


X = 4.3
box(X, 12.6, 3.0, 0.8, "Початок")
box(X, 11.2, 5.0, 0.95, "Стек = [(0, n − 1, 1)]\nmax_depth = 0")
diamond(X, 9.7, 3.4, 1.4, "Стек порожній?")
box(X, 8.0, 5.0, 0.95, "Взяти з вершини (lo, hi, d)")
diamond(X, 6.5, 3.4, 1.4, "lo ≥ hi?")
box(X, 4.9, 5.4, 0.95, "p = choose(a, lo, hi)  –  стратегія\nвибору опорного елемента")
box(X, 3.6, 5.4, 0.95, "Розбиття (Ломуто / Хоара / тристороннє),\nоновлення лічильників і max_depth")
box(X, 2.3, 5.4, 0.95, "Покласти у стек ліву та праву частини\n(у режимі optimized – меншу з глибиною d + 1)")
box(8.7, 9.7, 2.2, 1.0, "Повернути\nмасив і Stats")
arrow(X, 12.2, X, 11.7)
arrow(X, 10.7, X, 10.4)
arrow(X, 9.0, X, 8.5, "ні", 0.15, 0.0)
arrow(X + 1.7, 9.7, 7.6, 9.7, "так", 0.0, 0.15)
arrow(X, 7.5, X, 7.2)
arrow(X, 5.8, X, 5.4, "ні", 0.15, 0.0)
arrow(X, 4.4, X, 4.1)
arrow(X, 3.1, X, 2.8)
# цикл: з нижнього блоку на перевірку стека
ax.plot([X - 2.7, X - 3.3, X - 3.3, X - 1.7], [2.3, 2.3, 9.7, 9.7], color="black", lw=1)
ax.annotate("", xy=(X - 1.7, 9.7), xytext=(X - 2.0, 9.7), arrowprops=dict(arrowstyle="->", lw=1))
# так для lo>=hi - повернення до перевірки стека
ax.plot([X - 1.7, X - 2.4, X - 2.4], [6.5, 6.5, 9.7], color="black", lw=1)
ax.text(X - 2.0, 6.65, "так", fontsize=8)
fig.tight_layout()
fig.savefig("fig_2_1_scheme.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
