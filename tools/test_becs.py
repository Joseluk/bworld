"""Exercise the optional adapter against a local becs checkout, without changing either source tree."""

import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("becs", type=Path, help="path to the becs repository")
    args = parser.parse_args()
    source = args.becs.resolve() / "pkg" / "becs"
    if not (source / "package.blood").is_file():
        parser.error(f"no package.blood under {source}")

    # Blood 0.0.23 resolves local packages within a single workspace.
    target = ROOT / "target"
    target.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target, prefix="becs-") as directory:
        workspace = Path(directory)
        (workspace / "workspace.blood").write_text('Workspace { members: ["pkg/*"] }\n', encoding="utf-8")
        for name, folder in (
            ("becs", source),
            ("bworld", ROOT / "pkg" / "bworld"),
            ("bworld-becs", ROOT / "adapters" / "becs"),
        ):
            shutil.copytree(folder, workspace / "pkg" / name)
        for command in (["check"], ["lint"], ["test", "--release", "-k", "saved target"]):
            subprocess.run(["blood", *command], cwd=workspace, check=True)


if __name__ == "__main__":
    main()
