"""Prepare verified upstream inputs in the temporary Bifrost checkout."""
import os
from pathlib import Path

v = os.environ["SHEN_KERNEL"]
src = Path(os.environ["BIFROST_KERNEL"])
sha = os.environ["BIFROST_SHA256"]
if (src / "VERSION").read_text().strip() != v:
    raise SystemExit("kernel version mismatch")

def edit(name, old, new):
    path = Path(name)
    text = path.read_text()
    if text.count(old) != 1:
        raise SystemExit(f"review changed anchor in {name}: {old}")
    path.write_text(text.replace(old, new))

import shutil
def replace_tree(source, dest):
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src / source, dest)

def install_kl(folder):
    for old in folder.glob("*.kl"):
        if old.name != "backend.kl":
            old.unlink()
    for path in (src / "klambda").glob("*.kl"):
        shutil.copy2(path, folder)
    (folder / "PROVENANCE.md").write_text(
        f"ShenOSKernel {v} from Shen-Language/shen-sources tag shen-{v}.\n"
        f"Archive SHA-256 `{sha}`. Local backend.kl, if present, is a port fixture.\n")

import json
import re
old = json.loads(Path("bifrost-upgrade.json").read_text())["baseline"]
root = Path("shen-ocaml")
install_kl(root / "kernel")
# The OCaml test tree also contains port-specific fixtures.
suite = root / "test/shen"
fixtures = {name: (suite / name).read_bytes() for name in ["tiny.shen", "two.txt"]}
replace_tree("tests", suite)
for name, data in fixtures.items():
    if (suite / name).exists():
        raise SystemExit(f"review release collision with fixture {name}")
    (suite / name).write_bytes(data)
edit(root / "test/test_native_kernel.ml", f'(Str "{old}")', f'(Str "{v}")')
expected = int(os.environ["SHEN_BARE_COUNT"])
if expected <= 0:
    raise SystemExit("invalid bare suite count")
script = root / "scripts/check_kernel_suite.py"
prior = re.findall(r'expected=(\d+),', script.read_text())
if len(prior) != 1:
    raise SystemExit("review previous suite count")
edit(script, f'totals.get("passed") == {prior[0]}', f'totals.get("passed") == {expected}')
edit(script, f"expected={prior[0]}", f"expected={expected}")

# This port replaces its single bundled kernel. Review the next candidate
# against the release that will be in this checkout after the PR merges.
profile = Path("bifrost-upgrade.json")
settings = json.loads(profile.read_text())
settings.update(baseline=v, digest=sha)
profile.write_text(json.dumps(settings, indent=2) + "\n")
