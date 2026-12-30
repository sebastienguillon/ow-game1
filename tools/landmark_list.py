"""Adds up docs/LANDMARKS.md: how many places are good, how much work is left. Run it after changing a line there.

    python tools/landmark_list.py            writes the table of totals anew
    python tools/landmark_list.py --check    only says whether it is right

A place that is good is a line "- name `model` (x, z)" of its section; its models are counted, too. One that needs work is a line of a table: | priority | name | where | now | what is missing | minutes |."""
import re
import sys
from pathlib import Path

LIST = Path(__file__).resolve().parent.parent / "docs" / "LANDMARKS.md"
BEGIN, END = "<!-- totals -->\n", "<!-- /totals -->\n"
STATES = {"good", "close", "part", "crude", "house", "blocks", "empty", "fault"}


def hours(minutes):
    return "%.1f h" % (minutes / 60) if minutes else "–"


def totals(text):
    rows, section = [], None
    for line in text.splitlines():
        if line.startswith("## "):
            section = None
            if line.startswith("## Places: "):
                section = [line[len("## Places: "):], 0, 0, dict.fromkeys("ABC", 0), 0]
                rows.append(section)
        elif section and line.startswith("- "):
            section[1] += 1
            section[4] += len(re.findall(r"`\w+`", line))
        elif section and re.match(r"\| [ABC] \|", line):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) != 6 or cells[3] not in STATES or not cells[5].isdigit():
                sys.exit("not a line of the list: " + line)
            section[2] += 1
            section[3][cells[0]] += int(cells[5])
    out = ["| | Good now | Models | Lines to do | A | B | C | Together |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    whole = ["**All**", sum(r[1] for r in rows), sum(r[2] for r in rows), {p: sum(r[3][p] for r in rows) for p in "ABC"}, sum(r[4] for r in rows)]
    for name, good, todo, work, models in rows + [whole]:
        out.append("| %s | %d | %d | %d | %s | %s |" % (name, good, models, todo, " | ".join(hours(work[p]) for p in "ABC"), hours(sum(work.values()))))
    return "\n".join(out) + "\n"


def main():
    text = LIST.read_text(encoding="utf-8")
    head, rest = text.split(BEGIN)
    old, tail = rest.split(END)
    new = totals(text)
    if "--check" in sys.argv:
        sys.exit(0 if old == new else "the totals in docs/LANDMARKS.md are out of date: run tools/landmark_list.py")
    with open(LIST, "w", encoding="utf-8", newline="\n") as f:
        f.write(head + BEGIN + new + END + tail)
    print(new)


if __name__ == "__main__":
    main()
