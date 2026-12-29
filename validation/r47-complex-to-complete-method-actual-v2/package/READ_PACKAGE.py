"""Read exact archived routing records; optionally recompute only the command-plan oracle."""
import argparse,base64,hashlib,json,os,resource,signal,sys,time,types,zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def read(root,n,p=None):
 r=Path(n);need(not r.is_absolute()and all(s not in(".","..")for s in r.parts),"safe package relative path")
 need(not any((root/Path(*r.parts[:i])).is_symlink()for i in range(1,len(r.parts)+1)),"no symbolic archive path")
 b=(root/r).read_bytes()
 if p:need(pin(b)=={k:p[k]for k in("bytes","sha256")},"complete archived identity "+n)
 return b
def mod(name,b,path):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(b,str(path),"exec"),m.__dict__);return m
def inverse(I):
 b=I["whole_before_utf8"].encode();a=I["whole_after_utf8"].encode()
 need(pin(b)==I["before"]and pin(a)==I["after"],"complete endpoint identity")
 current=b
 for e in I["edits"]:
  x=e["before_utf8"].encode();y=e["after_utf8"].encode();at=e["offset"]
  need(current.count(x)==1 and current[at:at+len(x)]==x,"forward exact source span")
  current=current[:at]+y+current[at+len(x):]
 need(current==a,"whole forward")
 for e in reversed(I["edits"]):
  x=e["before_utf8"].encode();y=e["after_utf8"].encode();at=e["offset"]
  need(current[at:at+len(y)]==y,"inverse exact source span")
  current=current[:at]+x+current[at+len(y):]
 need(current==b,"whole inverse")
 return b,a
