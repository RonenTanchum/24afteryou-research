"""Audit the published offline comparison. No network or third-party modules."""
import base64
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows(filename):
    with (HERE / filename).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def detail(data, row):
    bits = base64.b64decode(data["bits"][row["mask"]], validate=True)
    return sum(not (bits[i // 8] & (128 >> (i % 8))) for i, _, _ in data["detail"])


def main():
    html = (HERE / "index.html").read_text(encoding="utf-8")
    data = json.loads(html.split("const d=", 1)[1].split(";\nconst $", 1)[0])
    cases = rows("scenarios.csv")
    assert len(cases) == len(data["rows"]) == 960
    assert len(set(data["positions"])) == 3165 + 17678
    assert len({i for i, x, y in data["detail"]}) == len(data["detail"]) == 98
    study = {}
    for record, r in zip(cases, data["rows"]):
        assert record == {k: str(v) for k, v in r.items()}
        key = (r["policy"], r["placement"], r["stock"], r["delay"], r["half"], r["reach"])
        assert key not in study
        study[key] = r
        if r["stock"] == 0:
            assert r["gesture"] == 0 and r["white"] == r["seam"] == 100
            assert detail(data, r) == 98

    late, early = "Narrow at the gap", "Narrow in advance"
    counts = [detail(data, study[name, "shift", 1, 0, 10, 120]) for name in (late, early)]
    assert counts == [77, 89]
    print("Pixels kept out of 98, on arrival and in advance", counts)
    reference = study["All turns", "base", 1, 0, 10, 120]
    before = study[early, "base", 1, 0, 10, 120]
    assert before["length_pct"] == study[late, "base", 1, 0, 10, 120]["length_pct"]
    print(f"Turn length {before['length_pct']:.1f}%")
    print(f"Matched directional contrast {100 * before['gesture'] / reference['gesture']:.1f}%")
    delayed = study["All turns", "base", 1, 20, 10, 120]
    print(f"Effect of a pause {delayed['seam'] - reference['seam']:+.2f} percentage points")
    results = rows("response.csv")
    assert len(results) == 8
    for cut, expected in [("0.25", [104, 128]), ("0.1", [92, 128])]:
        wide = {r["policy"]: r for r in results if r["test"] == "wider" and r["threshold"] == cut}
        assert [int(wide[name]["passing"]) for name in (late, early)] == expected
        assert all(int(r["cases"]) == 128 for r in wide.values())
        print(f"At opacity {cut}, passing scenarios out of 128", expected)


if __name__ == "__main__":
    main()
