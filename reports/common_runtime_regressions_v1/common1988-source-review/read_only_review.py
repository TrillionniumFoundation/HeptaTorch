from pathlib import Path
import hashlib,json,re,stat,sys,traceback
root=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common1988-a")
parent=Path("/home/qian-qi/heptatorch-1b03-run/common1972-a/native/runtime.hepta")
out=Path("/home/qian-qi/heptatorch-1b03-audit1988")
out.mkdir(exist_ok=False)
report={"status":"FAIL","native_executed":False,"complete_build_replay_performed_by_review":False,
        "whole_original1555_reconstruction_reexecuted":False,"runtime_qualified":False,
        "full_pytorch_rewrite_complete":False}
inputs={}
def read(p,pin=None):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)
 raw=p.read_bytes();b=p.lstat()
 fields=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 assert fields(a)==fields(b) and len(raw)==a.st_size
 digest=hashlib.sha256(raw).hexdigest()
 assert pin is None or digest==pin,(str(p),digest,pin)
 inputs[str(p)]={"bytes":len(raw),"sha256":digest}
 return raw
def bodies(raw):
 result={};positions={};active=None;start=0;cursor=0
 for line in raw.splitlines(keepends=True):
  if line.startswith(b"fn "):
   assert active is None
   active=line[3:line.index(b"(")].decode();start=cursor
   assert active not in result
  if line==b"end\n":
   assert active is not None
   result[active]=raw[start:cursor+len(line)];positions[active]=(start,cursor+len(line));active=None
  cursor+=len(line)
 assert active is None
 return result,positions
