import collections,hashlib,json,os,pathlib,resource,signal,sys,time,zlib,base64
P=pathlib.Path;resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(60)
c=json.loads(sys.argv[1]);start=time.monotonic();out=P(c["output"]);assert not out.exists();out.mkdir()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(n,b):
 if not isinstance(b,bytes):b=enc(b)
 with (out/n).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 return dict(path=str(out/n),**pin(b))
def diff(a,b,p=""):
 if type(a)!=type(b):return [dict(path=p,expected=a,actual=b,reason="type")]
 if isinstance(a,dict):
  if set(a)!=set(b):return [dict(path=p,expected_keys=sorted(a),actual_keys=sorted(b),reason="keys")]
  return [x for k in a for x in diff(a[k],b[k],p+"/"+k.replace("~","~0").replace("/","~1"))]
 if isinstance(a,list):
  if len(a)!=len(b):return [dict(path=p,expected_length=len(a),actual_length=len(b),reason="length")]
  return [x for i,(l,r) in enumerate(zip(a,b)) for x in diff(l,r,p+"/"+str(i))]
 return [] if a==b else [dict(path=p,expected=a,actual=b,reason="value")]
b=P(c["records"]["path"]).read_bytes();assert pin(b)=={k:c["records"][k] for k in ("bytes","sha256")};v=json.loads(b);assert len(v["rows"])==148
rows=[];patterns=collections.Counter();pairs=collections.Counter();stages=collections.Counter();original_keys=set()
for r in v["rows"]:
 d={k:json.loads(r[k]["whole_utf8"]) for k in ("plan","reference","observed","differences")}
 for k in d:assert pin(r[k]["whole_utf8"].encode())=={x:r[k][x] for x in ("bytes","sha256")}
 assert d["differences"]["expected"]==d["reference"] and d["differences"]["actual"]==d["observed"] and d["differences"]["case"]==d["plan"]
 original_keys.update(d["differences"])
 f=diff(d["reference"],d["observed"]);assert f
 for x in f:
  normalized="/".join("*" if y.isdigit() else y for y in x["path"].split("/"));patterns[normalized]+=1;stages[x["path"].split("/")[1]]+=1
  if x["path"].endswith("/error/message"):pairs[(x["expected"],x["actual"])]+=1
 rows.append(dict(case_id=r["case_id"],case=d["plan"],fields=f,original_values={k:{x:r[k][x] for x in ("bytes","sha256")} for k in d}))
report=dict(schema="r47.integer148.complete-field-classification.v1",count=148,field_count=sum(len(r["fields"]) for r in rows),all_error_diagnostics_only=all(x["path"].endswith(("/error/type","/error/qualified_type","/error/message")) for r in rows for x in r["fields"]),field_patterns=dict(patterns),message_pairs=[dict(expected=a,actual=b,count=n) for (a,b),n in pairs.items()],top_level_stages=dict(stages),original_difference_keys=sorted(original_keys),records=c["records"],native_executed=False,Torch_executed=False,source_changed=False)
full=put("COMPLETE_FIELDS.json",{**report,"schema":"r47.integer148.complete-original-fields.v1","cases":rows})
packed=zlib.compress((out/"COMPLETE_FIELDS.json").read_bytes(),9);assert zlib.decompress(packed)==(out/"COMPLETE_FIELDS.json").read_bytes()
report.update(complete_fields=full,transport=put("COMPLETE_FIELDS.json.zlib.b64",base64.b64encode(packed)+b"\n"),elapsed_seconds=time.monotonic()-start,memory_limit_bytes=1073741824,timeout_seconds=60)
put("CLASSIFY.py",c["source_code"].encode());put("INPUTS.json",{k:v for k,v in c.items() if k!="source_code"});r=put("REPORT.json",report)
print(json.dumps(dict(report=r,field_count=report["field_count"],all_error_diagnostics_only=report["all_error_diagnostics_only"],patterns=report["field_patterns"],message_pairs=report["message_pairs"]),sort_keys=True),flush=True)
