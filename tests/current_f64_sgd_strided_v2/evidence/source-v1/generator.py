#!/usr/bin/env python3
import copy,hashlib,json,shutil
from pathlib import Path
SRC=Path("/tmp/HeptaTorch-strided56-local-source-v1/repository")
SHARED=Path("/tmp/HeptaTorch-current3150-shared-source-v1/repository")
BASE=Path("/tmp/HeptaTorch-strided56-warning-source-v2")
ROOT=BASE/"repository";OLD=ROOT/"tests/current_f64_sgd_strided_v1";HERE=ROOT/"tests/current_f64_sgd_strided_v2"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(b if isinstance(b,bytes) else b.encode())
def js(path,value):write(path,json.dumps(value,indent=2)+chr(10))
def derive(raw,edits,label):
 text=raw.decode()
 for before,after,count in edits:
  need(text.count(before)==count and before!=after and after not in text,label+" forward");text=text.replace(before,after)
 recovered=text
 for before,after,count in reversed(edits):
  need(recovered.count(after)==count,label+" reverse");recovered=recovered.replace(after,before)
 need(recovered.encode()==raw,label+" entire inverse")
 return text.encode(),dict(original=pin(raw),derived=pin(text.encode()),edits=edits,whole_original_inverse=True)
BASE.mkdir(exist_ok=False);shutil.copytree(SRC,ROOT);HERE.mkdir()
oldwarning=SHARED/"tests/unified3131_sgd_saved_v2"
warning_raw=(oldwarning/"warning_admission.py").read_bytes()
need(pin(warning_raw)==dict(bytes=10796,sha256="846fc1e2e0aab639a1c37d005d87d1c8ddf0c212c79e4ec5d95e3a5fa904d7f8"),"whole old warning admission")
warning_edits=[
 ("heptatorch.unified3131.sgd-saved.warning-admission.v2","heptatorch.current3151.sgd-strided.warning-admission.v2",1),
 ("dict(cases=56, events=224, backwards=144, emitted_warnings=1)","dict(cases=56, events=392, backwards=168, emitted_warnings=1)",1),
 ('recipe["numel"] == 0','recipe["numel"] == expected["numel"]',1),
 ("only the actual empty layout that emitted the strict warning","only the actual singleton layout that emitted the strict warning",1),
 ('snapshot["numel"] == 0','snapshot["numel"] == specification["warning"]["numel"]',1),
 ("(224, 144, 1)","(392, 168, 1)",1),
 ("heptatorch.unified3131.sgd-saved.complete-warning-readback.v2","heptatorch.current3151.sgd-strided.complete-warning-readback.v2",1)]
warning_new,warning_inverse=derive(warning_raw,warning_edits,"warning metadata successor")
write(HERE/"warning_admission.py",warning_new)
for name in ["warning_admission.py","warning-lock.json"]:write(ROOT/"tests/unified3131_sgd_saved_v2"/name,(oldwarning/name).read_bytes())
spec=json.loads((oldwarning/"warning-lock.json").read_bytes())
for item in spec["Torch_sources"]:write(ROOT/item["repository_path"],(SHARED/item["repository_path"]).read_bytes())
strictpath="tests/current_f64_sgd_strided_v1/evidence/actual-reference-v1-strict-failure/actual-Torch.stderr"
strict=Path("/tmp/HeptaTorch-strided56-strict-warning-original.txt").read_bytes()
need(pin(strict)==dict(bytes=549,sha256="8e24cd3ba7a71c088033d86f3e6c0ef65f3340bad070e42f2da674768a239f49"),"whole actual strict warning")
write(ROOT/strictpath,strict)
spec["schema"]="heptatorch.current3151.sgd-strided.warning-admission.v2"
spec["population"]=dict(cases=56,events=392,backwards=168,emitted_warnings=1)
spec["original_strict_stderr"]=dict(repository_path=strictpath,**pin(strict))
spec["original_strict_failure_commit"]="8a02fae2a1fd7d73bf312bfed438ff11dcba448f"
body=strict.decode().split(": UserWarning: ",1)[1]
message=body.rsplit("\n  return Variable._execution_engine.run_backward(",1)[0]
spec["warning"].update(message=message,shape=[2,1,2,3],strides=[1,0,6,2],numel=12,formatted_bytes=len(strict),formatted_sha256=hashlib.sha256(strict).hexdigest(),formatted_hex=strict.hex())
spec["admission_source"]=pin(warning_new);js(HERE/"warning-lock.json",spec)
injection=r'''import importlib.util as _warning_import
_warning_path=HERE/"warning_admission.py"
_warning_raw=_warning_path.read_bytes()
_warning_pin=json.loads((HERE/"warning-lock.json").read_bytes())["admission_source"]
if len(_warning_raw)!=_warning_pin["bytes"] or hashlib.sha256(_warning_raw).hexdigest()!=_warning_pin["sha256"]:raise ValueError("whole warning capture helper")
_warning_spec=_warning_import.spec_from_file_location("strided_sgd_complete_warning_admission",_warning_path)
_warning=_warning_import.module_from_spec(_warning_spec)
_warning_spec.loader.exec_module(_warning)
if _warning_path.read_bytes()!=_warning_raw:raise ValueError("warning helper unchanged through import")
warning_edits=WARNING_EDITS_LITERAL
_unmodified_effective=source
for _a,_b,_n in warning_edits:
 if source.count(_a)!=_n or _b in source:raise ValueError("warning-only forward cardinality")
 source=source.replace(_a,_b)
_warning_inverse=source
for _a,_b,_n in reversed(warning_edits):
 if _warning_inverse.count(_b)!=_n:raise ValueError("warning-only inverse cardinality")
 _warning_inverse=_warning_inverse.replace(_b,_a)
if _warning_inverse!=_unmodified_effective:raise ValueError("entire original strided SGD effective source restored")
DERIVATION["warning_admission"]=dict(whole_previous_effective_source_inverse=True,
 previous_effective_sha256=hashlib.sha256(_unmodified_effective.encode()).hexdigest(),
 actual_effective_sha256=hashlib.sha256(source.encode()).hexdigest(),
 original_numeric_Owner_lifetime_and_process_predicates_unchanged=True,
 original_strict_stderr_unchanged=True,original_TORCH_WARN_ONCE_unchanged=True,
 native_executed=False,Torch_executed=False)
'''
we=[
 ('    import gc, struct\n','    import gc, struct\n    _warning_sources_before = _WARNING_SOURCES()\n',1),
 ('                returned = target.backward(seed, retain_graph=index < 2)\n','                with _WARNING_CONTEXT(result, sample):\n                    returned = target.backward(seed, retain_graph=index < 2)\n',1),
 ('        result["after"] = state()\n','        result["after"] = state()\n        _WARNING_EVENT(result, sample)\n',1),
 ('    return observation\n','    _WARNING_ROW(sample, observation, _warning_sources_before)\n    return observation\n',1)]
