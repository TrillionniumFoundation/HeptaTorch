import hashlib,json,os,pathlib,sys
q=json.load(sys.stdin)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(e):
 b=pathlib.Path(e["path"]).read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
def put(p,v):
 b=(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 return {"path":str(p),**pin(b)}
B=json.loads(read(q["before"]));A=json.loads(read(q["after"]));before=json.loads(read(B["observations"]));after=json.loads(read(A["observations"]));assert len(before)==len(after)==3043
badbefore={x["case"]["id"]for x in json.loads(read(B["differences"]))};badafter={x["case"]["id"]for x in json.loads(read(A["differences"]))};new=sorted(badbefore-badafter);regressed=sorted(badafter-badbefore);changed=[i for i,(b,a)in enumerate(zip(before,after))if b!=a]
assert new==changed==q["expected_changed"]and not regressed and A["counts"]["matched"]==128
artifact_bytes=0
for e in A["artifacts"].values():artifact_bytes+=len(read(e))
for e in A["watched_inputs"].values():read(e)
assert len(A["batches"])==24 and len(A["actual_children"])==48 and A["native"]==B["native"]
frames=owners=wire_pairs=0
for old,row in zip(B["batches"],A["batches"]):
 assert row["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY";frames+=row["native_terminal"]["completed_frames"];owners+=row["owner_summary"]["full_owner_reads"]
 for side in("native","replay"):
  for name in("requests.frames.bin","responses.frames.bin"):
   bo=pathlib.Path(old["root"])/side/name;ao=pathlib.Path(row["root"])/side/name
   assert bo.read_bytes()==ao.read_bytes();wire_pairs+=1
out=pathlib.Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
rows=[{"case_id":i,"before":before[i],"after":after[i]}for i in changed];rf=put(out/"ALL18_COMPLETE_OBSERVATION_CHANGES.json",rows)
S={"status":"VERIFIED_ORIGINAL3043_CLIENT_ONLY_DELTA","before_report":q["before"],"after_report":q["after"],"counts":A["counts"],"new_passed":new,"regressions":regressed,"changed_observations":changed,"all_other_observations_equal":True,"complete_artifacts_read":len(A["artifacts"]),"complete_artifact_bytes":artifact_bytes,"all_watched_inputs_read":len(A["watched_inputs"]),"batches":24,"children":48,"frames":frames,"owner_reads":owners,"whole_wire_files_equal_to_parent":wire_pairs,"complete_changed_observations":rf,"native":A["native"],"native_executed":False}
sf=put(out/"SUMMARY.json",S);print(json.dumps({"status":S["status"],"report":sf,"summary":S},sort_keys=True),flush=True)
