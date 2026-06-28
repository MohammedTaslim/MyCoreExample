"""
Chart generation for the 4-hour training deck:
"The Convergence of AI, Telecom & IoT in Education Systems".

All figures are rendered as high-resolution PNGs with a shared, brand-consistent
palette so they drop cleanly into the PowerPoint template.
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np

OUT = os.path.join(os.path.dirname(__file__), "charts")
os.makedirs(OUT, exist_ok=True)

# ----------------------------------------------------------------------------
# Brand palette (kept in sync with build_deck.py)
# ----------------------------------------------------------------------------
NAVY   = "#0F2A43"   # primary dark
TEAL   = "#00A6A6"   # accent
AMBER  = "#F2A900"   # secondary accent
CORAL  = "#E8615A"   # alert / contrast
SLATE  = "#5A6B7B"   # muted text
LIGHT  = "#EEF3F6"   # light panel
GREEN  = "#2E9E6B"   # positive

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 15,
    "axes.edgecolor": SLATE,
    "axes.labelcolor": NAVY,
    "text.color": NAVY,
    "xtick.color": NAVY,
    "ytick.color": NAVY,
    "axes.titlesize": 18,
    "axes.titleweight": "bold",
    "figure.dpi": 200,
})


def _save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, bbox_inches="tight", transparent=True, dpi=200)
    plt.close(fig)
    print("wrote", path)


def _style_axes(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color="#D6DEE4", linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)


# ----------------------------------------------------------------------------
# 1. Telecom latency comparison
# ----------------------------------------------------------------------------
def chart_latency():
    fig, ax = plt.subplots(figsize=(9, 5))
    techs = ["4G LTE", "Wi-Fi 6/6E\n(variable)", "5G", "Private 5G /\nOpen RAN"]
    vals  = [55, 30, 9, 8]
    colors = [SLATE, AMBER, TEAL, NAVY]
    bars = ax.bar(techs, vals, color=colors, zorder=3, width=0.62)
    for b, v in zip(bars, vals):
        label = f"~{v} ms" if v >= 10 else f"<{v+1} ms"
        ax.text(b.get_x()+b.get_width()/2, v+1.2, label,
                ha="center", va="bottom", fontweight="bold", fontsize=14)
    ax.set_ylabel("Typical end-to-end latency (ms)")
    ax.set_title("Lower Latency Unlocks Real-Time & Immersive Learning")
    ax.set_ylim(0, 65)
    _style_axes(ax)
    _save(fig, "latency.png")


# ----------------------------------------------------------------------------
# 2. Telecom AI operational ROI
# ----------------------------------------------------------------------------
def chart_telecom_roi():
    fig, ax = plt.subplots(figsize=(9, 5))
    labels = ["AT&T\nnetwork opex", "Vodafone DE\nmanual tasks", "TELUS\npredictive maint."]
    lows  = [15, 25, 0]
    highs = [20, 40, 0]
    # TELUS is an absolute saving; show the % pair and annotate TELUS separately
    x = np.arange(len(labels))
    ax.bar(x[:2], highs[:2], color=TEAL, zorder=3, width=0.5, label="Upper estimate")
    ax.bar(x[:2], lows[:2], color=NAVY, zorder=4, width=0.5, label="Lower estimate")
    ax.bar(x[2], 30, color=AMBER, zorder=3, width=0.5)
    ax.text(x[0], highs[0]+1, "15–20%", ha="center", fontweight="bold")
    ax.text(x[1], highs[1]+1, "25–40%", ha="center", fontweight="bold")
    ax.text(x[2], 31, "~$15M\nopex saved", ha="center", fontweight="bold", fontsize=13)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Reduction (%)  /  annotated value")
    ax.set_ylim(0, 48)
    ax.set_title("AI in Telecom Operations Delivers Measurable ROI")
    _style_axes(ax)
    _save(fig, "telecom_roi.png")


# ----------------------------------------------------------------------------
# 3. AI enterprise adoption vs. value gap
# ----------------------------------------------------------------------------
def chart_adoption_gap():
    fig, ax = plt.subplots(figsize=(9, 5))
    stages = ["Use AI in ≥1\nfunction", "Use GenAI\nspecifically", "Scaling AI\norg-wide", "Report EBIT\nimpact"]
    vals = [88, 79, 33, 39]
    colors = [TEAL, TEAL, AMBER, CORAL]
    bars = ax.barh(stages[::-1], vals[::-1], color=colors[::-1], zorder=3, height=0.6)
    for b, v in zip(bars, vals[::-1]):
        ax.text(v+1.5, b.get_y()+b.get_height()/2, f"{v}%", va="center", fontweight="bold")
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of organizations (%)")
    ax.set_title("The Adoption–Value Gap (McKinsey State of AI, 2025)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", color="#D6DEE4", linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)
    _save(fig, "adoption_gap.png")


# ----------------------------------------------------------------------------
# 4. Admin automation: processing-time reduction
# ----------------------------------------------------------------------------
def chart_admin_automation():
    fig, ax = plt.subplots(figsize=(8.5, 5))
    cats = ["Admissions", "Attendance", "Grading", "Scheduling"]
    before = [100, 100, 100, 100]
    after  = [42, 30, 45, 38]   # illustrative, anchored to "up to 62% cut"
    x = np.arange(len(cats))
    w = 0.38
    ax.bar(x-w/2, before, w, label="Manual baseline", color=SLATE, zorder=3)
    ax.bar(x+w/2, after, w, label="AI-assisted", color=TEAL, zorder=3)
    for i, a in enumerate(after):
        ax.text(x[i]+w/2, a+2, f"-{100-a}%", ha="center", fontweight="bold", color=GREEN, fontsize=12)
    ax.set_xticks(x); ax.set_xticklabels(cats)
    ax.set_ylabel("Relative processing time (indexed)")
    ax.set_title("AI Workflow Automation Cuts Admin Time by up to 62%")
    ax.legend(frameon=False, loc="upper right")
    ax.set_ylim(0, 120)
    _style_axes(ax)
    _save(fig, "admin_automation.png")


# ----------------------------------------------------------------------------
# 5. Mobile data traffic growth (Ericsson Mobility Report)
# ----------------------------------------------------------------------------
def chart_traffic_growth():
    fig, ax = plt.subplots(figsize=(9, 5))
    years = np.array([2025, 2026, 2027, 2028, 2029, 2030, 2031])
    total = np.array([1.00, 1.16, 1.34, 1.55, 1.79, 2.07, 2.40])
    five_g_share = np.array([0.40, 0.50, 0.59, 0.67, 0.74, 0.79, 0.83])
    five_g = total * five_g_share
    ax.fill_between(years, 0, total, color=LIGHT, zorder=2, label="Total mobile traffic")
    ax.fill_between(years, 0, five_g, color=TEAL, alpha=0.85, zorder=3, label="Carried by 5G")
    ax.plot(years, total, color=NAVY, lw=2.5, zorder=4)
    ax.annotate("2.4x growth by 2031", xy=(2031, 2.40), xytext=(2026.3, 2.15),
                fontweight="bold", color=NAVY,
                arrowprops=dict(arrowstyle="->", color=NAVY))
    ax.annotate("5G carries 83%+", xy=(2031, five_g[-1]), xytext=(2026.5, 1.2),
                fontweight="bold", color=TEAL,
                arrowprops=dict(arrowstyle="->", color=TEAL))
    ax.set_ylabel("Mobile data traffic (indexed to 2025 = 1.0)")
    ax.set_title("Mobile Data Traffic Growth & the Case for Green Networks")
    ax.legend(frameon=False, loc="upper left")
    _style_axes(ax)
    _save(fig, "traffic_growth.png")


# ----------------------------------------------------------------------------
# 6. Future-ready skills radar
# ----------------------------------------------------------------------------
def chart_skills_radar():
    labels = ["AI Literacy", "Problem\nSolving", "Data &\nDigital", "Collaboration\n& Empathy",
              "Responsible\nAI Use", "Creativity &\nAdaptability"]
    today  = [3.0, 4.2, 3.4, 4.5, 2.6, 3.8]
    target = [4.6, 4.8, 4.7, 4.7, 4.6, 4.8]
    angles = np.linspace(0, 2*np.pi, len(labels), endpoint=False).tolist()
    today += today[:1]; target += target[:1]; angles += angles[:1]
    fig, ax = plt.subplots(figsize=(7.5, 7.5), subplot_kw=dict(polar=True))
    ax.set_theta_offset(np.pi/2); ax.set_theta_direction(-1)
    ax.set_thetagrids(np.degrees(angles[:-1]), labels, fontsize=13)
    ax.plot(angles, target, color=TEAL, lw=2.5, label="Education 5.0 target")
    ax.fill(angles, target, color=TEAL, alpha=0.20)
    ax.plot(angles, today, color=AMBER, lw=2.5, label="Typical today")
    ax.fill(angles, today, color=AMBER, alpha=0.18)
    ax.set_ylim(0, 5)
    ax.set_yticks([1, 2, 3, 4, 5]); ax.set_yticklabels(["1","2","3","4","5"], color=SLATE, fontsize=10)
    ax.set_title("Future-Ready Skills Profile", pad=28)
    ax.legend(loc="upper right", bbox_to_anchor=(1.25, 1.12), frameon=False)
    _save(fig, "skills_radar.png")


# ----------------------------------------------------------------------------
# 7. Smart-campus energy / cost reduction donut
# ----------------------------------------------------------------------------
def chart_energy_donut():
    fig, ax = plt.subplots(figsize=(6.8, 6.8))
    vals = [40, 60]
    colors = [GREEN, LIGHT]
    ax.pie(vals, colors=colors, startangle=90, counterclock=False,
           wedgeprops=dict(width=0.34, edgecolor="white", linewidth=3))
    ax.text(0, 0.12, "up to 40%", ha="center", va="center", fontsize=30, fontweight="bold", color=NAVY)
    ax.text(0, -0.22, "operational cost &\nenergy reduction", ha="center", va="center",
            fontsize=14, color=SLATE)
    ax.set_title("IoT-Optimized Smart Campuses", fontsize=18)
    _save(fig, "energy_donut.png")


# ----------------------------------------------------------------------------
# 8. EdTech / AI-in-education market growth
# ----------------------------------------------------------------------------
def chart_market_growth():
    fig, ax = plt.subplots(figsize=(9, 5))
    years = [2024, 2026, 2028, 2030, 2032]
    ai_edu = [5.9, 12.5, 25, 45, 88]   # AI in education, $B (illustrative CAGR ~40%)
    bars = ax.bar([str(y) for y in years], ai_edu, color=TEAL, zorder=3, width=0.6)
    for b, v in zip(bars, ai_edu):
        ax.text(b.get_x()+b.get_width()/2, v+1.5, f"${v}B", ha="center", fontweight="bold", fontsize=13)
    ax.set_ylabel("AI in education market ($ Billion)")
    ax.set_title("AI in Education: ~40% CAGR Through 2032 (illustrative)")
    ax.set_ylim(0, 100)
    _style_axes(ax)
    _save(fig, "market_growth.png")


# ----------------------------------------------------------------------------
# 9. Convergence concept diagram (AI + Telecom + IoT)
# ----------------------------------------------------------------------------
def chart_convergence():
    from matplotlib.patches import Circle
    fig, ax = plt.subplots(figsize=(8.5, 6.5))
    ax.set_xlim(0, 10); ax.set_ylim(0, 9); ax.axis("off")
    circ = [
        (3.6, 5.4, TEAL,  "AI",      "Adaptive learning,\nautomation, insight"),
        (6.4, 5.4, AMBER, "Telecom", "5G/6G low-latency\nconnective backbone"),
        (5.0, 3.2, NAVY,  "IoT",     "Sensors, devices,\nsmart environments"),
    ]
    for x, y, c, t, sub in circ:
        ax.add_patch(Circle((x, y), 2.0, color=c, alpha=0.40, zorder=2))
    for x, y, c, t, sub in circ:
        ax.text(x, y+0.45, t, ha="center", va="center", fontsize=20, fontweight="bold", color=NAVY, zorder=5)
        ax.text(x, y-0.55, sub, ha="center", va="center", fontsize=11, color=NAVY, zorder=5)
    ax.text(5.0, 4.55, "Education\n5.0", ha="center", va="center", fontsize=15,
            fontweight="bold", color="white", zorder=6)
    ax.set_title("Convergence = More Than the Sum of Its Parts", fontsize=18, color=NAVY)
    _save(fig, "convergence.png")


if __name__ == "__main__":
    chart_latency()
    chart_telecom_roi()
    chart_adoption_gap()
    chart_admin_automation()
    chart_traffic_growth()
    chart_skills_radar()
    chart_energy_donut()
    chart_market_growth()
    chart_convergence()
    print("All charts generated.")
