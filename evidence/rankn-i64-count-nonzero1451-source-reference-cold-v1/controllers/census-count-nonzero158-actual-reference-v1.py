#!/usr/bin/env python3
"""Full read-only fixed158 observation census and independent integer count; no Torch, HIA, compiler or native."""
from pathlib import Path
import collections,copy,hashlib,importlib.util,itertools,json,math,stat,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_reference_v1"
R=B/"rankn-i64-count-nonzero-fixed-reference-v1"
O=B/"rankn-i64-count-nonzero-reference-census-v1"
OBS_SHA="11639e15fb2ba9245a789fc067dea15b5ca153668f8dcf0cb6d68c79e2e3dc00"
OBS_BYTES=336833231
FIELDS={"shape","strides","numel","storage_offset","storage_bytes","version","requires_grad","is_leaf","grad_fn","physical_hex","logical_hex","contiguous","channels_last","dtype","element_width","is_view","base_is_none"}
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)
def read(p,h=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary single-link input")
 raw=p.read_bytes();z=p.lstat();fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 need(fields(a)==fields(z)and len(raw)==a.st_size and(h is None or sha(raw)==h),"whole stable input "+str(p))
 row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode))
 need(str(p)not in WATCH or WATCH[str(p)]==row,"same input identity");WATCH[str(p)]=row;return raw
