"""Pack eight original PNGs and the reference into the offline viewer."""

import argparse
import base64
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
DATA = re.compile(r'(<script type="application/json" id="embedded">)(.*?)(</script>)', re.S)


def bundle(folder):
    names = ["target.png"]
    for mode in ("finite", "infinite"):
        names.extend(f"{mode}-{i}.png" for i in range(1, 4))
        names.append(f"fixed-{mode}.png")
    png, index = [], {}
    for name in names:
        data = base64.b64encode((folder / name).read_bytes()).decode("ascii")
        if data not in png:
            png.append(data)
        index[name] = png.index(data)
    return {"index": index, "png": png}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="replace embedded PNGs with local copies")
    args = parser.parse_args()
    path = HERE / "index.html"
    original = path.read_text(encoding="utf-8")
    match = DATA.search(original)
    if not match:
        raise ValueError("Missing viewer data section")
    new = bundle(HERE)
    if args.write:
        html = original[:match.start(2)] + json.dumps(new, indent=2) + original[match.end(2):]
        path.write_text(html, encoding="utf-8")
    elif json.loads(match[2]) != new:
        raise ValueError("Embedded files differ from the original PNGs")
    print("Verified offline viewer images.")


if __name__ == "__main__":
    main()
