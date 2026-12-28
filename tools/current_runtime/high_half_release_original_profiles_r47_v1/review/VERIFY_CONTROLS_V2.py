import ast,hashlib,json,pathlib,sys
P=pathlib.Path;q=json.loads(sys.argv[1]);root=P(q["output"]);assert not root.exists();root.mkdir()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def raw(e):
 p=P(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents));b=p.read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
files={e["path"]:raw(e)for e in q["files"]};N=q["native_root"];C=q["cold_root"];counts={}
def get(n):return files[N+"/"+n]
def inverse(v):
 b=v["whole_before_utf8"].encode();a=v["whole_after_utf8"].encode()
 if "before"in v:assert pin(b)=={k:v["before"][k]for k in("bytes","sha256")}
 if "after"in v:assert pin(a)=={k:v["after"][k]for k in("bytes","sha256")}
 x=b.decode()
 for e in v["exact_edits"]:
  count=e.get("count",1);assert type(count)is int and count>0 and x.count(e["before"])==count;x=x.replace(e["before"],e["after"],count)
 assert x.encode()==a
 for e in reversed(v["exact_edits"]):
  count=e.get("count",1);assert x.count(e["after"])==count;x=x.replace(e["after"],e["before"],count)
 assert x.encode()==b
 return b,a,len(v["exact_edits"])
v=json.loads(get("prepared-v1/CONTROLLER_INVERSE.json"));before,after,n=inverse(v);assert after==get("prepared-v1/NATIVE_HIGH_RANK_HALF196.py");counts["controller_exact_edits"]=n
def definition(b,name):
 t=ast.parse(b);items=[v for v in t.body if isinstance(v,(ast.FunctionDef,ast.ClassDef))and v.name==name];assert len(items)==1;v=items[0];return b"".join(b.splitlines(keepends=True)[v.lineno-1:v.end_lineno])
for name,e in v["original_functions"].items():
 a=definition(before,name);b=definition(after,name);assert a==b and pin(a)==e
assert len(v["original_functions"])==14
tail=v["observation_tail_revision"];a,b,n=inverse(tail);assert pin(a)=={k:v["original_observation_tail"][k]for k in("bytes","sha256")}and pin(b)=={k:v["current_observation_tail"][k]for k in("bytes","sha256")}
assert before.endswith(a)and after.endswith(b);counts["observation_tail_exact_edits"]=n
v=json.loads(get("prepared-v1/COMPLETE_BINDING_FORWARD_INVERSE.json"));a,b,n=inverse(v);assert b==get("prepared-v1/SOURCE_COLD_BINDING.py");counts["binding_exact_edits"]=n
dm=v["derived_method"];a,b,n=inverse(dm);assert b==definition(get("prepared-v1/SOURCE_COLD_BINDING.py"),dm["name"])+b"\n";counts["derived_binding_exact_edits"]=n
v=json.loads(get("operator-controls-v1/COMPLETE_OPERATOR_FORWARD_INVERSE.json"))
for name,row in v["files"].items():
 a,b,n=inverse(row);assert b==get("operator-controls-v1/"+name);counts[name]=n
for name in("prepared-v1/COMPLETE_ENDPOINT_FORWARD_INVERSE.json",):
 v=json.loads(get(name));assert pin(v["whole_before_utf8"].encode())=={k:v["before"][k]for k in("bytes","sha256")}
 assert v["whole_after_utf8"].encode()==get("prepared-v1/ENDPOINT.json")and pin(v["whole_after_utf8"].encode())=={k:v["after"][k]for k in("bytes","sha256")}
for kind in("canonical","matching"):
 v=json.loads(get("prepared-v1/"+kind+"/COMPLETE_REQUEST_LAUNCH_INVERSE.json"))
 assert v["whole_after_execution_utf8"].encode()==get("prepared-v1/"+kind+"/REQUEST.json")
 assert v["whole_after_launch_utf8"].encode()==get("prepared-v1/"+kind+"/LAUNCH.json")
 R=json.loads(v["whole_after_execution_utf8"]);assert R["client_kind"]==kind and R["original_resources"]==dict(batch_size=128,cwd="/home/qq/HeptaTorch-work",env={"PYTHONHASHSEED":"0"},memory_max_bytes=4294967296,native_timeout_seconds=30,replay_timeout_seconds=10,timeout_seconds=1200)
 assert raw(R["worker"])==after
selection=json.loads(get("prepared-v1/ORIGINAL196_SELECTION.json"));pop=json.loads(raw(selection["original_population"]))
assert pop["selected_count"]==selection["selected_count"]==196 and pop["original_count"]==selection["parent_count"]==3043
assert [c["id"]for c in pop["cases"]]==selection["original_case_ids"]and len(set(selection["original_case_ids"]))==196
assert all(c["source"]in("float16","bfloat16")and len(c["base_shape"])in(5,6)and c["requires_grad"]is True for c in pop["cases"])
for e in q["files"]:assert raw(e)==files[e["path"]]
R=dict(status="PASS_COMPLETE_ORIGINAL196_CONTROL_INVERSES_AND_FIXED_POPULATION",whole_files=len(files),original14_functions_byte_identical=True,original128plus68_batches_retained=True,original30s_native_10s_replay_1200s4GiB_retained=True,whole196_original_case_objects_read=True,original_population=selection["original_population"],edits=counts,native_executed=False,reference_rerun=False)
b=(json.dumps(R,sort_keys=True,indent=2)+"\n").encode();p=root/"REPORT.json";p.write_bytes(b);print(json.dumps(dict(status=R["status"],report=dict(path=str(p),**pin(b))),sort_keys=True),flush=True)
