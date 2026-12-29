"""Run the original query populations and the current page-cursor whole-function layer.
All original callables remain byte exact. Both layers execute within the calling
SOURCE Query process and its unchanged total 180-second, 2-GiB cgroup.
The legacy cut/component populations and the new complete target SSA are reported separately.
"""
import ast,contextlib,copy,hashlib,io,json,os,resource,sys,time,types,zlib
from pathlib import Path
K=json.loads(r'''{"target":"native_f32_graph_external_owner_r46_v1","runtime":"tools/current_runtime/source/runtime.hepta","owner":"tools/current_runtime/source/units/scan3920v1_27.hepta","manifest":"tools/current_runtime/source/manifest.json","source_index":{"bytes":41148,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/page-cursor-original65-actual-v1/DIAGNOSTIC_SOURCE_INDEX.json","sha256":"38d66e1833ddf96197e2fd69e2da495cd771ce210c29102babdd801cc25d3b17"},"original_index":{"bytes":41471,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/page-cursor-110-prepared-v1/STATIC_SOURCE_INDEX.json","sha256":"5a34f7f0163e344186ab4c9ffc1f2ded0c8ca301ffea6ebe8749ea98c0fe2bba"},"parent_index":{"bytes":41555,"sha256":"2a124c73802a32ce90922926358795ef58468190df19a9a2119375935408453b"},"runtime_before":{"bytes":15691888,"sha256":"43f021a8e770ce7741d5e7a473975915ef4b2e539cc3a31d4a46b4244fa3083a"},"runtime_after":{"bytes":15692695,"sha256":"25e2b5b38bb224baa356889c1b62d4b913039f251f3bec31cffb4e510a07962e"},"model_controller":{"bytes":51758,"sha256":"e4741d685ec559af3b0444942a28c562a7f210c716c1c214ec09b78ebcf051c1"},"original_query_integration":{"bytes":19167,"sha256":"d86b56eb40830407a451f31c85da2c6b6f936ea24907b29f0ec68efc718f5072"},"original_query_callable":{"bytes":3935,"sha256":"766531c0e87582fc74ce6567681050365891b5cf544f83a86c7615820e3252f8"},"builder":{"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"},"before":{"bytes":12943,"sha256":"3bcb36e53e4a05f995ad328828f64e7b12bc34e8341e0d66dc1c76e6b05f0aa7"},"after":{"bytes":13750,"sha256":"ece5b2455037730992eb4599031d0ffb0fce0cb0d83ab2a205e0778cbe6022f6"},"derivation":{"bytes":10803,"sha256":"72855db109c4fff62f16fdc7500f5af6e306d03036ed7e195ad662ef6d37dcbf"},"read_chain":{"bytes":19017,"sha256":"da843650d18f0b3878333e848b8a9888b3a018e6325ca7e1139291f23c9ef5ed"},"byte_summary_source_pins":{"getw":{"bytes":795,"sha256":"2f6a7b7f74b8c36a49e439d4760e03c9bdae8cd0e150471bb8a2bea945a4c317"},"r43_local_getw_scan3920v1_27":{"bytes":2445,"sha256":"b8c60775624677e6f90c61b26ec0e25f3d3ca4659712c409adf3252669160ca7"},"f64selection_state_word_v1":{"bytes":817,"sha256":"19160a0efb60366a241575782a487810e997fdf0fede028278b6fa4277f06041"},"f64selection_low_state_word_r43_v1":{"bytes":825,"sha256":"447f887393de2ac0bbac2c14c634f1a79a2fcc1067bc1b3e63b07f4c8546b77b"},"selfmul_getw_capacity_pub4_v1":{"bytes":820,"sha256":"0dc86a2518c2a6129f02995b8dbd86d16311efa1a80a0382be251877b3bc0a4b"},"so_uget":{"bytes":813,"sha256":"a8edf70b7ac20e2aff3d29f13c7a39859df14a2a640863ee302afc8feda1e1c4"}},"fixtures":[{"role":"short","bytes":748,"sha256":"784effad571e3a6cd39a87a50c20a88b1da545074d0648efc04e42c5d93f9648","decoded":{"bytes":436880,"sha256":"e41e5e0096c32b0c5235631d4b942e5e9324016836dd9b5e0001813407a229a6"},"census":{"bytes":9220,"sha256":"25055624d22cf7a97bf4124c89268d4a6b0ab87d8b4342ef33419b09af6c6d4f"},"case_id":1002,"frame":138},{"role":"multiple_pages","bytes":19324,"sha256":"19d33b076a2d921ece87122deb4876d3b5727383899b2a95f8e4302bfb829136","decoded":{"bytes":1223312,"sha256":"d05ea444f23ca66d415e3bd0b63a273d933edb577c39291a6188ec974d4e021d"},"census":{"bytes":10792,"sha256":"cc95d94e88552dbd3e3a5cb3a95251eade529fbf9e5e608fca98e2d9e52a65d0"},"case_id":1151,"frame":44721}],"limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096},"unit":"heptatorch-r47-c188-page-cursor-current47-source-v1-followupv2.service","population":{"seven_controls":1302,"seven_mutations":8,"unroll_controls":202,"unroll_mutations":5,"loop_concrete_controls":2304,"loop_mutations":6,"directory_controls":338,"directory_successful":192,"directory_trapping":146,"directory_mutations":6}}''')
RP,OP,MP,TARGET=K["runtime"],K["owner"],K["manifest"],K["target"]
GROUPS=(("source82",82),("client14",14),("canonical_client14",14))
STATUS="PASS_FOUR_ORIGINAL_QUERY_GROUPS_AND_CURRENT_WHOLE_SSA"
SCHEMA="r47.page-cursor.complete-query-layers.v1"
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):
 need(type(raw)is bytes,"complete bytes")
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 out={}
 for name,value in rows:
  need(name not in out,"duplicate JSON key");out[name]=value
 return out
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def once(raw,before,after,label):
 need(before and before!=after and raw.count(before)==1,"one complete occurrence: "+label)
 result=raw.replace(before,after,1)
 need(result.count(after)==1 and result.replace(after,before,1)==raw,"complete inverse: "+label)
 return result
