"""Validate clinical status pairs and regenerate the CSS and contrast ledger."""

from __future__ import annotations

import argparse
import csv
import json
import re
from io import StringIO
from pathlib import Path
from xml.etree import ElementTree

BASE = Path(__file__).resolve().parent
TOKENS = json.loads((BASE / "tokens.json").read_text(encoding="utf-8"))
THEMES = ("light", "dark")


def luminance(colour: str) -> float:
    """Relative luminance of an opaque sRGB swatch per WCAG 2.2."""
    if not re.fullmatch("#[A-Fa-f0-9]{6}", colour):
        raise ValueError(f"Unsupported swatch {colour}")
    values = [int(colour[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in values]
    return sum(v * coefficient for v, coefficient in zip(linear, (0.2126, 0.7152, 0.0722)))


def ratio(first: str, second: str) -> float:
    low, high = sorted((luminance(first), luminance(second)))
    return (high + 0.05) / (low + 0.05)


def measure() -> str:
    out = StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["theme", "pair", "foreground", "background", "ratio", "minimum"])
    icons = {node.get("id") for node in ElementTree.parse(BASE / "status.svg").getroot()}

    def check(name: str, ink: str, fill: str, target: float) -> None:
        result = ratio(ink, fill)
        if result < target:
            raise ValueError(f"{theme}/{name} {result} below {target}")
        writer.writerow([theme, name, ink, fill, f"{result:.2f}", target])

    for theme in THEMES:
        for name, state in TOKENS["status"].items():
            if state["icon"] not in icons or not state["edge"] or not state["label"]:
                raise ValueError(f"Missing non-colour cue for {name}")
            pair = state[theme]
            check(name, pair["ink"], pair["fill"], 7 if name == "critical" else 4.5)
        surface = TOKENS["surface"][theme]
        for background in ("canvas", "paper"):
            for field, target in (
                ("text", 4.5),
                ("secondary", 4.5),
                ("control", 3),
                ("focus", 3),
            ):
                check(f"{field}/{background}", surface[field], surface[background], target)
        check("action-button", surface["on-action"], surface["action"], 4.5)
    return out.getvalue()


def css() -> str:
    result = ["/* Generated from tokens.json by compile_tokens.py. */"]

    def block(selector: str, declarations: dict) -> None:
        result.append(selector + " {")
        result.extend(f"  {key}: {value};" for key, value in declarations.items())
        result.append("}")

    root = {f"--eh-{k}": v for k, v in TOKENS["palette"].items()}
    for name, family in TOKENS["font"].items():
        fonts = ", ".join(f'"{f}"' if " " in f else f for f in family)
        root[f"--eh-font-{name}"] = fonts
    for name, pair in TOKENS["type"].items():
        root[f"--eh-size-{name}"] = f"{pair['sizeRem']}rem"
        root[f"--eh-leading-{name}"] = pair["lineHeight"]
    for size in TOKENS["spacing"]:
        root[f"--eh-space-{size}"] = f"{size}px"
    for key, duration in TOKENS["motion"].items():
        root[f"--eh-motion-{key}"] = f"{duration}ms"
    block(":root", root)

    for theme in THEMES:
        values = {f"--eh-{k}": v for k, v in TOKENS["surface"][theme].items()}
        for name, state in TOKENS["status"].items():
            for key, colour in state[theme].items():
                values[f"--eh-status-{name}-{key}"] = colour
        block(
            (":root, " if theme == "light" else "") + f'[data-eh-theme="{theme}"]',
            values,
        )
    for name, dims in TOKENS["density"].items():
        values = {f"--eh-{k}": f"{dims[k]}px" for k in ("gap", "row", "target")}
        values["--eh-measure"] = f"{dims['measure']}ch"
        values["--eh-size"] = f"var(--eh-size-{dims['body']})"
        values["--eh-leading"] = f"var(--eh-leading-{dims['body']})"
        block(f'[data-eh-density="{name}"]', values)

    block(
        "[data-eh-status]",
        {
            "display": "inline-flex",
            "align-items": "center",
            "gap": "var(--eh-space-8)",
            "padding": "var(--eh-space-4) var(--eh-space-8)",
            "border-inline-start": "4px solid currentColor",
            "font-family": "var(--eh-font-interface)",
            "font-weight": 700,
            "line-height": "var(--eh-leading-body)",
            "font-variant-numeric": "tabular-nums",
        },
    )
    block(
        "[data-eh-status] svg",
        {
            "width": "1.25em",
            "height": "1.25em",
            "flex": "none",
            "fill": "none",
            "stroke": "currentColor",
            "stroke-width": 1.5,
            "stroke-linecap": "round",
            "stroke-linejoin": "round",
        },
    )
    for name, state in TOKENS["status"].items():
        values = {
            "color": f"var(--eh-status-{name}-ink)",
            "background-color": f"var(--eh-status-{name}-fill)",
            "border-inline-start-style": state["edge"],
        }
        if name == "critical":
            values.update({"animation": "none", "transition": "none"})
        block(f'[data-eh-status="{name}"]', values)
    result.append("@media (prefers-reduced-motion: reduce) {")
    block(":root", {"--eh-motion-standard": "0ms", "--eh-motion-section": "0ms"})
    result.append("}")
    return "\n".join(result) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Compare generated files without writing."
    )
    compare = parser.parse_args().check
    for name, content in (("contrast.csv", measure()), ("tokens.css", css())):
        target = BASE / name
        if compare:
            if target.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Regenerate {name} after updating tokens.")
        else:
            target.write_bytes(content.encode("utf-8"))


if __name__ == "__main__":
    main()
