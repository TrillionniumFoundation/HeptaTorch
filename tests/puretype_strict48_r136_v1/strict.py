#!/usr/bin/env python3
"""Join the entire actual3335 wire domain to the independent fixed Torch capture."""
import argparse,collections,gzip,hashlib,importlib.util,json,stat,struct,sys,traceback
from pathlib import Path
CORE={"bytes":5361,"sha256":"50da5cd383033205027994658fa306730096ff5f3ea2abfc21395bd096928523"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n")
def read(p):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink(),"ordinary single-link complete input "+str(p))
 raw=p.read_bytes();t=p.lstat()
 need(len(raw)==s.st_size and all(getattr(s,k)==getattr(t,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input "+str(p));return raw
def module(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated strict source verifier")
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument("--config",type=Path,required=True);parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
 out=args.output.absolute();need(not out.exists(),"new strict scope");out.mkdir(parents=True);ledger={}
 def bind(path,w=None):
  path=Path(path);raw=read(path);got=pin(raw)
  if w is not None:need(got=={k:w[k] for k in ("bytes","sha256")},"whole bound input "+str(path))
  if str(path) in ledger:need(ledger[str(path)]==got,"same complete input unchanged")
  ledger[str(path)]=got;return raw
 here=Path(__file__).resolve().parent;bind(here/"contract.py",CORE);C=module(here/"contract.py","source_owned_pure_type_contract")
 source_index=json.loads(bind(here/"source-index.json"));need(set(source_index["files"])=={"strict.py","contract.py","locked-inputs.json","official-source-bridge.json"},"exact strict source package")
 need({x.name for x in here.iterdir()}==set(source_index["files"])|{"source-index.json"},"all and only strict source files")
 for name,w in source_index["files"].items():bind(here/name,w)
 q=json.loads(bind(args.config));need(q==json.loads(bind(here/"locked-inputs.json")),"exact source-owned actual scope lock")
 result=dict(schema="heptatorch.puretype4608.strict-actual-torch.r131.v1",status="FAIL",error=None,global_counts_changed=False,full_contract_qualified=False,canonical_runtime_promoted=False,new_native_execution=False,new_Torch_execution=False,Owner_full_byte_replay=False)
 try:
  native_root=Path(q["native_root"]);ref_root=Path(q["reference_root"])
  native=json.loads(bind(native_root/"actual/report.json",q["native_report"]))
  config=json.loads(bind(native_root/"config.json"));need(config==q["native_config"],"actual frozen native configuration")
  need(native["schema"]=="heptatorch.native-puretype48x48-and-live-families.r130.v2" and native["status"]=="PASS_COMPLETE_NATIVE_TYPE_OBSERVATIONS_AND_ORIGINAL_LIVE_FAMILY_CONTROLS" and native["error"] is None,"complete original observer success")
  need(native["source"]==config["source"] and native["native"]==config["native"] and native["functions"]==3335 and native["native_executed"] is True and native["Torch_executed"] is False and native["strict_Torch_qualified"] is False,"native observation bound to exact3335 identity")
  actual_inputs=json.loads(bind(native_root/"actual/inputs.json",native["inputs"]))
  for path,w in actual_inputs.items():bind(path,w)
  bind(Path(config["admission"]),config["admission_pin"]);A=module(Path(config["admission"]),"unchanged_complete3335_cold_admission")
  admitted=A.admit(Path(config["paired"]));need(admitted["source"]==native["source"] and admitted["native"]==native["native"],"actual full native cold identity")
  for path,w in admitted["inputs"].items():bind(path,w)
  terminal=json.loads(bind(native_root/"process/terminal.json"))
  need(terminal["started"] is True and terminal["exit_code"]==0 and terminal["stdout_EOF"] is True and terminal["stderr_EOF"] is True and terminal["stderr_bytes"]==0 and not any(terminal.get(k) for k in ("timed_out","error","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"whole actual original supervisor terminal")
  for ch in ("stdout","stderr"):bind(native_root/"process"/("runner."+ch),dict(bytes=terminal[ch+"_bytes"],sha256=terminal[ch+"_sha256"]))
  matrix=json.loads(bind(q["reference_matrix"],q["reference_matrix_pin"]));expected=C.expected_matrix(matrix)
  analysis=json.loads(bind(q["reference_analysis"],q["reference_analysis_pin"]))
  need(analysis["status"]=="PASS_ACTUAL_COMPLETE_NATIVE_ENUM_AND_PUBLIC_CROSSCHECK" and analysis["derived_cells_complete_inverse"] is True and analysis["cases"]==16554 and analysis["all_inputs_unchanged"] is True,"complete original reference analysis")
  for path,w in analysis["inputs"].items():bind(path,w)
  reference=json.loads(bind(Path(matrix["actual_reference"]["path"]),matrix["actual_reference"]))
  outer=json.loads(bind(ref_root/"actual-v2/report.json",q["reference_outer"]))
  provenance=json.loads(bind(ref_root/"actual-v2/actual-provenance/report.json",outer["actual_eleven_report"]))
  full=json.loads(bind(ref_root/"actual-v2/actual-provenance/types-report.json",outer["actual_type_report"]))
  need(outer["status"]=="PASS_COMPLETE_SCALARTYPE_FIXED_TORCH_AND_FULL_CUSTODY" and outer["cases"]==16554 and outer["entire_before_after_custody_equal"],"whole actual reference supervisor")
  need(provenance["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES","all original eleven")
  need(all(provenance["actual_process"][k]==full["actual_process"][k]==reference["actual_process"][k]==matrix["actual_process"][k] for k in ("pid","argv","cwd","flags")),"same actual original provenance process")
  need(reference["rows"]==full["rows"] and len(reference["rows"])==16554 and reference["native_enum_values"]==list(range(48)) and full["rng_unchanged"] and full["audit"]==full["original_audit"]=={"process_attempts":0} and full["all_inputs_unchanged"],"complete actual reference and unchanged child state")
  before=bind(outer["before"]["path"],outer["before"]);after=bind(outer["after"]["path"],outer["after"]);need(before==after,"entire private17467 and official12567 file custody bytes")
  actual={}
  for row in reference["rows"]:
   need(row["actual_pid"]==matrix["actual_process"]["pid"],"every original observation has the same actual PID")
   if row["surface"]!="aten.native-enum":continue
   key=(row["operation"],row["identity"]["left"],row["identity"]["right"]);need(key not in actual,"unique actual native reference");actual[key]=row
  need(set(actual)=={(op,a,b) for op in C.OPS for a in range(48) for b in range(48)},"complete native reference identities")
  for oi,a,b,raised,value in matrix["rows"]:
   row=actual[C.OPS[oi],a,b]
   if raised:need(row["status"]=="RAISED" and row["exception"]==matrix["exceptions"][value],"full exception inverse without text normalization")
   else:
    r=row["result"];need(row["status"]=="RETURNED" and r["kind"]==("bool" if oi==0 else "int") and type(r["value"]) is type(value) and r["value"]==value,"full actual return inverse")
  bridge=json.loads(bind(here/"official-source-bridge.json"))
  need(bridge["target_commit"]=="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457" and bridge["reference_wheel_git_version"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and bridge["files_count"]==25 and bridge["whole_named_sources_byte_identical"] is True,"exact target/reference named semantic bridge")
  observer=Path(q["native_source"]);idx=json.loads(bind(observer/"source-index.json",config["source_index"]))
  for name,w in idx["files"].items():bind(observer/name,w)
  plan=json.loads(bind(observer/"cases.json",native["case_source"]))
  need(plan["matrix"]==[[op,a,b] for op in C.OPCODES for a in range(48) for b in range(48)] and plan["host_expected_type_results_computed"] is False and plan["oracle_results_embedded"] is False,"literal independent input plan")
  sessions=[native["matrix"]]+native["families"];need(len(sessions)==3 and [x["name"] for x in native["families"]]==["dtype5-rank5-family217","dtype5-rank5-family220"],"whole original live-family scopes")
  frames_by_name={};raw_by_name={};complete_frame_count=0
  for scope in sessions:
   name=scope["name"];directory=native_root/"actual"/("matrix" if name=="all48x48x2" else name)
   frames=json.loads(bind(directory/"capture/frames.json"))
   transport_directory=directory/("raw" if name=="all48x48x2" else "transport")
   requests=C.split_owner_stream(bind(transport_directory/"requests.frames.bin"),b"HTOWNR01")
   responses=C.split_owner_stream(bind(transport_directory/"responses.frames.bin"),b"HTOWNS01")
   transport=json.loads(bind(transport_directory/"transport.json"))
   need(len(frames)==len(requests)==len(responses)==scope["frames"]==transport["frames"] and transport["exit_code"]==scope["native_exit_code"]==0 and transport["pid"]==scope["actual_native_pid"] and transport["executable_sha256"]==native["native"]["sha256"] and transport["responses_before_stdin_eof"] is True,"all complete actual wire frames and successful child EOF")
   for i,(frame,request,response) in enumerate(zip(frames,requests,responses),1):
    need(frame["frame"]==i and frame["request"]==pin(request) and frame["response"]==pin(response) and "observation_error" not in frame,"whole frame census and raw binding")
    status,count,records=C.response(response)
    need((status,count,records)==(frame["status"],frame["header_record_count"],frame["records"]),"independent complete response parsing")
    for endpoint in (frame["before"],frame["after"]):
     need(endpoint["live"]==1 and endpoint["length"]==endpoint["raw"]["bytes"] and ((endpoint["pointer"]==0)==(endpoint["length"]==0)) and endpoint["family"] in (None,0,217,220),"whole declared Owner endpoint")
   frames_by_name[name]=frames;raw_by_name[name]=requests;complete_frame_count+=len(frames)
  need(complete_frame_count==native["frames"]==4961 and native["complete_Owner_endpoints"]==9922,"whole native frame/Owner population")
  differences=[];joined=[];counts=collections.Counter();owners=0
  def frame_for(scope,observation):
   frames=frames_by_name[scope["name"]];n=observation["frame"];need(type(n)is int and 1<=n<=len(frames),"literal complete frame id")
   return frames[n-1],raw_by_name[scope["name"]][n-1]
  def unchanged(frame,mode,refused=False):
   nonlocal owners
   a,b=frame["before"],frame["after"]
   need(a["family"]==b["family"]==mode and a["raw"]==b["raw"] and a["length"]==b["length"] and a["live"]==b["live"]==1,"pure observation full Owner identity and family unchanged")
   if refused:need(a["pointer"]==b["pointer"],"refusal retains the original Owner mapping")
   owners+=2
  observations=native["matrix"]["observations"];need(len(observations)==4608,"complete actual native matrix")
  for i,(row,spec) in enumerate(zip(observations,plan["matrix"])):
   op,a,b=spec;need(row["operation"]==C.OPS[i//2304] and [row["left"],row["right"]]==[a,b] and row["words"]==[op,1,a,b,0,0,0,0] and row["family"]==0 and row["complete_Owner_bytes_unchanged"] is True,"exact literal native matrix observation")
   frame,raw=frame_for(native["matrix"],row);need(raw==C.packet([row["words"]]),"whole literal request matches the reference identity")
   same,want=C.check_observation(row,frame,expected,row["words"]);unchanged(frame,0,bool(row["status"]))
   if not same:differences.append(dict(scope="matrix",operation=row["operation"],left=a,right=b,expected=want,actual=[row["status"],row["header_record_count"],row["records"]]))
   got=row["records"][0];joined.append([i,op,a,b,row["frame"],want[0],want[1],want[2][0]["value"],row["status"],row["header_record_count"],got["value"],same])
   counts[row["operation"]+"/"+("RAISED:"+str(want[2][0]["value"]) if want[0] else "RETURNED")]+=1
  repeated=0;protocol=0;framing=0;foreign=0
  for scope in sessions:
   mode=0 if scope is native["matrix"] else int(scope["name"].rsplit("family",1)[1])
   for row in scope.get("pure_observations",[]):
    frame,raw=frame_for(scope,row);need(raw==C.packet([row["words"]]),"whole interleaved pure request")
    same,want=C.check_observation(row,frame,expected,row["words"]);unchanged(frame,row["family"],bool(row["status"]))
    if not same:differences.append(dict(scope=scope["name"],label=row["label"],expected=want,actual=row["records"]))
    repeated+=1
   for row,spec in zip(scope["protocol_boundaries"],plan["protocol_boundaries"]):
    boundary_words=[int(w) for w in spec["words"]];need([str(w) for w in boundary_words]==spec["words"],"whole canonical decimal u64 source plan")
    frame,raw=frame_for(scope,row);need(row["words"]==boundary_words and raw==C.packet([boundary_words]),"exact declared protocol boundary")
    want=spec["declared_protocol"];need(frame["status"]==row["status"]==want["status"] and row["records"]==frame["records"] and row["header_record_count"]==frame["header_record_count"],"entire protocol boundary result")
    if "records" in want:need(want["records"]==0 and not frame["records"],"complete frame refusal")
    else:need(frame["records"]==[dict(opcode=boundary_words[0],error=want["error"],value=want["value"],payload_hex="")] and want["payload_bytes"]==0,"exact protocol diagnostic")
    unchanged(frame,row["family"],bool(row["status"]));protocol+=1
   need(len(scope["protocol_boundaries"])==len(plan["protocol_boundaries"])==39,"whole protocol boundary population")
   for row,spec in zip(scope["frame_boundaries"],plan["frame_boundaries"]):
    frame,raw=frame_for(scope,row);want=bytearray(C.packet([[61100,1,6,6,0,0,0,0]]))
    if spec["mutation"]=="magic_first_byte":want[0]^=1
    elif spec["mutation"]=="declared_size_plus8":struct.pack_into("<Q",want,16,len(want)+8)
    elif spec["mutation"]=="frame_padding_one":struct.pack_into("<Q",want,24,1)
    elif spec["mutation"]=="count_two_for_one":struct.pack_into("<Q",want,8,2)
    else:raise ValueError("unknown original frame boundary")
    need(raw==bytes(want) and frame["status"]==row["status"]==spec["expected_status"] and frame["header_record_count"]==0 and not frame["records"],"whole exact framing boundary")
    unchanged(frame,row["family"],True);framing+=1
   need(len(scope["frame_boundaries"])==len(plan["frame_boundaries"])==4,"whole framing boundary population")
   for row in scope["mixed_frames"]:
    frame,raw=frame_for(scope,row);inputs=row.get("type_inputs",row.get("inputs"));records=row.get("type_records",row.get("records"))
    need(records==[x for x in frame["records"] if x["opcode"] in C.OPCODES],"every complete mixed type record from raw frame")
    magic,ncmd,size,pad=struct.unpack_from("<8s3Q",raw)
    need(magic==b"HTORCH03" and size==len(raw) and pad==0 and 32+64*ncmd<=len(raw),"entire original mixed request geometry")
    commands=[list(struct.unpack_from("<8Q",raw,32+64*i)) for i in range(ncmd)]
    executed=commands[:len(frame["records"])];actual_type_inputs=[]
    for command in executed:
     if command[0] in C.OPCODES:
      need(command[1]==1 and command[4:]==[0]*4 and 0<=command[2]<48 and 0<=command[3]<48,"whole literal mixed type arguments")
      actual_type_inputs.append([command[0],command[2],command[3]])
    need(actual_type_inputs==inputs and len(executed)==len(frame["records"]) and [x[0] for x in executed]==[r["opcode"] for r in frame["records"]],"all mixed type identities derived from whole raw request")
    need(len(frame["records"])==(frame["header_record_count"]+bool(frame["status"])) and (len(frame["records"])==ncmd if not frame["status"] else len(frame["records"])<=ncmd),"whole successful prefix and aborted tail")
    want=[expected[tuple(x)] for x in inputs]
    if records!=want:differences.append(dict(scope=scope["name"],label=row["label"],expected=want,actual=records))
    need(frame["status"]==row["status"],"whole mixed frame status")
    if "header_record_count" in row:need(frame["header_record_count"]==row["header_record_count"],"mixed successful prefix count")
    unchanged(frame,row["family"],bool(row["status"]));repeated+=len(inputs)
   for row in scope.get("foreign_preflight",[]):
    frame,raw=frame_for(scope,row);need(frame["status"]==row["status"]==7 and frame["header_record_count"]==0 and not frame["records"],"whole original foreign-family refusal wins")
    unchanged(frame,mode,True);foreign+=1
  need(repeated==native["repeated_semantics"]==108 and protocol==native["protocol_boundaries"]==117 and framing==native["frame_boundaries"]==12 and foreign==native["foreign_interleaved_refusals"]==4,"all actual controls and repeated semantics retained")
  comparison=dict(schema="heptatorch.puretype4608.complete-join-rows.r131.v1",row_format=["ordinal","opcode","left","right","frame","expected_status","expected_header_count","expected_value","actual_status","actual_header_count","actual_value","equal"],rows=joined,reference_matrix=q["reference_matrix_pin"],reference_exceptions_preserved=1697,differences=differences)
  save(out/"complete-join.json",comparison);save(out/"diagnostic-classes.json",dict(exception_dictionary=q["reference_matrix_pin"],full_exception_texts_preserved=True,classes=[C.diagnostic(e) for e in matrix["exceptions"]],patterns=C.ERROR_PATTERNS))
  result.update(status="PASS_COMPLETE_NATIVE_DOMAIN_STRICT_ACTUAL_TORCH" if not differences else "FAIL_COMPLETE_NATIVE_DOMAIN_STRICT_ACTUAL_TORCH",source=native["source"],native=native["native"],functions=3335,actual_native_processes=[x["actual_native_pid"] for x in sessions],actual_Torch_process=matrix["actual_process"],matrix_cases=4608,per_operation_cases=2304,reference_calls=16554,reference_full_exception_texts=1697,return_and_exception_counts=dict(counts),Undefined_pairs_per_operator=95,NumOptions_in_primary_matrix=False,controls=dict(repeated_semantics=repeated,protocol=protocol,framing=framing,foreign=foreign),complete_raw_frames=complete_frame_count,complete_reported_Owner_endpoints=9922,pure_Owner_identities_checked=owners,whole_raw_request_response_reparsed=True,differences=len(differences),complete_join=pin(read(out/"complete-join.json")),diagnostic_classes=pin(read(out/"diagnostic-classes.json")),native_cold_pair=admitted["report"],original_eleven=True,whole17467_12567_custody_equal=True)
 except BaseException:result["error"]=traceback.format_exc()
 try:
  for path,w in ledger.items():need(pin(read(path))==w,"every whole input unchanged at strict exit")
  result["all_inputs_unchanged"]=True
 except BaseException:result["status"]="FAIL";result["input_error"]=traceback.format_exc()
 save(out/"inputs.json",ledger);result["inputs"]=pin(read(out/"inputs.json"));result["complete_inputs"]=len(ledger);save(out/"report.json",result)
 print(json.dumps({k:result.get(k) for k in ("status","matrix_cases","differences","controls","error","input_error","complete_inputs")},sort_keys=True),flush=True)
 return int(result["status"]!="PASS_COMPLETE_NATIVE_DOMAIN_STRICT_ACTUAL_TORCH")
if __name__=="__main__":raise SystemExit(main())