def module(name,raw,path):
 ast.parse(raw);value=types.ModuleType(name);value.__file__=str(path)
 exec(compile(raw,str(path),"exec"),value.__dict__);return value
def profile():
 raw=Path("/proc/self/cgroup").read_text();paths=[v[3:]for v in raw.splitlines()if v.startswith("0::")]
 need(len(paths)==1 and K["unit"]in paths[0],"one actual original SOURCE unit")
 p=Path("/sys/fs/cgroup")/paths[0].lstrip("/")
 result=dict(raw=raw,path=paths[0],memory_max=(p/"memory.max").read_text(),
  cpu_max=(p/"cpu.max").read_text(),cpu_limits=list(resource.getrlimit(resource.RLIMIT_CPU)),
  address_space_limits=list(resource.getrlimit(resource.RLIMIT_AS)),pid=os.getpid(),ppid=os.getppid())
 need(result["memory_max"].strip()=="2147483648","original total 2-GiB SOURCE cgroup")
 return result
def memory(profile_record):
 p=Path("/sys/fs/cgroup")/profile_record["path"].lstrip("/")
 raw={n:(p/n).read_text()for n in("memory.current","memory.peak","memory.events")}
 events={k:int(v)for k,v in(line.split()for line in raw["memory.events"].splitlines())}
 current,peak=int(raw["memory.current"]),int(raw["memory.peak"])
 need(0<=current<=peak<=2147483648 and events.get("oom_kill")==0,"original whole SOURCE memory gate")
 return dict(current_bytes=current,peak_bytes=peak,events=events,raw=raw)
