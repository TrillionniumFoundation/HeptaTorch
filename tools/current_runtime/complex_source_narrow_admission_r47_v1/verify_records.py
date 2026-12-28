"""Verify and restore the complete frozen source/model records in this package.

This reader executes no SOURCE controller, model, compiler, native image or Torch.
The separately pinned 110-file source inverse is not embedded in this package.
"""
import argparse,base64,hashlib,json,os,re,stat,sys,time,zlib
from pathlib import Path,PurePosixPath
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def pairs(items):
 out={}
 for k,v in items:need(k not in out,"duplicate JSON key");out[k]=v
 return out
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def relative(n):
 p=PurePosixPath(n)
 need(isinstance(n,str)and n and str(p)==n and not p.is_absolute()and".."not in p.parts and"."not in p.parts,"normalized relative member")
 return p
def real(p):return p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
def read(p,e=None):
 p=Path(p);need(real(p),"real absolute path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input");b=f.read();c=os.fstat(f.fileno())
 d=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(c,k)==getattr(d,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete read")
 if e is not None:need(pin(b)==ident(e),"whole identity "+str(p))
 return b
def write(p,b):
 need(real(p),"real output path");p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"whole output readback")
 return dict(path=str(p),**pin(b))
def inflate(b,e):
 d=zlib.decompressobj();raw=d.decompress(b,e["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b"","one complete bounded zlib stream")
 need(pin(raw)==ident(e),"whole decoded identity");return raw
def physical_members(root):
 result=set()
 for p in root.rglob("*"):
  need(not p.is_symlink(),"no symbolic package member")
  mode=p.lstat().st_mode;need(stat.S_ISREG(mode)or stat.S_ISDIR(mode),"ordinary package members")
  if stat.S_ISREG(mode):result.add(p.relative_to(root).as_posix())
 return result
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"python3 -I -S -B without optimization")
 here=Path(__file__).absolute().parent;out=a.output.absolute()
 need(real(here)and here.is_dir()and real(out)and not out.exists()and out!=here and here not in out.parents and out not in here.parents,"fresh separate output")
 started=time.time_ns()
 L=parse(read(here/"LOCK.json"));M=parse(read(here/"PACKAGE_MANIFEST.json",L["manifest"]))
 need(M["schema"]=="r47.complex-source-narrow-admission.package.v1","fixed package schema")
 need(physical_members(here)==set(M["files"])|{"PACKAGE_MANIFEST.json","LOCK.json"},"exact package membership")
 files={n:read(here/relative(n),e)for n,e in M["files"].items()}
 need(len(files)==M["file_count"]and sum(len(b)for b in files.values())==M["file_bytes"],"complete package counts")
 C=parse(files["CONTROL_MANIFEST.json"])
 for n,e in C["files"].items():need(pin(files[n])==e,"original whole source control")
 X=parse(files["SOURCE_CONTROL_INVERSE.json"])
 before=X["before"]["whole_utf8"];after=X["after"]["whole_utf8"];text=before
 need(before.encode()==files["SOURCE.original.py"]and after.encode()==files["SOURCE.py"],"complete source-controller endpoints")
 need(pin(before.encode())==ident(X["before"])and pin(after.encode())==ident(X["after"]),"whole source-controller identities")
 for e in X["edits"]:
  off=e["offset"];need(text[off:off+len(e["before"])]==e["before"],"exact control forward offset")
  text=text[:off]+e["after"]+text[off+len(e["before"]):]
 need(text==after,"complete source-controller forward")
 for e in reversed(X["edits"]):
  off=e["offset"];need(text[off:off+len(e["after"])]==e["after"],"exact control inverse offset")
  text=text[:off]+e["before"]+text[off+len(e["after"]):]
 need(text==before and len(X["edits"])==19,"complete 19-edit inverse")
 I=parse(files["records/INDEX.json"]);need(I["schema"]=="r47.complex-source-narrow-admission.records-index.v1"and I["codec"]=="zlib","fixed archive schema")
 packed=[];part_names=set()
 for i,e in enumerate(I["parts"]):
  n=e["name"];need(n=="records/parts/"+str(i).zfill(4)+".b64"and n not in part_names,"exact ordered archive parts");part_names.add(n)
  b=files[n];need(pin(b)==ident(e)and b.endswith(b"\n"),"part identity")
  raw=base64.b64decode(b[:-1],validate=True);need(base64.b64encode(raw)+b"\n"==b,"canonical complete base64");packed.append(raw)
 need(part_names=={n for n in files if n.startswith("records/parts/")},"all and only archive parts")
 packed=b"".join(packed);need(pin(packed)==I["compressed"],"whole compressed archive")
 A=parse(inflate(packed,I["decoded"]))
 need(A["schema"]=="r47.complex-source-narrow-admission.records.v1"and A["members"]==I["members"],"whole logical member map")
 need(len(A["members"])==I["member_count"]==36 and len(A["objects"])==I["object_count"]==31,"complete original record population")
 objects={}
 for digest,e in A["objects"].items():
  need(re.fullmatch("[0-9a-f]{64}",digest)is not None and e["sha256"]==digest,"content identity key")
  if e["encoding"]=="utf-8":b=e["content"].encode("utf-8")
  else:
   need(e["encoding"]=="base64","explicit binary encoding")
   b=base64.b64decode(e["content"],validate=True);need(base64.b64encode(b).decode()==e["content"],"canonical binary object")
  need(pin(b)==ident(e),"whole archive object");objects[digest]=b
 records={};originals={}
 for n,e in A["members"].items():
  relative(n);b=objects[e["object_sha256"]];need(pin(b)==ident(e),"whole logical record")
  path=e["source_path"];need(Path(path).is_absolute(),"explicit historical original path")
  need(path not in originals or originals[path]==b,"one original path identity")
  originals[path]=b;records[n]=b
 need({e["object_sha256"]for e in A["members"].values()}==set(objects),"no missing or unused object")
 def bound(e):
  b=originals[e["path"]];need(pin(b)==ident(e),"recorded path and whole identity");return b
 H=parse(records["source/HANDOFF.json"]);R=parse(bound(H["report"]));S=parse(bound(H["source_index"]));P=parse(files["PARENT_SOURCE_INDEX.json"])
 need(H["status"]==R["status"]==S["status"]=="PASS_COMPLEX_SOURCE_NARROW_ADMISSION_SOURCE_ONLY","recorded source terminal")
 need(S["schema"]=="r47.complex-source-narrow-admission.static-source-index.v1","recorded source index schema")
 need({k:S[k]for k in("functions","blocks","instructions","external_calls","unit_count")}==dict(functions=4455,blocks=44693,instructions=211345,external_calls=25282,unit_count=64),"recorded final source counts")
 need(S["limits"]==P["limits"]and len(S["limits"])==14,"all original14 limits")
 changed={}
 for g,count in(("source82",82),("client14",14),("canonical_client14",14)):
  need(len(S[g])==len(P[g])==count and set(S[g])==set(P[g]),"complete110 index populations")
  changed[g]=sorted(n for n in S[g]if ident(S[g][n])!=ident(P[g][n]))
 need(len(changed["source82"])==4 and not changed["client14"]and not changed["canonical_client14"],"recorded four source changes and all28 unchanged")
 for key in("all64_original14_passed","all_functions_and64_native_ssa_passed","all_declarations_unique","complete82_forward_inverse","complete28_forward_inverse","all28_clients_unchanged","complete_bounded_model_passed","all_inputs_unchanged"):need(R[key]is True,"recorded original source gate")
 need(R["original_native_ssa_limit"]==2047 and R["native_ssa_counts"]["candidate_functions"]==4455 and R["native_ssa_counts"]["candidate_unit_instances"]==4483 and R["native_ssa_counts"]["candidate_max"]==2047,"recorded complete native SSA check")
 need(R["original302_native_qualification"]is None and R["original302_execution_not_performed"]is True and R["source100_view_creation_fixed"]is False,"original302 qualification not transferred")
 for key in("compiler_executed","native_executed","Torch_executed","old_native_qualification_transferred"):need(R[key]is False,"source-only recorded boundary")
 for key in("bounded_model","native_ssa_proof","declaration_uniqueness_proof"):
  e=H[key];inflate(bound(e["file"]),e["decoded"])
 bound(H["unit_proof"]);bound(H["model_source_bindings"])
 D=parse(files["DETACHED_PROOFS.json"]);need(D["full_source_inverse"]==H["full_source_inverse"],"detached110 identity retained")
 for label in("standalone-model","model-in-source"):
  mr=parse(records[label+"/REPORT.json"]);need(mr["status"]=="PASS_EXACT_DISPATCH_AND_AUDIT_SELECTOR_MODEL_ONLY","recorded exact model status")
  need(mr["dispatch"]["states"]==29800 and mr["audit_states"]==13644 and mr["audit_new_route_states"]==24 and mr["audit_unchanged_complete_trace_states"]==13620,"complete recorded model populations")
  for key in("dispatch_complete","audit_complete"):
   e=mr[key];inflate(bound(e),e["decoded"])
 for label,name in(("actual-model","complex-source-narrow-model-v1"),("actual-source","complex-source-narrow-source-v1")):
  ah=parse(records[label+"/HANDOFF.json"]);ai=parse(bound(ah["artifacts"]));bound(ah["report"])
  for e in ai["files"].values():bound(e)
  receipt=parse(records[label+"/receipts/"+name+"/RECEIPT.json"])
  need(receipt["exit_code"]==0 and receipt["output_complete"]is True and receipt["observation_check"]is True and receipt["supervisor_timeout"]is False and receipt["error"]is None,"complete actual recorded source/model execution")
  need(receipt["timeout_seconds"]==180 and receipt["memory_max_bytes"]==2147483648 and receipt["stdin"]is None,"recorded original resources")
  for key in("request","launch","observed_cgroup","unit_before","unit_after","stdout","stderr"):bound(receipt[key])
 out.mkdir(parents=True);restored={}
 for n,b in records.items():restored[n]=write(out/"records"/relative(n),b)
 ip=write(out/"RESTORED_INDEX.json",enc(dict(members=restored,original_path_map=A["members"],all_original_bytes_preserved=True)))
 report=dict(schema="r47.complex-source-narrow-admission.record-readback.v1",status="PASS_COMPLETE_EMBEDDED_RECORD_RESTORATION_ONLY",
  started_time_ns=started,finished_time_ns=time.time_ns(),package=str(here),package_files=len(files)+2,records=len(records),objects=len(objects),
  restored_index=ip,source_index=H["source_index"],source_counts=R["counts_after"],source_changed=changed,
  all19_source_control_edits_forward_inverse=True,all_embedded_records_complete=True,all_nested_proof_decoded_identities_verified=True,
  detached_source_inverse=H["full_source_inverse"],detached_source_inverse_read_this_run=False,detached_source_inverse_not_embedded=True,
  source_reexecuted=False,models_reexecuted=False,compiler_executed=False,native_executed=False,Torch_executed=False,
  original302_native_qualification=None,full_SOURCE_admission=None)
 rp=write(out/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,records=len(records)),sort_keys=True),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
