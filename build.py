"""Rebuild exact historical HTML or the current candidate offline release. Python 3, no external dependencies."""
import argparse, base64, hashlib, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent
def joined(path, pattern):
    files = sorted(path.glob(pattern))
    if not files:
        raise ValueError(f"No parts: {path}/{pattern}")
    return b"".join(p.read_bytes() for p in files)
def check(data, expected):
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected:
        raise ValueError(f"SHA256 mismatch {actual} != {expected}")
    return data
def git_blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
HASHES = {
    "pavilion": "01d91722a54eb9db63401c6b65d95a20f8ed5f19bdc99f7c88f88fb730b200d6",
    "island": "dd9c7280dd607439e72c6b4f22c25fb754500258213c9d90a4e16ce64f847749",
    "workshop": "a75a1e06b422ce6e4b7aa42788b622981f5858310312ab7403dc2b1a89d6a1a4",
}
def assets():
    raw = check(joined(ROOT / "archive/pavilion", "part-*.txt"), HASHES["pavilion"]).decode("utf-8")
    ref = re.search(r"data:image/png;base64,[A-Za-z0-9+/=]+", raw).group(0)
    geometry = re.search(r"const data=(\[.*?\]);", raw, re.S).group(1)
    check(base64.b64decode(ref.split(",",1)[1]), "7252dca32ac17daab17f4de1aba94d8021393281b580f7e275599f07fd739e19")
    return raw, ref, geometry
def archive(name):
    raw, ref, geometry = assets()
    if name == "pavilion":
        return raw.encode("utf-8")
    template = (ROOT / "archive" / name / "template.html").read_text(encoding="utf-8")
    if name == "workshop":
        positions = iter(json.loads(joined(ROOT / "archive/workshop", "positions-*.txt")))
        def restore(m):
            value = next(positions)
            return m.group(0) if value is None else '"v":"' + value + '"'
        geometry = re.sub(r'"v":"([^"]+)"', restore, geometry)
        if next(positions, "end") != "end":
            raise ValueError("Unconsumed historical mesh positions")
    return check(template.replace("@@REFERENCE@@", ref).replace("@@GEOMETRY@@", geometry).encode("utf-8"), HASHES[name])
def offline():
    _, ref, geometry = assets()
    drawing_b64 = "".join((ROOT / "assets" / f"original-six-characters.png.b64.part-{i:02d}").read_text(encoding="ascii") for i in (1,2,3))
    check(base64.b64decode(drawing_b64, validate=True), "a9d15c156fdc474275d99327c68e602018add369e9a6f8b9fe73e0442af3edaa")
    vendor = ROOT / "vendor/three"
    core = joined(vendor, "three.module.min-*.txt")
    orbit = (vendor / "OrbitControls.js").read_bytes()
    license = (vendor / "LICENSE").read_bytes()
    for data, expected in [(core,"282d1087068fab752a7e59b65aaa61c8b0a4be8c"), (orbit,"7360aab9b347eb677b0ea1a18655c5b86626d29d"), (license,"d33709fbf00f10b928bae20baf72a5c6da92d03a")]:
        if git_blob(data) != expected:
            raise ValueError("Vendored upstream file differs from pinned Git blob")
    def uri(data):
        return "data:text/javascript;base64," + base64.b64encode(data).decode("ascii")
    imports = json.dumps({"imports":{"three":uri(core), "three/addons/controls/OrbitControls.js":uri(orbit)}}, separators=(",",":"))
    template = (ROOT / "src/template.html").read_text(encoding="utf-8")
    sim = (ROOT / "src/simulation.cjs").read_text(encoding="utf-8")
    scene = (ROOT / "src/scene.js").read_text(encoding="utf-8")
    # Source-generated material plates; retain source pixels in the repository.
    # Offline HTML inlines the exact tile atlas and makes no network requests.
    material_b64 = (ROOT / "assets/material-atlas.webp.b64").read_text(encoding="ascii").strip()
    material_bytes = check(base64.b64decode(material_b64), "0cbb854a7e71c7ada047f7d51c666e1444103bf69b5276c5b4242b4b3f309617")
    scene = scene.replace("@@MATERIAL_ATLAS@@", base64.b64encode(material_bytes).decode("ascii"))
    module = "const data="+geometry+";\n"+sim+"\n"+scene
    # The MIT licence is retained in the distribution and the unmodified vendored files.
    return (template.replace("@@REFERENCE@@",ref).replace("@@ORIGINAL_DRAWING@@", "data:image/png;base64," + drawing_b64).replace("@@MATERIAL_ATLAS@@",material_b64).replace("@@IMPORTMAP@@",imports).replace("@@MODULE@@",module) + "\n<!--\n" + license.decode("utf-8") + "\n-->\n").encode("utf-8")
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive",choices=list(HASHES))
    parser.add_argument("--output",type=Path,default=ROOT/"dist/clay-world.html")
    args=parser.parse_args()
    data=archive(args.archive) if args.archive else offline()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_bytes(data)
    print(args.output, len(data), hashlib.sha256(data).hexdigest())