def endpoint(current_endpoint,actual_groups,read):
 need(set(current_endpoint)=={"source_index","original_index","member_path_map"},"canonical current endpoint fields")
 need(current_endpoint["source_index"]==K["source_index"]and current_endpoint["original_index"]==K["original_index"],
  "exact original AI395 diagnostic and source endpoint rows")
 mp=current_endpoint["member_path_map"];mapping=parse(read(mp["path"],mp))
 need(mapping["original_source_index"]==current_endpoint["source_index"]and
  mapping["original_origin_index"]==current_endpoint["original_index"],"map canonical AI395 endpoint rows")
 diag_row,origin_row=mapping["original_index_bytes"],mapping["original_origin_index_bytes"]
 need(ident(diag_row)==ident(K["source_index"])and ident(origin_row)==ident(K["original_index"]),"exact complete local index copies")
 diag_raw,origin_raw=read(diag_row["path"],diag_row),read(origin_row["path"],origin_row)
 diag,origin=parse(diag_raw),parse(origin_raw)
 need(diag["original_index"]==K["original_index"]and diag["parent_index"]==origin["parent_index"],"full source/diagnostic linkage")
 need(ident(origin["parent_index"])==K["parent_index"]and origin["actual_source"]is False
  and origin["full_SOURCE_admission"]is None and origin["native"]is None,"unqualified new physical source endpoint")
 need(mapping["member_counts"]==dict(GROUPS)and len(mapping["members"])==110,"whole110 local map")
 members={(r["group"],r["name"]):r for r in mapping["members"]}
 need(len(members)==110 and set(actual_groups)=={g for g,_ in GROUPS},"complete unique110 map and roles")
 for g,count in GROUPS:
  need(diag[g]==origin[g]and len(actual_groups[g])==len(diag[g])==count and set(actual_groups[g])==set(diag[g]),
   "whole physical group: "+g)
  for name,original in diag[g].items():
   row=members[(g,name)];local=row["desktop"];raw=actual_groups[g][name]
   need(row["original"]==original and ident(local)==ident(original)and pin(raw)==ident(original),
    "complete original/local/current identity: "+g+"/"+name)
   need(row["original_put_fsync_and_full_readback"]is True and row["whole_utf8_roundtrip"]is True,
    "actual complete materialization receipt")
   need(read(local["path"],local)==raw and raw.decode().encode()==raw,"whole current physical bytes")
 need(set(members)=={(g,n)for g,_ in GROUPS for n in diag[g]},"no unmapped or extra member")
 return diag,origin,mapping,members
def assets(page_inputs,read):
 expected={"integration","model_controller","original_query_integration","before","after","derivation","read_chain","parent_index","fixtures"}
 need(set(page_inputs)==expected,"all explicit immutable page-cursor inputs")
 raw={}
 for name in sorted(expected-{"integration","fixtures"}):
  row=page_inputs[name];need(ident(row)==K[name],"fixed unchanged complete asset: "+name)
  raw[name]=read(row["path"],row)
 own=page_inputs["integration"];raw["integration"]=read(own["path"],own)
 need(Path(__file__).resolve()==Path(own["path"]).resolve()and Path(__file__).read_bytes()==raw["integration"],
  "exact executed current query integration")
 need(len(page_inputs["fixtures"])==2,"both original complete Owner fixtures")
 for actual,expected_fixture in zip(page_inputs["fixtures"],K["fixtures"]):
  row=copy.deepcopy(actual);del row["path"];del row["census"]["path"]
  need(row==expected_fixture,"whole original fixture metadata retained")
  raw["fixture:"+actual["role"]]=read(actual["path"],actual)
  raw["census:"+actual["role"]]=read(actual["census"]["path"],actual["census"])
 return raw
