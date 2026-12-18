"""Install the independently bound successor before any immutable numeric imports."""
import importlib.util,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE=ROOT/"tests/f64_retained_optimizer_v2"
def load(name,path):
 prior=sys.modules.get(name)
 if prior is not None:
  if Path(prior.__file__).resolve()!=path.resolve():raise ValueError("mixed retained96 candidate modules")
  return prior
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
 sys.modules[name]=module;spec.loader.exec_module(module);return module
def install():
 sys.path.insert(0,str(HERE))
 binding=load("binding",HERE/"binding.py")
 sys.path.insert(0,str(BASE))
 binding.need(binding.HERE==BASE and binding.SUCCESSOR_HERE==HERE,"immutable physical reference and explicit successor")
 return binding
def numeric():
 binding=install();load("engine",HERE/"engine.py");return binding
