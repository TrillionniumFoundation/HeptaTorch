from pathlib import Path
import importlib.util
path=Path(__file__).resolve().parent/'runtime.py'
spec=importlib.util.spec_from_file_location('resource7_successor_loader',path)
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
raise SystemExit(mod.execute('adapter'))
