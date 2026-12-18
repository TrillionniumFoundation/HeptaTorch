import io,json,runpy,sys
from pathlib import Path
here=Path(__file__).resolve().parent
raw=(here/"config.json").read_text()
sys.stdin=io.StringIO(raw)
sys.argv=[str(here/"native-controller.py")]
runpy.run_path(str(here/"native-controller.py"),run_name="__main__")