def full_inverse(actual_groups,origin,source,raw):
 parent=parse(raw["parent_index"])
 need(ident(origin["parent_index"])==pin(raw["parent_index"])==K["parent_index"],"complete actual2a parent index")
 before,after=raw["before"],raw["after"];derivation=parse(raw["derivation"])
 need(ident(derivation["baseline"])==pin(before)and ident(derivation["candidate"])==pin(after)
  and len(derivation["edits"])==12,"both whole function endpoints and all12 edits")
 current=before
 for edit in derivation["edits"]:current=once(current,edit["before"].encode(),edit["after"].encode(),edit["label"])
 need(current==after,"all12 complete forward substitutions")
 for edit in reversed(derivation["edits"]):current=once(current,edit["after"].encode(),edit["before"].encode(),edit["label"])
 need(current==before,"all12 complete reverse substitutions")
 restored={g:dict(values)for g,values in actual_groups.items()}
 for path in(RP,OP):
  restored["source82"][path]=once(actual_groups["source82"][path],after,before,"whole "+path)
 old_manifest=parent["source82"][MP];manifest=actual_groups["source82"][MP]
 pairs=[(source["source82"][RP]["sha256"].encode(),parent["source82"][RP]["sha256"].encode()),
  (source["source82"][OP]["sha256"].encode(),parent["source82"][OP]["sha256"].encode()),
  (b'"blocks": 44272',b'"blocks": 44269')]
 for old,new in pairs:manifest=once(manifest,old,new,"whole manifest inverse")
 need(pin(manifest)==ident(old_manifest),"entire original manifest restored")
 restored["source82"][MP]=manifest
 forward=manifest
 for old,new in reversed(pairs):forward=once(forward,new,old,"whole manifest forward")
 need(forward==actual_groups["source82"][MP],"entire current manifest regenerated")
 census=[];changed=[]
 for g,count in GROUPS:
  need(len(parent[g])==count and set(parent[g])==set(actual_groups[g]),"all110 inverse membership")
  for name,current in actual_groups[g].items():
   old=restored[g][name]
   need(pin(old)==ident(parent[g][name])and pin(current)==ident(source[g][name]),"full110 reverse/forward endpoints")
   is_changed=old!=current
   if is_changed:changed.append(g+"/"+name)
   census.append(dict(group=g,name=name,before=pin(old),after=pin(current),changed=is_changed))
 need(sorted(changed)==sorted("source82/"+n for n in(RP,OP,MP))and len(changed)==3,"only exact3 page-cursor files")
 need(pin(restored["source82"][RP])==K["runtime_before"]and pin(actual_groups["source82"][RP])==K["runtime_after"],
  "complete whole-runtime endpoints")
 need(parent["limits"]==origin["limits"]==K["limits"],"all14 original limits")
 return parent,restored,dict(schema="r47.page-cursor.query-full110-inverse.v1",
  parent_index=pin(raw["parent_index"]),current_source_index=K["original_index"],all110=census,
  changed=changed,unchanged_files=107,all28_clients_unchanged=True,complete_function_derivation=derivation,
  full_runtime_and_owner_inverse=True,full_manifest_inverse=True,all110_complete_bytes_recomputed=True,
  physical_gate_must_use_current_source=True,qualification_transferred=False)
