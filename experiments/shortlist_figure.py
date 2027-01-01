"""Generate the eight-finalist figure from replay output. Uses the standard library."""
from html import escape


def render(rows, archive_size):
    """Render the published case study. Line endpoints come from the two rankings."""
    if len(rows) != 8 or sorted(row["holdout"] for row in rows) != list(range(1, 9)):
        raise ValueError("the case study needs eight ranked finalists")
    ink = "#18202a"
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="530" viewBox="0 0 1200 530"',
        ' font-family="Nimbus Roman, Times New Roman, Liberation Serif, serif" role="img">',
        '<title>Development and holdout ranks on 29 December 2026</title>',
        '<rect width="1200" height="530" fill="white"/>',
        '<rect x="15" y="16" width="1170" height="448" rx="15" fill="white" '
        'stroke="#808997" stroke-width="1.15" stroke-dasharray="6 5"/>',
    ]
    add = parts.append

    def text(x, y, label, size, color=ink, bold=False, align="start", style="normal"):
        add(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" '
            f'fill="{color}" font-weight="{700 if bold else 400}" font-style="{style}">'
            f'{escape(str(label))}</text>')

    text(42, 57, "Development rank", 23, bold=True)
    text(600, 57, "Eight finalists on 29 December", 23, bold=True, align="middle")
    text(863, 57, "Holdout rank", 23, bold=True)
    add('<path d="M42 77H1158" stroke="#b6c0c6" stroke-width="1.15"/>')

    def foreground(item):
        _, row = item
        return row["nominated"] or row["rank"] == 1 or row["holdout"] == 1

    def height(i):
        return 110 + 46.5 * i

    for j, row in sorted(enumerate(rows), key=foreground):
        y, end = height(j), height(row["holdout"] - 1)
        if row["holdout"] == 1:
            edge, fill, line, label = "#106457", "#d5eee4", "#237e6a", "Selected to trade"
        elif row["rank"] == 1:
            edge, fill, line, label = "#245889", "#d7e8f8", "#4581bd", "Backtest leader"
        elif row["nominated"]:
            edge, fill, line, label = "#684c9b", "#ece8fc", "#684c9b", "Second nominee"
        else:
            edge, fill, line, label = "#8596a7", "#e5eaf0", "#93a4b7", ""
        dash = ' stroke-dasharray="8 6"' if row["nominated"] and row["holdout"] != 1 else ""
        width = 4.2 if row["holdout"] == 1 else 3.35 if label else 2
        add(f'<g id="{row["uid"]}"><title>{row["uid"]}, Team {row["team"]}, '
            f'development {row["rank"]}, holdout {row["holdout"]}</title>')
        path = f"M307 {y} C523 {y} 606 {end} 829 {end}"
        if label:
            add(f'<path d="{path}" stroke="white" stroke-width="8" fill="none"/>')
        add(f'<path d="{path}" stroke="{line}" stroke-width="{width}" fill="none"{dash}/>')
        for x, v in [(307, y), (829, end)]:
            if row["nominated"]:
                add(f'<path d="M{x-9} {v}l9 -9 9 9 -9 9Z" fill="{fill}" '
                    f'stroke="{edge}" stroke-width="2"/>')
            else:
                add(f'<circle cx="{x}" cy="{v}" r="{7 if label else 5.2}" '
                    f'fill="{fill}" stroke="{edge}" stroke-width="1.6"/>')
        color = edge if label else "#384654"
        rank = str(row["rank"]) + (" (tie)" if row["tied"] else "")
        text(42, y + 7, rank, 22.2, color, bool(label))
        text(168, y + 7, "Nominated" if row["nominated"] else "Team " + row["team"], 21.2, color)
        text(868, end + 7, row["holdout"], 22.2, color, bool(label))
        if label:
            add(f'<rect x="910" y="{end-17}" width="{246 if row["holdout"] == 1 else 218}" '
                f'height="34" rx="5" fill="{fill}"/>')
            text(926, end + 7, label, 21.3, edge, row["holdout"] == 1)
        add("</g>")
    text(27, 504, f"Development ranks cover all {archive_size} eligible versions.", 20.6, "#536171")
    text(1173, 504, "Each line follows one program.", 20.6, "#536171", align="end", style="italic")
    return "\n".join(parts + ["</svg>", ""])
