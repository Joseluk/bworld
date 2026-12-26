"""Exercise the optional adapter against a local becs checkout, without changing either source tree."""

import argparse
import io
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("becs", type=Path, help="path to the becs repository")
    parser.add_argument("--rev", help="read a committed becs revision instead of files in progress")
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
        if args.rev:
            git = ["git", "-C", str(args.becs.resolve())]
            rev = subprocess.check_output(
                [*git, "rev-parse", "--verify", "--end-of-options", args.rev + "^{commit}"], text=True
            ).strip()
            print(f"Testing becs {rev}", flush=True)
            archive = subprocess.check_output([*git, "archive", "--format=zip", rev, "pkg/becs"])
            with zipfile.ZipFile(io.BytesIO(archive)) as files:
                files.extractall(workspace)
        else:
            shutil.copytree(source, workspace / "pkg" / "becs")
        shutil.copytree(ROOT / "pkg" / "bworld", workspace / "pkg" / "bworld")
        shutil.copytree(ROOT / "adapters" / "becs", workspace / "pkg" / "bworld-becs")
        for command in (["check"], ["lint"], ["test", "--release", "-k", "becs adapter"]):
            subprocess.run(["blood", *command], cwd=workspace, check=True)


if __name__ == "__main__":
    main()
