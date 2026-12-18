"""Install the complete candidate admission before the unchanged numerical and Owner modules."""
import importlib.util,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/"tests/unified3131_sgd_saved_v2"
REFERENCE=ROOT/"tests/current_f64_sgd_strided_v2"
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path)
 m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 spec.loader.exec_module(m);return sys.modules[name]
def install():
 if "binding" in sys.modules:
  b=sys.modules["binding"]
  if Path(b.__file__).resolve()!=HERE/"binding.py":raise ValueError("new56 admission must precede every numeric import")
  return b
 sys.path.insert(0,str(HERE))
 b=load("binding",HERE/"binding.py")
 b._consumer_spec()
 b.need(b.HERE==REFERENCE and b.ROOT==ROOT,"actual new56 reference producer path")
 load("cases",REFERENCE/"cases.py")
 load("lifetime",ORIGINAL/"lifetime.py")
 load("model",ORIGINAL/"model.py")
 load("reader",HERE/"reader.py")
 load("engine",ORIGINAL/"engine.py")
 b.need(sys.modules["engine"].DERIVATION["effective_sha256"]=="0509fee769b5c48e17cafc3783b427f889e9b6c634982d223c314e2f9c721136","entire original numerical and lifetime engine")
 b.need("torch" not in sys.modules,"native and pure source import never uses Torch")
 return b