def dump(p,x):
 raw=(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 p.chmod(0o644);need(p.read_bytes()==raw,"complete new evidence");return dict(path=str(p),bytes=len(raw),sha256=sha(raw),mode=420)
def integer(x):return type(x)is int
def eq(a,b,m):need(canonical(a)==canonical(b),m)
def cstrides(shape):
 out=[0]*len(shape);step=1
 for i in range(len(shape)-1,-1,-1):out[i]=step;step*=max(1,shape[i])
 return out
def contiguous(shape,strides):
 if math.prod(shape)==0:return True
 step=1
 for size,stride in reversed(list(zip(shape,strides))):
  if size!=1:
   if stride!=step:return False
   step*=size
 return True
def snapshot(s):
 need(type(s)is dict and set(s)==FIELDS,"exact17 snapshot fields")
 for k in("shape","strides"):
  need(type(s[k])is list and all(integer(x)and x>=0 for x in s[k]),"integer geometry "+k)
 need(len(s["shape"])==len(s["strides"])<=64,"snapshot rank")
 for k in("numel","storage_offset","storage_bytes","version","requires_grad","element_width"):
  need(integer(s[k])and s[k]>=0,"integer snapshot "+k)
 for k in("is_leaf","contiguous","channels_last","is_view","base_is_none"):need(type(s[k])is bool,"boolean snapshot "+k)
 need(s["requires_grad"]==0 and s["is_leaf"]is True and s["grad_fn"]is None and s["dtype"]=="torch.int64"and s["element_width"]==8 and s["is_view"]is False and s["base_is_none"]is True,"CPU I64 detached noAD leaf")
 need(type(s["physical_hex"])is str and type(s["logical_hex"])is str,"full hex strings")
 physical=bytes.fromhex(s["physical_hex"]);logical=bytes.fromhex(s["logical_hex"])
 need(physical.hex()==s["physical_hex"]and logical.hex()==s["logical_hex"],"canonical whole hexadecimal")
 need(len(physical)==s["storage_bytes"]and len(logical)==s["numel"]*8 and s["numel"]==math.prod(s["shape"]),"complete physical/logical byte lengths")
 need(s["contiguous"]is contiguous(s["shape"],s["strides"]),"actual ordinary contiguity predicate")
 return physical,logical
def geometry(g):
 need(g["rank"]==len(g["shape"])==len(g["strides"])and g["numel"]==math.prod(g["shape"]),"frozen geometry")
 raw=bytes.fromhex(g["physical_hex"]);coords=list(itertools.product(*(range(n)for n in g["shape"])))
 words=[]
 for coord in coords:
  index=g["offset"]+sum(i*s for i,s in zip(coord,g["strides"]));at=index*8
  need(at>=0 and at+8<=len(raw),"bounded original strided input")
  words.append(int.from_bytes(raw[at:at+8],"little"))
 logical=b"".join(w.to_bytes(8,"little")for w in words)
 need(len(words)==g["numel"],"all logical input positions")
 return raw,coords,words,logical
def axis_domain(spec):
 rank=spec["geometry"]["rank"];d=spec["dim"];kind=d["kind"];axes=d["axes"]
 need(kind in("none","int","tuple","list")and type(axes)is list and all(integer(x)for x in axes),"frozen axis representation")
 need((kind!="none"or len(axes)==0)and(kind!="int"or len(axes)==1),"optional/scalar axis")
 if not axes:return True,tuple(range(rank)),"all"
 norm=[];span=max(rank,1)
 for axis in axes:
  if axis< -span or axis>=span:return False,(),"out_of_range"
  normalized=axis+span if axis<0 else axis
  if normalized in norm:return False,(),"duplicate"
  norm.append(normalized)
 return True,tuple(sorted(norm)),"axes"
def math_output(spec,geo):
 valid,axes,reason=axis_domain(spec)
 if not valid:return valid,None,None,reason
 g=spec["geometry"];kept=[i for i in range(g["rank"])if i not in axes];shape=[g["shape"][i]for i in kept]
 values=[0]*math.prod(shape)
 for coords,word in zip(geo[1],geo[2]):
  index=0
  for axis in kept:index=index*g["shape"][axis]+coords[axis]
  values[index]+=int(word!=0)
 logical=b"".join(n.to_bytes(8,"little")for n in values)
 return True,shape,logical,reason
def check(spec,row,geo):
 need(type(row)is dict,"observation object");eq(row["spec"],spec,"exact original ordered full case")
 physical,logical=snapshot(row["before"]);g=spec["geometry"]
 need(physical==geo[0]and logical==geo[3],"complete actual input physical/logical words")
 for k in("shape","strides","numel"):eq(row["before"][k],g[k],"input "+k)
 need(row["before"]["storage_offset"]==g["offset"]*8 and row["before"]["storage_bytes"]==g["storage_elements"]*8,"input logical offset and whole backing")
 valid,shape,wanted,reason=math_output(spec,geo)
 expected_status="SUCCESS"if valid else"REJECTED"
 need(row["status"]==expected_status,"actual reference axis acceptance equals independent domain")
 snapshot(row["input_after"]);eq(row["input_after"],row["before"],"full input unchanged after operation/error")
 if not valid:
  need(set(row)=={"spec","before","status","error_type","message","input_after"},"exact rejected observation envelope")
  need(row["error_type"]in("RuntimeError","IndexError","TypeError","OverflowError")and type(row["message"])is str and bool(row["message"]),"complete actual exception")
  return dict(status="REJECTED",reason=reason,error_type=row["error_type"],rank=g["rank"],kind=spec["dim"]["kind"],input_version=row["before"]["version"],input_empty=g["numel"]==0)
 need(set(row)=={"spec","before","status","output","input_after","same_tensor","same_storage","fill_returns_same_tensor","output_after_mutation","input_after_output_mutation","input_after_output_release"},"exact successful observation envelope")
 need(row["same_tensor"]is False and row["same_storage"]is False and row["fill_returns_same_tensor"]is True,"actual independent Tensor/Storage and real fill identity")
 physical_out,logical_out=snapshot(row["output"]);out=row["output"]
 eq(out["shape"],shape,"exact count output shape");eq(out["strides"],cstrides(shape),"bounded exact fresh C strides")
 need(out["storage_offset"]==0 and out["numel"]==math.prod(shape)and out["storage_bytes"]==out["numel"]*8,"complete exact new output geometry")
 need(physical_out==logical_out==wanted,"all independent integer count words and physical words")
 after=row["output_after_mutation"];snapshot(after)
 changed=dict(out,version=out["version"]+1,physical_hex=(int(9).to_bytes(8,"little")*out["numel"]).hex(),logical_hex=(int(9).to_bytes(8,"little")*out["numel"]).hex())
 eq(after,changed,"full17 after actual fill and exact Version increment")
 for key in("input_after_output_mutation","input_after_output_release"):
  snapshot(row[key]);eq(row[key],row["before"],"full original input after output mutation/release")
 return dict(status="SUCCESS",reason=reason,rank=g["rank"],kind=spec["dim"]["kind"],input_version=row["before"]["version"],output_version=out["version"],mutated_output_version=after["version"],output_words=out["numel"],output_shape=shape,output_strides=out["strides"],output_empty=out["numel"]==0,input_empty=g["numel"]==0,same_tensor=False,same_storage=False,channels_last=out["channels_last"])
def controls(success,rejected):
 spec,row,geo=success;mutants=[]
 def add(name,change):
  bad=copy.deepcopy(row);change(bad);mutants.append((name,spec,bad,geo))
 add("missing-output-field",lambda b:b["output"].pop("version"))
 add("extra-output-field",lambda b:b["output"].update(extra=0))
 add("boolean-version",lambda b:b["output"].update(version=True))
 add("same-Tensor-alias",lambda b:b.update(same_tensor=True))
 add("same-Storage-alias",lambda b:b.update(same_storage=True))
 add("wrong-fill-identity",lambda b:b.update(fill_returns_same_tensor=False))
 add("wrong-full-count-word",lambda b:b["output"].update(logical_hex=(int(99).to_bytes(8,"little")*b["output"]["numel"]).hex()))
 add("wrong-physical-count-word",lambda b:b["output"].update(physical_hex=(int(99).to_bytes(8,"little")*b["output"]["numel"]).hex()))
 add("wrong-output-Storage-length",lambda b:b["output"].update(storage_bytes=b["output"]["storage_bytes"]+8))
 add("wrong-output-offset",lambda b:b["output"].update(storage_offset=8))
 add("wrong-output-dtype",lambda b:b["output"].update(dtype="torch.float64"))
 add("missing-Version-increment",lambda b:b["output_after_mutation"].update(version=b["output"]["version"]))
 add("extra-Version-increment",lambda b:b["output_after_mutation"].update(version=b["output"]["version"]+2))
 add("wrong-mutated-word",lambda b:b["output_after_mutation"].update(logical_hex=(int(7).to_bytes(8,"little")*b["output"]["numel"]).hex()))
 add("input-mutated-by-output-fill",lambda b:b["input_after_output_mutation"].update(version=b["before"]["version"]+1))
 add("input-mutated-by-output-release",lambda b:b["input_after_output_release"].update(version=b["before"]["version"]+1))
 add("wrong-case-index",lambda b:b["spec"].update(index=b["spec"]["index"]+1))
 add("unexpected-row-field",lambda b:b.update(extra=0))
 rs,rr,rg=rejected
 bad=copy.deepcopy(rr);bad["error_type"]="UnknownError";mutants.append(("unknown-error-type",rs,bad,rg))
 bad=copy.deepcopy(rr);bad["message"]="";mutants.append(("missing-actual-exception-message",rs,bad,rg))
 results=[]
 check(spec,row,geo);check(rs,rr,rg)
 for name,s,b,g in mutants:
  fixture=dump(O/"negative-fixtures"/(name+".json"),b)
  try:check(s,b,g)
  except (AssertionError,KeyError,ValueError,TypeError,IndexError)as e:results.append(dict(name=name,fixture=fixture,status="REJECTED",exception=type(e).__name__,reason=str(e)))
  else:raise AssertionError("undetected actual-observation mutation "+name)
 need(len(results)==20,"twenty actual-observation refusals")
 dump(O/"controls.json",dict(positive_actual_rows=2,negative_mutations=20,results=results));return results
def deny(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp","resource.prlimit","resource.setrlimit"):raise RuntimeError("census forbids process/resource changes")
 if event=="import"and args and(args[0]=="torch"or args[0].startswith("torch.")):raise RuntimeError("census forbids Torch")
LAST={}
def main():
 global LAST
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed isolated Python312")
 sys.addaudithook(deny);started=time.monotonic();O.mkdir(parents=True,exist_ok=False);read(Path(__file__))
 contract=json.loads(read(Q/"reference-contract.json","384f3ce2b467bff846a2f5bd2c3fa57889009e5a41c9da61cdc6a6e8f9222962"))
 need(contract["cases"]==82274 and contract["matrix"]["geometries"]==1494,"full frozen matrix")
 for name,pin in contract["local_inputs"].items():read(Q/name,pin)
 intent=json.loads(read(B/"continuation-inputs/scope-count-nonzero158-fixed82274-reference-intent-v1.json","b7d0fd945d71f5e85ee81d20d0961941d1b68e679ecc872cb7078ab55cc4a000"))
 auth=json.loads(read(R/"actual-authority-raw-v1.json","54f7c512585fe73d330a326e09851ce52f74595106b4a7ec51cbe447bbb31071"))
 need(auth["schema"]=="heptatorch.original-H-authority.v1"and auth["job_id"]=="1a26af8257c-10ced-f6c5","actual original H identity")
 eq(auth["request"],intent["request"],"exact approved reference request")
 launch=json.loads(auth["launch_raw"]);terminal=json.loads(auth["terminal_raw"])
 need(launch["job"]["id"]==terminal["job_id"]==auth["job_id"]and launch["job"]["launch_state"]=="launched"and launch["reused"]is False,"one actual launch")
 for k in("executable","args","cwd","idempotency_key"):eq(launch["job"][k],intent["request"][k],"actual launch "+k)
 eq(sorted(launch["job"]["env_keys"]),sorted(intent["request"]["env"]),"actual environment key set")
 need(terminal["state"]=="succeeded"and terminal["exit_code"]==0 and terminal["output_complete"]and terminal["output_durable"]and not terminal["cancelled"]and not terminal["timed_out"],"actual complete terminal")
 need(len(auth["output_pages_raw"])==1,"one full actual page")
 page=json.loads(auth["output_pages_raw"][0]);need(page["job_id"]==auth["job_id"],"actual output job")
 for kind in("stdout","stderr"):
  s=page[kind];raw=s["text"].encode()
  need(s["offset"]==0 and s["next_offset"]==s["size"]==len(raw)==terminal["log_bytes"][kind]["stored"]==terminal["log_bytes"][kind]["seen"]and s["eof"]and bytes.fromhex(s["bytes_hex"])==raw and not terminal["log_truncated"][kind]and terminal["log_synced"][kind]and terminal["log_errors"][kind]is None,"full original H stream "+kind)
 need(page["stdout"]["size"]==6851 and not page["stderr"]["text"],"exact full actual stdout/stderr")
 report_bytes=read(R/"report.json");report=json.loads(report_bytes);emitted=json.loads(page["stdout"]["text"].splitlines()[-1]);eq(report,emitted,"physical report equals complete final actual H report")
 need(report["status"]=="PASS_FIXED_REFERENCE_ONLY"and report["cases"]==82274 and report["counts"]["observed"]==82274 and report["counts"]["success"]==55382 and report["counts"]["rejected"]==26892,"actual full observation denominator")
 need(report["observations"]==dict(bytes=OBS_BYTES,sha256=OBS_SHA),"original whole observations pin")
 need(len(report["custody"]["original_eleven_checks"])==11 and all(x is True for x in report["custody"]["original_eleven_checks"].values())and report["custody"]["installed_before_members"]==report["custody"]["installed_after_members"]==12567,"actual complete fixed custody")
 eq(report["matrix"],contract["matrix"],"actual premeasurement matrix unchanged")
 cases_raw=read(Q/"cases.py",contract["local_inputs"]["cases.py"]);m=type(sys)("count158_frozen_cases");m.__file__=str(Q/"cases.py");sys.modules[m.__name__]=m;exec(compile(cases_raw,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
 specs=m.rows();need(len(specs)==82274 and m.digest(specs)==contract["cases_sha256"]==report["cases_sha256"],"all exact original input rows")
 eq(m.census(specs),contract["matrix"],"all geometry/axis input classes")
 obs=R/"observations.jsonl";before=obs.lstat();need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and before.st_size==OBS_BYTES,"complete physical observation file")
 hs=hashlib.sha256();seen=0;counts=collections.Counter();kinds={};ranks={};versions=collections.Counter();input_versions=collections.Counter();deltas=collections.Counter();reasons=collections.Counter();errors=collections.Counter();layout=collections.Counter();witnesses={}
 current_id=None;geo=None;good=None;bad=None
 summary_path=O/"all-case-census.jsonl";summary_sha=hashlib.sha256();summary_bytes=0
 with obs.open("rb")as stream,summary_path.open("xb")as out:
  for index,spec in enumerate(specs):
   line=stream.readline();need(bool(line)and line.endswith(b"\n"),"one complete row for every frozen case")
   hs.update(line);seen+=len(line);row=json.loads(line);need((json.dumps(row,sort_keys=True,allow_nan=False)+"\n").encode()==line,"full canonical original row bytes")
   LAST=dict(index=index,spec=spec,actual=row)
   gid=spec["geometry"]["index"]
   if gid!=current_id:geo=geometry(spec["geometry"]);current_id=gid
   fact=check(spec,row,geo);counts[fact["status"]]+=1
   kinds.setdefault(fact["kind"],collections.Counter())[fact["status"]]+=1
   ranks.setdefault(str(fact["rank"]),collections.Counter())[fact["status"]]+=1
   input_versions[str(fact["input_version"])]+=1;reasons[fact["reason"]]+=1
   if fact["status"]=="SUCCESS":
    versions[str(fact["output_version"])]+=1;deltas[str(fact["mutated_output_version"]-fact["output_version"])]+=1
    key=canonical(dict(kind=fact["kind"],input_empty=fact["input_empty"],output_empty=fact["output_empty"],version=fact["output_version"]))
    if key not in witnesses:witnesses[key]=dict(index=index,spec=spec,output=row["output"],output_after_mutation=row["output_after_mutation"],same_tensor=row["same_tensor"],same_storage=row["same_storage"])
    gh=sha(canonical(dict(shape=fact.pop("output_shape"),strides=fact.pop("output_strides"))).encode());layout[gh]+=1;fact["output_geometry_sha256"]=gh
    if good is None and row["output"]["numel"]>0:good=(spec,row,geo)
   else:
    errors[fact["error_type"]]+=1
    if bad is None:bad=(spec,row,geo)
   entry=dict(index=index,geometry=gid,observation_sha256=sha(line),**fact);data=(canonical(entry)+"\n").encode();out.write(data);summary_sha.update(data);summary_bytes+=len(data)
  need(stream.read(1)==b"","no extra observation row or bytes")
 after=obs.lstat();fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 need(fields(before)==fields(after)and seen==OBS_BYTES and hs.hexdigest()==OBS_SHA,"whole original observations immutable")
 need(counts=={"SUCCESS":55382,"REJECTED":26892},"full independent accepted/rejected census")
 need(good is not None and bad is not None,"actual success/reject fixture availability")
 negative=controls(good,bad)
 layout_pin=dump(O/"all-output-layout-hashes.json",dict(layout))
 witness_pin=dump(O/"actual-version-and-ownership-witnesses.json",witnesses)
 dump(O/"complete-source-inputs.json",WATCH)
 result=dict(schema="heptatorch.count158.fixed-reference-whole-census.v1",status="PASS_FIXED_REFERENCE_ALL82274_INDEPENDENT_INTEGER_WORDS_AND_FULL17_LIFECYCLE_ONLY",
  cases=82274,geometries=1494,success=counts["SUCCESS"],rejected=counts["REJECTED"],source_contract_sha256=sha(read(Q/"reference-contract.json")),
  original_reference_job=auth["job_id"],original_authority_sha256=sha(read(R/"actual-authority-raw-v1.json")),original_report=dict(bytes=len(report_bytes),sha256=sha(report_bytes)),
  observations=dict(bytes=seen,sha256=hs.hexdigest()),all_case_census=dict(bytes=summary_bytes,sha256=summary_sha.hexdigest()),dimension_kinds=kinds,rank_census=ranks,
  actual_input_versions=dict(input_versions),actual_output_initial_versions=dict(versions),actual_output_mutation_version_deltas=dict(deltas),actual_error_types=dict(errors),axis_semantic_reasons=dict(reasons),
  complete_all_physical_logical_words=True,complete17_fields=True,same_Tensor_and_Storage_false_all_successes=True,complete_input_unchanged_after_fill_and_release=True,
  actual_version_witnesses=witness_pin,all_output_layout_hashes=layout_pin,actual_observation_refusals=len(negative),actual_observation_positive_controls=2,
  bound_original_custody_11_and12567=True,original_reference_reexecuted=False,Torch_executed=False,HIA_executed=False,native_executed=False,full_upstream_contract_qualified=False,seconds=time.monotonic()-started)
 dump(O/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  O.mkdir(parents=True,exist_ok=True)
  if not(O/"failure.json").exists():dump(O/"failure.json",dict(status="FAIL_FIXED_REFERENCE_CENSUS",traceback=traceback.format_exc(),last_case=LAST,Torch_executed=False,HIA_executed=False,native_executed=False))
  raise
