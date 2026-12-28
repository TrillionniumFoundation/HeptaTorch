import ast,hashlib,json,os,pathlib,resource,signal,sys,time,traceback
P=pathlib.Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return {"path":str(p),**pin(b)}
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60)
started=time.monotonic();raw=P(sys.argv[1]).read_bytes();assert hashlib.sha256(raw).hexdigest()==sys.argv[2]
q=json.loads(raw);root=P(q["root"]);root.mkdir(parents=True,exist_ok=False);controls=root/"controls-v1"
report={"schema":"r47.original344-record-collector-preparation.v1","status":"RUNNING","native_executed":False,"Torch_executed":False,"address_space_limit_bytes":2147483648,"wall_alarm_seconds":60,"cgroup_limit_claimed":False,"input":{"path":sys.argv[1],**pin(raw)},"files":{}}
try:
 for name,row in q["files"].items():
  assert not name.startswith("/")and".."not in P(name).parts
  b=row["whole_utf8"].encode();assert pin(b)==row["pin"]
  report["files"][name]=write(controls/name,b)
  if name.endswith(".py"):ast.parse(b);compile(b,str(controls/name),"exec")
 for name in("COMPLETE_COLLECTOR_INVERSE.json","COMPLETE_RUNNER_INVERSE.json"):
  v=json.loads((controls/name).read_bytes());a=P(v["before"]["path"]).read_bytes();b=P(v["after"]["path"]).read_bytes()
  assert pin(a)=={k:v["before"][k]for k in("bytes","sha256")}and pin(b)=={k:v["after"][k]for k in("bytes","sha256")}
  assert a.decode()==v["whole_before_utf8"]and b.decode()==v["whole_after_utf8"]
  t=a.decode()
  for e in v["exact_edits"]:
   assert t.count(e["before"])==1;t=t.replace(e["before"],e["after"],1)
  assert t.encode()==b
  for e in reversed(v["exact_edits"]):
   assert t.count(e["after"])==1;t=t.replace(e["after"],e["before"],1)
  assert t.encode()==a
 old=(controls/"original196/VERIFY_MATCHING196_RECORDS.py").read_text()
 new=(controls/"VERIFY_ORIGINAL344_RECORDS.py").read_text()
 def functions(text):
  lines=text.splitlines(keepends=True);return {n.name:"".join(lines[n.lineno-1:n.end_lineno])for n in ast.walk(ast.parse(text))if isinstance(n,ast.FunctionDef)}
 assert functions(old)==functions(new)
 cold_start=' base=F/"operator-cold-v1"';cold_end=' allobs={};alldiff={};OBS_BY_JOB={};DIFF_BY_JOB={}'
 assert old[old.index(cold_start):old.index(cold_end)]==new[new.index(cold_start):new.index(cold_end)]
 batch_start='  for batch in r["batches"]:';batch_end='  for point in checkpoints:'
 assert old[old.index(batch_start):old.index(batch_end)]==new[new.index(batch_start):new.index(batch_end)]
 v=json.loads((controls/"COMPLETE_REQUEST_INVERSE.json").read_bytes());a=json.loads(v["whole_before_utf8"]);b=json.loads(v["whole_after_utf8"])
 assert v["whole_before_utf8"].encode()==P(v["before"]["path"]).read_bytes()and v["whole_after_utf8"].encode()==P(v["after"]["path"]).read_bytes()
 cur=dict(a)
 for row in v["top_level_changes"]:
  k=row["key"];assert(k in cur)==row["before_present"]and cur.get(k)==row["before"]
  if row["after_present"]:cur[k]=row["after"]
  else:del cur[k]
 assert cur==b
 for row in reversed(v["top_level_changes"]):
  k=row["key"];assert(k in cur)==row["after_present"]and cur.get(k)==row["after"]
  if row["before_present"]:cur[k]=row["before"]
  else:del cur[k]
 assert cur==a
 for k in("original_plan","reference_report","original_reference_observations"):assert a[k]==b[k]
 assert len(b["original344_ids"])==len(set(b["original344_ids"]))==344 and [j["client_kind"]for j in b["jobs"]]==["canonical","matching"]
 for j in b["jobs"]:
  assert j["operator_task_kind"]=="native344"and j["kind"]=="original344"and j["expected_exit_code"]==0
  assert j["actual"]["counts"]=={"cases":344,"errors":0,"fields":0,"matched":344,"mismatched":0,"observed":344,"values":344}and j["actual"]["failure"]is None
 report.update(status="PASS_EXACT_ORIGINAL_COLLECTOR_ADAPTATION_AND_FULL_INVERSES",unchanged_functions={k:pin(v.encode())for k,v in functions(new).items()},original64_body_unchanged=True,complete_batch_wire_owner_replay_body_unchanged=True,controller_edits=6,runner_schema_edits=2,request_key_changes=[x["key"]for x in v["top_level_changes"]],native344_qualification_inherited=False,collector_executed=False)
except BaseException as e:report.update(status="FAIL_RECORD_COLLECTOR_PREPARATION",error={"type":type(e).__name__,"text":str(e),"traceback":traceback.format_exc()})
report["elapsed_seconds"]=time.monotonic()-started
r=write(root/"preparation-v1/REPORT.json",enc(report));print(json.dumps({"report":r,"status":report["status"],"error":report.get("error")},sort_keys=True),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_")else 1)
