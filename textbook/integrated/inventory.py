"""The five projects and their optional web lessons and archived examples."""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COURSE = ROOT / "integrated"
WEB = "https://corporalcupcake.github.io/learning-center/courses/"
WORKSHOPS = json.loads((COURSE / "resources/workshops.json").read_text(encoding="utf-8"))
ARCHIVE = ("https://github.com/CorporalCupcake/learning-center/blob/"
           "5f57be153bce187393415c54b26cd654dccac696/textbook/integrated/library/")


def notebooks():
    names = [f"{p['folder']}/{slug}.ipynb" for p in WORKSHOPS for slug, *_ in p["workshops"]]
    assert len(WORKSHOPS) == 5 and all(len(p['workshops']) == 4 for p in WORKSHOPS)
    assert all(Path(name).name.startswith(f"{i:02}-") for i, name in enumerate(names, 1))
    assert {Path(name).stem for name in names} == {p.stem for p in (HERE/'core').glob('*.md')}
    return names
