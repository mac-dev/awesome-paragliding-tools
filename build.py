"""Build both GitHub pages with Python 3.9+ (standard library only)."""
import json
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
data = json.loads((ROOT / "tools.json").read_text(encoding="utf-8"))
tools = data["tools"]
seen = set()
for tool in tools:
    name = tool["name"]
    date.fromisoformat(tool["reviewed"])
    if name.casefold() in seen or tool["url"] in seen:
        raise ValueError(f"Duplicate: {name}")
    seen.update([name.casefold(), tool["url"]])
    for key in ("url", "source", "repository", "video_url"):
        if key in tool:
            link = urlparse(tool[key])
            if link.scheme != "https" or not link.hostname:
                raise ValueError(f"Bad URL for {name}")
    if bool(tool.get("repository")) != bool(tool.get("license")):
        raise ValueError(f"Check license and repository for {name}")
    for key, group in [("category", "categories"), ("pricing", "pricing"), ("coverage", "coverage")]:
        if tool[key] not in data[group]:
            raise ValueError(f"Bad {key} for {name}")


def build(lang):
    def tr(en, de):
        return en if lang == "en" else de

    rows = [
        "# " + tr("Awesome Paragliding Tools", "Tools für Gleitschirm- und Drachenpiloten"),
        tr("**English** · [Deutsch](README.de.md)", "[English](README.md) · **Deutsch**"),
        tr(f"{len(tools)} tools for paragliding and hang gliding. Choose a launch, plan a route or review a flight.",
           f"{len(tools)} Werkzeuge für die Startplatzwahl, Streckenplanung und Flugauswertung."),
        tr("[Suggest a tool](CONTRIBUTING.md) · [Browse the data](tools.json)",
           "[Eintrag vorschlagen](CONTRIBUTING.md) · [Daten ansehen](tools.json)"),
        " · ".join(f"[{v[lang]}](#{v[lang].lower().replace(' ', '-')})" for v in data["categories"].values()) + " · [Open Source](#open-source)",
        tr("**Before you fly** — Check current site rules, airspace and local conditions. Tracking gaps are common. A missing marker says nothing about whether the airspace is clear.",
           "**Vor dem Flug** — Prüfe Geländeauflagen, Luftraum und Wetter vor Ort. Empfangslücken sind möglich. Eine leere Trackingkarte bedeutet keinen freien Luftraum."),
    ]
    for key, label in data["categories"].items():
        rows.append("## " + label[lang])
        table = [tr("| Tool | When to use it | Coverage | Cost |","| Tool | Einsatzzweck | Abdeckung | Kosten |"), "|---|---|---|---|"]
        for t in sorted(tools, key=lambda x: x["name"].casefold()):
            if t["category"] != key:
                continue
            desc = t["description"][lang]
            if not desc.strip() or "|" in desc:
                raise ValueError(t["name"])
            link = f'[{t["name"]}]({t["url"]})'
            if t.get("maintainerProject"):
                link += tr(" (our project)", " (eigenes Projekt)")
            if t.get("video_url"):
                desc += " [" + tr("Watch on YouTube", "Video auf YouTube") + "](" + t["video_url"] + ")"
            if t.get("source"):
                desc += " [" + tr("Source", "Quelle") + "](" + t["source"] + ")"
            area = data["coverage"][t["coverage"]][lang]
            cost = data["pricing"][t["pricing"]][lang]
            table.append(f"| {link} | {desc} | {area} | {cost} |")
        rows.append("\n".join(table))
    rows += ["## Open Source", "\n".join(
        f'- [{t["name"]}]({t["repository"]}) · {t["license"]}'
        for t in tools if t.get("repository"))]
    rows.append(tr("**How to read this list** — Alphabetical within each category. Coverage describes the main use case. Free web access may exclude some features. Unconfirmed details are marked. See the review date for each entry in the JSON file.",
                   "**Zur Liste** — Alphabetisch je Kategorie. Die Abdeckung beschreibt den typischen Einsatz. Ein kostenloser Webzugang kann einzelne Funktionen ausschließen. Ungeklärte Angaben sind markiert. Das Prüfdatum jedes Eintrags steht in der JSON-Datei."))
    return "\n\n".join(rows) + "\n"


for language, filename in [("en", "README.md"), ("de", "README.de.md")]:
    (ROOT / filename).write_text(build(language), encoding="utf-8")