def program_relation(M,current,reference,parent,before,after,legacy,owner,reference_owner):
 need(set(current["definitions"])==set(parent["definitions"])and len(current["definitions"])==4461,
  "all4461 current and baseline names")
 need(current["signatures"]==parent["signatures"],"all4461 full ABI retained")
 need(current["definitions"][TARGET]==after and parent["definitions"][TARGET]==before,"actual new full target")
 changed={n for n,b in current["definitions"].items()if b!=parent["definitions"][n]}
 need(changed=={TARGET},"exact one changed whole current body")
 need((current["functions"],current["blocks"],current["instructions"])==(4461,44272,211637),
  "full current source counts")
 need((parent["functions"],parent["blocks"],parent["instructions"])==(4461,44269,211637),
  "full original model source counts")
 bindings={}
 for name,row in legacy["all_actual_model_bodies_and_ABI_exact"].items():
  original=row["whole_utf8"].encode()
  need(pin(original)==row["physical"]==row["reference"],"whole original query reference body")
  need(current["signatures"][name]==reference["signatures"][name],"current/reference complete query ABI")
  if name==TARGET:need(original==before and current["definitions"][name]==after,"exact12-step Query boundary")
  else:need(current["definitions"][name]==original,"every other actual original query-model body")
  bindings[name]=dict(reference=pin(original),current=pin(current["definitions"][name]),
   relation="complete12-step-current-query-and-same-budget-whole-SSA"if name==TARGET else"whole-byte-identical",
   original_whole_utf8=original.decode(),current_whole_utf8=current["definitions"][name].decode())
 need(TARGET in bindings,"current query root included")
 left,right=M.parse_source(reference_owner,unit=True),M.parse_source(owner,unit=True)
 need(left["signatures"]==right["signatures"]and set(left["definitions"])==set(right["definitions"]),
  "all256 owner ABI and complete116 owner definition names")
 need(len(right["signatures"])==256 and len(right["definitions"])==116 and len(right["imports"])==140,
  "original owner signature limit")
 need(right["definitions"][TARGET]==after and left["definitions"][TARGET]==before,"whole current/reference owner Query")
 owners={n:dict(reference=pin(left["definitions"][n]),current=pin(body),
  byte_identical=left["definitions"][n]==body,reference_whole_utf8=left["definitions"][n].decode(),
  current_whole_utf8=body.decode())for n,body in right["definitions"].items()}
 return dict(query_model_bodies=bindings,all116_owner_bodies=owners,
  reference_owner=pin(reference_owner),current_owner=pin(owner),
  owner_abi_all256_identical=True,current_owner_instructions=right["instructions"],
  current_owner_blocks=right["blocks"],other_owner_changes=[n for n,r in owners.items()if not r["byte_identical"]and n!=TARGET],
  legacy_owner_qualification_transferred=False,whole_current64_physical_gate_required=True)
def binding_negatives(M,current,reference,parent,before,after,legacy,owner,reference_owner):
 rows=[]
 for name in("old_query_body","changed_getw_body","changed_dptr_body","extra_namespace_body","changed_query_ABI","old_owner_query"):
  bad=dict(current);bad["definitions"]=dict(current["definitions"]);bad["signatures"]=dict(current["signatures"]);bad_owner=owner
  if name=="old_query_body":bad["definitions"][TARGET]=before
  elif name=="changed_getw_body":bad["definitions"]["getw"]+=b"\n"
  elif name=="changed_dptr_body":bad["definitions"]["dptr"]+=b"\n"
  elif name=="extra_namespace_body":bad["definitions"]["page_cursor_unbound_namespace"]=before
  elif name=="changed_query_ABI":bad["signatures"][TARGET]="unsupported changed ABI"
  else:bad_owner=once(owner,after,before,"negative owner")
  try:program_relation(M,bad,reference,parent,before,after,legacy,bad_owner,reference_owner)
  except AssertionError as error:rows.append(dict(name=name,rejected=True,error=str(error)))
  else:raise AssertionError("unsupported current/reference binding accepted: "+name)
 need(len(rows)==6,"all six explicit current-binding negatives")
 return rows
