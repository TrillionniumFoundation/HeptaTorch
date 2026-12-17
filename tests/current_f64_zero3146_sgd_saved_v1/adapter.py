"""Keep the actual v2 reference and whole Model/engine; install final candidate admission."""
import importlib.util,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE=ROOT/"tests/unified3131_sgd_saved_v2"
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path)
 module=importlib.util.module_from_spec(spec);sys.modules[name]=module
 spec.loader.exec_module(module);return module
def install():
 for name in ("binding","paired_readback"):
  prior=sys.modules.get(name)
  if prior is not None and Path(prior.__file__).resolve()!=HERE/(name+".py"):
   raise ValueError("candidate admission must precede every original numeric module")
 if sys.modules.get("binding") is not None and sys.modules.get("paired_readback") is not None:
  return sys.modules["binding"]
 sys.path.insert(0,str(HERE))
 binding=load("binding",HERE/"binding.py")
 load("paired_readback",HERE/"paired_readback.py")
 sys.path.insert(0,str(BASE))
 binding.need(binding.HERE==BASE and binding.ROOT==ROOT,"same real reference producer and original physical paths")
 return binding
