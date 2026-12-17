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

root = Path("shen-ocaml")
install_kl(root / "kernel")
replace_tree("tests", root / "test/shen")
expected = int(os.environ["SHEN_BARE_COUNT"])
if expected <= 0:
    raise SystemExit("invalid bare suite count")
script = root / "scripts/check_kernel_suite.py"
edit(script, 'totals.get("passed") == 154', f'totals.get("passed") == {expected}')
edit(script, "expected=154", f"expected={expected}")
