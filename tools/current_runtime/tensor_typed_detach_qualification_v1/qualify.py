#!/usr/bin/env python3
"""Typed detach: exact original21 fixture, new21 lifecycle, full physical replay."""
from pathlib import Path
import argparse,ast,hashlib,importlib.util,json,stat,struct,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
D=B/"typed-detach1300-draft-v1";S=D/"source-v1";COLD=D/"native-build-v1";REF=D/"reference-v2"
HERE=Path(__file__).resolve().parent;PROD=T/"tensor_typed_detach_v1";TR=T/"tensor_typed_detach_reference_v1"
SOURCE="506b40fa93366bbceeb1f6eaa060e923fa18443ea1bf10d2d91b7233d7ac6672"
ELF="b94a287aaaa26d6dd9de593bbff49333541f3ccdefc746a668f1bd246c602c27"
BUILD="5d79bc0983f5ef18403315d0155c3b7be7a5e669391af49e2562f837e6625e76"
QPATH=T/"tensor_is_contiguous_memory_format_qualification_v1/qualify.py"
QHASH="1af4717b1d58e2c346e11a904aafa9fe3b95e39802c5e2994ab741fa7d8e0065"
raw=QPATH.read_bytes()
if hashlib.sha256(raw).hexdigest()!=QHASH:raise ValueError("entire unchanged physical observation framework")
sp=importlib.util.spec_from_file_location("typed_detach_frozen_physical_framework",QPATH);q=importlib.util.module_from_spec(sp);sys.modules[sp.name]=q;exec(compile(raw,str(QPATH),"exec",dont_inherit=True,optimize=0),q.__dict__)
need=q.need;read=q.read;sha=q.sha;dump=q.dump;enc=q.enc;module=q.module
MASK=(1<<64)-1
def reference_admission():
 contract=json.loads(read(TR/"reference-contract.json","2eb46081e7879fe8124bbab9a605dfb38fe1bb5a1af77062bdc4396e76dff332"))
 for name,h in contract["local_inputs"].items():read(TR/name,h)
 cases=module(TR/"cases.py",contract["local_inputs"]["cases.py"],"typed_detach_frozen_reference_cases")
 rows=[json.loads(x)for x in read(REF/"observations.jsonl","935a999ed73f2e6ddcc55dcf8bde769cfaa41fcfa263907fed675123058ce495").splitlines()]
 need(len(rows)==21 and [r["spec"]for r in rows]==cases.rows()and cases.digest(cases.rows())==contract["cases_sha256"],"all original21 reference inputs")
 need(all(r["status"]=="SUCCESS"for r in rows),"all21 actual reference successes")
 q.terminal(REF,"b6df434c66f00c2682cb0d914a3e99dc9c874ddbba2741f9d632d105fe663f37","4220f5221e3746b312a1c1c626383df9f0375b0463165c12d84d862252882798","1a2679f0c73-10ced-b2c4")
 report=json.loads(read(REF/"report.json","5d64032db0883cd3488a1f5d4480c630df52d65378b5fd04bf8360967251b2c6"))
 need(report["counts"]==dict(detach_calls=21,mutation_calls=42,rejected=0,success=21),"all actual reference denominators")
 need(report["custody"]["installed_before_members"]==report["custody"]["installed_after_members"]==12567 and len(report["custody"]["original_eleven_checks"])==11 and all(v is True for v in report["custody"]["original_eleven_checks"].values()),"full original reference custody")
 original=json.loads(read(REF/"source-input-manifest.json","cd7a5ebde49ec27af132ced8780c2c207f5c33452406664eef1497a80363bca8"))
 for p,m in original.items():
  raw=read(Path(p),m["sha256"]);need(len(raw)==m["bytes"]and stat.S_IMODE(Path(p).stat().st_mode)==m["mode"]and read(REF/m["snapshot"],m["sha256"])==raw,"whole original reference source and independent physical snapshot")
 inputs=json.loads(read(REF/"reference-capsule/reference-inputs.json","d84a3d733159cb9265d6cdfd32680ae7a4ea78763263465cbb78b1fa77e82406"))
 need(inputs["cpu_capability"]=="AVX2"and inputs["actual_process"]["environment"]["HEPTA_RUNTIME_JOB_ID"]=="1a2679f0c73-10ced-b2c4"and inputs["full_installation_provenance_verified"]is True and inputs["original_eleven_checks_recomputed"]is True,"actual fixed oracle installation/process")
 for m in inputs["inputs"].values():need(len(read(Path(m["path"]),m["sha256"]))==m["bytes"]and stat.S_IMODE(Path(m["path"]).stat().st_mode)==m["mode"],"full actual oracle input")
 before=json.loads(read(REF/"reference-capsule/installed-before.json"));after=json.loads(read(REF/"reference-capsule/installed-after.json"))
 need(before["members"]==after["members"]and len(before["members"])==12567,"entire12567 installed before/after identical")
 for m in before["members"].values():need(len(read(Path(m["path"]),m["sha256"]))==m["bytes"]and stat.S_IMODE(Path(m["path"]).stat().st_mode)==m["mode"],"all12567 original installation bytes and modes")
 olddir=B/"is-contiguous-native-draft-v1/reference-v1"
 q.terminal(olddir,"a8e56155a027d6c9de73c3f013230ef730c72d9ffce09d4953ad222ff15053bf","7770478a0a9832b1b6c39c316d4f7c9791c36c23dba5b3b87f9283e729bca074","1a26774078b-10ced-b0aa")
 old=[json.loads(x)for x in read(olddir/"observations.jsonl","e791efc0511f993acf7a826f3be6e98d535911f4beae23fa829bf36be9aef703").splitlines()]
 need(len(old)==2730,"all frozen query inputs retained")
 selected=[old[r["spec"]["index"]]for r in rows]
 need([r["spec"]for r in selected]==[r["spec"]for r in rows],"same21 old failing/successful fixture inputs")
 return rows,selected
