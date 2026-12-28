"""Prepare the support-private namespace control repair without running SOURCE."""
import ast,copy,hashlib,json,os,pathlib,stat,concurrent.futures
P=pathlib.Path
D=P("/home/qq/HeptaTorch-work/r47-complex-source-entry-precision-v1")
old=D/"view-source-controls-v2";out=D/"view-source-controls-v3"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute nonsymbolic input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link file");b=f.read();c=os.fstat(f.fileno())
 d=p.lstat();need(all(getattr(a,k)==getattr(c,k)==getattr(d,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete read")
 if e is not None:need(pin(b)=={k:e[k]for k in("bytes","sha256")},"whole fixed file "+str(p))
 return b
def write(p,b):
 if not isinstance(b,bytes):b=enc(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"whole create-only readback");return dict(path=str(p),**pin(b))
payload=read(D/"VIEW_SOURCE_CONTROLS_PAYLOAD_V3.json",dict(bytes=134288,sha256="f000a1f83786017162077cb5c5e31baee71209bf6c3e0a2a393c144b6f386b78"))
Q=json.loads(payload);manifest_raw=read(old/"CONTROL_MANIFEST.json",dict(bytes=4868,sha256="5d50796be4aca47bc548f7a078b5a7a133a357e6243dd6d3ee270203710be93b"))
M=json.loads(manifest_raw);files={n:read(old/n,e)for n,e in M["files"].items()}
need(not out.exists(),"fresh v3 controls")
need(pin(files["SOURCE.py"])==dict(bytes=22256,sha256="17acee60e461557a0bd766b1d6f752e262785372137a7b5531df93b732751b69"),"whole frozen v2 controller")
need(Q["files"]["SOURCE.namespace-original.py"].encode()==files["SOURCE.py"],"whole original namespace controller")
inv=json.loads(Q["files"]["SOURCE_NAMESPACE_CONTROL_INVERSE.json"]);t=inv["whole_before"]
for e in inv["edits"]:need(t.count(e["before"])==1,"one namespace forward span");t=t.replace(e["before"],e["after"],1)
need(t==inv["whole_after"]==Q["files"]["SOURCE.py"],"whole namespace forward")
for e in reversed(inv["edits"]):need(t.count(e["after"])==1,"one namespace inverse span");t=t.replace(e["after"],e["before"],1)
need(t==inv["whole_before"]and len(inv["edits"])==1,"whole namespace inverse")
diagnostic=Q["files"]["NAMESPACE_DIAGNOSTIC.original.json"].encode()
need(pin(diagnostic)==dict(bytes=29537,sha256="1b72c13f15f1b12264b0387d65d2ce02710129326a1b617e46bb20b505cf1719"),"whole actual namespace diagnostic")
diag=json.loads(diagnostic)
need(diag["all_mismatches_are_inherited_pinned_support"]is True and len(diag["mismatches"])==6 and {r["function"]for r in diag["mismatches"]}=={"getr","getw","putw","get4","read4","put4"},"six complete original private-body witnesses")
for n,t in Q["files"].items():files[n]=t.encode()
need(pin(files["SOURCE.py"])==dict(bytes=22694,sha256="a29ca93ebeed99d76e2fb79d46f285860e3e42d678cd6e9fa04a3cfd2e4731ad"),"whole v3 controller identity")
files["REQUEST_RELOCATION_INVERSE.v1-v2.json"]=files["REQUEST_RELOCATION_INVERSE.json"]
version="v3";stage_name="complex-view-closure-source-"+version
cfg_before=files["RUN_SOURCE_INPUTS.json"];decl_before=files["DECLARED_CLI.json"];cfg=json.loads(cfg_before);decl=json.loads(decl_before)
new_cfg=copy.deepcopy(cfg);new_cfg["actual_output"]=str(D/("actual-view-source-"+version));new_cfg["proposal_output"]=str(D/("view-source-proposal-"+version))
new_cfg["stage"]["name"]=stage_name;new_cfg["stage"]["unit"]="heptatorch-r47-c188-"+stage_name+"-followupv2.service"
new_cfg["stage"]["command"]=[v.replace(str(old),str(out)).replace(str(D/"view-source-proposal-v2"),new_cfg["proposal_output"])for v in cfg["stage"]["command"]]
need(new_cfg["stage"]["timeout_seconds"]==180 and new_cfg["stage"]["memory_max_bytes"]==2147483648,"unchanged original source resources")
new_decl=copy.deepcopy(decl);new_decl["argv"]=new_cfg["stage"]["command"];new_decl["cwd"]=str(out)
need(not P(new_cfg["actual_output"]).exists()and not P(new_cfg["proposal_output"]).exists(),"fresh independent v3 outputs")
files["RUN_SOURCE_INPUTS.json"]=enc(new_cfg);files["DECLARED_CLI.json"]=enc(new_decl)
files["REQUEST_RELOCATION_INVERSE.json"]=enc(dict(schema="r47.tracked-complex-view-closure.v3-explicit-request-relocation.v1",before=dict(inputs=dict(pin(cfg_before),whole_utf8=cfg_before.decode()),declaration=dict(pin(decl_before),whole_utf8=decl_before.decode())),after=dict(inputs=dict(pin(files["RUN_SOURCE_INPUTS.json"]),whole_utf8=files["RUN_SOURCE_INPUTS.json"].decode()),declaration=dict(pin(files["DECLARED_CLI.json"]),whole_utf8=files["DECLARED_CLI.json"].decode())),allowed_changes=["stage.name","stage.unit","stage.command controller/index/output locators","actual_output","proposal_output","declaration.argv","declaration.cwd"],unchanged_parent_assembly=True,unchanged_run_controller=True,original_source_budget_unchanged=True))
fixed=json.loads(files["FIXED_INPUTS.json"])
for n in Q["files"]:fixed["files"][n]=pin(files[n])
files["FIXED_INPUTS.json"]=enc(fixed)
s=os.statvfs(D);capacity=dict(available_bytes=s.f_bavail*s.f_frsize,available_inodes=s.f_favail);need(capacity["available_bytes"]>=536870912,"complete source inverse output capacity")
files["CONTROL_PREPARATION.json"]=enc(dict(schema="r47.tracked-complex-view-closure.v3-control-preparation.v1",status="PASS_FIXED_CONTROLS_AND_PYTHON_SYNTAX_ONLY",previous_manifest=pin(manifest_raw),payload=pin(payload),source_control_inverse=pin(files["SOURCE_NAMESPACE_CONTROL_INVERSE.json"]),capacity=capacity,source_gate_executed=False,models_executed=False,compiler_executed=False,native_executed=False,product_HIA_unchanged=True,original_support_units_pinned=True,workers=4))
for n,b in files.items():
 need(pathlib.PurePosixPath(n).name==n,"flat normalized name")
 if n.endswith(".py"):ast.parse(b,n);compile(b,n,"exec")
files["CONTROL_MANIFEST.json"]=enc(dict(schema="r47.tracked-complex-view-closure.control-manifest.v3",files={n:pin(b)for n,b in sorted(files.items())},source_only=True,workers=4))
out.mkdir()
with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
 futures=[pool.submit(write,out/n,b)for n,b in files.items()]
 for future in futures:future.result()
failed=D/"view-source-failure-v2";need(not failed.exists(),"fresh v2 failure index")
failure_files={}
for directory in("view-source-proposal-v2","actual-view-source-v2"):
 for p in sorted((D/directory).rglob("*")):
  if p.is_file():failure_files[p.relative_to(D).as_posix()]=dict(path=str(p),**pin(read(p)))
need(pin(read(D/"view-source-proposal-v2"/"REPORT.json"))==dict(bytes=1206,sha256="92abb8dfb10236f53398fe1ab952a57f7d7ab47f99647ed2ab7dad0c9bdcbde0"),"whole preserved v2 source failure")
idx=write(failed/"COMPLETE_FILE_INDEX.json",dict(schema="r47.tracked-complex-view-closure.original-namespace-failure-file-index.v1",files=failure_files,count=len(failure_files),bytes=sum(e["bytes"]for e in failure_files.values()),status="FAILED_SOURCE_NAMESPACE_ASSERTION",candidate_unqualified=True,old_files_modified=False))
print(json.dumps(dict(status="PASS_FIXED_CONTROLS_AND_PYTHON_SYNTAX_ONLY",directory=str(out),files=len(files),source=pin(files["SOURCE.py"]),source_control_inverse=pin(files["SOURCE_NAMESPACE_CONTROL_INVERSE.json"]),manifest=dict(path=str(out/"CONTROL_MANIFEST.json"),**pin(files["CONTROL_MANIFEST.json"])),failure_index=idx,capacity=capacity,source_gate_executed=False,models_executed=False),sort_keys=True),flush=True)
