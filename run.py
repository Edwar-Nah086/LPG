"""LPG launcher."""
import os
import sys
from pathlib import Path

if __name__=="__main__":
    if "--self-test" in sys.argv:
        try:
            os.environ.setdefault("SDL_VIDEODRIVER","dummy")
            os.environ.setdefault("SDL_AUDIODRIVER","dummy")
            from lpg.selftest import run
            preview = sys.argv[sys.argv.index("--preview-dir")+1] if "--preview-dir" in sys.argv else None
            result=run(preview);status=0
        except Exception as error:
            result=f"FAIL: {type(error).__name__}: {error}";status=1
        if "--report" in sys.argv:Path(sys.argv[sys.argv.index("--report")+1]).write_text(result,encoding="utf-8")
        elif sys.stdout is not None:print(result)
        sys.exit(status)
    else:
        from lpg.game import launch
        launch()
