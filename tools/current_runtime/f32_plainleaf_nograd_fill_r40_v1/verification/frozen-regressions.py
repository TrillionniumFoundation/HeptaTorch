import ast,base64,difflib,gzip,hashlib,importlib.util,json,os,re,stat,sys
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["root"]);P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watched={};outputs={}
if not(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):raise SystemExit("isolated unoptimized")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def oid(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ph(p):return{k:str(getattr(p.stat(),k))for k in P}
def read(row):
 p=Path(row["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute nonsymlink input");a=ph(p);s=p.stat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"single regular input");b=p.read_bytes();need(pin(b)=={k:row[k]for k in("bytes","sha256")}and ph(p)==a,"complete input");need(row.get("physical",a)==a,"recorded physical identity changed");state={**pin(b),"physical":a};need(str(p)not in watched or watched[str(p)]==state,"input changed");watched[str(p)]=state;return b
need(not O.exists()and not any(x.is_symlink()for x in(O,*O.parents)),"fresh output");O.mkdir(mode=0o700)
def put(rel,b):
 p=O/rel;need(not Path(rel).is_absolute()and ".."not in Path(rel).parts,"relative output")
 missing=[];cur=p.parent
 while not cur.exists():missing.append(cur);cur=cur.parent
 for d in reversed(missing):d.mkdir(mode=0o700)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete write");f.flush();os.fsync(f.fileno())
 p.chmod(0o600);need(p.read_bytes()==b,"complete readback");r={"path":str(p),**pin(b),"git_blob":oid(b),"physical":ph(p)};outputs[str(p)]=r;return r
put("run.py",q["script"].encode());put("request.json",js(q))

import struct,traceback,types
report={"schema":"heptatorch.f32-plainleaf-frozen-regressions.r40.v1","status":"RUNNING","phases":[],"groups":{},"Torch_executed":False,"expected_values_generated":False,"full_pytorch_rewrite_complete":False}
def mod(row,name):
 raw=read(row);m=types.ModuleType(name);m.__file__=row["path"];exec(compile(raw,row["path"],"exec"),m.__dict__);return m
ck=mod(q["checker"],"plainleaf_frozen_check");sup=mod(q["supervisor"],"plainleaf_frozen_supervisor")
trees={}
def checked(path):
 p=Path(path);b=p.read_bytes();return read({"path":str(p),**pin(b)})
def accept_tree(path):
 path=Path(path);need(str(path)not in trees,"accept tree once");names=[]
 for p in sorted(path.rglob("*")):
  need(not p.is_symlink(),"no result symlink")
  if p.is_file():checked(p);names.append(str(p.relative_to(path)))
 trees[str(path)]=names
def phase(name,argv,timeout=900):
 argv=list(map(str,argv));terminal=None
 try:terminal=ck.run_phase(O,name,argv,timeout,sup.supervise)
 except BaseException:
  tp=O/(name+"-terminal.json")
  if tp.exists():terminal=json.loads(checked(tp));report["phases"].append({"name":name,"terminal":terminal})
  raise
 for suffix in("-request.json","-terminal.json",".stdout",".stderr"):checked(O/(name+suffix))
 ck.exact({"argv":argv,"timeout_seconds":timeout,"environment":{"PATH":""},"automatic_retry":False},json.loads(checked(O/(name+"-request.json"))),name+".request")
 ck.exact(terminal,json.loads(checked(O/(name+"-terminal.json"))),name+".terminal")
 for stream in("stdout","stderr"):need(pin(checked(O/(name+"."+stream)))==terminal[stream],"phase full stream pin")
 report["phases"].append({"name":name,"terminal":terminal});ck.save(O/"report.json",report,replace=(O/"report.json").exists())
 print(json.dumps({"completed_phase":name,"exit_code":terminal["exit_code"]}),flush=True)
 return terminal
try:
 cold=json.loads(read(q["cold_report"]));need(cold["status"]=="PASS_ONE_COLD_BUILD"and cold["actual_elf_external_calls"]==32765,"fixed new repair cold")
 for row in q["products"].values():read(row)
 for name,row in q["modules"].items():read({"path":str(Path(q["bindings"])/name),**row})
 inventory=json.loads(read(q["inspection_report"]));optional={r["label"]:r for r in inventory["optional_inputs"]};profiles={}

 for label,ncase in(("fill96",96),("unbind12",12)):
  item=q["fixtures"][label];root=Path(item["root"]);index_raw=read({"path":str(root/"FIXTURE_INPUTS.json"),**item["index"]});index=json.loads(index_raw)
  for row in index["files"]:read({"path":str(root/row["path"]),"bytes":row["bytes"],"sha256":row["sha256"]})
  source=root/"source";baseline=json.loads(checked(root/"baseline-profile.json"));profile=json.loads(json.dumps(baseline))
  profile.update(bindings=q["bindings"],modules=q["modules"],products=q["products"],explicit_scope="same frozen original population on isolated F32 plainleaf admission repair")
  pp=put(label+"-profile.json",js(profile));profiles[label]=pp
  ref=optional[label+"/reference-case-results.jsonl"]["restored"];read(ref)
  argv=["/usr/bin/python3","-I","-S","-B",str(source/"native_runner.py"),"--inputs-sha256",item["index"]["sha256"],"--profile",pp["path"],"--profile-sha256",pp["sha256"]]
  native_out=O/(label+"-native");phase(label+"-native",argv+["--mode","native","--output",str(native_out)]);accept_tree(native_out)
  native=json.loads(checked(native_out/"report.json"));need(native["cases"]==ncase and native["released_public_tensor_handles_revoked_and_audits_pass"]is True,"full native population and lifetimes")
  compare_out=O/(label+"-comparison");phase(label+"-comparison",["/usr/bin/python3","-I","-S","-B",str(source/"compare.py"),"--inputs-sha256",item["index"]["sha256"],"--reference",ref["path"],"--candidate",str(native_out/"case-results.jsonl"),"--output",str(compare_out),"--require-pass"]);accept_tree(compare_out)
  comparison=json.loads(checked(compare_out/"report.json"));need(comparison["status"]=="PASS"and comparison["cases"]==comparison["passed"]==comparison["semantic_pass"]==comparison["native_lifetime_pass"]==ncase and comparison["failed"]==0,"strict complete comparison")
  replay_out=O/(label+"-replay");phase(label+"-replay",argv+["--mode","replay","--replay",str(native_out),"--output",str(replay_out)]);accept_tree(replay_out)
  replay=json.loads(checked(replay_out/"report.json"));need(replay["same_complete_replay_observations"]is True and checked(replay_out/"case-results.jsonl")==checked(native_out/"case-results.jsonl"),"full saved-wire replay")
  report["groups"][label]={"status":"PASS","cases":ncase,"fields":comparison["compared_fields"],"frames":native["frames"],"commands":native["commands"],"lifetime_pass":True,"comparison":{"path":str(compare_out/"report.json"),**pin(checked(compare_out/"report.json"))},"native":{"path":str(native_out/"report.json"),**pin(checked(native_out/"report.json"))},"replay":{"path":str(replay_out/"report.json"),**pin(checked(replay_out/"report.json"))}}
 for name,row in q["protocol_source"].items():put("protocol-source/"+name,read(row))
 probe=O/"protocol-source/probe.py";plan=O/"protocol-source/plan.json";pp=profiles["fill96"]
 argv=["/usr/bin/python3","-I","-S","-B",str(probe),"--profile",pp["path"],"--profile-sha256",pp["sha256"],"--plan",str(plan)]
 protocol_out=O/"protocol54-native";phase("protocol54-native",argv+["--output",str(protocol_out)]);accept_tree(protocol_out)
 pr=json.loads(checked(protocol_out/"report.json"));need(pr["status"]=="PASS"and pr["cases"]==54 and len(pr["sessions"])==2,"original full54 protocol")
 replay_out=O/"protocol54-replay";phase("protocol54-replay",argv+["--replay",str(protocol_out),"--output",str(replay_out)]);accept_tree(replay_out)
 rr=json.loads(checked(replay_out/"report.json"));need(rr["status"]=="PASS"and rr["cases"]==54 and checked(protocol_out/"observations.json")==checked(replay_out/"observations.json"),"full54 protocol replay")
 report["groups"]["protocol54"]={"status":"PASS","cases":54,"sessions":2,"frames":sum(x["frames"]for x in pr["sessions"]),"commands":sum(x["commands"]for x in pr["sessions"]),"native":{"path":str(protocol_out/"report.json"),**pin(checked(protocol_out/"report.json"))},"replay":{"path":str(replay_out/"report.json"),**pin(checked(replay_out/"report.json"))}}

 root24=json.loads(read(q["root24_receipt"]));root24_inputs=root24["inputs"];new_rows_path=Path(q["root24_new"])/"native/case-results.jsonl"
 new_rows=[json.loads(x)for x in read({"path":str(new_rows_path),**root24_inputs[str(new_rows_path)]}).splitlines()]
 old_rows=[json.loads(x)for x in read(q["root24_original_rows"]).splitlines()]
 old_by={r["case_id"]:r for r in old_rows};new_by={r["case_id"]:r for r in new_rows}
 need(len(old_by)==len(new_by)==24 and set(old_by)==set(new_by),"same24 whole cases")
 f64=[k for k in old_by if k.startswith("retain-float64-")];need(len(f64)==12 and all(old_by[k]["semantic"]==new_by[k]["semantic"]for k in f64),"all12 F64 semantics byte-structure unchanged")
 originally_refused=[k for k,r in old_by.items()if k.startswith("retain-float32-")and(r["semantic"].get("error")or{}).get("type")=="NativeError"]
 need(len(originally_refused)==10,"exact original10 F32 native refusals");closure=[]
 for case in originally_refused:
  records=[]
  for label,root in(("original",Path(q["root24_original_native"])),("repair",Path(q["root24_new"])/"native")):
   trace=root/"traces"/case;idx=checked(trace/"frames.jsonl");request_raw=checked(trace/"requests.frames.bin");response_raw=checked(trace/"responses.frames.bin");rq=rs=0;fills=[]
   for frame in map(json.loads,idx.splitlines()):
    a=request_raw[rq:rq+frame["request"]["bytes"]];b=response_raw[rs:rs+frame["response"]["bytes"]];need(pin(a)==frame["request"]and pin(b)==frame["response"],"original complete frame identities");rq+=len(a);rs+=len(b)
    if len(a)==112:
     words=struct.unpack("<14Q",a);command=words[6:]
     if command[0]==201 and command[1:3]==(1,1)and command[4:]==(3225419776,1,0,0):fills.append({"command":[str(v)for v in command],"status":frame["status"],"request":pin(a),"response":pin(b)})
   need(rq==len(request_raw)and rs==len(response_raw),"complete original/repair stream consumed")
   need(len(fills)==1,"exact one base fill per original counterexample");records.append({"label":label,"fill":fills[0]})
  need(records[0]["fill"]["command"]==records[1]["fill"]["command"]and records[0]["fill"]["status"]==7 and records[1]["fill"]["status"]==0,"original exact base fill7 now0")
  closure.append({"case_id":case,"records":records})
 proof=put("plainleaf-counterexamples.json",js({"status":"PASS_EXACT_ORIGINAL10_FILL_REFUSAL_CLOSED","cases":10,"original_reference_and_observer_unchanged":True,"all12_F64_semantic_rows_unchanged":True,"whole_frame_proofs":closure}))
 for path,names in trees.items():need(names==sorted(str(p.relative_to(path))for p in Path(path).rglob("*")if p.is_file()),"accepted output tree membership unchanged")
 for p,r in watched.items():need(ph(Path(p))==r["physical"]and pin(Path(p).read_bytes())=={k:r[k]for k in("bytes","sha256")},"all input/accepted bytes and9fields")
 report.update(status="PASS_FROZEN108_PROTOCOL54_AND_EXACT10_FILL_EDGE",strict_cases=108,protocol_cases=54,counterexample_cases=10,all12_F64_semantic_rows_unchanged=True,counterexample_proof=proof,all_inputs_and_accepted_outputs_whole_bytes_and_nine_fields_unchanged=True,accepted_trees=trees,accepted_files=len(watched),inputs=watched,ROOT24_full_semantic_parity=False,ROOT24_remaining_cases_with_differences=10,ROOT24_unavailable_version_fields=78)
except BaseException as e:
 report.update(status="FAIL",error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()});ck.save(O/"report.json",report,replace=(O/"report.json").exists());raise
ck.save(O/"report.json",report,replace=(O/"report.json").exists())
raw=(O/"report.json").read_bytes();print(json.dumps({"status":report["status"],"report":{"path":str(O/"report.json"),**pin(raw)},"groups":report["groups"],"counterexamples":10,"all12_F64_unchanged":True},sort_keys=True),flush=True)
