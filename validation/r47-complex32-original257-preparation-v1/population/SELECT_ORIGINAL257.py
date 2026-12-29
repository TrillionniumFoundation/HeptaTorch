#!/usr/bin/env python3
"""Select all original complex32 cases and their unchanged recorded observations."""
import collections,hashlib,json,os,pathlib,re,resource,signal,stat,sys,time,traceback
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
signal.alarm(60)
started=time.monotonic()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise AssertionError(m)
def read(e):
 p=pathlib.Path(e["path"]);s=p.lstat()
 need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,"regular input "+str(p))
 b=p.read_bytes();need(pin(b)=={k:e[k]for k in("bytes","sha256")},"whole input "+str(p));return b
qr=pathlib.Path(sys.argv[1]).read_bytes();need(hashlib.sha256(qr).hexdigest()==sys.argv[2],"request identity")
q=json.loads(qr);read(q["controller"])
O=pathlib.Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
def put(name,b):
 if not isinstance(b,bytes):b=enc(b)
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"output readback "+name)
 return {"path":str(p),**pin(b)}
put("REQUEST.raw.json",qr)
decoder=json.JSONDecoder(parse_constant=lambda x:(_ for _ in()).throw(ValueError(x)))
space=re.compile(r"\s*")
def ws(t,p):return space.match(t,p).end()
def members(raw,key):
 t=raw.decode("utf-8");need(t.encode("utf-8")==raw,"exact UTF8")
 p=ws(t,0)
 if key is not None:
  need(t[p]=="{","object");p=ws(t,p+1);found=False
  while t[p]!="}":
   k,p=decoder.raw_decode(t,p);p=ws(t,p);need(t[p]==":","colon");p=ws(t,p+1)
   if k==key:found=True;break
   _,p=decoder.raw_decode(t,p);p=ws(t,p)
   if t[p]==",":p=ws(t,p+1)
   else:need(t[p]=="}","object separator")
  need(found,"named array "+key)
 need(t[p]=="[","array");p=ws(t,p+1);last_char=0;last_byte=0;i=0
 while t[p]!="]":
  start=p;v,end=decoder.raw_decode(t,p)
  offset=last_byte+len(t[last_char:start].encode("utf-8"));b=t[start:end].encode("utf-8")
  need(raw[offset:offset+len(b)]==b,"raw original member")
  yield i,v,b,offset
  i+=1;last_char=end;last_byte=offset+len(b);p=ws(t,end)
  if t[p]==",":p=ws(t,p+1)
  else:need(t[p]=="]","array separator")
 if key is None:need(ws(t,p+1)==len(t),"complete array EOF")
def group(rows,key):
 out={}
 for c in rows:
  k=str(key(c));out.setdefault(k,[]).append(c["id"])
 return {k:{"count":len(v),"ids":v}for k,v in sorted(out.items())}
inputs={k:read(e)for k,e in q["inputs"].items()}
plan=json.loads(inputs["plan"])
need(len(plan["cases"])==plan["counts"]["cases"]==3043,"original population")
need([c["id"]for c in plan["cases"]]==list(range(3043)),"original full order")
ref=json.loads(inputs["reference_report"])
need(ref["status"]=="PASS_FIXED_TORCH_CAST_AUTOGRAD_OBSERVATIONS_ONLY"and not ref["native_executed"],"original fixed reference status")
need(len(ref["eleven_checks"])==11 and all(ref["eleven_checks"].values()),"original reference predicates")
need(ref["observations"]==q["inputs"]["expected"]and ref["plan"]==q["inputs"]["plan"],"original reference identities")
need(ref["common"]==q["inputs"]["common"],"original common identity")
original_q=json.loads(inputs["original_request"])
for k in("plan","common","fixed_reference_controller","strict_comparer"):
 need(original_q[k]==q["inputs"][k],"original control "+k)
cases=[];case_bytes=[];expected=[];expected_bytes=[];ranges={"plan":[],"expected":[]}
all_plan_seen=[]
for i,c,b,offset in members(inputs["plan"],"cases"):
 need(c==plan["cases"][i]and c["id"]==i,"all original case equality");all_plan_seen.append(i)
 if c["source"]=="complex32":
  cases.append(c);case_bytes.append(b);ranges["plan"].append({"case_id":i,"original_member_index":i,"offset":offset,**pin(b)})
