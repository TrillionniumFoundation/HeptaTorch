from pathlib import Path
import json,hashlib
r=Path("/workspace/scratch/c10d27f434b9/heptatorch-pair633f-custody-recovery-c10d-v1/profile6178-existing-readback-v1")
p=r/"all-call-timings.json";raw=p.read_bytes();entries=json.loads(raw)["entries"]
hot="/tmp/heptatorch-final3485-entry-python31216-parent-source-c10d-v1/source/dense-support/tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"
targets={e["code"]["actual_code_object_identity"] for e in entries if e["code"].get("filename")==hot and e["code"].get("function")=="parse_source"}
all_edges=[];wanted=set(targets);seen=set(targets)
for depth in range(1,5):
 rows=[];next_set=set()
 for i,e in enumerate(entries):
  for call in e.get("calls") or []:
   if call["code"].get("actual_code_object_identity") in wanted:
    rows.append({"depth":depth,"caller_index":i,"caller":e["code"],"callee":call["code"],"callcount":call["callcount"],"inlinetime":call["inlinetime"],"totaltime":call["totaltime"]})
    identity=e["code"].get("actual_code_object_identity")
    if identity is not None and identity not in seen:next_set.add(identity)
 all_edges.extend(rows);seen|=next_set;wanted=next_set
 if not wanted:break
out={"schema":"heptatorch.dense-hot-path-existing-profile-incoming-edges.v1","source":{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()},"hot_filename":hot,"hot_code_objects":len(targets),"edges":all_edges,"new_profile_executed":False}
dest=Path("/dev/shm/heptatorch-dense-hot-loader-review-c10d-v1/profile-incoming-edges.json")
b=(json.dumps(out,sort_keys=True,indent=2)+"\n").encode()
with dest.open("xb") as f:f.write(b)
dest.chmod(0o644)
summaries={}
for x in all_edges:
 key=(x["depth"],x["caller"].get("filename",x["caller"].get("description")),x["caller"].get("function"),x["callee"].get("filename"),x["callee"].get("function"))
 if key not in summaries:summaries[key]={"depth":key[0],"caller_file":key[1],"caller_function":key[2],"callee_file":key[3],"callee_function":key[4],"callcount":0,"edges":0,"totaltime":0.0}
 y=summaries[key];y["callcount"]+=x["callcount"];y["edges"]+=1;y["totaltime"]+=x["totaltime"]
print(json.dumps({"saved_bytes":len(b),"saved_sha256":hashlib.sha256(b).hexdigest(),"edge_count":len(all_edges),"groups":list(summaries.values())},sort_keys=True,indent=2))
