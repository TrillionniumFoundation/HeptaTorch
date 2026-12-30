import ast,hashlib,importlib.util,json,shutil,sys,traceback
from pathlib import Path
from types import MappingProxyType
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n")
def mod(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
V=mod(HERE/"verifier.py","source_owned_puretype_current_r54_c8fd")
A=mod(HERE/"acceptance_contracts.py","unchanged_acceptance_engine")
q=json.loads((HERE/"request-inputs.json").read_bytes())
need(q.get("ready")is True and all(q["pins"][k]is not None for k in("build","execution","readback")),"unbound current full-contract request rejected before output")
need(q["source"]==V.LOCKS["source"] and q["pins"]["native_image"]==V.LOCKS["native"] and q["pins"]["reference"]==V.LOCKS["reference"],"same exact current source/image and original independent reference")
out=HERE/"actual";out.mkdir();repo=out/"candidate";repo.mkdir()
report=dict(status="FAIL",production_registry_changed=False,canonical_runtime_promoted=False,native_executed=False,Torch_executed=False)
try:
 need(A.VERIFIERS=={},"original production registry remains empty")
 code=(HERE/"verifier.py").read_bytes();t=ast.parse(code)
 banned={"exec","eval","compile","open","__import__"}
 need(not [n.func.id for n in ast.walk(t) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in banned],"callback starts no process and executes no evidence code")
 evidence={};files={}
 for role,path in q["evidence"].items():
  src=Path(path);raw=src.read_bytes();need(pin(raw)==q["pins"][role],"complete external immutable input")
  target=repo/("evidence/"+role+".bin");target.parent.mkdir(exist_ok=True);target.write_bytes(raw);target.chmod(0o644)
  evidence[role]=dict(path=target.relative_to(repo).as_posix(),**pin(raw));files[role]=raw
 bdir=Path(q["canonical_source"])
 mraw=(bdir/"manifest.json").read_bytes();need(pin(mraw)==q["manifest"],"whole pre-fixed current R54 c8fd manifest")
 manifest=json.loads(mraw)
 need(manifest["expected_native_sha256"]==q["pins"]["native_image"]["sha256"] and len(manifest["units"])==64 and all("expected_object_sha256" in e for e in manifest["units"]),"all original64 explicit object/image identities")
 source_root=repo/"tools/current_runtime/source";source_root.mkdir(parents=True)
 source_files={}
 for e in [manifest["runtime"]]+manifest["units"]:
  src=bdir/e["path"];raw=src.read_bytes();need(pin(raw)["sha256"]==e["sha256"],"whole actual current source member")
  dst=source_root/e["path"];dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(raw);dst.chmod(0o644)
  source_files[dst.relative_to(repo).as_posix()]=raw
 need(V.json_bytes(manifest)==mraw,"complete canonical manifest encoding")
 (source_root/"manifest.json").write_bytes(mraw)
 source_files[V.MANIFEST]=mraw
 snap=A.Snapshot("native",V.SCHEMAS[0],pin(mraw)["sha256"],q["pins"]["native_image"]["sha256"],MappingProxyType(source_files),MappingProxyType(files))
 detailed=V.check_snapshot(snap);save(out/"complete-contract-predicates.json",detailed)
 registry=V.build_specs(A);need(len(registry)==2 and not A.VERIFIERS,"unregistered explicit candidate factory")
 admitted=[]
 for i,name in enumerate(V.SCHEMAS):
  envelope=dict(schema="heptatorch.full-contract-evidence.v1",upstream_commit=A.UPSTREAM,
   contract=dict(kind="native",name=name),verifier_id=registry["native",name].identifier,
   verifier_source_sha256=pin(code)["sha256"],
   admission_engine_sha256=pin((HERE/"acceptance_contracts.py").read_bytes())["sha256"],
   runtime_manifest_sha256=pin(mraw)["sha256"],files=evidence)
  path=repo/("claim-%d.json"%i);raw=V.json_bytes(envelope);path.write_bytes(raw)
  admitted.append(A.admit(repo,"native",name,dict(path=path.name,**pin(raw)),registry))
 rejected=[]
 variants=[("wrong_kind",snap._replace(kind="subsystem")),
           ("another_declaration",snap._replace(name="result_type(Tensor tensor, Tensor other) -> ScalarType")),
           ("another_native_image",snap._replace(files=MappingProxyType({**files,"native_image":files["native_image"][:-1]+bytes([files["native_image"][-1]^1])}))),
           ("missing_reference",snap._replace(files=MappingProxyType({k:v for k,v in files.items() if k!="reference"}))),
           ("execution_byte_change",snap._replace(files=MappingProxyType({**files,"execution":files["execution"]+b"\n"}))),
           ("truncated_build_archive",snap._replace(files=MappingProxyType({**files,"build":files["build"][:-1]}))),
           ("truncated_reference_archive",snap._replace(files=MappingProxyType({**files,"reference":files["reference"][:-1]}))),
           ("truncated_raw_Owner_archive",snap._replace(files=MappingProxyType({**files,"readback":files["readback"][:-1]})))]
 for label,variant in variants:
  try:V.check_snapshot(variant)
  except (ValueError,AssertionError,KeyError) as e:rejected.append(dict(case=label,error_type=type(e).__name__,error=str(e)))
  else:raise ValueError("negative gate accepted: "+label)
 need(len(rejected)==8 and not A.VERIFIERS,"all meaningful negative gates and unchanged actual registry")
 report.update(status="PASS_TWO_COMPLETE_NATIVE_CONTRACTS_ON_EXACT_CURRENT_R54_C8FD",verifier=pin(code),admission_engine=pin((HERE/"acceptance_contracts.py").read_bytes()),candidate_manifest=pin(mraw),native=q["pins"]["native_image"],source=q["source"],contracts=admitted,negative_gates=rejected,complete_predicates=pin((out/"complete-contract-predicates.json").read_bytes()),full_domain=48*48*2,global_counts_changed=False,complete_inputs=q["pins"])
except BaseException:report["error"]=traceback.format_exc()
save(out/"report.json",report)
print(json.dumps({k:report.get(k) for k in ("status","full_domain","error","global_counts_changed")},sort_keys=True),flush=True)
raise SystemExit(int(not report["status"].startswith("PASS_")))
