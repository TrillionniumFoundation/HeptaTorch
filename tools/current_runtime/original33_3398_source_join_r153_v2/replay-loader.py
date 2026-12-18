"""Replay exactly the frozen controller's data-loading block without running a gate."""
import ast,base64,hashlib,json,zlib
from pathlib import Path
ROOT=Path("/dev/shm/heptatorch-audit-source33-3398-h-v2")
OWNER=Path("/dev/shm/heptatorch-owner-generator-supplement-r154-v1/out")
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
raw=(ROOT/"H-controller-v2.py").read_bytes()
assert pin(raw)=={"bytes":10776,"sha256":"2818a57c44eaf4ddecae9e732843e958be459863e1ec67530d33531329431dbb"}
tree=ast.parse(raw.decode());compile(tree,"complete-frozen-controller","exec")
ns={"Path":Path,"hashlib":hashlib,"json":json,"base64":base64,"zlib":zlib,"stat":__import__("stat")}
helpers=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ("need","pin","enc","read")]
assert len(helpers)==4
exec(compile(ast.Module(body=helpers,type_ignores=[]),"whole-original-read-helpers","exec"),ns)
spec_raw=(ROOT/"H-spec-v2.json").read_bytes()
assert pin(spec_raw)=={"bytes":30776,"sha256":"fcf62a1b6e69dd6d0b81098fe12901d20e12c6dabd0991772678517771d514db"}
spec=json.loads(spec_raw)
spec["package_path"]="/dev/shm/heptatorch-audit-source33-3398-r153-v2/out/overlay-package.json.gz"
spec["supplement_path"]=str(OWNER/"supplement.json.gz")
ns.update(spec=spec,candidate=Path(spec["candidate"]),predecessor=Path(spec["predecessor"]))
main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="main")
lines=raw.decode().splitlines(keepends=True)
start=next(i for i,s in enumerate(lines) if s.startswith(' packed=read(spec["package_path"]'))
end=next(i for i,s in enumerate(lines) if s==' prior={}\n')
selected=[n for n in main.body if n.lineno>=start+1 and n.end_lineno<=end]
assert selected and selected[0].lineno==start+1 and selected[-1].end_lineno==end
exec(compile(ast.Module(body=selected,type_ignores=[]),"exact-controller-package-block","exec"),ns)
expected=(OWNER/"final-package.json").read_bytes()
assert ns["package_raw"]==expected
report={"status":"PASS_EXACT_FROZEN_H2_CONTROLLER_PACKAGE_LOADING","controller":pin(raw),"spec":pin(spec_raw),"complete_original_loader_block":pin("".join(lines[start:end]).encode()),"base_package":spec["base_package_raw"],"supplement":spec["supplement_raw"],"final_package":pin(expected),"all188_members":len(ns["package"]["files"]),"loader_statements":len(selected),"original33_executed":False,"native_executed":False,"Torch_executed":False,"only_physical_transport_paths_rebound_for_local_replay":True}
(ROOT/"loader-readback.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
print(json.dumps(report,sort_keys=True))