def run_whole_model(page_inputs,raw,restored,current,output,read,put):
 output=Path(output);before_profile=profile();before_memory=memory(before_profile)
 runtime_row=put(output/"model-inputs"/"runtime.before.hepta",restored["source82"][RP])
 builder_row=put(output/"model-inputs"/"build.py",restored["source82"]["tools/current_runtime/build.py"])
 need(ident(runtime_row)==K["runtime_before"]and ident(builder_row)==K["builder"],"whole original model source inputs")
 request=dict(schema="heptatorch.r47.page-cursor.whole-ssa.request.v1",
  controller=page_inputs["model_controller"],builder=builder_row,runtime=runtime_row,
  before=page_inputs["before"],after=page_inputs["after"],derivation=page_inputs["derivation"],
  read_chain=page_inputs["read_chain"],byte_summary_source_pins=K["byte_summary_source_pins"],
  fixtures=page_inputs["fixtures"],original_14_limits=K["limits"],allow_native_execution=False,
  allow_compilation=False,output=str(output/"whole-ssa"),full_SOURCE_admission=None,full3043_qualification=None)
 request_raw=enc(request);request_row=put(output/"model-inputs"/"REQUEST.json",request_raw)
 M=module("_page_cursor_same_source_complete_ssa",raw["model_controller"],page_inputs["model_controller"]["path"])
 original_argv=sys.argv;stdout,stderr=io.StringIO(),io.StringIO();failure=None;code=None
 started=time.monotonic()
 try:
  sys.argv=[page_inputs["model_controller"]["path"],"--request",request_row["path"],"--request-sha256",request_row["sha256"]]
  with contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(stderr):code=M.main()
 except BaseException as error:failure=error
 finally:
  sys.argv=original_argv
  stdout_raw,stderr_raw=stdout.getvalue().encode(),stderr.getvalue().encode()
  stdout_row=put(output/"WHOLE_SSA.stdout.log",stdout_raw);stderr_row=put(output/"WHOLE_SSA.stderr.log",stderr_raw)
 if failure is not None:raise failure
 need(code==0,"original complete SSA main returned exit0")
 report_path=output/"whole-ssa"/"REPORT.json";report_raw=read(report_path);report=parse(report_raw)
 need(report["status"]=="PASS_MODEL_ONLY"and report["compiled"]is False and report["native_executed"]is False,
  "actual whole SSA model-only terminal")
 need(report["source_qualification"]is None and report["full3043_qualification"]is None
  and report["full_pytorch_rewrite_complete"]is False,"no external/source/native qualification transfer")
 for key,value in dict(full_function_cases=67,complete_upper_bound_scan_descriptors=65535,page_tail_continuations=256,
  byte_reader_comparisons=822,original_inline_dptr_comparisons=117,negative_mutants_detected=6).items():
  need(report[key]==value,"complete actual original SSA population: "+key)
 need(report["all_inputs_unchanged"]is True and len(report["full_original_blocks_exercised"])==15
  and len(report["full_candidate_blocks_exercised"])==18,"all original/current target blocks")
 need(stderr_raw==b""and len(stdout_raw.splitlines())==1,"complete original model terminal streams")
 printed=parse(stdout_raw)
 need(printed["status"]==report["status"]and printed["full_function_cases"]==67
  and printed["complete_upper_bound_scan_descriptors"]==65535 and printed["page_tail_continuations"]==256
  and printed["native_executed"]is False,"exact actual model terminal population")
 detail_row=report["complete_details"];data=read(detail_row["path"],detail_row);z=zlib.decompressobj()
 decoded=z.decompress(data,detail_row["decoded"]["bytes"]+1)
 need(not z.unconsumed_tail and len(decoded)<=detail_row["decoded"]["bytes"],"bounded complete new model detail")
 decoded+=z.flush()
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(decoded)==detail_row["decoded"],
  "single whole new model record")
 detail=parse(decoded);custody=detail["source_custody"]
 need(custody==report["source_custody"]and custody["complete_runtime"]==K["runtime_before"]
  and custody["full_target_before"]==K["before"]and custody["full_target_after"]==K["after"]
  and custody["twelve_step_forward_and_reverse"]is True,"same-budget actual full target endpoints")
 closure=custody["complete_static_call_closure"]
 need(len(closure)==390 and TARGET in closure,"whole390 original target closure")
 for name,body_pin in closure.items():
  need(pin(current["definitions"][name])==(K["after"]if name==TARGET else body_pin),
   "every actual current whole SSA callee bound: "+name)
 need(len(detail["whole_function_cases"])==67 and len({r["name"]for r in detail["whole_function_cases"]})==67,
  "all67 complete actual entry cases")
 need(all(r["all_owner_bytes_equal"]is True and r["identical_first_trap_or_return"]is True
  for r in detail["whole_function_cases"]),"all complete current/original Owner states and results")
 need(len(detail["all_256_page_tail_continuations"])==256 and len(detail["negative_mutants"])==6
  and all(r["detections"]for r in detail["negative_mutants"]),"all256 tails and all6 actual semantic negatives")
 maximum=next(r for r in detail["whole_function_cases"]if r["name"]=="complete-scan-65536")
 need([r[0]for r in maximum["complete_descriptor_read_sequence"]]==list(range(1,65536)),
  "every original descriptor in full upper-bound scan")
 after_profile=profile();after_memory=memory(after_profile)
 need(after_profile==before_profile and time.monotonic()-started<=180,"same process and total SOURCE resource profile")
 need(read(page_inputs["model_controller"]["path"],page_inputs["model_controller"])==raw["model_controller"],
  "whole original51758B model controller unchanged after execution")
 return dict(schema="r47.page-cursor.whole-ssa-same-source-execution.v1",status="PASS_CURRENT_WHOLE_SSA_IN_SAME_SOURCE_PROCESS",
  request=request_row,controller=page_inputs["model_controller"],report=dict(path=str(report_path),**pin(report_raw)),
  complete_details=detail_row,stdout=stdout_row,stderr=stderr_row,source_custody=custody,
  full_function_cases=67,all_descriptors=65535,page_tails=256,semantic_negative_controls=6,
  byte_reader_comparisons=822,inline_dptr_comparisons=117,actual_exit_code=code,
  actual_elapsed_seconds=report["elapsed_seconds"],before_profile=before_profile,after_profile=after_profile,
  before_memory=before_memory,after_memory=after_memory,own_subprocess_started=False,
  new_resource_allowance=False,outer_source_budget=dict(timeout_seconds=180,memory_max_bytes=2147483648),
  compiled=False,native_executed=False,external_model_result_reused=False,
  original_51758_byte_model_and_every_case_unchanged=True,source_qualification=None,full3043_qualification=None)
