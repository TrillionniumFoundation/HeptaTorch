#!/usr/bin/env python3
"""Finite input-contract controls; no deployment, source gate or native execution."""
import copy,hashlib,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
raw=(HERE/"assemble.py").read_bytes()
assert len(raw)==15921 and hashlib.sha256(raw).hexdigest()=="a1026b95fffb1830d9b1cf13ed56c6c0f4fe5ed86bd62970caa79949018a7c63"
m=types.ModuleType("fixed_input_assembly_controls");m.__file__=str(HERE/"assemble.py")
exec(compile(raw,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
f,data,physical=m.load_inputs();groups,merged,prior,overlap=m.inventory(f,data)
assert len(merged)==2907 and len(overlap)==11
results=[dict(name="all six real complete inputs and original 2130 verifier",status="PASS"),
         dict(name="complete 2130 + 83 + 209 + 496 union with all 11 overlaps",status="PASS")]
def reject(name,filename,mutate):
 changed=dict(data);value=json.loads(changed[filename]);mutate(value);changed[filename]=json.dumps(value).encode()
 try:m.inventory(f,changed)
 except (ValueError,KeyError,AssertionError,TypeError)as exc:
  results.append(dict(name=name,status="EXPECTED_REJECTION",exception=type(exc).__name__,message=str(exc)))
 else:raise AssertionError("accepted "+name)
reject("old failed foundation report","foundation-report.json",lambda v:v.update(status="FAIL"))
reject("different foundation physical repository","foundation-report.json",lambda v:v.update(repository="/tmp/other"))
reject("missing original2130 file","foundation-manifest.json",lambda v:v["files"].pop(next(iter(v["files"]))))
reject("changed whole original Git object","foundation-report.json",lambda v:v["files"][0].update(git_blob_sha1="0"*40))
reject("lost original221 population","foundation-manifest.json",lambda v:v["files"][next(k for k,r in v["files"].items()if "original221"in r.get("original_roles",[]))]["original_roles"].remove("original221"))
reject("lost supplemental file","supplement-manifest.json",lambda v:v["files"].pop(next(iter(v["files"]))))
reject("different E48 component subject","components-manifest.json",lambda v:v.update(source_sha256="0"*64))
reject("missing one materializer source","materializer-files.json",lambda v:v.pop())
reject("escaping materializer path","materializer-files.json",lambda v:v[0].update(path="../outside.py"))
reject("unsupported executable mode","materializer-files.json",lambda v:v[0].update(mode=0o777))
reject("conflicting entire profile bytes","materializer-files.json",lambda v:next(r for r in v if r["path"].endswith("noalias_profile_v1/profile.py")).update(sha256="0"*64))
reject("duplicate materializer path","materializer-files.json",lambda v:v[0].update(path=v[1]["path"]))
assert sum(r["status"]=="EXPECTED_REJECTION"for r in results)==12
assert m.load_inputs()[1]==data and m.load_inputs()[2]==physical
report=dict(schema="heptatorch.noalias-input-assembly.controls.v1",status="PASS_FINITE_INPUT_CONTROLS_ONLY",
 positive=2,negative=12,controls=results,program_sha256=hashlib.sha256(raw).hexdigest(),
 all_fixed_input_bytes_and_physical_identities_unchanged=True,
 deployment_executed=False,original33_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False)
(HERE/"controls-report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
print(json.dumps(report,sort_keys=True))
