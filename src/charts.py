"""Generate all chart and formula images for the inventory lecture deck."""
import os
from math import sqrt

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
from scipy.stats import norm

OUT = os.path.join(os.path.dirname(__file__), "..", "build", "img")
os.makedirs(OUT, exist_ok=True)

for f in ["Regular", "Bold", "Italic", "BoldItalic"]:
    p = f"/opt/libreoffice26.2/share/fonts/truetype/Carlito-{f}.ttf"
    if os.path.exists(p):
        font_manager.fontManager.addfont(p)

NAVY = "#0B2545"; INK = "#1E293B"; SLATE = "#475569"; MUTED = "#94A3B8"
LINE = "#E2E8F0"; TEAL = "#0E7C86"; AMBER = "#D97706"; RED = "#B91C1C"
TEAL_L = "#9FD3D6"; GREY = "#CBD5E1"

plt.rcParams.update({
    "font.family": "Carlito", "font.size": 15, "axes.edgecolor": MUTED,
    "axes.labelcolor": INK, "xtick.color": SLATE, "ytick.color": SLATE,
    "axes.spines.top": False, "axes.spines.right": False, "axes.titleweight": "bold",
    "axes.titlesize": 17, "axes.titlecolor": NAVY, "legend.frameon": False,
    "mathtext.fontset": "stixsans", "savefig.dpi": 220,
})


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- ABC Pareto
def pareto():
    n = 30
    k = np.arange(1, n + 1)
    v = 1 / k ** 1.4
    v = v / v.sum() * 100
    cum = np.cumsum(v)
    cls = np.where(cum <= 80.5, "A", np.where(cum <= 95.5, "B", "C"))
    col = {"A": TEAL, "B": AMBER, "C": GREY}
    fig, ax = plt.subplots(figsize=(8.2, 4.9))
    ax.bar(k, v, color=[col[c] for c in cls], width=0.8)
    ax.set_xlabel("SKUs ranked by annual usage value (1 = highest)")
    ax.set_ylabel("Share of annual usage value (%)")
    ax.set_xlim(0.3, n + 0.7)
    ax2 = ax.twinx()
    ax2.plot(k, cum, color=NAVY, lw=2.2, marker="o", ms=3.5)
    ax2.set_ylim(0, 105)
    ax2.set_ylabel("Cumulative share (%)", color=NAVY)
    ax2.spines["right"].set_visible(True)
    for y in (80, 95):
        ax2.axhline(y, color=SLATE, ls=":", lw=1)
        ax2.text(n + 0.6, y + 1.2, f"{y}%", ha="right", color=SLATE, fontsize=12)
    stats = {}
    for c in "ABC":
        m = cls == c
        stats[c] = (m.sum(), m.sum() / n * 100, v[m].sum())
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=col[c], label=f"{c}: {stats[c][0]} SKUs ({stats[c][1]:.0f}%) → {stats[c][2]:.0f}% of value") for c in "ABC"],
              loc="center right", bbox_to_anchor=(1.0, 0.5), fontsize=13)
    ax.set_title("Illustrative ABC Pareto: 30 SKUs", loc="left")
    save(fig, "pareto.png")
    return stats


# ---------------------------------------------------------- Cost trade-off
def tradeoff():
    x = np.linspace(2, 60, 300)
    hold = 1.0 * x
    short = 900 / (x + 6)
    total = hold + short
    i = total.argmin()
    fig, ax = plt.subplots(figsize=(7.6, 4.8))
    ax.plot(x, hold, color=TEAL, lw=2.5, label="Holding / carrying cost")
    ax.plot(x, short, color=RED, lw=2.5, label="Shortage, expediting & lost-sales cost")
    ax.plot(x, total, color=NAVY, lw=3.2, label="Total relevant cost")
    ax.scatter([x[i]], [total[i]], color=AMBER, s=90, zorder=5)
    ax.annotate("System optimum", (x[i], total[i]), (x[i] + 7, total[i] + 30),
                color=AMBER, fontsize=14, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=AMBER))
    ax.axvspan(2, 12, color=RED, alpha=0.06)
    ax.axvspan(45, 60, color=TEAL, alpha=0.07)
    ax.text(3, 135, "“Cut inventory”\nservice collapses", color=RED, fontsize=12.5)
    ax.text(46, 100, "“Never stock out”\ncash tied up", color=TEAL, fontsize=12.5)
    ax.set_xlabel("Inventory investment (days of supply)")
    ax.set_ylabel("Annual cost (index)")
    ax.set_yticks([])
    ax.set_ylim(0, 150)
    ax.legend(loc="upper center", fontsize=12.5, ncol=1, bbox_to_anchor=(0.6, 1.0))
    ax.set_title("Stylised trade-off (not to scale)", loc="left")
    save(fig, "tradeoff.png")


