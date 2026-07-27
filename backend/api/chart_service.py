import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from django.conf import settings

STATIC_FOLDER = os.path.join(settings.BASE_DIR, "static")
os.makedirs(STATIC_FOLDER, exist_ok=True)

# ---------------- Chart ----------------
def generate_chart(results):
    names = [r["name"] for r in results]
    scores = [r["score"] for r in results]

    # Red for Not Selected (<70), Green for Selected (>=70)
    colors = ['#28a745' if r["score"] >= 70 else '#dc3545' for r in results]

    plt.figure(figsize=(7, 3.6))
    bars = plt.barh(names, scores, color=colors, edgecolor="black")
    plt.xlabel("Score (%)")
    plt.xlim(0, 100)
    plt.title("Resume Ranking Chart")

    for bar, score in zip(bars, scores):
        plt.text(
            score + 1,
            bar.get_y() + bar.get_height() / 2,
            f"{score}%",
            va="center",
            fontsize=9
        )

    chart_path = os.path.join(STATIC_FOLDER, "ranking_chart.png")
    plt.tight_layout()
    plt.savefig(chart_path, bbox_inches="tight")
    plt.close()

    return "/static/ranking_chart.png"