injection=injection.replace("WARNING_EDITS_LITERAL",repr(we))
marker='scope=dict(__name__="current3151_strided_complete_sgd_reference",__file__=str(Path(__file__).resolve()))\n'
ref_edits=[
 (marker,injection+marker+'scope.update(_WARNING_SOURCES=_warning.sources,_WARNING_CONTEXT=_warning.backward_context,_WARNING_EVENT=_warning.finish_event,_WARNING_ROW=_warning.finish_row)\n',1),
 ('main=scope["main"]\n','_original_main=scope["main"]\ndef main():\n _original_main()\n _warning.collector_complete()\n',1)]
ref_new,ref_inverse=derive((OLD/"reference.py").read_bytes(),ref_edits,"full original reference wrapper");write(HERE/"reference.py",ref_new)
for name in ["cases.py","cases.json","collect_reference.py","reference_stage.py"]:write(HERE/name,(OLD/name).read_bytes())
origins=dict(schema="heptatorch.current3151.strided56.warning-source-inverse.v2",
 reference=dict(original_path="tests/current_f64_sgd_strided_v1/reference.py",**ref_inverse),
 warning_admission=dict(original_path="tests/unified3131_sgd_saved_v2/warning_admission.py",**warning_inverse),
 unchanged_files={name:pin((OLD/name).read_bytes()) for name in ["cases.py","cases.json","collect_reference.py","reference_stage.py"]},
 effective_reference_edits=we,original_numerical_body_unchanged=True,
 first_strict_failure_reclassified=False,actual_successor_reference_not_yet_executed=True)
js(HERE/"warning-derivation.json",origins)
write(HERE/"reference-derivation.json",(OLD/"reference-derivation.json").read_bytes())
lock=json.loads((OLD/"inputs-lock.json").read_bytes());add={}
for p in (ROOT/"tests/current_f64_sgd_strided_v1").glob("*"):
 if p.is_file():add[str(p.relative_to(ROOT))]=pin(p.read_bytes())["sha256"]
for p in [ROOT/strictpath,ROOT/"tests/unified3131_sgd_saved_v2/warning_admission.py",ROOT/"tests/unified3131_sgd_saved_v2/warning-lock.json"]+[ROOT/x["repository_path"] for x in spec["Torch_sources"]]:
 add[str(p.relative_to(ROOT))]=pin(p.read_bytes())["sha256"]
for p in HERE.glob("*"):
 if p.is_file() and p.name not in ["inputs-lock.json","cases.py","reference.py","collect_reference.py"]:add[str(p.relative_to(ROOT))]=pin(p.read_bytes())["sha256"]
lock["inherited_sources"].update(add)
lock["warning_successor_scope"]=dict(original_schema_preserved=True,original_strict_stderr_unchanged=True,original_TORCH_WARN_ONCE_unchanged=True,warning_capture="all WarningMessage fields and exact actual549bytes",full_original_population_unchanged=True,known_warning_shape=[2,1,2,3],known_warning_strides=[1,0,6,2],original_strict_failure="RETAINED",qualified=False)
js(HERE/"inputs-lock.json",lock)
print(json.dumps(dict(status="WROTE_SOURCE_ONLY",path=str(HERE),files=len(list(HERE.iterdir())),warning=pin(warning_new),reference=pin(ref_new),warnings=spec["population"])))
