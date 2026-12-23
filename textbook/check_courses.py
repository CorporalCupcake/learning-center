"""Check published navigation, embedded examples and indexed coverage. Run from any directory."""
import csv
import json
import re
from functools import cache
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
AI = ROOT / "ai-machine-learning"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.refs = []
        self.relations = {}
        self.lessons = []
        self.html = path.read_text(encoding="utf-8")
        self.feed(self.html)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        for key in ("src", "href"):
            if attrs.get(key):
                self.refs.append(attrs[key])
        if tag == "a" and "data-key" in attrs:
            self.lessons.append(attrs["href"])
        if tag == "a" and attrs.get("rel") in ("prev", "next"):
            assert attrs["rel"] not in self.relations, attrs
            self.relations[attrs["rel"]] = attrs["href"]


@cache
def read(path):
    return Page(path)


def links():
    home = ROOT / "index.html"
    files = [home]
    for entry in read(home).refs:
        folder = (ROOT / entry).parent
        assert folder.parent == ROOT, entry
        files.extend(p for p in folder.rglob("*.html") if p.name != "_template.html")
    for path in files:
        for ref in read(path).refs:
            link = urlsplit(ref)
            if link.scheme or link.netloc or ref == "#":
                continue
            target = (path.parent / unquote(link.path)).resolve() if link.path else path
            if target.is_dir():
                target /= "index.html"
            assert target.is_file(), (path, ref)
            if link.fragment and target.suffix == ".html":
                assert unquote(link.fragment) in read(target).ids, (path, ref)
    print(f"Local links and section anchors checked on {len(files)} pages")


def check_ai():
    home = AI / "index.html"
    lessons = [AI / f for f in read(home).lessons]
    assert len(lessons) == len(set(lessons)) and lessons
    cases = json.loads((ROOT / "textbook/cases.json").read_text())
    assert len(cases) == 186
    assert {p.name for p in lessons if p.parent == AI / "practice"} == set(cases)
    path = lessons[0]
    previous = home
    for i, expected in enumerate(lessons, 1):
        assert path == expected, (i, path, expected)
        page = read(path)
        assert f"Lesson {i} of {len(lessons)}" in page.html, path
        assert (path.parent / urlsplit(page.relations["prev"]).path).resolve() == previous, path
        if path.name in cases:
            opening = unescape(page.html.split('id="idea"')[0])
            for field in ("question", "example", "answer", "explanation"):
                assert cases[path.name][field] in opening, (path, field)
            assert {"idea", "step1", "step2", "step3", "check"} <= page.ids, path
        previous, path = path, (path.parent / urlsplit(page.relations["next"]).path).resolve()
    assert path == home
    with (AI / "topic-index.csv").open(newline="", encoding="utf-8") as f:
        topics = list(csv.DictReader(f))
    assert len(topics) == len({r["Original ID"] for r in topics}) == 1242
    for row in topics:
        filename, anchor = row["Location"].split("#")
        chapter = AI / filename
        assert lessons[int(row["Lesson"]) - 1] == chapter, row
        assert anchor in read(chapter).ids, row
        assert row["Location"] in read(AI / "topics.html").html, row
    print(f"Verified the {len(lessons)}-lesson AI sequence, {len(cases)} embedded examples and {len(topics)} topic destinations")


def check_outlines():
    health = read(ROOT / 'public-health-epidemiology/index.html')
    lectures = {ref for ref in health.refs if ref.startswith("lectures/") and ref.endswith(".html")}
    assert len(lectures) == 114, "Check the 113 public health lectures and diagnostic"
    print("Public health lectures and diagnostic", len(lectures))
    for name in ("quantum-computing", "blockchain-crypto-stablecoins", "banking-treasury", "project-management"):
        folder = ROOT / name
        index = read(folder / "index.html").html
        order = re.findall(r'<a href="([^"]+\.html)"><small>\d+</small>', index)
        assert len(order) == len(set(order)) and order
        labs = 0
        for i, lesson in enumerate(order):
            page = read(folder / lesson)
            labs += int('class="lab"' in page.html)
            assert f"Lesson {i+1:02} of {len(order)}" in page.html, lesson
            assert all(link in page.refs for link in order[max(0, i-1):i] + order[i+1:i+2]), lesson
        summary = f"{len(order)} lessons · {labs} labs"
        assert summary in index and summary in read(ROOT / "index.html").html, name
        print(name, summary)


if __name__ == "__main__":
    links()
    check_ai()
    check_outlines()
