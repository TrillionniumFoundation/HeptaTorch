#!/usr/bin/env python3
"""Validate a whole-body partition refinement with unchanged native build tools."""
from collections import Counter
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,stat,struct,sys,time,traceback

HERE=Path(__file__).resolve().parent
SUPERVISOR={"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}
SOURCE={"bytes":11435500,"sha256":"d7e537a577afff8a7f5db8cbcfaf6f0a58dd0837db45d9656b14530e625df7ee"}
COMPILER={"bytes":729088,"sha256":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"}
LINKER={"bytes":450560,"sha256":"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"}
LIMITS={"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,
 "blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,
 "link_bytes":33554432,"image_bytes":16777216,"stack_path_bytes":8384512,
 "stack_bytes":8388608,"stack_reserve_bytes":4096}
EMPTY=hashlib.sha256(b"").hexdigest()
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def js(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def need(ok,message):
 if not ok:raise ValueError(message)
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def relocation_census(raw,source,B):
 """Decode every original ELF text relocation and match each imported call by name."""
 need(raw[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<HH",raw,16)==(1,62),"x86-64 ET_REL")
 table=struct.unpack_from("<Q",raw,40)[0];width,count=struct.unpack_from("<HH",raw,58)
 need(width==64 and count==9 and table+width*count<=len(raw),"whole original section table")
 sections=[struct.unpack_from("<IIQQQQIIQQ",raw,table+i*64)for i in range(count)]
 for s in sections:need(s[4]+s[5]<=len(raw),"complete ELF section bytes")
 text=sections[1];need(text[1]==1,"original text section")
 parsed=B.parse_source(source,unit=True)
 expected=Counter(t.decode()for t in B.CALL.findall(source)if t.decode()in parsed["imports"])
 observed=Counter();records=[]
 for section_index,s in enumerate(sections):
  if s[1]!=4:continue
  need(s[7]==1 and s[9]==24 and s[5]%24==0 and s[6]<count,"all RELA target original text")
  sy=sections[s[6]];need(sy[1]==2 and sy[9]==24 and sy[5]%24==0 and sy[6]<count,"whole symbol table")
  strings=sections[sy[6]];need(strings[1]==3,"symbol string table")
  for at in range(s[4],s[4]+s[5],24):
   offset,info,addend=struct.unpack_from("<QQq",raw,at);ordinal,kind=info>>32,info&0xffffffff
   need(ordinal<sy[5]//24 and 0<offset and offset+4<=text[5],"relocation symbol and site bounds")
   name_at,info8,other,shndx,value,size=struct.unpack_from("<IBBHQQ",raw,sy[4]+ordinal*24)
   need(name_at<strings[5],"symbol name bounds")
   begin=strings[4]+name_at;end=raw.find(b"\0",begin,strings[4]+strings[5]);need(end>=begin,"terminated symbol")
   name=raw[begin:end].decode("ascii")
   need(shndx==0 and value==0 and size==0 and name in parsed["imports"],"undefined original import symbol")
   need(kind==4 and addend==-4 and raw[text[4]+offset-1]==0xe8,"original PLT32 call relocation encoding")
   observed[name]+=1;records.append({"section":section_index,"offset":offset,"symbol":name,"type":kind,"addend":addend})
 need(observed==expected,"complete actual imported-relocation census equals complete source calls")
 return {"source":pin(source),"object":pin(raw),"count":sum(observed.values()),
         "by_function":dict(sorted(observed.items())),"source_calls":dict(sorted(expected.items())),
         "all_text_relocations_decoded":True,"records":records}

def main():
 ap=argparse.ArgumentParser();ap.add_argument("--config",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B")
 os.umask(0o022);a.output.mkdir(parents=True,exist_ok=False);out=a.output.resolve()
 ledger={};report={"schema":"heptatorch.capacity-refinement.paired-native.v1","status":"CHECKING",
 "source":SOURCE,"limits":LIMITS,"additional_instruction_limit":7000,"global_patch_capacity":32768,
 "original_phase_timeout_seconds":1200,"original_outer_timeout_seconds":3600,"phases":[],
 "numerical_qualification_granted":False,"full_pytorch_rewrite_complete":False,"original35_qualification_granted":False}
 def save():(out/"report.json").write_bytes(js(report))
 def read(path,expected=None,mode=0o644):
  path=Path(path).absolute();need(path.resolve(strict=True)==path,"no symbolic input path")
  before=path.lstat();need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==mode,"regular single-link input with exact mode: "+str(path))
  with path.open("rb")as stream:
   opened=os.fstat(stream.fileno());raw=stream.read();closed=os.fstat(stream.fileno())
  after=path.lstat()
  ident=lambda s:[s.st_dev,s.st_ino,s.st_size,stat.S_IMODE(s.st_mode),s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
  need(ident(before)==ident(opened)==ident(closed)==ident(after)and len(raw)==before.st_size,"stable physical read")
  actual=pin(raw)
  if expected is not None:need(actual==expected,"whole expected bytes and hash: "+str(path))
  record={**actual,"mode":mode,"physical_identity":ident(before)}
  need(str(path)not in ledger or ledger[str(path)]==record,"bound input identity unchanged: "+str(path))
  ledger[str(path)]=record;return raw
 started=time.monotonic()
 try:
  read(Path(__file__));config_raw=read(a.config);cfg=json.loads(config_raw)
  need(set(cfg)=={"schema","basis","original_partition","original_build","compiler","linker","refinement","expected_manifest","expected_external_calls","basis_files"},"exact config fields")
  need(cfg["schema"]=="heptatorch.capacity-refinement.native-inputs.v1"and cfg["expected_external_calls"]==30805,"frozen source candidate")
  basis=Path(cfg["basis"]);previous=Path(cfg["original_build"]);partition=Path(cfg["original_partition"])
  for relative,expected in cfg["basis_files"].items():read(basis/relative,expected)
  read(cfg["compiler"],COMPILER,0o500);read(cfg["linker"],LINKER,0o500)
  supervisor=HERE/"basis-process.py";read(supervisor,SUPERVISOR);P=module(supervisor,"original_supervisor")
  checker=basis/"frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"
  portable=basis/"frozen-builder/tools/current_runtime/linker_image16_v1/portable.py"
  B=module(checker,"original_complete_source_checker")
  runtime=read(partition/"runtime.hepta",SOURCE)
  original_report=json.loads(read(partition/"partition.json"));original_manifest=json.loads(read(partition/"manifest.json"))
  need(original_report["partition_capacity"]["external_call_sites"]==31568 and original_report["units_planned"]==31,"original actual capacity")
  _,_,old_summary=B.check_sources(original_manifest,partition,lambda p,e=None:read(p,None if e is None else {"bytes":p.stat().st_size,"sha256":e}))
  need(old_summary["functions"]==3634 and old_summary["source_sha256"]==SOURCE["sha256"],"complete unchanged aggregate")
  original_pair_raw=read(previous/"paired.json",{"bytes":18243,"sha256":"436973e5f7d73b5a935a77291b212e2a332794955501e8e800549d139416204f"})
  original_pair=json.loads(original_pair_raw)
  need(original_pair["products_count"]==66 and original_pair["all_products_whole_bytes_and_modes_identical"],"complete original paired result")
  baseline_raw=read(previous/"native-first/build.json",{"bytes":48868,"sha256":"24bc229bb68860b7e9e7b9dd631def2d07c8b9034aac24c4bf08160a243f3056"})
  baseline=json.loads(baseline_raw);need(baseline["limits"]==LIMITS and baseline["status"]=="PASS_NATIVE_BUILD_ONLY","all original 14 build limits")
  for row in original_pair["products"]:
   expected={k:row[k]for k in("bytes","sha256")}
   need(read(previous/"native-first"/row["path"],expected,row["mode"])==read(previous/"native-second"/row["path"],expected,row["mode"]),"original paired whole bytes and modes")
  old_relocations={}
  for row in original_manifest["units"]:
   name=row["name"];source=read(partition/row["path"])
   old_relocations[name]=relocation_census(read(previous/"native-first"/(name+".o")),source,B)
  need(sum(x["count"]for x in old_relocations.values())==31568,"original actual relocation total")
  (out/"original-relocations.json").write_bytes(js(old_relocations))
  (out/"original-paired.json").write_bytes(original_pair_raw);(out/"original-build-first.json").write_bytes(baseline_raw)
  refinement=HERE/"refine_partition.py";read(refinement,cfg["refinement"])
  def phase(label,argv):
   control=out/(label+"-control");control.mkdir()
   (control/"request-intent.json").write_bytes(js({"argv":argv,"cwd":str(out),"timeout_seconds":1200,"original_supervisor":SUPERVISOR}))
   receipt=P.execute(argv,control,1200,cwd=out,mirror_stderr=True)
   report["phases"].append({"name":label,"receipt":receipt});save()
   need(receipt["started"]and receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]and not receipt["forced_cleanup"]and not receipt.get("timed_out")and not receipt.get("execution_error")and not receipt["cleanup_errors"]and not receipt["running_descendants_after_cleanup"]and receipt["stderr_bytes"]==0,"complete original supervised phase: "+label)
   for stream in("stdout","stderr"):read(control/("runner."+stream),{"bytes":receipt[stream+"_bytes"],"sha256":receipt[stream+"_sha256"]})
   read(control/"runner.json");read(control/"request-intent.json")
  new=out/"partition"
  phase("refinement",[sys.executable,"-I","-S","-B",str(refinement),"--builder",str(checker),"--input",str(partition),"--runtime",str(partition/"runtime.hepta"),"--output",str(new),"--max-moves","512"])
  refinement_raw=read(new/"report.json");refined=json.loads(refinement_raw)
  need(refined["status"]=="PASS_COMPLETE_ORIGINAL_SOURCE_CHECK_ONLY"and refined["source"]==SOURCE and refined["external_calls"]==30805 and refined["original_external_calls"]==31568 and refined["units"]==31 and refined["functions"]==3634 and refined["whole_original_capacity_report_reproduced"]and refined["whole_original_unit_sources_reproduced"],"complete original source and inverse reproduction")
  need(refined["global_patch_capacity"]==32768 and refined["additional_instruction_limit"]==7000 and refined["original_limits"]==B.LIMITS,"refinement keeps complete source limits")
  new_manifest_raw=read(new/"manifest.json",cfg["expected_manifest"]);new_manifest=json.loads(new_manifest_raw)
  _,new_units,new_summary=B.check_sources(new_manifest,new,lambda p,e=None:read(p,None if e is None else {"bytes":p.stat().st_size,"sha256":e}))
  need(new_summary["functions"]==3634 and new_summary["units_planned"]==31 and new_summary["source_sha256"]==SOURCE["sha256"],"all unchanged functions and module DAG")
  for path,record in refined["inputs"].items():
   read(path,{k:record[k]for k in("bytes","sha256")},record["mode"])
   need(ledger[path]["physical_identity"]==record["physical_identity"],"actual refinement source custody")
  reports=[];new_relocations={};products=[]
  for label in("native-first","native-second"):
   target=out/label
   phase(label,[sys.executable,"-I","-S","-B",str(portable),"--manifest",str(new/"manifest.json"),"--source-root",str(new),"--compiler",cfg["compiler"],"--linker",cfg["linker"],"--output",str(target)])
   raw=read(target/"build.json");build=json.loads(raw);reports.append(build)
   need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["limits"]==LIMITS and build["source_sha256"]==SOURCE["sha256"]and build["functions"]==3634 and build["complete_core_bodies_matched"]==3634 and build["units_planned"]==31 and build["all_inputs_unchanged"],"whole original native build predicates")
   need(build["compiler_sha256"]==COMPILER["sha256"]and build["linker_sha256"]==LINKER["sha256"]and not build["objects_reused"]and not build["torch_executed"]and not build["runtime_qualified"],"exact original cold tools")
   need(build["linker_image16_derivation"]["complete_original_source_inverse"]and build["linker_image16_derivation"]["all_original_compiler_object_module_stack_abi_and_process_predicates_preserved"],"whole original builder inverse")
   need(build["stack"]["maximum_path_bytes"]<=LIMITS["stack_path_bytes"]and build["stack"]["required_stack_bytes"]<=LIMITS["stack_bytes"],"original actual machine stack budget")
   need(len(build["processes"])==32 and len(build["units"])==31,"complete 31 compiler processes and linker")
   expected_names=[r["name"]for r in new_manifest["units"]]+["link"]
   need([p["name"]for p in build["processes"]]==expected_names,"all actual native processes")
   for proc in build["processes"]:
    need(proc["started"]and proc["exit_code"]==0 and proc["stdout_EOF"]and proc["stderr_EOF"]and proc["stderr_bytes"]==0 and proc["stderr_sha256"]==EMPTY and not proc.get("timed_out"),"original compiler/linker complete process")
    name=proc["name"];produced=target/("heptatorch"if name=="link"else name+".o");mode=0o500 if name=="link"else 0o644
    read(produced,{"bytes":proc["stdout_bytes"],"sha256":proc["stdout_sha256"]},mode)
    read(target/(name+".stderr"),{"bytes":0,"sha256":EMPTY})
   for path,record in build["inputs"].items():
    mode=0o500 if Path(path)in(Path(cfg["compiler"]),Path(cfg["linker"]))else 0o644
    read(path,record,mode)
   read(target/"toolchain/stack-module-compiler",COMPILER,0o500);read(target/"toolchain/stack-linker-session",LINKER,0o500)
   for row in build["units"]:
    need(row["object_bytes"]<=LIMITS["object_bytes"]and row["instructions"]<=7000 and row["compiler_exit"]==0 and row["compiler_stderr_bytes"]==0,"original object and tightened instruction budgets")
   census={}
   for row in new_manifest["units"]:
    name=row["name"];source=read(target/(name+".hepta"))
    census[name]=relocation_census(read(target/(name+".o")),source,B)
   need(sum(x["count"]for x in census.values())==30805 and sum(x["count"]for x in census.values())<=32768,"actual original linker relocation capacity")
   new_relocations[label]=census;(out/(label+"-relocations.json")).write_bytes(js(census))
  need(reports[0]["native_sha256"]==reports[1]["native_sha256"]and reports[0]["native_bytes"]==reports[1]["native_bytes"],"paired image identity")
  expected_products=sorted(["runtime.hepta","manifest.json","heptatorch","link.request.bin"]+[r["name"]+suffix for r in new_manifest["units"]for suffix in(".hepta",".o")])
  need(len(expected_products)==66,"whole original paired product set")
  for name in expected_products:
   mode=0o500 if name=="heptatorch"else 0o644
   first=read(out/"native-first"/name,mode=mode);second=read(out/"native-second"/name,mode=mode)
   need(first==second,"whole paired product equality: "+name);products.append({"path":name,**pin(first),"mode":mode})
  need(new_relocations["native-first"]==new_relocations["native-second"],"paired complete actual relocation records")
  for path,record in list(ledger.items()):read(path,{k:record[k]for k in("bytes","sha256")},record["mode"])
  report.update(status="PASS_UNCHANGED_BODY_PAIRED_NATIVE_AND_ACTUAL_RELOCATION_CAPACITY",
   source_report=pin(refinement_raw),manifest=pin(new_manifest_raw),functions=3634,units=31,products_count=66,products=products,
   all_products_whole_bytes_and_modes_identical=True,all_inputs_unchanged=True,
   original_actual_external_relocations=31568,actual_external_relocations=30805,relocations_saved=763,
   original_remaining_capacity=1200,remaining_capacity=1963,
   compiler_linker_processes=64,native={"bytes":reports[0]["native_bytes"],"sha256":reports[0]["native_sha256"]},
   inputs=ledger,elapsed_seconds=time.monotonic()-started)
  save();print(json.dumps({k:report[k]for k in("status","native","units","products_count","actual_external_relocations","remaining_capacity")},sort_keys=True));return 0
 except BaseException as e:
  report.update(status="FAIL",error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()},inputs=ledger,elapsed_seconds=time.monotonic()-started);save();raise
if __name__=="__main__":raise SystemExit(main())
