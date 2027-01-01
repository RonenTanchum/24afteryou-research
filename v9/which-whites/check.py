"""Verify the published summary, without any dependencies or controller."""
import csv, json, pathlib, re
base = pathlib.Path(__file__).parent
def read(file):
    with (base / file).open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))
rows = read("responses.csv")
groups = read("groups.csv")
assert sum(int(g["openings"]) for g in groups) == 826
assert sum(int(g["pixels"]) for g in groups) == 51536
assert len(rows) == len({(r["treatment"], r["placement"], r["half_life_min"], r["pigment"]) for r in rows}) == 72
embedded = json.loads(re.search(r"const rows=(.*?),el=id=>", (base/"index.html").read_text()).group(1))
assert [{k: str(v) for k,v in row.items()} for row in embedded] == rows
for r in rows:
    assert 0 <= int(r["covered"]) <= int(r["light_pixels"]) == 31067
    assert 0 <= int(r["protected_covered"]) <= int(r["protected_pixels"]) == 20469
shown = [r for r in rows if (r["placement"],r["half_life_min"],r["pigment"]) == ("shifted","30","archive")]
assert [round(float(r["movement_pct"]),1) for r in shown] == [73.6,89.7,80.3]
assert [round(100*(1-int(r["covered"])/31067),1) for r in shown] == [100,36.9,83.3]
assert int(shown[1]["covered"])-int(shown[2]["covered"]) == 14390
assert all(int(r["protected_covered"]) == 0 for r in shown)
print("Verified the 72 published results, 826 openings and shifted comparison.")
