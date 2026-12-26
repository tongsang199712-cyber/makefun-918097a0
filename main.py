"""Eight Arms, One Ramen Pot.

Copies the pre-rendered picture shipped beside this file (entry.png)
to /output/entry.png, as the competition rules require. Standard
library only, so it runs in the grader image without PIL.
"""

import shutil
from pathlib import Path


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    output_dir = Path("/output") if Path("/output").is_dir() else Path("output")
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / "entry.png"
    # Guard the local fallback: never copy the picture onto itself.
    if source.resolve() != destination.resolve():
        shutil.copyfile(source, destination)
    print(destination)


if __name__ == "__main__":
    main()
