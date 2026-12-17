#!/usr/bin/env python3
"""Normal Half/BFloat16 leaf factory and requires_grad calls; complete original Owner/descriptor-page checks."""
import argparse,hashlib,importlib.util,json,math,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE="aa9ccc6eba4a1e558e872bd14c8dce1bd3bbc11a678a0d03ea4a096f23c8e915"
ELF="2f7abd91568b63e8407f2179e6603ea74ca22a89fa60215bf2d19b46fda416da"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(p,name):
 sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def one_case(probe,wire,memory,lifetime,binary,out,spec):
 n=probe.Observer(binary,out,wire,memory,lifetime);row=dict(spec=spec,status="FAIL");handles=[];released=set()
 try:
  token,handles=n.create(spec);initial=n.tensor(token)
  expected=probe.module("literal_encoding").encode(spec["dtype"],spec["values"]).hex()
  need(initial["dtype"]==spec["dtype"] and initial["shape"]==spec["shape"]
       and initial["numel"]==6 and initial["requires_grad"]==bool(spec["requires"])
       and initial["is_leaf"] and not initial["is_view"] and not initial["retains_grad"]
       and initial["logical_hex"]==expected==initial["storage_hex"] and initial["version"]==0
       and initial["storage_offset"]==0,"entire factory payload and all normal leaf metadata")
  baseline=lifetime.capture(memory,n.after["bytes"]);row["initial"]=initial;row["initial_lifetime"]=baseline
  snapshots=[]
  for flag in (1,0,1):
   answer=n.one((101,token,flag));need(answer["value"]==token and not answer["payload"],"requires_grad_ preserves original public handle")
   actual=n.tensor(token);wanted=dict(initial);words=list(initial["node_words"]);words[4]=hex(flag)
   wanted.update(requires_grad=bool(flag),node_words=words)
   need(actual==wanted,"every original descriptor word and public field unchanged except requested requires_grad")
   census=lifetime.capture(memory,n.after["bytes"])
   need(census["counts"]==baseline["counts"] and census["descriptor_page_pointers"]==baseline["descriptor_page_pointers"]
        and census["descriptor_page_holds"]==baseline["descriptor_page_holds"],"original ownership population unchanged by flag")
   need(n.one((53,))["value"]==1,"complete original native audit after flag")
   snapshots.append(dict(flag=flag,actual=actual,lifetime=census))
  row["toggles"]=snapshots
  for handle in handles:n.one((41,handle));released.add(handle)
  need(n.one((53,))["value"]==1,"complete native audit after release")
  final=lifetime.finish(memory,n.after["bytes"],baseline)
  need(final["counts"]==[0,1,0,0,0,1,0,0],"only exact original descriptor-page storage and hold remain")
  row["final_lifetime"]=final;row["status"]="PASS_NORMAL_HALF_LEAF_FACTORY_FLAG_AND_RELEASE"
 except BaseException:row["error"]=traceback.format_exc()
 finally:
  for handle in handles:
   if handle not in released:
    try:n.one((41,handle));released.add(handle)
    except BaseException:row.setdefault("cleanup_errors",[]).append(traceback.format_exc());break
  try:n.finish()
  except BaseException:row["finish_error"]=traceback.format_exc();row["status"]="FAIL"
  row.update(frames=len(n.frames),complete_owner_endpoints=2*len(n.frames),actual_pid=n.s.pid,native_exit_code=n.s.exit_code)
  save(out/"report.json",row)
 return row
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"real -I -S -B")
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--basis",type=Path,required=True);ap.add_argument("--build",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 a.output.mkdir(parents=True,exist_ok=False)
 source=(a.build/"runtime.hepta").read_bytes();image=(a.build/"heptatorch").read_bytes();build_raw=(a.build/"build.json").read_bytes();build=json.loads(build_raw)
 need(pin(source)["sha256"]==SOURCE and pin(image)["sha256"]==ELF
      and build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["functions"]==2780
      and build["source_sha256"]==SOURCE and build["native_sha256"]==ELF,"whole exact2780 source, native and build")
 basis={str(p):pin(p.read_bytes()) for p in sorted(a.basis.iterdir()) if p.is_file()}
 need(len(basis)==11 and all(not p.is_symlink() and p.is_file() for p in a.basis.iterdir()),"all eleven exact copied original basis files")
 probe=module(a.basis/"probe.py","whole_original_matmul94_probe")
 wire=probe.module("protocol");memory=probe.module("memory");lifetime=probe.module("lifetime")
 rows=[]
 for dtype in (5,6):
  for rank in (1,2,3,4):
   shape=[6] if rank==1 else [1]*(rank-2)+[2,3]
   for requires in (0,1):
    spec=dict(dtype=dtype,shape=shape,requires=requires,values=[0,1,-1,0.5,-0.5,2])
    row=one_case(probe,wire,memory,lifetime,a.build/"heptatorch",a.output/("%02d-dtype%d-rank%d-grad%d"%(len(rows),dtype,rank,requires)),spec);rows.append(row)
    print(json.dumps(dict(index=len(rows)-1,dtype=dtype,rank=rank,requires=requires,status=row["status"],error=row.get("error"))),flush=True)
 need({str(p):pin(p.read_bytes()) for p in sorted(a.basis.iterdir()) if p.is_file()}==basis,"all original basis source bytes and population unchanged")
 need((a.build/"runtime.hepta").read_bytes()==source and (a.build/"heptatorch").read_bytes()==image and (a.build/"build.json").read_bytes()==build_raw,"complete native inputs unchanged")
 failed=[i for i,r in enumerate(rows) if r["status"]!="PASS_NORMAL_HALF_LEAF_FACTORY_FLAG_AND_RELEASE"]
 report=dict(schema="heptatorch.lowrank-half-leaf2780.normal16.actual.v1",status="PASS_ALL16_NORMAL_FACTORY_FLAGS_AND_RELEASE" if not failed else "FAIL_NORMAL_LEAF16",cases=16,rows=rows,failed=failed,source=pin(source),native=pin(image),build_report=pin(build_raw),original_basis_files=basis,frames=sum(r["frames"] for r in rows),complete_owner_endpoints=sum(r["complete_owner_endpoints"] for r in rows),original_full_memory_and_lifetime_predicates_unchanged=True,Torch_executed=False,matmul_executed=False,clone_or_backward_executed=False,independent_pure_replay=False)
 save(a.output/"report.json",report);print(json.dumps({k:report[k] for k in ("status","cases","failed","frames","complete_owner_endpoints")}),flush=True)
 return int(bool(failed))
if __name__=="__main__":raise SystemExit(main())
