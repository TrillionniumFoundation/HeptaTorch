import io,json,runpy,sys
from pathlib import Path
root=Path(__file__).resolve().parent
raw=(root/"config.json").read_bytes()
json.loads(raw)
sys.stdin=io.StringIO(raw.decode("utf-8"))
runpy.run_path(str(root/"native-controller.py"),run_name="__main__")
