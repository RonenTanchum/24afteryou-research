"""Check V9 summary tables and offline reader. Run with Python 3.9+."""
from pathlib import Path
import csv
import json

HERE = Path(__file__).resolve().parent


def table(name):
    with (HERE / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def sky(width):
    rows = {r["case"]: r for r in table("overlap")
            if r["width_mm"] == width and r["window"] == "sky"}
    visits = []
    for key in ("single", "pressure", "mixed"):
        r = rows[key]
        counts = [int(r[t]) for t in ("unreached", "once", "twice", "3_or_4", "5_plus")]
        assert sum(counts) == int(r["cells"]) == 620 * 95
        assert int(r["gained_vs_single"]) == int(r["lost_vs_single"]) == 0
        visits.append(counts)
    baseline, contact, flow = visits
    assert baseline == contact and contact[0] == flow[0]
    extra = sum(flow[2:]) - sum(contact[2:])
    assert extra == contact[1] - flow[1]
    print(f"{width} mm   reached {620*95-flow[0]:,}   net additional repeated cells {extra:,}")
    return extra


def brightness():
    html = (HERE / "index.html").read_text(encoding="utf-8")
    embedded = json.loads(html.split("const data=", 1)[1].split(", pictures=", 1)[0])
    values = {}
    for r in table("thresholds"):
        k, t = r["case"], r["threshold_lt"]
        v = float(r["dark_pct"])
        assert 0 <= v <= 100 and embedded[k][t] == v
        values.setdefault(k, {})[int(t)] = v
    assert len(values) == 6
    for series in values.values():
        assert sorted(series) == list(range(60, 161, 5))
        assert [series[t] for t in sorted(series)] == sorted(series.values())
    diff = {t: values["mixed"][t] - values["pressure"][t] for t in range(60, 161, 5)}
    assert diff[110] > 0 > diff[115]
    for t in (90, 120):
        print(f"Cut {t}   flow minus contact {diff[t]:+.2f} percentage points")
    for k in ("v8-reach", "v9-reach", "v9-limited"):
        print(f"{k}   {values[k][120]:.2f}% below 120")


def alignment():
    rows = [r for r in table("directions") if r["radius_mm"] == "8"
            and int(r["end_mm_exclusive"]) - int(r["start_mm"]) == 8]
    assert len(rows) == 4 and sum(int(r["segments"]) for r in rows) == 2665
    for r in rows:
        change = float(r["control_deg"]) - float(r["turn_deg"])
        assert abs(change - float(r["difference_deg"])) < .002
        print(f'{r["start_mm"]}–{r["end_mm_exclusive"]} mm   {change:.1f}° closer')


def cost():
    rows = {r["stage"]: r for r in table("versions")}
    a, b = rows["pressure"], rows["mixed"]
    delta = [float(b[k]) - float(a[k]) for k in ("strokes", "pickups", "motion_min")]
    assert delta[:2] == [139, 29]
    print(f"Flow adds {delta[0]:.0f} strokes, {delta[1]:.0f} pickups, {delta[2]:.2f} model minutes")


if __name__ == "__main__":
    assert sky("6") == 4406
    assert sky("7.5") == 2964
    brightness()
    alignment()
    cost()
