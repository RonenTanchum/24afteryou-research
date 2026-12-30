"""Author the four matched NCF tiles. No external artwork or scene assets."""

from pathlib import Path
from shutil import copyfile

ROOT = Path(__file__).resolve().parent
SEED = 214
CASES = ("static", "bare", "padded", "matte")
MARGIN = {"upper": 1, "step": True, "gain": "ramp"}


def rect(x, y, width, height, color=None):
    fill = f'<fill><paint><solid color="{color}"/></paint></fill>' if color else ""
    return (f'<shape><rect width="{width}" height="{height}" anchor-u="0" anchor-v="0" '
            f'offset-x="{x}" offset-y="{y}"/>{fill}</shape>')


def filter_xml(name, values):
    args = ""
    for k, v in values.items():
        if k == "gain" and v == "ramp":
            keys = "".join(f'<key frame="{t}" value="{g}" ease="linear"/>'
                           for t, g in ((0, 0), (4, 0), (20, 1), (28, 1), (44, 0)))
            keys += '<key frame="48" value="0"/>'
            args += ('<param name="gain" value="0"><animate attributeName="value" '
                     f'fill="freeze">{keys}</animate></param>')
        else:
            args += f'<param name="{k}" value="{v}"/>'
    return f"""<filter><shader href="./{name}.wgsl">
      <param name="frame" value="0">
        <animate attributeName="value" fill="freeze">
          <key frame="0" value="0" ease="linear"/><key frame="48" value="48"/>
        </animate>
      </param>
      {args}
    </shader></filter>"""


def probe(seed=SEED, step=False, pan=0, gain=1, upper=10):
    lines = ['<scene width="384" height="48" frame-rate="24" camera="view">',
             f'  <camera id="view" center-x="{192+pan}" center-y="24"/>']
    for j, case in enumerate(CASES):
        pad = 2 if case == "padded" else 0
        lines.append(f'  <!-- {case} -->')
        lines.append(f'  <group translate-x="{8+96*j}" translate-y="8">')
        for start, end in ((-pad, upper), (upper+1, 21), (22, 32+pad)):
            lines.append("    " + rect(0, start, 80, end-start, "#234458FF"))
        lines.append("    " + rect(10, 14, 60, 4, "#FFD879FF"))
        if case != "static":
            values = dict(seed=seed, stepTest=int(step), style=int(case=="matte"), gain=gain)
            lines.append("    " + filter_xml("gap", values))
        lines.append('    <mask type="geometry">' + rect(0, 0, 80, 32) + '</mask>')
        lines.append('  </group>')
    return "\n".join(lines + ["</scene>", ""])


def prepare(out):
    out.mkdir(parents=True, exist_ok=False)
    copyfile(ROOT/"gap.wgsl", out/"gap.wgsl")
    for name, settings in (("probe", {}), ("step", {"step": True}),
                           ("pan", {"pan": 3}), ("identity", {"gain": 0}),
                           ("alt", {"seed": SEED+1}),
                           ("margin", MARGIN)):
        (out/(name+".nothing")).write_text(probe(**settings), encoding="utf-8")


if __name__ == "__main__":
    (ROOT/"probe.nothing").write_text(probe(), encoding="utf-8")
    (ROOT/"margin.nothing").write_text(probe(**MARGIN), encoding="utf-8")
