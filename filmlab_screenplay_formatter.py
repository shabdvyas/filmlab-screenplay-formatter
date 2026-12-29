"""Screenplay formatter: standard margins, page count, runtime estimate."""
import re
from dataclasses import dataclass, field

PAGE_LINES = 55          # usable lines per screenplay page
WIDTH = 60               # characters across the text block

@dataclass
class Element:
    kind: str            # heading | action | character | dialogue | parenthetical | transition
    text: str

@dataclass
class Script:
    title: str
    elements: list = field(default_factory=list)

    def scenes(self):
        return [e for e in self.elements if e.kind == "heading"]

    def dialogue_lines(self):
        return [e for e in self.elements if e.kind == "dialogue"]

    def characters(self):
        return sorted({e.text for e in self.elements if e.kind == "character"})

def classify(line, prev_kind):
    text = line.strip()
    if re.match(r"^(INT\.|EXT\.|INT/EXT\.)", text):
        return "heading"
    if text.endswith("TO:") and text.isupper():
        return "transition"
    if text.startswith("(") and text.endswith(")"):
        return "parenthetical"
    if text.isupper() and len(text) <= 30 and prev_kind in ("action", "heading", None):
        return "character"
    if prev_kind in ("character", "parenthetical", "dialogue"):
        return "dialogue"
    return "action"

def parse(title, raw):
    script, prev = Script(title), None
    for line in raw.strip().splitlines():
        if not line.strip():
            prev = None if prev == "dialogue" else prev
            continue
        kind = classify(line, prev)
        script.elements.append(Element(kind, line.strip()))
        prev = kind
    return script

def wrap(text, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return lines or [""]

LAYOUT = {  # kind -> (left indent, wrap width)
    "heading": (0, WIDTH), "action": (0, WIDTH),
    "character": (22, 30), "dialogue": (10, 35),
    "parenthetical": (16, 25), "transition": (45, 15),
}

def format_script(script):
    out, line_count = [], 0
    for e in script.elements:
        indent, width = LAYOUT[e.kind]
        if e.kind in ("heading", "character", "transition") and out:
            out.append("")
            line_count += 1
        for part in wrap(e.text, width):
            out.append(" " * indent + part)
            line_count += 1
    return "\n".join(out), line_count

def estimate_pages(line_count):
    return max(1, round(line_count / PAGE_LINES + 0.49))

SAMPLE = """
INT. OLD CINEMA - NIGHT
Dust dances in the projector beam. MEERA threads the final reel
with steady hands while the hall holds its breath.
MEERA
(whispering)
One more show. That is all I ask.
ARJUN
Then let us make it unforgettable.
EXT. CINEMA ROOFTOP - DAWN
The marquee flickers awake over a sleeping street.
CUT TO:
"""

def main():
    script = parse("The Last Reel", SAMPLE)
    text, lines = format_script(script)
    print(f"=== {script.title} ===\n")
    print(text)
    pages = estimate_pages(lines)
    print(f"\nScenes: {len(script.scenes())} | Characters: {', '.join(script.characters())}")
    print(f"Dialogue blocks: {len(script.dialogue_lines())} | Formatted lines: {lines}")
    print(f"Estimated length: {pages} page(s) ~ {pages} minute(s) of screen time")

if __name__ == "__main__":
    main()