def admission(O,contract_sha):
 c=json.loads(read(HERE/"input-contract.json",contract_sha))
 need(c["source_sha256"]==SOURCE and c["native_sha256"]==ELF and c["build_sha256"]==BUILD and c["functions"]==1300 and c["reference_cases"]==21 and c["original_fixture_cases"]==21 and c["session_timeout_seconds"]==120,"new exact candidate and full denominators")
 need(c["qualifier_sha256"]==sha(read(Path(__file__).resolve())),"whole frozen producer and pure reader")
 for path,m in c["pinned_inputs"].items():need(len(read(Path(path),m["sha256"]))==m["bytes"]and stat.S_IMODE(Path(path).stat().st_mode)==m["mode"],"all predeclared source/reference inputs")
 for directory,wanted in c["frozen_directory_census"].items():
  actual=sorted(str(p.relative_to(directory))for p in Path(directory).rglob("*")if p.is_file())
  need(actual==wanted,"no omitted or extra frozen reference files")
 p=module(PROD/"project.py","f9af209a28134e361b21ab5bbe0e840b974a011de8a118a2bea0680508fd5c4b","typed_detach_qualified_project")
 read(PROD/"source-contract.json","3548ed2b11247421e09a75187eedf457fd75a9a34a0ee1b77a7e09c0cd6482b0")
 source=read(S/"aggregate.hepta",SOURCE);proof=p.verify_source(source,read)
 need(proof["functions"]==1300 and proof["whole_parent_byte_inverse"]is True and proof["changed"]==["command_argument"]and proof["added"]==[]and proof["native_qualification_transferred"]is False,"one complete source body changed")
 ancestor=module(B/"continuation-inputs/derive-retaintrue-math1300-source-v1.py","5def558403a43a50f7dccbf58fc8d961a1788381212089068565a01dcd88b951","typed_detach_whole_parent_ancestry")
 ancestry=ancestor.verify_complete_ancestry(p.recover_parent(source),read)
 q.terminal(S,"658d352cbc4e2a2b83aabf644449aa5ff34036b915022635015369b06782e464","71347c8d66feafa6da19353b8a649f6bc85b345b4724940bd4570290bf8d5eb0","1a2679aaa28-10ced-b27a")
 q.terminal(COLD,"bc3416bc5e9e3b6318d2b2cd669879d3efbcd3b2718cf6af55475b387452b948","546cd363fe9ff8b1b3f4d78704c43aa78bfc66dcb90fe7cc01ce1585adf8acc8","1a2679c05fe-10ced-b298")
 build=module(S/"build.py","66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a","typed_detach_original_builder")
 manifest=json.loads(read(S/"partition/manifest.json"));_,_,summary=build.check_sources(manifest,S/"partition",read)
 need(summary["source_sha256"]==SOURCE and summary["functions"]==1300 and summary["units_planned"]==26,"all original complete physical partitions")
 b=json.loads(read(COLD/"cold/build.json",BUILD))
 need(b["status"]=="PASS_NATIVE_BUILD_ONLY"and b["source_sha256"]==SOURCE and b["functions"]==1300 and len(b["units"])==26 and b["native_sha256"]==ELF and not b["objects_reused"]and not b["runtime_qualified"]and not b["result_executable_executed"],"own complete cold only")
 need(b["compiler_sha256"]==build.COMPILER and b["linker_sha256"]==build.LINKER and b["stack_inspector_sha256"]==build.INSPECTOR and b["limits"]==build.LIMITS,"original exact tools and all budgets")
 need(len(read(COLD/"cold/heptatorch",ELF))==b["native_bytes"],"whole own executable")
 for m in b["units"]:need(len(read(COLD/"cold"/(m["name"]+".o"),m["object_sha256"]))==m["object_bytes"],"every actual cold object")
 rows,fixtures=reference_admission()
 helpers=module(T/"empty_saved_view_lifetime/qualify.py","9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7","typed_detach_frozen_helpers");ctx=helpers.helpers()
 half=sys.modules["half_logical.native"];read(Path(half.__file__),"9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f")
 metadata=module(T/"integrated_activation1083_metadata_v2/metadata_gate.py","88cefa285e56e20aae594888e6eba33ab0543939a3394e20e8f4f00bd6b000ac","typed_detach_full_owner_metadata")
 for path,raw in helpers.witness.source_inventory([helpers,half,metadata,q,*ctx["modules"],*list(sys.modules.values())]).items():need(read(path,sha(raw))==raw,"all actual observation framework source")
 dump(O/"admission.json",dict(source_sha256=SOURCE,native_sha256=ELF,build_sha256=BUILD,source_inverse=proof,parent_ancestry_stages=ancestry["stages"],functions=1300,units=26,actual_independent_single_cold=True,two_cold_claimed=False,old_fixture_cases=21,new_reference_cases=21,contract_sha256=contract_sha,original_session_timeout_seconds=120,parent_native_qualification_transferred=False))
 return rows,fixtures,ctx,half,metadata
