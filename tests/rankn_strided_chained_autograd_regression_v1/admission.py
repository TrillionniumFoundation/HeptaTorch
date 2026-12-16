"""Strict shared admission for unchanged direct-view gates on the new chain image."""
import hashlib
import importlib.util
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
CHAIN=HERE.parent/"rankn_strided_chained_autograd_fix_v1/native.py"
CHAIN_SHA="2cef6384ac467d3e7cc36fd3af0cc0b002c659c77a1edc08f7660b3e7de735c0"
SOURCE="140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7"
NATIVE="862c6a44dcf6797e2dbba84ad310c10bdcae0b79001d7c1609498c6b319f7a80"
def identity(path):
 raw=Path(path).read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
raw=CHAIN.read_bytes()
if hashlib.sha256(raw).hexdigest()!=CHAIN_SHA:raise ValueError("whole fixed new-chain image admission")
spec=importlib.util.spec_from_file_location("chain2414_complete_image_admission",CHAIN)
chain=importlib.util.module_from_spec(spec);spec.loader.exec_module(chain)
if CHAIN.read_bytes()!=raw:raise ValueError("complete admission source unchanged through import")
configured=False
def configure(options):
 global configured
 if (options.source_sha256,options.native_sha256)!=(SOURCE,NATIVE):
  raise ValueError("exact new source and native images")
 configured=True
def source_proof():
 raw=(HERE/"entrypoints.json").read_bytes();value=json.loads(raw)
 if value["native_entrypoint"]!=identity(HERE/"native.py") or value["admission"]!=identity(Path(__file__)):
  raise ValueError("entire current entrypoint and admission producer identities")
 if value["native_entrypoint_original"]!=identity(HERE.parent/"rankn_strided_autograd_fix_v1/native.py"):
  raise ValueError("whole original entrypoint identity")
 for row in value["unchanged_entrypoints"]:
  original=HERE.parent/"rankn_strided_autograd_fix_v1"/row["name"]
  copied=HERE/row["name"]
  if identity(original)!=row["identity"] or copied.read_bytes()!=original.read_bytes():
   raise ValueError("every original direct-view entrypoint preserved byte for byte")
 if (HERE/"entrypoints.json").read_bytes()!=raw:raise ValueError("entire original entrypoint proof unchanged")
 return value
def producer_paths():
 proof=source_proof()
 paths=set(chain.producer_paths())
 paths.update(HERE/name for name in ("admission.py","native.py","derive.py","native-edits.json",
  "targeted.py","version.py","replay.py","targeted_replay.py","negative.py","targeted_negative.py","entrypoints.json"))
 paths.update(HERE.parent/"rankn_strided_autograd_fix_v1"/name for name in
  ("native.py","derive.py","native-edits.json","targeted.py","version.py","replay.py","targeted_replay.py",
   "negative.py","targeted_negative.py"))
 return sorted(paths)
def bind(binary,report):
 if not configured:raise ValueError("explicit new image identities configured before admission")
 proof=source_proof()
 inputs={str(p.resolve()):identity(p) for p in producer_paths()}
 value=chain.bind(binary,report)
 if value["functions"]!=2414:raise ValueError("exact successor function census")
 if any(identity(p)!=pin for p,pin in inputs.items()):raise ValueError("whole admission sources unchanged")
 return dict(value,admission_derivation=proof,admission_producers=inputs)
