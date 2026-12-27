import shutil
import subprocess
import sys
from pathlib import Path


def main(source: str, out_dir: str, verbose: bool = False) -> None:
    src, out = Path(source), Path(out_dir)
    if not src.exists():
        sys.exit(f"build.py: {src} not found")

    # Prefer the installed CLI; fall back to `python -m` for source checkouts
    cli = shutil.which("htmlxify")
    cmd = (
        [cli, str(src), str(out)]
        if cli
        else [sys.executable, "-m", "htmlxify.cli", str(src), str(out)]
    )
    if not verbose:
        cmd.append("--quiet")

    # htmlxify 1.0.6 writes <stem>.html/.css/.js/.html.map directly
    sys.exit(subprocess.run(cmd).returncode)


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        sys.exit("usage: build.py page.htmlxify out_dir [--verbose]")
    main(sys.argv[1], sys.argv[2], verbose="--verbose" in sys.argv[3:])
