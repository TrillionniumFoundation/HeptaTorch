#!/usr/bin/env python3
"""Read every frozen cumprod observation; no oracle, HIA or product execution."""
from pathlib import Path
import hashlib,json,math,stat,sys,collections
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_cumprod_reference_v1"
REF=B/"rankn-i64-cumprod-fixed-reference-v1";O=B/"cumprod156-observation-census-v2"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
watch={}
def read(p,pin):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
 raw=p.read_bytes();z=p.lstat();ident=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
 need(ident(a)==ident(z)and len(raw)==a.st_size and sha(raw)==pin,"complete immutable input "+str(p))
 watch[str(p)]={"bytes":len(raw),"sha256":pin,"mode":stat.S_IMODE(a.st_mode)};return raw
def write(name,obj):
 p=O/name
 with p.open("xb")as f:f.write((json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
original=read(B/"continuation-inputs/audit-scope-cumsum155-actual-observations-v1.py","ceb6cd1edb152414e635548bb73996bd883d08b4cec29555c63bdac0d2a17c4e")
need(len(sys.argv)==2 and len(sys.argv[1])==64,"mandatory complete derivation pin")
inverse=json.loads(read(Path(__file__).with_name("audit-runtime-cumprod156-actual-observations-v2-derivation.json"),sys.argv[1]))
own=read(Path(__file__),inverse["derived_sha256"]);restored=own
for edit in reversed(inverse["edits"]):
 before=edit["before"].encode();after=edit["after"].encode()
 need(edit["count"]==1 and restored.count(after)==1,"whole original census inverse occurrence")
 restored=restored.replace(after,before,1)
need(restored==original,"whole original actual-observation census recovered")
raw=read(REF/"observations.jsonl","6d0732291b4cd7baebbeafe78196bbcefc1d4c039251f396a9f039b4a4617087")
need(len(raw)==124717557,"whole raw observation size")
report=json.loads(read(REF/"report.json","af01fb78f355541be056a3ec58f4413ec60d3e124698d9fd8dc7823beea3218d"))
contract=json.loads(read(Q/"reference-contract.json","59eb29e29d486ca177c0d805b81ce75e46d030d4f0e9a0408643b36ac648b92c"))
auth=json.loads(read(REF/"actual-authority-raw-v1.json","4bce3b6ddca78b51658a8ab0e80a83b44e8354a54d27275ea414c5ff28f1ba9f"))
st=json.loads(auth["terminal_raw"]);need(st["state"]=="succeeded"and st["exit_code"]==0 and st["output_complete"]and st["output_durable"]and st["job_id"]==auth["job_id"]=="1a26a0a9e0d-10ced-e7f6","actual completed reference")
need(report["custody"]["installed_before_members"]==report["custody"]["installed_after_members"]==12567 and all(report["custody"]["original_eleven_checks"].values()),"whole original custody")
m=type(sys)("fixed_cumprod_cases");m.__file__=str(Q/"cases.py");exec(compile(read(Q/"cases.py",contract["local_inputs"]["cases.py"]),m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
cases=m.rows();need(len(cases)==21422 and m.digest(cases)==contract["cases_sha256"]==report["cases_sha256"],"fixed whole premeasurement cases")
fields={"shape","strides","numel","storage_offset","storage_bytes","version","requires_grad","is_leaf","grad_fn","physical_hex","logical_hex","contiguous","channels_last","dtype","element_width","is_view","base_is_none"}
counts=collections.Counter();versions=collections.Counter();input_versions=collections.Counter();errors=collections.Counter();examples={}
rows=raw.splitlines();need(len(rows)==len(cases),"exact row denominator")
for i,(line,spec)in enumerate(zip(rows,cases)):
 r=json.loads(line);need(r["spec"]==spec and spec["index"]==i,"whole original case order")
 b=r["before"];need(set(b)==fields and r["input_after"]==b,"all17 input metadata/bytes unchanged")
 need(b["shape"]==spec["geometry"]["shape"]and b["strides"]==spec["geometry"]["strides"]and b["logical_hex"]==r["input_after"]["logical_hex"],"actual input geometry")
 rank=len(b["shape"]);dim=spec["dim"]["value"];limit=max(rank,1);valid=-limit<=dim<limit
 counts["cases"]+=1;input_versions[str(b["version"])]+=1
 if r["status"]=="REJECTED":
  need(not valid,"actual rejection is an invalid dimension");counts["rejected"]+=1;errors[r["error_type"]]+=1
  examples.setdefault("invalid_axis",r);continue
 need(r["status"]=="SUCCESS"and valid,"actual valid-axis success")
 y=r["output"];need(set(y)==fields,"all17 output observation fields")
 counts["success"]+=1;versions[str(y["version"])]+=1
 need(y["shape"]==b["shape"]and y["numel"]==b["numel"]and y["strides"]==m.c_strides(b["shape"]),"actual same-shape canonical C output")
 need(y["storage_offset"]==0 and y["storage_bytes"]==y["numel"]*8 and y["physical_hex"]==y["logical_hex"],"actual fresh exact-length C physical output")
 need(y["element_width"]==8 and y["dtype"]=="torch.int64"and y["requires_grad"]==0 and y["is_leaf"]is True and y["grad_fn"]is None and y["is_view"]is False and y["base_is_none"]is True,"actual noAD I64 detached leaf")
 need(r["same_tensor"]is False and r["same_storage"]is False,"actual distinct result Tensor and Storage")
 src=bytes.fromhex(b["logical_hex"]);out=bytes.fromhex(y["logical_hex"]);count=b["numel"]
 need(len(src)==len(out)==count*8,"all logical words present")
 if rank==0:counts["scalar_successes"]+=1;examples.setdefault("scalar",r)
 if not count:
  counts["empty_successes"]+=1;examples.setdefault("empty",r);continue
 axis=dim%limit;extent=b["shape"][axis]if rank else 1;inner=math.prod(b["shape"][axis+1:])if rank else 1
 need(extent>0 and inner>0 and count%(extent*inner)==0,"actual nonempty scan lanes")
 has_overflow=False
 for outer in range(count//(extent*inner)):
  for lane in range(inner):
   total=1
   for position in range(extent):
    index=outer*extent*inner+position*inner+lane
    total*=int.from_bytes(src[8*index:8*index+8],"little",signed=True)
    if not -(1<<63)<=total<(1<<63):has_overflow=True;counts["prefixes_outside_signed_range"]+=1
    observed=int.from_bytes(out[8*index:8*index+8],"little")
    need(observed==total%(1<<64),"actual full-prefix I64 modulo observation at case "+str(i))
    counts["prefix_words_checked"]+=1
 if has_overflow:counts["cases_with_overflow_prefix"]+=1;examples.setdefault("overflow",r)
 if dim<0:counts["negative_axis_successes"]+=1
 if spec["geometry"]["case_extension"]=="long_prefix_axis":counts["long_prefix_successes"]+=1
 if spec["geometry"]["case_extension"]=="multiple_scan_lanes":counts["multi_lane_successes"]+=1
need(counts["cases"]==21422 and counts["success"]==14758 and counts["rejected"]==6664,"actual full observed denominator")
need(dict(versions)=={"0":14758},"all actual fresh result versions")
for p,meta in watch.items():
 b=Path(p).read_bytes();need(len(b)==meta["bytes"]and sha(b)==meta["sha256"]and stat.S_IMODE(Path(p).stat().st_mode)==meta["mode"],"original observations/source unchanged")
O.mkdir(exist_ok=False)
write("examples.json",examples)
result={"schema":"heptatorch.cumprod156.actual-observation-census.v1","status":"PASS_COMPLETE_FROZEN_REFERENCE_SEMANTIC_CENSUS_ONLY","cases":21422,"reference_observations_sha256":report["observations"]["sha256"],"counts":dict(counts),"successful_result_versions":dict(versions),"input_versions":dict(input_versions),"error_types":dict(errors),"exact17fields_preserved":True,"complete_original_inputs":watch,"all_original_bytes_modes_unchanged":True,"python_integer_consistency_check_only":True,"HIA_interpreted":False,"native_executed":False,"Torch_executed":False,"full_upstream_schema_qualified":False}
write("report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