def replay(C,context,J,fixed,here,out,read,put,packed,mark,
 current_endpoint,actual_groups,actual_parsed,page_inputs):
 started=time.monotonic();initial_profile=profile();initial_memory=memory(initial_profile)
 raw=assets(page_inputs,read)
 source,origin,path_map,members=endpoint(current_endpoint,actual_groups,read)
 need(pin(actual_groups["source82"]["tools/current_runtime/build.py"])==K["builder"],"unchanged original full source parser")
 M=module("_page_cursor_current_source_parser",actual_groups["source82"]["tools/current_runtime/build.py"],
  members[("source82","tools/current_runtime/build.py")]["desktop"]["path"])
 need(M.LIMITS==K["limits"],"original14 limits")
 current=M.parse_source(actual_groups["source82"][RP])
 need(current==actual_parsed,"entire actual current parsed runtime object")
 current=actual_parsed
 parent,restored,inverse=full_inverse(actual_groups,origin,source,raw)
 before_parsed=M.parse_source(restored["source82"][RP])
 original_module=module("_page_cursor_original_query_groups",raw["original_query_integration"],
  page_inputs["original_query_integration"]["path"])
 function_raw=raw["original_query_integration"][raw["original_query_integration"].index(b"def replay_query_groups("):]
 need(pin(function_raw)==K["original_query_callable"],"whole original3935B four-group callable")
 out=Path(out);need(out.is_absolute()and not out.exists(),"independent create-only query-layer output")
 out.mkdir(parents=True,exist_ok=False)
 legacy=original_module.replay_query_groups(C,context,J,fixed,here,out/"original",read,put,packed,mark)
 need(legacy["status"]=="PASS_ALL_ORIGINAL_QUERY_AND_SEVEN_POPULATIONS","all four original groups actually completed")
 for name,value in K["population"].items():need(legacy[name]==value,"entire original query population: "+name)
 for name in("original_complete_callables_and_VM_unchanged","whole_proofs_equal_original","all163_inputs_unchanged"):
  need(legacy[name]is True,"original complete predicate retained: "+name)
 legacy_row=put(out/"ORIGINAL_QUERY_RESULT.json",legacy)
 need(pin(J["after"]["source82"][OP])==legacy["physical_owner"],"whole original reference owner")
 relation=program_relation(M,current,J["parsed"],before_parsed,raw["before"],raw["after"],legacy,
  actual_groups["source82"][OP],J["after"]["source82"][OP])
 negatives=binding_negatives(M,current,J["parsed"],before_parsed,raw["before"],raw["after"],legacy,
  actual_groups["source82"][OP],J["after"]["source82"][OP])
 relation_row=packed(out/"COMPLETE_CURRENT_REFERENCE_RELATIONS.json.zlib",dict(
  schema="r47.page-cursor.current-and-original-query-relations.v1",current_endpoint=current_endpoint,
  original_result=legacy_row,full110_inverse=inverse,all_body_relations=relation,binding_negatives=negatives,
  legacy_model_scopes=dict(seven="original complete1302 and8",unroll="original complete202 and5",
   loop="original complete2304 loop cut and6",directory="original complete338 dptr/reader component and6; whole Owner lifecycle not executed by this original component"),
  new_model_scope="complete current/original target entry SSA plus all256 page-tail continuations; separate finite whole-function layer",
  no_external_model_or_native_qualification_inherited=True))
 del before_parsed,parent,inverse,relation,members,function_raw,M,original_module
 whole=run_whole_model(page_inputs,raw,restored,current,out,read,put)
 need(whole["before_profile"]==initial_profile and whole["after_profile"]==initial_profile,
  "same original SOURCE Query process for both complete layers")
 need(assets(page_inputs,read)==raw,"all complete page-cursor controls and original fixtures unchanged")
 source_after,origin_after,map_after,_=endpoint(current_endpoint,actual_groups,read)
 need(source_after==source and origin_after==origin and map_after==path_map,"all110 current source inputs unchanged")
 final_profile=profile();final_memory=memory(final_profile)
 need(final_profile==initial_profile and time.monotonic()-started<=180,"same unchanged total SOURCE budget")
 current_result=dict(schema="r47.page-cursor.current-query-whole-ssa-binding.v1",
  status="PASS_CURRENT_QUERY_BINDING_AND_WHOLE_SSA",current_endpoint=current_endpoint,
  actual_physical_runtime=pin(actual_groups["source82"][RP]),actual_physical_owner=pin(actual_groups["source82"][OP]),
  original_baseline_runtime=pin(restored["source82"][RP]),reference_runtime=legacy["physical_runtime"],
  reference_owner=legacy["physical_owner"],original_result=legacy_row,complete_reference_relations=relation_row,
  model=whole,page_inputs=page_inputs,all110_current_files_bound=True,full12_function_inverse=True,
  full3_member_and107_unchanged_inverse=True,all28_clients_unchanged=True,
  all_original_model_dependencies_bound=True,other_model_bodies_and_ABI_byte_identical=True,
  query_full_current_body_modeled=True,full_original_four_groups_reexecuted=True,
  current_binding_negative_controls=negatives,full_function_cases=67,all_descriptors=65535,page_tails=256,
  semantic_negative_controls=6,initial_profile=initial_profile,final_profile=final_profile,
  initial_memory=initial_memory,final_memory=final_memory,elapsed_seconds=time.monotonic()-started,
  outer_source_budget=dict(timeout_seconds=180,memory_max_bytes=2147483648),new_resource_allowance=False,
  external_result_reused=False,legacy_cut_or_component_scope_promoted=False,
  physical_current64_gate_required=True,full_SOURCE_admission=None,native_qualification=None,
  full3043_qualification=None)
 current_row=put(out/"CURRENT_PAGE_CURSOR_BINDING.json",current_result)
 result=dict(schema=SCHEMA,status=STATUS,original_query=legacy,
  current_page_cursor=dict(record=current_row,**current_result))
 mark("query_child_current_page_cursor_full67_and6_passed")
 return result
