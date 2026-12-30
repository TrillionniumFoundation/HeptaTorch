"""Local-only exact-byte projection; never launches H/native or requalifies SOURCE."""
import hashlib,json,os,pathlib,sys,time
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
need(len(sys.argv)==3,"local input manifest and fresh local output")
mraw=pathlib.Path(sys.argv[1]).read_bytes();m=json.loads(mraw)
need(m["schema"]=="r54.c8fd.original3043.local-projection-materials.v1","explicit local fixture scope")
rows={};values={}
for item in m["inputs"]:
 row=item["row"];p=pathlib.Path(item["local_path"])
 need(p.is_absolute()and p.is_file()and not p.is_symlink(),"exact local original file")
 raw=p.read_bytes();need(pin(raw)=={k:row[k]for k in("bytes","sha256")},"whole transported original bytes")
 need(row["path"]not in values,"closed unique original input path")
 rows[row["path"]]=row;values[row["path"]]=raw
code=pathlib.Path(m["factory"]["local_path"]).read_bytes()
need(pin(code)==m["factory"]["pin"],"exact frozen pure factory")
guard_code=pathlib.Path(m["guard"]["local_path"]).read_bytes()
need(pin(guard_code)=={"bytes":2346,"sha256":"54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9"},"original whole NoEffects")
scope={"__name__":"_local_pure_original3043_projection","__file__":m["factory"]["local_path"]}
exec(compile(code,m["factory"]["local_path"],"exec"),scope)
g={"__name__":"_original_no_effects"};exec(compile(guard_code,m["guard"]["local_path"],"exec"),g)
qraw=pathlib.Path(m["request"]["local_path"]).read_bytes();need(pin(qraw)==m["request"]["pin"],"exact ready request");q=json.loads(qraw)
guard=g["NoEffects"]();calls=[];began=time.monotonic()
def callback(row):
 need(rows.get(row["path"])==row,"closed exact callback input")
 calls.append(row);return values[row["path"]]
with guard:
 files,proof=scope["derive"](callback,q)
need(not guard.events and not guard.stdout.getvalue()and not guard.stderr.getvalue(),"no side effects or output during pure projection")
need(calls==proof["ordered_input_reads"],"every callback exactly ledgered")
need(set(rows)==set(proof["complete_watched_inputs"]),"complete exact callback material set without unconsumed inputs")
need(len(files)==12,"six commands and six full declaration inverses")
for item in m["inputs"]:
 need(pathlib.Path(item["local_path"]).read_bytes()==values[item["row"]["path"]],"terminal local byte stability")
out=pathlib.Path(sys.argv[2]);need(out.is_absolute()and not out.exists(),"fresh local projection output")
out.mkdir(parents=True)
def put(name,raw):
 rel=pathlib.PurePosixPath(name);need(str(rel)==name and not rel.is_absolute()and ".."not in rel.parts,"safe relative payload")
 p=out/str(rel);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw,"complete local payload readback");return dict(name=name,path=str(p),**pin(raw))
written=[put(name,files[name])for name in sorted(files)]
pr=put("PROJECTION_PROOF.json",enc(proof))
report=dict(schema="r54.c8fd.original3043.local-actual-projection.v1",status="PASS_ACTUAL_PREPARATION_WHOLE_PROJECTIONS_LOCAL_ONLY",inputs=len(rows),ordered_reads=len(calls),input_bytes=sum(x["bytes"]for x in rows.values()),factory=pin(code),request=pin(qraw),manifest=pin(mraw),complete_source_snapshot_stable=True,original_NoEffects_events=[],H_process_started=False,native_executed=False,original_PREPARE_main_executed=False,source_owned_projection_helpers_executed=True,actual_SOURCE_reexecuted=False,files=written,proof=pr,elapsed_seconds=time.monotonic()-began)
rr=put("LOCAL_ACTUAL_PROJECTION_REPORT.json",enc(report))
print(json.dumps(dict(status=report["status"],report=rr,files=written,proof=pr,inputs=len(rows),ordered_reads=len(calls)),sort_keys=True))
