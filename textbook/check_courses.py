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
COURSES_DIR = ROOT / "courses"
AI = COURSES_DIR / "ai-machine-learning"
AI_SOURCE = ROOT / "textbook/ai-machine-learning"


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
    files = [home, ROOT / "integrated/index.html", *COURSES_DIR.rglob("*.html")]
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


def check_chapter(path, manuscript, leads):
    source = (ROOT / "textbook/chapters" / f"{manuscript}.md").read_text()
    numbers = re.findall(r"^## (\d+\.\d+) ", source, re.M)
    methods = re.findall(
        r'<(?:section|div) class="method" id="([^"]+)"><p class="worked">(.*?)</p>\s*<h2>',
        read(path).html,
    )
    assert numbers and len(methods) == len(numbers), path
    for number, (anchor, text) in zip(numbers, methods):
        assert leads.pop(number) == unescape(text), (path, number)
        if path.parent == AI:
            assert "#" + anchor in read(path).refs, (path, anchor)
    assert len({anchor for anchor, _ in methods}) == len(numbers), path
    return len(numbers)


def check_ai():
    home = AI / "index.html"
    lessons = [AI / f for f in read(home).lessons]
    assert len(lessons) == len(set(lessons)) and lessons
    assert f"{len(lessons)} lessons" in read(ROOT / "index.html").html
    first_unit = read(home).html.split('id="unit-1">')[1].split('</details>')[0]
    assert "Data science and statistics" in first_unit
    for filename in re.findall(r'data-key="[^"]+" href="([^"]+)"', first_unit):
        assert not re.search(r'\b(python|sql|numpy|pandas)\b|<pre>', read(AI / filename).html, re.I), filename
    for name in ("time-series", "forecast-models", "forecast-replay", "forecast-risk"):
        assert AI / (name + ".html") in lessons, name
    for workshop, anchor in (("neighbors", "a-tiny-trial"), ("pilot", "what-would-you-report-before-seeing-the-answers")):
        assert anchor in read(AI / f"{workshop}.html").ids, workshop
    cases = json.loads((AI_SOURCE / "cases.json").read_text())
    assert len(cases) == 186
    transfers = json.loads((AI_SOURCE / "transfers.json").read_text())
    dialogues = json.loads((AI_SOURCE / "dialogues.json").read_text())
    assert {p.name for p in lessons if p.parent == AI / "practice"} == set(dialogues)
    assert set(dialogues) == set(cases) - transfers.keys()
    methods = 0
    leads = json.loads((AI_SOURCE / "section-examples.json").read_text())
    fallback = (ROOT / "404.html").read_text()
    bookmarks = json.loads(fallback.split('id="bookmarks">')[1].split('</script>')[0])
    for old, dest in bookmarks.items():
        if isinstance(dest, list):
            assert old == 'case-' + dest[0] and set(dest) <= cases.keys(), old
            continue
        page, _, anchor = dest.partition('#')
        assert (COURSES_DIR / page).is_file(), (old, dest)
        if anchor:
            assert anchor in read(COURSES_DIR / page).ids, (old, dest)
    for name, target in transfers.items():
        dest = COURSES_DIR / target
        assert dest.name in read(dest.parent / "index.html").refs, target
        if name in cases:
            assert cases[name]["example"] in unescape(read(dest).html), target
            redirect = AI / "practice" / name
        else:
            methods += check_chapter(dest, Path(name).stem[-2:], leads)
            redirect = AI / name
        assert target == bookmarks[redirect.relative_to(AI).as_posix()].split("#")[0], name
    chapters = json.loads((AI_SOURCE / "chapter-dialogues.json").read_text())
    assert {p.name for p in lessons if p.name.startswith("reference-")} == {
        f"reference-{key}.html" for key in chapters
    }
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
            dialogue = dialogues[path.name]
            assert len(dialogue) >= 6 and len(dialogue) % 2 == 0, path
            assert '<div class="application" id="calculation">' in opening, path
            for step, question in enumerate(dialogue[4::2], 1):
                target = 'further' if step == 1 else f'further-{step}'
                assert f'<h2 id="{target}">{question}</h2>' in opening, path
                assert '#' + target in page.refs, path
            for paragraph in dialogues[path.name]:
                assert paragraph in opening, path
            assert {"reason", "try", "calculation"} <= page.ids, path
            assert 'class="lesson-head"' not in page.html, path
            assert 'id="bank"' not in page.html, path
        if path.name.startswith("reference-"):
            opening = unescape(page.html.split('id="methods"')[0])
            for paragraph in chapters[path.stem[-2:]]:
                assert paragraph in opening, path
            methods += check_chapter(path, path.stem[-2:], leads)
        previous, path = path, (path.parent / urlsplit(page.relations["next"]).path).resolve()
    assert path == home
    assert not leads, "Unused section introductions"
    print(f"Verified {len(dialogues)} lesson dialogues and {methods} sections across AI, Banking and PM")
    with (AI / "topic-index.csv").open(newline="", encoding="utf-8") as f:
        topics = list(csv.DictReader(f))
    with (AI_SOURCE / "topic-index.csv").open(newline="", encoding="utf-8") as f:
        original = list(csv.DictReader(f))
    assert len(original) == len({r["Original ID"] for r in original}) == 1225
    retained = set()
    for row in original:
        file = "reference-" + Path(row["Original manuscript"]).stem + ".html"
        if file in transfers:
            assert "section-" + row["Section line"] in read(COURSES_DIR / transfers[file]).ids, row
        else:
            retained.add(row["Original ID"])
    assert len(topics) == len(retained) and {r["Original ID"] for r in topics} == retained
    for row in topics:
        filename, anchor = row["Location"].split("#")
        chapter = AI / filename
        assert lessons[int(row["Lesson"]) - 1] == chapter, row
        assert anchor in read(chapter).ids, row
        assert row["Location"] in read(AI / "topics.html").html, row
    print(f"Verified the {len(lessons)}-lesson AI sequence, {len(cases)} embedded examples and all {len(original)} topic destinations across AI, Banking and PM")


def check_outlines(courses):
    home = read(ROOT / "index.html")
    expected = {f"{name}/index.html" for name in courses}
    assert {ref for ref in home.refs if ref.endswith("/index.html")} == {f"courses/{path}" for path in expected} | {"integrated/index.html"}
    navigation = (COURSES_DIR / "assets/courses.js").read_text()
    assert set(re.findall(r"'([\w-]+/index\.html)'", navigation)) == expected
    for name in courses:
        if name == "ai-machine-learning":  # Validated separately by check_ai.
            continue
        folder = COURSES_DIR / name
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
    from build_tutoring import COURSES, publish
    links()
    check_ai()
    check_outlines(COURSES)
    print('Checked', sum(publish(course, check=True) for course in COURSES),
          'lesson endings against their teaching manuscripts')