def run(root,replay):
 man=json.loads(read(root,"PACKAGE_MANIFEST.json"));files=man["files"]
 need({p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(files)|{"PACKAGE_MANIFEST.json"},"complete exact archive file closure")
 for n,p in files.items():read(root,n,p)
 need(not root.is_symlink(),"regular package root")
 get=lambda n:read(root,n,files[n])
 S=json.loads(get("controls/PATCH_SPEC.json"));T=mod("_read_route_transform",get("controls/TRANSFORM.py"),root/"controls/TRANSFORM.py")
 M=mod("_read_route_model",get("controls/MODEL.py"),root/"controls/MODEL.py")
 P=mod("_read_route_population",get("controls/POPULATION.py"),root/"controls/POPULATION.py")
 iv={r:json.loads(get("controls/"+c["inverse_filename"]))for r,c in S["clients"].items()}
 relation=T.verify(S,iv)
 need(relation==json.loads(get("actual/model/COMPLETE_TRANSFORM_RELATION.json")),"original full whole-client relation")
 old,new=inverse(json.loads(get("controls/MODEL_V1_TO_V2_WHOLE_INVERSE.json")))
 need(old==get("history/MODEL.original-v1.py")and new==get("controls/MODEL.py"),"only four explicit portable-model locator edits")
 qi=json.loads(get("controls/INPUTS_V1_TO_V2_WHOLE_INVERSE.json"))
 for name in("before","after"):need(pin(qi["whole_"+name+"_utf8"].encode())==qi[name],"whole request endpoint "+name)
 need(qi["whole_before_utf8"].encode()==get("history/INPUTS.original-v1.json")and qi["whole_after_utf8"].encode()==get("controls/INPUTS.json"),"whole portable request inverse")
 Q=json.loads(get("controls/INPUTS.json"));I=json.loads(get("inputs/ORIGINAL_STATIC_SOURCE_INDEX.json"))
 need(pin(get("inputs/ORIGINAL_STATIC_SOURCE_INDEX.json"))=={k:S["parent_source_index"][k]for k in("bytes","sha256")},"original index full identity")
 for r,c in S["clients"].items():
  need(c["full_parent14"]==I[c["group"]],"full original parent fourteen")
  need(pin(get("inputs/"+r+"._native.py"))==c["native_exact"],"original full native codec")
 need(pin(get("inputs/_grad_mode.py"))==S["clients"]["canonical"]["grad_mode_exact"]==S["clients"]["matching"]["grad_mode_exact"],"original complete gradient mode")
 need(Q["budget"]==S["budget"]==dict(cpu_seconds=60,as_bytes=2147483648,alarm_seconds=90),"unchanged component resource budget")
 need(Q["model"]==pin(get("controls/MODEL.py")),"complete executing model identity")
 for n,p in Q["files"].items():need(pin(get("controls/"+n))==p,"all exact executing control inputs")
 complete_inputs={str(Path(Q["controls_root"])/n):p for n,p in Q["files"].items()}
 complete_inputs[Q["parent_index"]["path"]]=pin(get("inputs/ORIGINAL_STATIC_SOURCE_INDEX.json"))
 projection=[]
 for role,c in S["clients"].items():
  group=I[c["group"]];locations=Q["physical_client_paths"][role];need(set(group)==set(locations),"all fourteen explicit locators")
  for n,p in group.items():
   raw=get("inputs/client28/"+role+"/"+n)
   need(pin(raw)=={k:p[k]for k in("bytes","sha256")},"whole original client source "+role+"/"+n)
   complete_inputs[locations[n]]=pin(raw)
   projection.append(dict(role=role,name=n,original_path=p["path"],physical_path=locations[n],bytes=p["bytes"],sha256=p["sha256"]))
  need(get("inputs/client28/"+role+"/heptatorch/_tensor.py")==iv[role]["whole_before_utf8"].encode(),"whole actual parent Tensor")
  need(get("inputs/client28/"+role+"/heptatorch/_native.py")==get("inputs/"+role+"._native.py"),"same complete protocol input")
  need(get("inputs/client28/"+role+"/heptatorch/_grad_mode.py")==get("inputs/_grad_mode.py"),"same complete gradient-mode input")
 population=P.generate();identity=P.identity(population)
 need(identity==S["population"]==json.loads(get("controls/POPULATION_EXPECTED.json")),"entire ordered population")
 R=json.loads(get("actual/model/REPORT.json"));A=json.loads(get("actual/model/ACTUAL.json"))
 need(R["status"]=="PASS_COMPLETE_TO_METHOD_ROUTING_AND_NATIVE_CODEC_COMPONENT"and R["exit_code"]==A["exit_code"]==0,"actual original complete model success")
 need(R["population"]==identity and R["budget"]==A["budget"]==dict(cpu_seconds=60,as_bytes=2147483648,alarm_seconds=90),"original scope and unchanged resource bound")
 need(A["report"]==dict(path=A["report"]["path"],**pin(get("actual/model/REPORT.json"))),"entire actual report binding")
 need(R["input"]==dict(path=str(Path(Q["controls_root"])/"INPUTS.json"),**pin(get("controls/INPUTS.json"))),"complete actual request binding")
 need(R["inputs"]==complete_inputs and R["complete_locator_projection"]==projection,"all actual controls and twenty-eight source reads/unchanged identities")
 need(R["original_parent_index"]==pin(get("inputs/ORIGINAL_STATIC_SOURCE_INDEX.json")),"original complete source endpoint")
 for name in("HIA_executed","Owner_model_executed","numerical_model_executed","production_files_modified"):need(R[name]is False,"recorded component scope "+name)
 need(R["actual_SOURCE"]is None and R["actual_native"]is None,"no qualification transfer")
 prep=json.loads(get("actual/preparation/REPORT.json"));pa=json.loads(get("actual/preparation/ACTUAL.json"))
 need(prep["status"]==pa["status"]=="PASS_EXACT_TO_COMPONENT_MATERIALIZATION_AST_AND_FACTORY_ONLY"and prep["exit_code"]==pa["exit_code"]==0,"complete original preparation")
 need(pa["report"]==dict(path=pa["report"]["path"],**pin(get("actual/preparation/REPORT.json"))),"complete original preparation receipt")
 need(prep["budget"]==pa["budget"]==dict(cpu_seconds=30,as_bytes=2147483648,alarm_seconds=60),"original preparation resource budget")
 need(all(x["rejected"]is True for x in prep["all4_endpoint_negatives"]),"all four endpoint rejections")
 for prefix,pid in(("actual/preparation",pa["pid"]),("actual/model",A["pid"])):
  hq=json.loads(get(prefix+"/H_REQUEST.json"));hl=json.loads(get(prefix+"/H_LAUNCH.json"));ht=json.loads(get(prefix+"/H_TERMINAL_READ.json"))
  need(hq["host"]==hl["host"]==ht["request"]["host"]==ht["result"]["host"]=="ai395","actual bounded execution host")
  need(hl["session_id"]==ht["request"]["session_id"]==ht["result"]["session_id"]and hl["status"]["pid"]==ht["result"]["status"]["pid"]==pid,"single actual process custody")
  terminal=ht["result"];need(terminal["status"]["state"]=="exited"and terminal["status"]["exit_code"]==0 and terminal["output_complete"]and terminal["status"]["output_complete"],"complete original terminal")
  data=bytes.fromhex(terminal["bytes_hex"]);need(pin(data)==dict(bytes=terminal["next_offset"],sha256=terminal["chunk_sha256"])and terminal["offset"]==0 and terminal["available_end"]==len(data),"complete original raw terminal identity")
  need(get(prefix+"/terminal.log")==data,"all exact terminal bytes retained")
 need(len(prep["complete_original28"])==28 and len(prep["all4_endpoint_negatives"])==4 and prep["all12_complete_mutants_parsed"]is True,"complete preparation input and negative boundaries")
 parts=json.loads(get("PROOF_PARTS.json"));need(parts["compressed"]==R["complete_records"]["compressed"]and parts["decoded"]==R["complete_records"]["decoded"],"exact full trace identities")
 d=zlib.decompressobj();hc=hashlib.sha256();hd=hashlib.sha256();cn=dn=records=0;pending=b"";previous=None;changed=unchanged=mutants=0
 expected_mutations=M.mutation_rows(S["method"]["whole_after_utf8"],population)
 def consume(block):
  nonlocal dn,pending,records,previous,changed,unchanged,mutants
  hd.update(block);dn+=len(block);need(dn<=parts["decoded"]["bytes"],"decoded exact expansion bound")
  pending+=block
  while b"\n"in pending:
   line,pending=pending.split(b"\n",1);need(len(line)<=1048576,"bounded complete record")
   obj=json.loads(line);need(enc(obj)==line+b"\n","complete canonical original JSONL record")
   if records<2*len(population):
    case=population[records//2];role=("canonical","matching")[records%2]
    need(obj["kind"]=="original_case_pair"and obj["role"]==role and obj["case"]==case,"whole original row and stable role order")
    actual=obj["complete_actual"];expected=obj["independent_expected"]
    need(set(actual)==set(expected)=={"before","after"}and actual==expected,"every original complete method outcome/expected equality")
    delta=actual["before"]!=actual["after"];need(obj["changed"]is delta,"complete recorded delta")
    if delta:need(M.changed_domain(case),"no route changes outside original explicit new domain");changed+=1
    else:unchanged+=1
    if not M.changed_domain(case):need(actual["before"]==actual["after"],"all old routes unchanged")
    if replay:
     for stage in("before","after"):need(expected[stage]==M.oracle(case,stage),"independent full command-plan replay")
    if role=="canonical":previous=actual
    else:need(previous==actual,"both complete role observations exact");previous=None
   else:
    ix=records-2*len(population);need(ix<24,"no extra mutant record");role=("canonical","matching")[ix//12];mutation=expected_mutations[ix%12]
    need(ix<24 and obj["kind"]=="exact_method_mutant"and obj["role"]==role and obj["mutation"]==mutation,"all exact whole-method mutation records")
    need(obj["rejected"]is True and obj["actual"]!=obj["expected"],"unchanged oracle detects each mutant")
    if replay:need(obj["expected"]==M.oracle(mutation["case"],"after"),"mutation full command-plan oracle")
    mutants+=1
   records+=1
 for p in parts["parts"]:
  raw=get(p["path"]);need(raw.endswith(b"\n"),"canonical base64 newline")
  b=base64.b64decode(raw[:-1],validate=True);need(base64.b64encode(b)+b"\n"==raw,"canonical complete base64")
  need(p["offset"]==cn and len(b)==p["decoded_bytes"]and hashlib.sha256(b).hexdigest()==p["decoded_sha256"],"exact contiguous compressed segment")
  hc.update(b);cn+=len(b);data=b
  while data:
   block=d.decompress(data,65536);data=d.unconsumed_tail;consume(block)
   need(not d.unused_data,"no trailing compressed data")
 consume(d.flush());need(d.eof and not d.unused_data and not d.unconsumed_tail and not pending,"whole zlib/JSONL terminal")
 need(dict(bytes=cn,sha256=hc.hexdigest())==parts["compressed"]and dict(bytes=dn,sha256=hd.hexdigest())==parts["decoded"],"full compressed and expanded identities")
 need(records==parts["jsonl_records"]==25240 and mutants==24 and changed==592 and unchanged==24624,"all original case pairs and mutants, without filtering")
 need(R["counts"]==dict(cases=12608,complete_method_invocations=50432,changed_pairs=changed,unchanged_pairs=unchanged,mutations=mutants),"all original reported counts independently recomputed")
 return dict(schema="r47.complex-to-route.archive-reader.v1",status="PASS_COMPLETE_ORIGINAL_COMPONENT_RECORDS",files=len(files),
  compressed=parts["compressed"],decoded=parts["decoded"],records=records,original_cases=12608,original_method_invocations=50432,
  mutations=mutants,changed_pairs=changed,unchanged_pairs=unchanged,oracle_replayed=replay,Tensor_methods_reexecuted=False,
  HIA_executed=False,SOURCE_executed=False,native_executed=False,original_component_scope_only=True)
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
 signal.alarm(60)
 a=argparse.ArgumentParser();a.add_argument("--package",required=True);a.add_argument("--output",required=True);a.add_argument("--replay-oracle",action="store_true");q=a.parse_args()
 start=time.monotonic();cpu=time.process_time();r=run(Path(q.package).absolute(),q.replay_oracle)
 r.update(wall_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,budget=dict(cpu_seconds=30,as_bytes=2147483648,alarm_seconds=60))
 p=Path(q.output).absolute();need(not p.exists(),"create-only reader result");p.parent.mkdir(parents=True,exist_ok=True)
 raw=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode()
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw,"whole readback");print(json.dumps(dict(report=dict(path=str(p),**pin(raw)),status=r["status"])),flush=True)
if __name__=="__main__":main()