def callnames(raw):
 return [x.decode() for x in re.findall(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"',raw)]
def closure(all_bodies,rootname):
 found=set();todo=[rootname]
 while todo:
  name=todo.pop()
  if name in found:continue
  assert name in all_bodies,name
  found.add(name);todo+=callnames(all_bodies[name])
 return found
def ident(raw):
 return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def samepin(raw,row):
 assert ident(raw)=={k:row[k] for k in ("bytes","sha256")}
 if "git_blob_sha1" in row:
  assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob_sha1"]
try:
 old=read(parent,"958c40ceb7b00375969383b07f8d493b83082687b0a1926989bd3376f91f834a")
 new=read(root/"composed/aggregate.hepta","c6c9880b122da65632044173336de67908994b665be27f54fa2862b37c6f2da9")
 assert read(root/"native/runtime.hepta")==new
 prior,priorpos=bodies(old);current,currentpos=bodies(new)
 assert len(prior)==1972 and len(current)==1988
 removed=set(prior)-set(current);added=set(current)-set(prior)
 changed=sorted(n for n in prior if prior[n]!=current[n])
 assert not removed and changed==["command"] and len(added)==16
 admission=json.loads(read(root/"composed/source-admission.json"))
 proofpaths=[p for p in admission["inputs"] if p.endswith("/original1555/whole-derivation.json")]
 assert len(proofpaths)==1
 proof=json.loads(read(proofpaths[0],"719c5f044ddb18816becfa3dd03eaae368ee84cb5b7f26a47d5c41302c3723c7"))
 assert proof["candidate"]["sha256"]=="44145f8cca9d538aaa0c6772f94e184d564df6d45a0370a8ba3dbcd2b69b2a82"
 helpers=[n for n in proof["added_functions"] if n!="rankn_typed_view_vjp_previous_command"]
 seeds=["rankn_geometry_count","rankn_descriptor_valid","rankn_lookup"]
 fallback="typed_view_vjp_common_previous_command"
 assert len(helpers)==12 and added=={"u1555_"+n for n in helpers+seeds}|{fallback}
 assert current[fallback].replace(("fn "+fallback+"(").encode(),b"fn command(",1)==prior["command"]
 boundary=min(currentpos[n][0] for n in added)
 remaining=new[:boundary]
 assert remaining.count(current["command"])==1
 assert remaining.replace(current["command"],prior["command"],1)==old
 assert callnames(current["command"])==["getr","u1555_rankn_typed_view_vjp_command",fallback]
 assert current["command"].count(b'{"value":212}')==1
 assert prior["to_view_base_release"]==current["to_view_base_release"]
 gateway="rankn_adview_common_private_base"
 assert gateway in callnames(current["to_view_base_release"])
 assert current[gateway]==prior[gateway]
 pins=dict(proof["complete_delegation_closure"]["body_pins"])
 pins.update(proof["operation_data_path_closure"]["bodies"])
 pins.update(proof["added_bodies"])
 names={n:("u1542_"+n if "u1542_"+n in prior else "u1524_"+n if "u1524_"+n in prior else n) for n in pins}
 for n in helpers+seeds:names[n]="u1555_"+n
 inverse={}
 for n,v in names.items():
  assert v not in inverse or inverse[v]==n,(n,v)
  inverse[v]=n
 def restore(raw,n,actual):
  header=("fn "+actual+"(").encode()
  assert raw.startswith(header)
  raw=raw.replace(header,("fn "+n+"(").encode(),1)
  raw=re.sub(rb'("function"\s*:\s*")([A-Za-z_][A-Za-z0-9_]*)(")',
   lambda m:m[1]+inverse.get(m[2].decode(),m[2].decode()).encode()+m[3],raw)
  return raw
 imported={};seed_pins={}
 for n in helpers+seeds:
  body=restore(current["u1555_"+n],n,"u1555_"+n)
  if n=="rankn_typed_view_vjp_emit_response":
   assert body.count(b'{"value":212}')==1
   body=body.replace(b'{"value":212}',b'{"value":166}',1)
  samepin(body,pins[n]);imported[n]=body
  if n in seeds:seed_pins[n]=ident(body)
 # Parent bindings use parent symbols, while the new operation privatizes seed names.
 for n in seeds:
  parentname="u1542_"+n if "u1542_"+n in prior else "u1524_"+n if "u1524_"+n in prior else n
  inverse[parentname]=n
 rows=admission["borrowed_dependency_classification"]
 assert len(rows)==109
 reconstructed=dict(imported);different=[]
 for n,row in rows.items():
  target="u1542_"+n if "u1542_"+n in prior else "u1524_"+n if "u1524_"+n in prior else n
  assert row["current_name"]==target
  normal=restore(prior[target],n,target)
  expected={k:pins[n][k] for k in ("bytes","sha256")}
  assert row["original"]==expected
  if ident(normal)!=expected:different.append(n)
  if n in ("rankn_geometry_count","rankn_descriptor_valid"):
   original=proof["operation_data_path_closure"]["bodies"][n]["text"].encode()
  elif n=="to_view_base_release":
   replacement=b'"function":"'+gateway.encode()+b'"'
   assert normal.count(replacement)==1
   original=normal.replace(replacement,b'"function":"rankn_adview_private_base"',1)
  else:original=normal
  samepin(original,pins[n]);reconstructed[n]=original
 assert set(different)=={"rankn_geometry_count","rankn_descriptor_valid","to_view_base_release"}
 assert len(reconstructed)==121
 original_handler=closure(reconstructed,"rankn_typed_view_vjp_command")
 original_numeric=closure(reconstructed,"rankn_typed_view_vjp_tensor")
 assert original_handler==set(reconstructed)
 assert original_numeric==set(proof["operation_data_path_closure"]["bodies"]) and len(original_numeric)==72
 for n in original_numeric:
  assert reconstructed[n]==proof["operation_data_path_closure"]["bodies"][n]["text"].encode()
 current_handler=closure(current,"u1555_rankn_typed_view_vjp_command")
 assert {"u1555_"+n for n in seeds}<=current_handler
 required=[("rankn_typed_view_vjp_command","rankn_lookup"),
 ("rankn_typed_view_vjp_admit","rankn_descriptor_valid"),
 ("rankn_lookup","rankn_descriptor_valid"),
 ("rankn_descriptor_valid","rankn_geometry_count")]
 for caller,callee in required:
  callees=callnames(current["u1555_"+caller])
  assert "u1555_"+callee in callees
  assert callee not in callees and "u1524_"+callee not in callees and "u1542_"+callee not in callees
 before=dict(inputs)
 for path,row in before.items():assert ident(read(path,row["sha256"]))==row
 report.update(status="PASS_INDEPENDENT_COMPLETE_COMMON1988_SOURCE_REVIEW",
  parent_source_sha256=hashlib.sha256(old).hexdigest(),candidate_source_sha256=hashlib.sha256(new).hexdigest(),
  parent_functions=len(prior),candidate_functions=len(current),changed_parent_functions=changed,
  unchanged_parent_functions=1971,added_functions=sorted(added),complete_parent_byte_inverse=True,
  aggregate_equals_native_runtime_source=True,all_15_imported_bodies_match_frozen_original_pins=True,
  original_seed_pins=seed_pins,original_handler_functions=121,original_numerical_functions=72,
  borrowed_dependency_functions=109,unchanged_borrowed_dependency_functions=106,
  exact_borrowed_differences=sorted(different),all_original_72_numerical_bodies_equal=True,
  current_handler_functions=len(current_handler),shared_GC_release_and_gateway_unchanged=True,
  original_strict_seed_call_edges_preserved=True,inputs=inputs)
except BaseException as error:
 report.update(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),inputs=inputs)
(out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True),flush=True)
sys.exit(0 if report["status"]=="PASS_INDEPENDENT_COMPLETE_COMMON1988_SOURCE_REVIEW" else 1)
