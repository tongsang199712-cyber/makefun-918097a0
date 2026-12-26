"""Serve up the ramen picture.

"Eight Arms, One Ramen Pot" was rendered in advance; the finished
image travels with this repository as entry.png.  The grading image
carries no third-party image packages, so delivery here is done with
nothing beyond the standard library: read the bundled file, confirm
it really is a PNG, then write those bytes out again into the output
folder as a brand-new, world-readable file.
"""

import os
from pathlib import Path

SIGNATURE = bytes((0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A))
ARTWORK = "entry.png"


def destination_folder():
    """Honour MAKEFUN_OUTPUT_DIR, then /output, then ./output."""
    from_env = (os.getenv("MAKEFUN_OUTPUT_DIR") or "").strip()
    if from_env:
        # Tolerate stray whitespace and a leading ~ in the setting.
        return Path(from_env).expanduser()
    system_output = Path("/output")
    if system_output.is_dir():
        return system_output
    return Path("output")


def bundled_bytes():
    """Load the artwork that sits alongside this script."""
    here = Path(__file__).resolve().parent
    artwork_path = here / ARTWORK
    try:
        blob = artwork_path.read_bytes()
    except OSError as exc:
        raise RuntimeError(f"cannot read bundled artwork {artwork_path}") from exc
    if blob[: len(SIGNATURE)] != SIGNATURE:
        raise RuntimeError(f"{artwork_path} lacks a PNG signature; refusing to deliver")
    return blob


def deliver():
    blob = bundled_bytes()
    folder = destination_folder()
    folder.mkdir(parents=True, exist_ok=True)
    out_path = folder / ARTWORK
    # Deliberately a plain write of fresh bytes: copying with preserved
    # metadata could carry over a read-only mode from the repo mount.
    out_path.write_bytes(blob)
    out_path.chmod(0o644)
    # Read the size back so a truncated write fails loudly here rather
    # than surfacing later as a mysteriously broken picture.
    written = out_path.stat().st_size
    if written != len(blob):
        raise RuntimeError(
            f"short write to {out_path}: {written} of {len(blob)} bytes"
        )
    print(f"delivered {out_path} ({len(blob)} bytes)")


if __name__ == "__main__":
    deliver()
