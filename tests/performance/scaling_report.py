"""Lecture des statistiques Locust et courbe de montée en charge."""
import csv
from html import escape
from pathlib import Path

COLORS = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd", "#ff7f0e"]
WIDTH, HEIGHT = 720, 380
MARGIN_LEFT, MARGIN_RIGHT, MARGIN_TOP, MARGIN_BOTTOM = 70, 30, 20, 50


def read_stats(stats_csv: Path) -> dict[str, dict]:
    """Retourne, par requête, le temps moyen et le temps max en ms.

    Lit le fichier ``*_stats.csv`` écrit par Locust ; la ligne de total
    (``Aggregated``) est ignorée.
    """
    with stats_csv.open(encoding="utf-8", newline="") as stats_file:
        return {
            row["Name"]: {
                "average": float(row["Average Response Time"]),
                "max": float(row["Max Response Time"]),
            }
            for row in csv.DictReader(stats_file)
            if row["Name"] != "Aggregated"
        }


def format_table(results: dict[int, dict[str, dict]]) -> str:
    """Retourne le temps moyen (ms) de chaque requête, par palier."""
    counts = sorted(results)
    names = list(results[counts[0]])
    lines = [f"{'Requête':<40}" + "".join(f"{count:>10}" for count in counts)]
    for name in names:
        averages = "".join(f"{results[count][name]['average']:>10.0f}" for count in counts)
        lines.append(f"{name:<40}{averages}")
    return "\n".join(lines)


def _chart(results: dict[int, dict[str, dict]]) -> str:
    """Retourne le graphique SVG : temps moyen selon le nombre de compétitions."""
    counts = sorted(results)
    names = list(results[counts[0]])
    top_value = max(results[c][n]["average"] for c in counts for n in names) * 1.1 or 1
    plot_w = WIDTH - MARGIN_LEFT - MARGIN_RIGHT
    plot_h = HEIGHT - MARGIN_TOP - MARGIN_BOTTOM

    def x_of(count: int) -> float:
        return MARGIN_LEFT + (count - counts[0]) / (counts[-1] - counts[0]) * plot_w

    def y_of(value: float) -> float:
        return MARGIN_TOP + plot_h - value / top_value * plot_h

    parts = [f'<svg viewBox="0 0 {WIDTH} {HEIGHT}" role="img" '
             f'aria-label="Temps moyen selon le nombre de compétitions">']
    for step in range(5):
        value = top_value * step / 4
        y = y_of(value)
        parts.append(f'<line x1="{MARGIN_LEFT}" x2="{WIDTH - MARGIN_RIGHT}" y1="{y:.0f}" y2="{y:.0f}" stroke="#ddd"/>')
        parts.append(
            f'<text x="{MARGIN_LEFT - 8}" y="{y + 4:.0f}" text-anchor="end" font-size="12">{value:.0f} ms</text>'
        )
    for count in counts:
        x = x_of(count)
        parts.append(f'<text x="{x:.0f}" y="{HEIGHT - 28}" text-anchor="middle" font-size="12">{count}</text>')
    parts.append(f'<text x="{MARGIN_LEFT + plot_w / 2:.0f}" y="{HEIGHT - 8}" text-anchor="middle" font-size="12">'
                 f'compétitions à venir</text>')
    for color, name in zip(COLORS, names):
        points = " ".join(f"{x_of(c):.0f},{y_of(results[c][name]['average']):.0f}" for c in counts)
        parts.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2"/>')
        for count in counts:
            parts.append(f'<circle cx="{x_of(count):.0f}" cy="{y_of(results[count][name]["average"]):.0f}" '
                         f'r="4" fill="{color}"/>')
    parts.append("</svg>")
    return "\n".join(parts)


def write_report(results: dict[int, dict[str, dict]], path: Path):
    """Écrit la page HTML : courbe, légende et tableau des temps moyens."""
    counts = sorted(results)
    names = list(results[counts[0]])
    legend = "".join(
        f'<li><span style="background:{color}"></span>{escape(name)}</li>'
        for color, name in zip(COLORS, names)
    )
    rows = ""
    for name in names:
        cells = "".join(f"<td>{results[count][name]['average']:.0f}</td>" for count in counts)
        rows += f"<tr><td>{escape(name)}</td>{cells}</tr>"
    header = "".join(f"<th>{count}</th>" for count in counts)
    path.write_text(
        f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>Montée en charge</title>
<style>
body {{ font-family: sans-serif; max-width: 760px; margin: 2em auto; }}
ul {{ list-style: none; padding: 0; }}
li span {{ display: inline-block; width: 14px; height: 14px; margin-right: 8px; }}
table {{ border-collapse: collapse; }} td, th {{ border: 1px solid #ccc; padding: 4px 10px; text-align: right; }}
td:first-child {{ text-align: left; }}
</style></head><body>
<h1>Montée en charge : temps moyen de réponse</h1>
<p>Seuils du cahier des charges : page &lt; 5000 ms, mise à jour des points &lt; 2000 ms.</p>
<ul>{legend}</ul>
{_chart(results)}
<table><tr><th>Temps moyen (ms) / compétitions à venir</th>{header}</tr>{rows}</table>
</body></html>
""",
        encoding="utf-8",
    )