def node(n,ctx,handle):return ctx["Memory"](n.owner()["bytes"]).node(handle)
def snapshot(n,ctx,handles):return {name:q.capture_tensor(n,ctx,h)for name,h in handles.items()}
def case_fixture(n,ctx,row):
 s=row["spec"];n.phase="original-fixture-%d/create"%s["index"]
 raw=bytes.fromhex(s["physical_hex"]);root=ctx["prod"].create(ctx["wire"],n,s["dtype"],[len(raw)//s["width"]],raw,0)
 view=n.run([ctx["old"].view_packet(ctx["wire"],root,s["shape"],s["strides"],s["offset"])])[0]["value"]
 n.phase="original-fixture-%d/detach"%s["index"];out=n.one(19,view)["value"]
 need(out not in (root,view)and out!=0,"real distinct detached Tensor")
 n.one(41,view)
 if s["requires_grad"]:need(n.one(90,out,1)["value"]==out,"same original independent leaf requires setting")
 actual=q.capture_tensor(n,ctx,out);need(actual==row["before"],("all15 original frozen fixture fields",s["index"],actual,row["before"]))
 n.run([(41,out),(41,root)])
 return dict(index=s["index"],dtype=s["dtype"],requires_grad=s["requires_grad"],rank=len(s["shape"]),all15_fields=actual,old_status=7 if s["dtype"]in (4,5,6)else 0,new_status=0)
def case_lifecycle(n,ctx,row):
 s=row["spec"];n.phase="lifecycle-%d/create"%s["index"]
 raw=bytes.fromhex(s["physical_hex"]);root=ctx["prod"].create(ctx["wire"],n,s["dtype"],[len(raw)//s["width"]],raw,int(s["requires_grad"]))
 value=n.run([ctx["old"].view_packet(ctx["wire"],root,s["shape"],s["strides"],s["offset"])])[0]["value"]
 hs=dict(root=root,input=value);before=snapshot(n,ctx,hs)
 need(before==row["before"],("actual complete15 input/root fields",s["index"],before,row["before"]))
 n.phase="lifecycle-%d/detach"%s["index"];out=n.one(19,value)["value"];hs["output"]=out
 nodes={name:node(n,ctx,h)for name,h in hs.items()}
 actual=snapshot(n,ctx,hs)
 detached=dict(actual,distinct_tensor=out!=value,shared_storage=len({z[27]for z in nodes.values()})==1,
  output_grad_fn_is_none=nodes["output"][5]==0,output_base_is_none=nodes["output"][83]==0,output_is_view=bool(nodes["output"][51]))
 need(detached==row["detached"],("all exact detach object/reference fields",s["index"],detached,row["detached"]))
 need(out not in (0,root,value)and len({z[28]for z in nodes.values()})==1 and nodes["output"][4]==0 and nodes["output"][5]==0,"real distinct disconnected leaf; shared exact Version object")
 storage=nodes["output"][27];version=nodes["output"][28]
 first_word={0:0x3f800000,1:1,2:1,4:0x3ff0000000000000,5:0x3c00,6:0x3f80}[s["dtype"]]
 second_word={0:0x40000000,1:1,2:2,4:0x4000000000000000,5:0x4000,6:0x4000}[s["dtype"]]
 n.phase="lifecycle-%d/mutate-original"%s["index"];n.one(100,value,first_word,1);first=snapshot(n,ctx,hs)
 need(first==row["input_mutation"],("full shared Storage/Version first mutation",s["index"],first,row["input_mutation"]))
 n.phase="lifecycle-%d/mutate-detached"%s["index"];n.one(100,out,second_word,1);second=snapshot(n,ctx,hs)
 need(second==row["detached_mutation"],("full reverse mutation",s["index"],second,row["detached_mutation"]))
 for h in hs.values():
  z=node(n,ctx,h);need(z[27]==storage and z[28]==version,"same exact Storage and Version identities through both writes")
 n.phase="lifecycle-%d/release-originals"%s["index"];n.run([(41,value),(41,root)])
 after=q.capture_tensor(n,ctx,out)
 need(after==row["after_source_release"]["output"],("all15 detached fields survive actual source release",s["index"],after,row["after_source_release"]))
 n.error([(13,value)],1);n.error([(13,root)],1)
 need(row["after_source_release"]["input_collected"]is True and row["after_source_release"]["root_collected"]is True,"both fixed reference weakrefs were collected")
 z=node(n,ctx,out);need(z[27]==storage and z[28]==version and z[83]==0 and z[51]==0,"detached output holds no source/base Tensor")
 n.one(41,out)
 return dict(index=s["index"],before=before,detached=detached,input_mutation=first,detached_mutation=second,after_source_release=dict(output=after,input_public_released=True,root_public_released=True),
  source_version_handle=version,source_storage_handle=storage,fixed_reference_warnings=row["warnings"],warning_comparison_claimed=False)
def run_controls(n,ctx):
 p=ctx["prod"];w=ctx["wire"];checks=[];n.phase="controls/start"
 generator=n.one(60,1729)["value"];rng=n.one(63,generator)["payload"];need(len(rng)==5056,"entire original generator state")
 for dtype,width,one in ((4,8,0x3ff0000000000000),(5,2,0x3c00),(6,2,0x3f80)):
  n.phase="controls/unrelated-dtype-%d"%dtype
  root=p.create(w,n,dtype,[2],one.to_bytes(width,"little")*2,0)
  view=n.run([ctx["old"].view_packet(w,root,[2],[1],0)])[0]["value"]
  checks.append(n.error([(18,view)],7))
  checks.append(n.error([(100,view,one,2)],7))
  for handle in (0,1,view^(1<<32),w.reference(1),w.reference(16383)):
   checks.append(n.error([(19,handle)],1))
  n.phase="controls/prefix-success-%d"%dtype
  rs=n.run([(19,view),(19,w.reference(1))]);a,b=rs[0]["value"],rs[1]["value"]
  need(len({a,b,view,root})==4,"distinct public detach allocations through FE")
  need(q.capture_tensor(n,ctx,a)==q.capture_tensor(n,ctx,b),"FE observes complete detached Tensor")
  n.run([(41,b),(41,a)])
  n.phase="controls/prefix-failure-%d"%dtype
  checks.append(n.error([(19,view),(19,0)],1))
  checks.append(n.error([(100,view,one,1),(19,view),(19,0)],1))
  n.run([(41,view),(41,root)]);checks.append(n.error([(19,view)],1))
 n.phase="controls/private3"
 root=p.create(w,n,0,[1],struct.pack("<I",0x3f800000),1)
 product=n.one(114,root,0x3ff0000000000000)["value"];private=n.one(107,product,1)["value"]
 need(node(n,ctx,private)[72]==3,"actual wrapped private scalar64 fixture")
 checks.append(n.error([(19,private)],7));n.run([(41,private),(41,product),(41,root)])
 n.phase="controls/requires-write"
 root=p.create(w,n,0,[2],struct.pack("<2I",0x3f800000,0x40000000),1)
 view=n.run([ctx["old"].view_packet(w,root,[2],[1],0)])[0]["value"]
 checks.append(n.error([(100,view,0x3f800000,0)],5));n.run([(41,view),(41,root)])
 n.phase="controls/end";need(n.one(63,generator)["payload"]==rng,"all5056 RNG bytes unchanged");n.one(66,generator)
 return dict(refusals=checks,private_dtype3_preserved=True,unrelated_wide_clone_refusals_preserved=True,requires_write_refusal_preserved=True,whole_Owner_Storage_Version_rollback=True,all5056_rng_unchanged=True)
def worker(mode,record,O,label,rows,ctx,half,metadata,kind):
 directory=record/"children"/label
 physical=half.Live(COLD/"cold/heptatorch",ctx["wire"],directory,read)if mode=="actual"else half.Replay(COLD/"cold/heptatorch",ctx["wire"],directory,read)
 n=q.API(physical,ctx,metadata);completed=[];finished=None;failed=None
 try:
  baseline=q.initialize(n,ctx)
  if kind=="controls":completed=run_controls(n,ctx)
  else:
   fn=case_fixture if kind=="fixture"else case_lifecycle
   for row in rows:completed.append(fn(n,ctx,row))
  end=q.final_counts(n,ctx,baseline)
 except BaseException:
  failed=dict(phase=n.phase,frames=n.frames,completed=completed,traceback=traceback.format_exc());raise
 finally:
  try:finished=n.finish()
  finally:
   if failed is not None:dump(O/"failures"/(label+".json"),dict(failed,finish=finished,events=n.events))
 result=dict(label=label,kind=kind,cases=completed,baseline=baseline,terminal=end,finish=finished);raw=enc(result)
 if mode=="actual":
  with(directory/"result.json").open("xb")as f:f.write(raw)
 else:need(raw==read(directory/"result.json"),"complete original worker object, frames, all Owners, and counters identical")
 dump(O/"worker-results"/(label+".json"),result)
 return dict(label=label,kind=kind,cases=len(rows)if kind!="controls"else 0,frames=finished["physical"]["frames"],owner_reads=finished["physical"]["owner_reads"],mapping_reads=finished["physical"]["mapping_reads"],result_sha256=sha(raw),refusals=len(completed["refusals"])if kind=="controls"else 2*len(rows)if kind=="lifecycle"else 0)
def main(a):
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"original isolated Python3.12")
 O=a.output;O.mkdir(parents=True,exist_ok=False);(O/"worker-results").mkdir();started=time.monotonic()
 record=O if a.mode=="actual"else a.record;need(record is not None and(a.mode=="actual"or record!=O),"separate pure output")
 rows,fixtures,ctx,half,metadata=admission(O,a.contract_sha256)
 if a.mode=="replay":
  prior=json.loads(read(record/"report.json"));need(prior["status"]=="PASS_TYPED_DETACH_FIXED21_FIXTURE_AND21_LIFECYCLE_NATIVE"and prior["source_sha256"]==SOURCE and prior["native_sha256"]==ELF,"actual same-source producer")
  q.terminal(record,a.actual_terminal_sha256,a.actual_output_sha256,a.actual_job_id)
  manifest=json.loads(read(record/"complete-physical-files.json",prior["complete_physical_files_sha256"]));wanted=set()
  for m in manifest:
   p=Path(m["path"]);need(not p.is_absolute()and ".."not in p.parts and str(p)==m["path"]and m["path"]not in wanted,"normalized unique physical path");wanted.add(m["path"])
   need(len(read(record/p,m["sha256"]))==m["bytes"]and stat.S_IMODE((record/p).stat().st_mode)==m["mode"],"all complete physical files/modes")
  need({str(p.relative_to(record))for p in(record/"children").rglob("*")if p.is_file()}==wanted,"complete physical census, no omitted or extra files")
 results=[]
 for label,kind,selected in (("original-fixture21","fixture",fixtures),("new-lifecycle21","lifecycle",rows),("boundary-controls","controls",[])):
  results.append(worker(a.mode,record,O,label,selected,ctx,half,metadata,kind));print(json.dumps(dict(stage=a.mode,label=label,cases=len(selected))),flush=True)
 execution=dict(children=results,fixture_cases=results[0]["cases"],lifecycle_cases=results[1]["cases"],frames=sum(x["frames"]for x in results),owner_reads=sum(x["owner_reads"]for x in results),mapping_reads=sum(x["mapping_reads"]for x in results),refusals=sum(x["refusals"]for x in results))
 need(execution["fixture_cases"]==execution["lifecycle_cases"]==21 and len(results)==3,"complete42 cases plus independent controls")
 if a.mode=="replay":need(execution==prior["execution"],"whole exact original result/counter denominators")
 for path,m in list(q.WATCH.items()):read(Path(path),m["sha256"])
 dump(O/"input-inventory.json",q.WATCH)
 if a.mode=="actual":
  files=[]
  for path in sorted((record/"children").rglob("*")):
   if path.is_file():
    raw=read(path);files.append(dict(path=str(path.relative_to(record)),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode)))
  dump(O/"complete-physical-files.json",files);ph=sha((O/"complete-physical-files.json").read_bytes())
 else:ph=prior["complete_physical_files_sha256"]
 report=dict(status="PASS_TYPED_DETACH_FIXED21_FIXTURE_AND21_LIFECYCLE_NATIVE"if a.mode=="actual"else"PASS_COMPLETE_TYPED_DETACH21_PLUS21_PURE_READBACK",source_sha256=SOURCE,native_sha256=ELF,build_sha256=BUILD,functions=1300,contract_sha256=a.contract_sha256,execution=execution,
  previously_refused_fixed_cases=9,previously_successful_fixed_cases=12,all15_reference_metadata_fields=True,exact_shared_Storage_and_Version=True,source_parents_released_output_alive=True,
  all_original_reference_bytes_unchanged=True,full_physical_Owner_replay=a.mode=="replay",complete_physical_files_sha256=ph,
  independent_cold_builds=1,native_executed=a.mode=="actual",Torch_executed=False,parent_qualification_transferred=False,query144_executed=False,full_upstream_contract_qualified=False,seconds=time.monotonic()-started)
 dump(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--mode",choices=["actual","replay"],required=True);p.add_argument("--output",type=lambda x:Path(x).resolve(),required=True);p.add_argument("--record",type=lambda x:Path(x).resolve());p.add_argument("--contract-sha256",required=True)
 for n in ("actual-terminal-sha256","actual-output-sha256","actual-job-id"):p.add_argument("--"+n)
 a=p.parse_args()
 try:main(a)
 except BaseException:
  if a.output.exists()and not(a.output/"failure.json").exists():dump(a.output/"failure.json",dict(status="FAIL_TYPED_DETACH_NATIVE_OR_PURE",mode=a.mode,source_sha256=SOURCE,traceback=traceback.format_exc()))
  raise
