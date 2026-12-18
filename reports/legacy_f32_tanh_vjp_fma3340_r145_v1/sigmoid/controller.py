from pathlib import Path
import ast,hashlib,importlib.util,json,os,stat,sys,gzip
C=json.loads(Path(sys.argv[1]).read_bytes())
proof=C.pop("controller_inverse");basis=C.pop("basis_controller");current=C["controller_code"]
identity=lambda text:dict(bytes=len(text.encode()),sha256=hashlib.sha256(text.encode()).hexdigest())
assert identity(basis)==proof["original"] and identity(current)==proof["derived"]
for edit in reversed(proof["edits"]):
 at=edit["offset"];assert current[at:at+len(edit["after"])]==edit["after"]
 current=current[:at]+edit["before"]+current[at+len(edit["after"]):]
assert current==basis
os.umask(0o022);R=Path(C["root"]);R.mkdir(exist_ok=False)
(R/"basis-controller.py").write_text(basis)
(R/"controller-inverse.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1
 raw=p.read_bytes();b=p.lstat();assert all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"));return raw
def save(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
(R/"controller.py").write_text(C.pop("controller_code"));overlays=C.pop("overlays");save(R/"request.json",C)
base=Path(C["basis"]);S=R/"probe";S.mkdir();original={}
indexraw=read(C["basis_index"]);assert pin(indexraw)==C["basis_index_pin"];index=json.loads(indexraw)
assert {p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file()}==set(index)
changed={r["name"] for r in overlays}
for name,want in index.items():
 p=base/name;raw=read(p);assert pin(raw)==want;original[str(p)]=want
 if name in changed:continue
 q=S/name;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw);q.chmod(0o644)
for row in overlays:
 raw=row["text"].encode();assert pin(raw)==row["pin"] and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["blob"]
 q=S/row["name"];assert not q.exists();q.write_bytes(raw);q.chmod(0o644)
inventory={}
for p in S.rglob("*"):
 if p.is_file():
  raw=read(p);inventory[p.relative_to(S).as_posix()]=pin(raw)
  if p.suffix==".py":ast.parse(raw)
assert len(inventory)==35;save(R/"source-index.json",inventory)
original_probe=read(S/"basis-f32-rankn16-probe.py");derived=read(S/"probe.py");inverse=json.loads(read(S/"lowrank-observer-inverse.json"))
assert pin(original_probe)==inverse["original"] and pin(derived)==inverse["derived"]
restored=derived.decode()
for e in reversed(inverse["edits"]):
 at=e["offset"];assert restored[at:at+len(e["after"])]==e["after"];restored=restored[:at]+e["before"]+restored[at+len(e["after"]):]
assert restored.encode()==original_probe
def body(raw):return raw[raw.index(b"def observe("):raw.index(b"def main():")]
expected_body=body(original_probe)
for before,after in ((b"need(status3 == 7 and results3 == [],",b"need(status3 == 10 and results3 == [],"),(b"need(status4 == 7 and results4 == [] and o.after[\'bytes\'] == before_transactional,",b"need(status4 == 10 and results4 == [] and o.after[\'bytes\'] == before_transactional,")):
 assert expected_body.count(before)==1;expected_body=expected_body.replace(before,after,1)
assert expected_body==body(derived)
assert not inverse["observe_function_unchanged"] and inverse["observe_body_only_two_ordinary57_error_codes_changed"] and inverse["original_full_Owner_byte_equality_assertions_unchanged"]
build=Path(C["build"]);identity=C["identity"];assert pin(read(build/"runtime.hepta"))==identity["source"] and pin(read(build/"heptatorch"))==identity["native"]
buildraw=read(build/"build.json");assert pin(buildraw)==C["build_pin"];save(R/"identity.json",identity)
sup=S/"observer-basis/process.py";assert pin(read(sup))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
sp=importlib.util.spec_from_file_location("original_whole_process",sup);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
logs=R/"process";logs.mkdir();argv=[sys.executable,"-I","-S","-B",str(S/"probe.py"),"--build",str(build),"--identity",str(R/"identity.json"),"--output",str(R/"actual")]
save(logs/"request.json",dict(argv=argv,cwd=str(R),timeout_seconds=1800))
t=P.execute(argv,logs,1800,cwd=R,mirror_stderr=True);save(logs/"terminal.json",t)
for ch in ("stdout","stderr"):assert pin(read(logs/("runner."+ch)))==dict(bytes=t[ch+"_bytes"],sha256=t[ch+"_sha256"])
assert t["started"] and t["stdout_EOF"] and t["stderr_EOF"] and not any(t.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
raw=read(R/"actual/report.json");actual=json.loads(raw);packed=gzip.compress(raw,mtime=0);(R/"actual-report.json.gz").write_bytes(packed);assert gzip.decompress(packed)==raw
for path,want in original.items():assert pin(read(path))==want
assert read(C["basis_index"])==indexraw and read(build/"build.json")==buildraw
assert pin(read(build/"runtime.hepta"))==identity["source"] and pin(read(build/"heptatorch"))==identity["native"]
assert {p.relative_to(S).as_posix():pin(read(p)) for p in S.rglob("*") if p.is_file()}==inventory
result=dict(schema="heptatorch.lowrank-sigmoid-legacy-ABI.original-native-observation.r143.v1",status=actual["status"],identity=identity,build=C["build_pin"],cases=actual["cases"],frames=actual["frames"],complete_Owner_endpoints=actual["complete_Owner_endpoints"],observation_failed=actual["observation_failed"],functionality_incomplete=actual["functionality_incomplete"],actual_report=pin(raw),actual_report_gzip=pin(packed),terminal=t,source_index=pin(read(R/"source-index.json")),all_inputs_unchanged=True,original_complete_observe_body_unchanged=False,original_observe_body_only_two_ordinary57_error_codes_changed=True,original_full_Owner_byte_equality_assertions_unchanged=True,numerical_reference_compared=False,full_pytorch_rewrite_complete=False)
save(R/"report.json",result);print(json.dumps({k:result[k] for k in ("status","cases","frames","complete_Owner_endpoints","observation_failed","functionality_incomplete")}),flush=True)
raise SystemExit(int(t["exit_code"]!=0 or result["status"]!="PASS_COMPLETE_OBSERVATION_ONLY"))