need(all_plan_seen==list(range(3043))and len(cases)==257,"complete selected257")
ids=[c["id"]for c in cases];selected=set(ids);all_expected_seen=[];expected_result_counts=collections.Counter()
for i,row,b,offset in members(inputs["expected"],None):
 need(row["case_id"]==i,"original observation order");all_expected_seen.append(i)
 if i in selected:
  expected.append(row);expected_bytes.append(b);ranges["expected"].append({"case_id":i,"original_member_index":i,"offset":offset,**pin(b)})
  for step in row.get("backward",[]):expected_result_counts[step.get("result",step.get("seed",{})).get("kind","missing")]+=1
need(all_expected_seen==list(range(3043))and [r["case_id"]for r in expected]==ids,"complete original expected membership")
cr=b"[\n"+b",\n".join(case_bytes)+b"\n]\n";er=b"[\n"+b",\n".join(expected_bytes)+b"\n]\n"
need(json.loads(cr)==cases and json.loads(er)==expected,"selected raw-member arrays")
cp=put("ORIGINAL257_CASES.json",cr);ep=put("ORIGINAL257_EXPECTED.json",er);mp=put("ORIGINAL257_MEMBER_RANGES.json",{"schema":"r47.complex32.original257.exact-member-ranges.v1","inputs":q["inputs"],"original_population":3043,"ids":ids,"members":ranges,"member_payloads_reencoded":False,"array_delimiters_rebuilt":True})
layout=lambda c:"as_strided"if c["as_strided"]is not None else("dense"if c["permutation"]==list(range(c["rank"]))else"permuted")
census={name:group(cases,f)for name,f in{
 "rank":lambda c:c["rank"],"target":lambda c:c["target"],"group":lambda c:c.get("group"),"layout":layout,
 "memory_format":lambda c:c["memory_format"],"rank_target_layout":lambda c:(c["rank"],c["target"],layout(c)),
 "requires_grad":lambda c:c["requires_grad"],"copy":lambda c:c["copy"],"no_grad":lambda c:c["no_grad"],
 "mutation":lambda c:None if c["mutation"]is None else(c["mutation"]["where"],c["mutation"]["value"])}.items()}
rows=[{"id":c["id"],"rank":c["rank"],"source":c["source"],"target":c["target"],"group":c.get("group"),"base_shape":c["base_shape"],"shape":c.get("shape"),"permutation":c["permutation"],"as_strided":c["as_strided"],"layout":layout(c),"memory_format":c["memory_format"],"requires_grad":c["requires_grad"],"copy":c["copy"],"no_grad":c["no_grad"],"mutation":c["mutation"],"backward_count":len(c["backward"]),"seed_dtypes":[s["seed_dtype"]for s in c["backward"]]}for c in cases]
inventory=put("COMPLETE257_CENSUS.json",{"schema":"r47.complex32.original257.complete-census.v1","counts":{"cases":257,"backwards":sum(len(c["backward"])for c in cases),"expected_result_kinds":dict(expected_result_counts)},"ids":ids,"groups":census,"rows":rows,"original_case_values_preserved":True,"original_expected_values_preserved":True})
for k,e in q["inputs"].items():need(read(e)==inputs[k],"unchanged original input "+k)
r={"schema":"r47.complex32.original257.raw-selection-report.v1","status":"PASS_ORIGINAL257_CASES_AND_EXPECTED_RAW_SELECTION_ONLY","controller":q["controller"],"request":pin(qr),"inputs":q["inputs"],"original_population":3043,"selection_predicate":"case['source'] == 'complex32'","selected_population":257,"ids":ids,"cases":cp,"expected":ep,"member_ranges":mp,"census":inventory,"all3043_case_identities_checked":True,"all3043_expected_identities_checked":True,"all_selected_member_bytes_exact":True,"all_original_inputs_rechecked":True,"case792_member_present":792 in selected,"numeric_execution":False,"native_execution":False,"Torch_execution":False,"reference_recomputed":False,"SOURCE_admission":False,"budget":{"cpu_seconds":60,"wall_alarm_seconds":60,"address_space_bytes":2147483648,"cgroup_limit_claimed":False},"elapsed_seconds":time.monotonic()-started}
rp=put("REPORT.json",r)
print(json.dumps({"status":r["status"],"report":rp,"cases":cp,"expected":ep,"census":inventory,"selected":257,"elapsed_seconds":r["elapsed_seconds"]},sort_keys=True),flush=True)