# ------------------------------------------------------------------ EOQ curve
def eoq_curve():
    D, S, H = 24000, 150, 20
    q = np.linspace(150, 1500, 400)
    o = D / q * S; h = q / 2 * H; t = o + h
    fig, ax = plt.subplots(figsize=(8.4, 4.9))
    ax.axvspan(480, 720, color=AMBER, alpha=0.10)
    ax.plot(q, o / 1000, color=RED, lw=2.4, label="Annual ordering cost  (D/Q)·S")
    ax.plot(q, h / 1000, color=TEAL, lw=2.4, label="Annual holding cost  (Q/2)·H")
    ax.plot(q, t / 1000, color=NAVY, lw=3.2, label="Total relevant cost")
    ax.axvline(600, color=SLATE, ls="--", lw=1.2)
    ax.scatter([600], [12], color=AMBER, s=90, zorder=5)
    ax.annotate("EOQ = 600 units\nTRC = \\$12,000", (600, 12), (270, 19.5),
                fontsize=14, fontweight="bold", color=NAVY,
                arrowprops=dict(arrowstyle="->", color=NAVY))
    ax.annotate("At EOQ, ordering = holding\n= \\$6,000 each", (600, 6), (690, 0.7),
                fontsize=12.5, color=SLATE, arrowprops=dict(arrowstyle="->", color=SLATE))
    ax.text(600, 27.3, "±20% band: cost ≤ +2.5%", ha="center", color=AMBER, fontsize=12.5, fontweight="bold")
    ax.set_xlim(150, 1500); ax.set_ylim(0, 28.5)
    ax.set_xlabel("Order quantity Q (units per order)")
    ax.set_ylabel("Annual cost ($ thousands)")
    ax.legend(loc="upper right", fontsize=12.5, bbox_to_anchor=(1.0, 0.93))
    ax.set_title("Illustrative data: D = 24,000 units/yr, S = \\$150/order, H = \\$20/unit/yr", loc="left", fontsize=14)
    save(fig, "eoq.png")


