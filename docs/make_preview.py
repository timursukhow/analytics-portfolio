"""Render a static preview of the dashboard into docs/dashboard.png.

Not a live browser screenshot — a matplotlib rendering of the same queries the
Streamlit app shows, so the README has a visual without a running server.
Run: python docs/make_preview.py   (requires matplotlib)
"""
import os
import sqlite3

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(__file__))
DB = os.path.join(ROOT, "data", "game.db")

BG, PANEL, ACCENT, FG, SUB, BORDER = (
    "#0e1117", "#161b22", "#2ea3a3", "#e6edf3", "#8b949e", "#30363d")


def _query(con, sql):
    cur = con.execute(sql)
    return [d[0] for d in cur.description], cur.fetchall()


def _card(fig, x, label, value):
    ax = fig.add_axes([x, 0.66, 0.26, 0.16])
    ax.set_facecolor(PANEL)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color(BORDER)
    ax.text(0.07, 0.60, label, color=SUB, fontsize=12, transform=ax.transAxes)
    ax.text(0.07, 0.16, value, color=FG, fontsize=22, fontweight="bold",
            transform=ax.transAxes)


def main() -> None:
    con = sqlite3.connect(DB)
    players = con.execute("SELECT COUNT(*) FROM players").fetchone()[0]
    total_rev = con.execute(
        "SELECT COALESCE(SUM(ad_revenue + iap_revenue), 0) FROM revenue").fetchone()[0]
    arpu = total_rev / players if players else 0
    _, arpu_rows = _query(con, open(os.path.join(ROOT, "sql", "03_unit_economics.sql")).read())
    fcols, frows = _query(con, open(os.path.join(ROOT, "sql", "02_funnel_conversion.sql")).read())
    con.close()

    plt.rcParams.update({"text.color": FG, "axes.labelcolor": FG,
                         "xtick.color": SUB, "ytick.color": SUB, "font.size": 11})
    fig = plt.figure(figsize=(11, 6), facecolor=BG)
    fig.suptitle("Game Analytics — demo dashboard", color=FG, fontsize=17,
                 fontweight="bold", x=0.07, ha="left", y=0.96)
    fig.text(0.07, 0.905, "Синтетические данные · метрики, ARPU по сегментам, воронка",
             color=SUB, fontsize=10, ha="left")

    for i, (label, value) in enumerate(
            [("Players", f"{players:,}"), ("Revenue", f"${total_rev:,.0f}"),
             ("ARPU", f"${arpu:.3f}")]):
        _card(fig, 0.07 + i * 0.30, label, value)

    ax1 = fig.add_axes([0.07, 0.10, 0.40, 0.44])
    ax1.set_facecolor(PANEL)
    ax1.bar([r[0] for r in arpu_rows], [r[3] for r in arpu_rows], color=ACCENT)
    ax1.set_title("ARPU по сегментам RAM", color=FG, fontsize=12, loc="left")
    for s in ax1.spines.values():
        s.set_color(BORDER)

    ax2 = fig.add_axes([0.56, 0.10, 0.40, 0.44])
    ax2.set_facecolor(PANEL)
    stages, vals = fcols[:4], list(frows[0][:4])
    ypos = list(range(len(stages)))[::-1]
    ax2.barh(ypos, vals, color=ACCENT)
    ax2.set_yticks(ypos)
    ax2.set_yticklabels(stages)
    ax2.set_title("Воронка: install → play → mission → pay", color=FG, fontsize=12, loc="left")
    for y, v in zip(ypos, vals):
        ax2.text(v, y, f" {v}", va="center", color=FG, fontsize=10)
    for s in ax2.spines.values():
        s.set_color(BORDER)

    out = os.path.join(ROOT, "docs", "dashboard.png")
    fig.savefig(out, dpi=120, facecolor=BG, bbox_inches="tight")
    print("wrote", out)


if __name__ == "__main__":
    main()
