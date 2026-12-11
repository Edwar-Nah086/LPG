"""Keep third-party notices with the portable distribution."""
from pathlib import Path
import importlib.metadata as md
import shutil
import sys

target=Path(sys.argv[1])/"licenses";target.mkdir(parents=True,exist_ok=True)
license=Path(sys.base_prefix)/"LICENSE.txt"
if license.exists():shutil.copy2(license,target/"Python-LICENSE.txt")
for distname in ("pygame-ce","pyinstaller","pyinstaller-hooks-contrib","packaging","altgraph","pefile","pywin32-ctypes"):
    try:dist=md.distribution(distname)
    except md.PackageNotFoundError:continue
    for i,entry in enumerate(dist.files or []):
        if any(word in entry.name.lower() for word in ("license","copying","notice","lgpl")):
            path=Path(dist.locate_file(entry))
            if path.is_file():shutil.copy2(path,target/f"{distname}-{i}-{entry.name}")