# --------------------------------------------------------------- Sawtooth
def sawtooth():
    rng = np.random.default_rng(7)
    Q, L, ROP, SS = 600, 5, 474, 74
    days = 26
    on_hand = [SS + Q]
    ip = [SS + Q]
    pipeline = []  # (arrival_day, qty)
    orders = []; arrivals = []
    demand = np.clip(rng.normal(80, 20, days * 10), 30, 140)
    t_series = [0.0]
    oh = SS + Q; pos = SS + Q
    steps = 10
    for step in range(days * steps):
        t = (step + 1) / steps
        dmd = demand[step] / steps
        oh -= dmd; pos -= dmd
        # arrivals
        for a in list(pipeline):
            if t >= a[0] - 1e-9:
                oh += a[1]; pipeline.remove(a); arrivals.append(t)
                t_series.append(t); on_hand.append(oh - a[1]); ip.append(pos)
        if pos <= ROP:
            pipeline.append((t + L, Q)); orders.append(t)
            t_series.append(t); on_hand.append(oh); ip.append(pos)
            pos += Q
        t_series.append(t); on_hand.append(oh); ip.append(pos)
    t_series = np.array(t_series); on_hand = np.array(on_hand); ip = np.array(ip)
    fig, ax = plt.subplots(figsize=(10.6, 4.5))
    ax.fill_between([0, days], 0, SS, color=TEAL, alpha=0.12)
    ax.plot(t_series, ip, color=AMBER, lw=1.6, ls="--", label="Inventory position (on-hand + on-order)")
    ax.plot(t_series, on_hand, color=NAVY, lw=2.4, label="On-hand inventory")
    ax.axhline(ROP, color=RED, lw=1.4, ls="-.")
    ax.text(days - 0.15, ROP - 50, "ROP = 474", ha="right", color=RED, fontsize=13, fontweight="bold")
    ax.text(days - 0.2, SS - 45, "Safety stock = 74", ha="right", color=TEAL, fontsize=13, fontweight="bold")
    o, a = orders[1], arrivals[1]
    ax.scatter([o], [ROP], color=RED, zorder=6, s=45)
    ax.annotate("Order placed when inventory\nposition hits the reorder point", (o, ROP), (o - 7.5, 1170), fontsize=12.5,
                color=RED, arrowprops=dict(arrowstyle="->", color=RED))
    ax.annotate("", (a, -35), (o, -35), arrowprops=dict(arrowstyle="<->", color=SLATE, lw=1.3))
    ax.text((o + a) / 2, -62, "Lead time L = 5 days", ha="center", va="top", fontsize=12.5, color=SLATE)
    ax.annotate("Replenishment arrives (+Q = 600)", (a, 420), (a + 0.6, 1170), fontsize=12.5,
                color=NAVY, arrowprops=dict(arrowstyle="->", color=NAVY))
    ax.annotate("", (o, ROP - 4), (o, SS + 4), arrowprops=dict(arrowstyle="<->", color=TEAL, lw=1.4))
    ax.text(o + 0.25, 175, "d × L = 400", ha="left", va="center", fontsize=12.5, color=TEAL, fontweight="bold")
    ax.set_xlim(0, days); ax.set_ylim(-130, 1300)
    ax.set_yticks([0, 200, 400, 600, 800, 1000, 1200])
    ax.set_xlabel("Operating days"); ax.set_ylabel("Units")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2, fontsize=12.5)
    ax.set_title("Illustrative simulation: mean d = 80/day, σd = 20/day, Q = 600, L = 5 days, 95% CSL", loc="left", fontsize=14)
    save(fig, "sawtooth.png")
    return orders, arrivals


# ------------------------------------------------------ Service vs SS curve
def service_curve():
    sdl = 20 * sqrt(5)
    c = np.linspace(0.80, 0.999, 400)
    ss = norm.ppf(c) * sdl
    fig, ax = plt.subplots(figsize=(8.0, 4.9))
    ax.plot(c * 100, ss, color=NAVY, lw=3)
    ax.fill_between(c * 100, 0, ss, color=TEAL, alpha=0.08)
    pts = [(0.90, "90%"), (0.95, "95%"), (0.99, "99%"), (0.999, "99.9%")]
    for p, lab in pts:
        s = norm.ppf(p) * sdl
        ax.scatter([p * 100], [s], color=AMBER, s=70, zorder=5)
        ax.text(p * 100 - 0.25, s + 6, f"{lab}: {s:.0f} units\n(\\${s*20:,.0f}/yr)", ha="right", fontsize=12.5, color=INK)
    ax.annotate("", (99, 104), (95, 73.6), arrowprops=dict(arrowstyle="->", color=RED, lw=1.8,
                                                           connectionstyle="arc3,rad=-0.25"))
    ax.text(90.5, 118, "95% → 99%: +4 pts service\n= +41% safety stock", color=RED, fontsize=13.5, fontweight="bold", ha="center")
    ax.xaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter("%d"))
    ax.set_xlim(80, 100.4); ax.set_ylim(0, 165)
    ax.set_xlabel("Cycle-service level (%)")
    ax.set_ylabel("Safety stock (units)")
    sec = ax.secondary_yaxis("right", functions=(lambda u: u * 20 / 1000, lambda k: k * 1000 / 20))
    sec.set_ylabel("Annual holding cost of SS ($ thousands)")
    ax.set_title("SS = z·σd·√L with σd = 20/day, L = 5 days, H = \\$20/unit/yr (illustrative)", loc="left", fontsize=13.5)
    save(fig, "service_curve.png")


