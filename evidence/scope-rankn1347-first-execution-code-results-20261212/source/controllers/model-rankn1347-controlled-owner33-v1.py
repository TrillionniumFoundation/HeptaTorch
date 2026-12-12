#!/usr/bin/env python3
"""Run every independently listed controlled-Owner case through complete actual1347 HIA."""
from pathlib import Path
import collections,hashlib,importlib.util,json,struct,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");I=B/"rankn1347-controlled-owner-baseline-model-v1"
S=B/"tensor-rankn-geometry-draft-v1/source-v2";O=B/"rankn1347-controlled-owner33-model-v1"
SOURCE="b89a3cc39b88e5575c55b318c643ed599760b25d875026b6c1406918b0e8bc94"
watched={};BASE=139264;TAG=1<<63
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def read(p,pin=None):
 p=Path(p);a=p.stat();b=p.read_bytes();z=p.stat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)and len(b)==a.st_size and(pin is None or sha(b)==pin),"whole stable input "+str(p))
 row=dict(bytes=len(b),sha256=sha(b));need(str(p)not in watched or watched[str(p)]==row,"one whole input identity");watched[str(p)]=row;return b
def dump(p,v):
 with p.open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def word(raw,at):return struct.unpack_from("<Q",raw,at)[0]
def write(raw,at,value):need(0<=at<=len(raw)-8,"controlled full word bounds");struct.pack_into("<Q",raw,at,value)
def independent_references(raw):
 slots=word(raw,BASE+16);strong=collections.Counter();versions=collections.Counter();rows={}
 for kind in range(1,9):
  rows[kind]=[]
  for index in range(1,slots+1):
   at=BASE+128+((kind-1)*slots+index-1)*64;v=struct.unpack_from("<8Q",raw,at)
   if v[1]==0:continue
   need(v[1]==1 and v[0]>0,"complete live typed row")
   token=(v[0]<<32)|(kind<<24)|index;rows[kind].append((token,at,v))
   if kind==1:strong[v[2]]+=1;versions[v[3]]+=1
   elif kind==6:strong[v[2]]+=1
   elif kind in(4,5,7,8):raise AssertionError("undeclared reference class in frozen noAD alias fixture")
 for token,at,v in rows[2]:need(v[5]==strong[token]and v[6]==int(strong[token]>0)and v[7]==0,"independent exact Storage strong/implicit weak accounting")
 for token,at,v in rows[3]:need(v[3]==versions[token],"independent exact Version references")
 return dict(storage={str(t):dict(strong=v[5],weak=v[6])for t,at,v in rows[2]},version={str(t):v[3]for t,at,v in rows[3]},live={str(k):len(v)for k,v in rows.items()})
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure unoptimized exact HIA")
 O.mkdir(exist_ok=False);started=time.monotonic();stage="baseline";completed=[]
 try:
  report=json.loads(read(I/"report.json","43a236a82367373b80c6a836d1e62091045a1b31d03ea96ca03e822d06c594d6"))
  baseline=read(I/"actual-before-owner.bin",report["Owner_sha256"]);request=read(I/"actual-audit-request.bin")
  roles=json.loads(read(I/"roles.json",report["roles_sha256"]));source=roles["source"];p=source["descriptor_physical"];g=source["geometry"]
  candidate=read(S/"aggregate.hepta",SOURCE);engine=read(I/"engine1347.py",report["engine_derived_sha256"])
  inverse=json.loads(read(I/"engine-whole-inverse.json"));old=inverse["original_text"].encode()
  need(sha(old)==report["engine_original_sha256"]and engine.replace(inverse["new"].encode(),inverse["old"].encode())==old,"whole original interpreter framework byte inverse")
  sp=importlib.util.spec_from_file_location("rankn_owner33_fixed_entry_engine",I/"engine1347.py");m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m
  exec(compile(engine,str(I/"engine1347.py"),"exec",dont_inherit=True,optimize=0),m.__dict__)
  manifest=json.loads(read(B/"scope-rankn-negative-controls-v1/manifest.json","438055ba89392a703c835a4ffe62e306b0178f74e8399a319c167cfcc07e13ff"))
  cases=manifest["controlled_owner_fixtures"];need(len(cases)==33,"all independently fixed ownership cases")
  counts=independent_references(baseline);zero=b"HTORCH03"+struct.pack("<3Q",0,32,0)
  def fresh(label):
   folder=O/label;folder.mkdir();e=m.make_engine(candidate,baseline,request,folder)
   need(e["run"]("so_audit",[1],None)==0 and bytes(e["buffers"][1])==baseline,"each original complete Owner passes unchanged")
   return e,folder
  def alloc_hold(e,n):
   address=e["run"]("alloc",[1,n],None);hold=e["run"]("getw",[1,80],None)
   need(address&TAG and hold and e["run"]("getw",[1,0],None)==0,"actual HIA bounded allocation and hold")
   response=m.run_entry(e,zero);need(m.status(response)==0 and e["run"]("getw",[1,80],None)==0,"actual entry performs its own temporary allocation cleanup")
   row=e["run"]("so_slot_lookup",[1,6,hold],None);need(row>0,"actual new internal hold")
   return address,hold,row
  for item in cases:
   label=item["label"];stage=label;e,folder=fresh(label);raw=e["buffers"][1];mutation=item.get("mutation",{});preparation=[]
   if label=="geometry-strong-not-one":
    hold=e["run"]("so_slot_new",[1,6],None);need(hold>0,"real free Hold slot")
    row=e["run"]("so_slot_lookup",[1,6,hold],None)
    e["run"]("so_uput",[1,row+16,g["storage"]],None);e["run"]("so_uput",[1,row+24,1],None)
    need(e["run"]("so_storage_retain",[1,g["storage"]],None)==0,"real second Storage reference")
    preparation.append(dict(actual_additional_internal_hold=hold,reference_accounting=independent_references(raw)))
    need(word(raw,g["storage_physical"]+40)==2,"exact truthful geometry strong2")
   elif "base"in mutation:
    base={"descriptor":p,"geometry-buffer":g["buffer_physical"],"geometry-kind6-row":g["hold_physical"],"geometry-Storage-row":g["storage_physical"]}[mutation["base"]]
    at=base+mutation["offset_u64_bytes"];prior=word(raw,at);value=prior^1 if mutation["value"]=="different-or-nonzero"else int(mutation["value"])
    write(raw,at,value);preparation.append(dict(physical_word=at,old=prior,new=value))
   elif label=="orphan-geometry-row-names-valid-tensor":
    address,hold,row=alloc_hold(e,g["bytes"]);physical=e["run"]("object_address",[1,address],None)
    original_geo=TAG+(g["buffer_physical"]-(BASE+144+552*word(raw,BASE+16)))
    need(e["run"]("rankn_copy_within_owner",[1,original_geo,address,g["bytes"]],None)==1,"actual complete geometry copy")
    need(e["run"]("so_audit",[1],None)==0,"ordinary internal hold preserves every original invariant")
    independent_references(raw)
    need(e["run"]("rankn_register_geometry_hold",[1,hold,source["node"],source["descriptor_words"][40],g["bytes"]],None)==1,"actual pristine tag4 registration")
    preparation.append(dict(additional_orphan_hold=hold,geometry_physical=physical,original_descriptor_hold=word(raw,p+104),reference_accounting=independent_references(raw)))
    need(word(raw,p+104)!=hold,"only reverse exact row association is absent")
   elif label=="two-tensors-share-one-geometry":
    target=roles["first"]["descriptor_physical"];before=word(raw,target+104);write(raw,target+104,g["hold"])
    preparation.append(dict(physical_word=target+104,old=before,new=g["hold"],reference_accounting=independent_references(raw)))
   elif label=="geometry-equals-data-Storage":
    oldstorage=word(raw,p+216);need(e["run"]("so_storage_release",[1,oldstorage],None)==0 and e["run"]("so_storage_retain",[1,g["storage"]],None)==0,"actual reference transfer to geometry Storage")
    tensorrow=e["run"]("so_slot_lookup",[1,1,source["handle"]],None)
    e["run"]("so_uput",[1,tensorrow+16,g["storage"]],None)
    write(raw,p+216,g["storage"]);start=BASE+144+552*word(raw,BASE+16);data=TAG+(g["buffer_physical"]-start)+word(raw,p+232);write(raw,p+16,data)
    need(e["run"]("so_tensor_live",[1,source["handle"]],None)>0,"old typed Tensor live obligations remain valid")
    preparation.append(dict(original_data_storage=oldstorage,new_data_storage=g["storage"],reference_accounting=independent_references(raw),new_invariants_violated=["data/geometry separation","exclusive geometry strong1"]))
   elif label=="duplicate-register-geometry":
    before=bytes(raw);values=[]
    for attempt in range(2):
     value=e["run"]("rankn_register_geometry_hold",[1,g["hold"],source["node"],source["descriptor_words"][40],g["bytes"]],None)
     values.append(value);need(value==0 and word(raw,0)==9,"existing registration refuses actual HIA")
     need(raw[8:]==before[8:],"only original terror error word may change")
    (folder/"controlled-before.bin").write_bytes(before);(folder/"model-after.bin").write_bytes(raw)
    row=dict(label=label,status="PASS",registration_results=values,error_word=word(raw,0),unchanged_except_original_error_word=True,engine=m.engine_record(e));dump(folder/"report.json",row);completed.append(row);continue
   elif label.startswith("old-kind6-invalid-"):
    address,hold,row=alloc_hold(e,16);need(e["run"]("so_audit",[1],None)==0,"ordinary old flag1/tag0 positive")
    e["run"]("so_uput",[1,row+24,mutation["flag"]],None);e["run"]("so_uput",[1,row+32,mutation["tag"]],None)
    need(all(word(raw,BASE+row+n)==0 for n in(40,48,56)),"all original ordinary reserved fields remain zero")
    preparation.append(dict(new_ordinary_hold=hold,flag=mutation["flag"],tag=mutation["tag"],reference_accounting=independent_references(raw)))
   else:raise AssertionError("unhandled independent fixture "+label)
   controlled=bytes(raw);(folder/"controlled-before.bin").write_bytes(controlled)
   actual=e["run"]("so_audit",[1],None);need(actual==item["expected"]["so_audit_return"]==9,("actual original HIA audit must reject",label,actual))
   (folder/"model-after.bin").write_bytes(raw)
   row=dict(label=label,status="PASS",so_audit_return=actual,controlled_before_sha256=sha(controlled),after_sha256=sha(raw),preparation=preparation,engine=m.engine_record(e))
   dump(folder/"report.json",row);completed.append(row)
  need([r["label"]for r in completed]==[r["label"]for r in cases],"all33 exactly once")
  for path,row in m.watched.items():read(Path(path),row["sha256"])
  for path,row in list(watched.items()):read(Path(path),row["sha256"])
  dump(O/"input-inventory.json",watched);dump(O/"all-cases.json",completed)
  result=dict(status="PASS_ALL33_CONTROLLED_OWNER_HIA_MODELS",source_sha256=SOURCE,cases=33,actual_audit_refusals=32,duplicate_registration_refusals=2,
   baseline_full_native_entry_reproduced=True,baseline_owner_sha256=sha(baseline),baseline_reference_counts=counts,all_cases_sha256=sha((O/"all-cases.json").read_bytes()),
   original_inputs_unchanged=True,native_executed=False,Torch_executed=False,OS_allocator_or_growth_executed=False,
   explicit_existing_Owner_HIA_allocator_executed=True,full_runtime_native_qualification_claimed=False,source_mutants_executed=0,seconds=time.monotonic()-started)
  dump(O/"report.json",result);print(json.dumps(dict(report=result,report_sha256=sha((O/"report.json").read_bytes()))),flush=True)
 except BaseException:
  dump(O/"failure.json",dict(status="FAIL_MODEL",stage=stage,completed=len(completed),traceback=traceback.format_exc(),native_executed=False,Torch_executed=False));raise
if __name__=="__main__":main()