# --------------------------------------------------------------- Pooling
def pooling():
    rho = np.linspace(0, 1, 101)
    fig, ax = plt.subplots(figsize=(7.0, 4.9))
    for N, col in [(2, TEAL_L), (4, TEAL), (8, NAVY)]:
        r = np.sqrt(N + N * (N - 1) * rho) / N * 100
        ax.plot(rho, r, color=col, lw=2.6, label=f"N = {N} locations")
    ax.axhline(100, color=SLATE, ls=":", lw=1.2)
    ax.text(0.02, 102, "Decentralised = 100%", color=SLATE, fontsize=12.5)
    for x, y, lab in [(0, 50, "ρ = 0: 50%\n(147 vs 294 units)"), (0.5, 79.1, "ρ = 0.5: 79%\n(233 vs 294 units)")]:
        ax.scatter([x], [y], color=AMBER, s=75, zorder=5)
        ax.annotate(lab, (x, y), (x + 0.1, y - 22), fontsize=12.5, color=INK,
                    arrowprops=dict(arrowstyle="->", color=SLATE))
    ax.set_xlim(-0.02, 1.02); ax.set_ylim(0, 112)
    ax.set_xlabel("Correlation of demand across locations (ρ)")
    ax.set_ylabel("Centralised SS as % of decentralised")
    ax.legend(loc="lower right", fontsize=12.5)
    ax.set_title("Pooling benefit shrinks as demand correlation rises", loc="left", fontsize=14)
    save(fig, "pooling.png")


# --------------------------------------------------------------- Formulas
def formula(name, tex, size=30, color=NAVY):
    fig = plt.figure(figsize=(0.01, 0.01))
    fig.text(0, 0, tex, fontsize=size, color=color)
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight", pad_inches=0.04, transparent=True, dpi=300)
    plt.close(fig)


def formulas():
    formula("f_eoq.png", r"$Q^{*}=\sqrt{\frac{2DS}{H}}$", 40)
    formula("f_trc.png", r"$TRC(Q)=\dfrac{D}{Q}\,S+\dfrac{Q}{2}\,H$", 26)
    formula("f_eoq_num.png", r"$Q^{*}=\sqrt{\frac{2\times24{,}000\times150}{20}}=\sqrt{360{,}000}=600$", 26)
    formula("f_c1.png", r"$\sigma_{DL}=\sigma_d\sqrt{L}$", 26)
    formula("f_c2.png", r"$\sigma_{DL}=\bar{d}\,\sigma_L$", 26)
    formula("f_c3.png", r"$\sigma_{DL}=\sqrt{L\,\sigma_d^{\,2}+{\bar{d}}^{\;2}\,\sigma_L^{\,2}}$", 26)
    formula("f_ss.png", r"$SS=z\,\sigma_{DL}\qquad ROP=\bar{d}\,L+SS$", 28)
    formula("f_fr.png", r"$FR=1-\frac{\sigma_{DL}\,G(z)}{Q}$", 28)
    formula("f_pool.png", r"$\sigma_{central}=\sigma\sqrt{N+N(N-1)\rho}$", 26)
    formula("f_cr.png", r"$CSL^{*}=\frac{C_u}{C_u+C_o}$", 28)
    formula("f_ss_w.png", r"$SS=z\,\sigma_{DL}\qquad ROP=\bar{d}\,L+SS$", 28, color="white")
    formula("f_cr_w.png", r"$CSL^{*}=\frac{C_u}{C_u+C_o}$", 28, color="white")
    formula("f_rop.png", r"$ROP=\bar{d}\times L$", 30)


if __name__ == "__main__":
    print("pareto", pareto())
    tradeoff(); eoq_curve()
    print("sawtooth", sawtooth())
    service_curve(); pooling(); formulas()
    print("ok", sorted(os.listdir(OUT)))
