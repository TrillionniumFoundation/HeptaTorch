import ast,copy,hashlib,json,pathlib,types
P=pathlib.Path("/tmp/heptatorch-d5c0a953b5f8-unified-source-bridge")
O=P/"query-parent-v5/prepared";D=P/"query-unified-v1/factory";D.mkdir(parents=True,exist_ok=True)
A=O/"query-page-cursor-v1/inputs"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def module(n,b):
 m=types.ModuleType(n);m.__file__="/immutable-local/query/whole-source/"+n;exec(compile(b,m.__file__,"exec"),m.__dict__);return m
def change(raw,a,b,label,edits):
 a,b=a.encode(),b.encode();assert a!=b and raw.count(a)==1
 at=raw.index(a);out=raw[:at]+b+raw[at+len(a):];assert out.count(b)==1 and out.replace(b,a,1)==raw
 edits.append(dict(label=label,offset=at,before_utf8=a.decode(),after_utf8=b.decode(),whole_before=pin(raw),whole_after=pin(out)))
 return out
def relation(a,b,edits):
 r=dict(before=dict(pin(a),whole_utf8=a.decode()),after=dict(pin(b),whole_utf8=b.decode()),edits=edits)
 v=b
 for e in reversed(edits):
  x,y=e["before_utf8"].encode(),e["after_utf8"].encode();assert v.count(y)==1 and pin(v)==e["whole_after"];v=v.replace(y,x,1);assert pin(v)==e["whole_before"]
 assert v==a
 return r
runtime=(P/"numeric-local-restoration/candidate/source82/tools/current_runtime/source/runtime.hepta").read_bytes()
builder_raw=(P/"numeric-local-restoration/candidate/source82/tools/current_runtime/build.py").read_bytes()
builder=module("whole_original_query_builder",builder_raw);parsed=builder.parse_source(runtime)
old_model=(A/"PAGE_CURSOR_WHOLE_SSA_CONTROL.py").read_bytes();model_edits=[]
model=change(old_model,'require(parsed["blocks"] == 44358 and parsed["instructions"] == 211340, "runtime shape")','require(parsed["blocks"] == 44356 and parsed["instructions"] == 211317, "runtime shape")',"current full target-before shape",model_edits)
assert pin(model)==dict(bytes=51758,sha256="504dd9557f9f5fd7697a32a32ae10058b2bc855c9d852aeb69b97105e3b7ae44")
old_factory=(A/"CURRENT_QUERY_SSA_FACTORY.py").read_bytes();factory=old_factory;edits=[]
oldF=module("original_whole_query_factory",old_factory)
for key,value in [("RUNTIME",pin(runtime)),("CURRENT_MODEL",pin(model)),("CURRENT_COUNTS",(4470,44359,211317)),("BEFORE_COUNTS",(4470,44356,211317))]:
 line=next(line for line in factory.decode().splitlines(True)if line.startswith(key+"="))
 factory=change(factory,line,key+"="+repr(value)+"\n","exact "+key,edits)
factory=change(factory,'need(len(baseline)==15711826,"complete current baseline size")','need(len(baseline)==15710468,"complete current baseline size")',"exact baseline whole length",edits)
factory=change(factory,'b\'require(parsed["blocks"] == 44358 and parsed["instructions"] == 211340, "runtime shape")\'','b\'require(parsed["blocks"] == 44356 and parsed["instructions"] == 211317, "runtime shape")\'',"same whole generated model shape",edits)
factory=change(factory,'"actual4470/44361/211340"','"actual4470/44359/211317"',"precise diagnostic shape",edits)
assert len(edits)==7 and pin(factory)==dict(bytes=7924,sha256="a0e0b50f00bc78f65ccd0c3a2fad5cf2484206681738bd8c98fff92697ff80a4")
F=module("current_whole_query_factory",factory)
args=[(A/"ORIGINAL_QUERY_WHOLE_SSA.py").read_bytes(),runtime,parsed,(A/"FUNCTION.before.hepta").read_bytes(),(A/"FUNCTION.after.hepta").read_bytes(),(A/"EXACT_DERIVATION.json").read_bytes(),json.loads((A/"CURRENT_QUERY395_GRAPH.json").read_bytes())]
derived=F.derive(*args)
assert derived["model_bytes"]==model
assert pin(derived["baseline_bytes"])==dict(bytes=15710468,sha256="1b10838f68f240a365365e311586c68b69eae250d0714e5deb1938b1b532b9b6")
proof=enc(derived["proof"])
assert pin(proof)==dict(bytes=485072,sha256="19051075d85651d46be5a2fe717860f291edd6c4d309620f3398e6b4947dca15")
I=module("original_current_query_integration",(O/"query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py").read_bytes())
negative=I.factory_binding_negatives(F,args);assert len(negative)==12 and all(r["rejected"]for r in negative)
model_inverse=json.loads((O/"WHOLE_MODEL_INVERSE.json").read_bytes());model_inverse.update(derived["proof"]["whole_model_inverse"])
model_inverse["factory_source_inverse"]=relation(old_factory,factory,edits)
new_index=json.loads((P/"source110-v1/expected/SOURCE_INDEX.prepared.json").read_bytes())
new_report=json.loads((P/"source110-v1/SOURCE110_REPORT.actual.json").read_bytes())
model_inverse["previous_current_runtime"]=model_inverse["current_runtime"]
model_inverse["previous_source_endpoint"]=model_inverse["source_endpoint"]
model_inverse["current_runtime"]=new_index["source82"]["tools/current_runtime/source/runtime.hepta"]
model_inverse["source_endpoint"]=dict(source_index=new_report["source_index"],original_index=new_report["origin_index"],member_path_map=new_report["member_path_map"])
outputs={"CURRENT_QUERY_SSA_FACTORY.py":factory,"PAGE_CURSOR_WHOLE_SSA_CONTROL.py":model,"COMPLETE_FACTORY_DERIVATION.json":proof,"WHOLE_FACTORY_INVERSE.json":enc(relation(old_factory,factory,edits)),"V5_UNIFIED_WHOLE_MODEL_INVERSE.json":enc(relation(old_model,model,model_edits)),"WHOLE_MODEL_INVERSE.json":enc(model_inverse)}
for n,b in outputs.items():(D/n).write_bytes(b)
report=dict(schema="r54.unified-query.factory-preparation.v1",runtime=pin(runtime),baseline=pin(derived["baseline_bytes"]),current_counts=[4470,44359,211317],baseline_counts=[4470,44356,211317],factory=pin(factory),model=pin(model),deterministic_proof=pin(proof),full395_graph_equal=True,original38652_prefix_equal=True,original_twelve_refusals=negative,outputs={n:pin(b)for n,b in outputs.items()},H_executed=False,model_executed=False,full_SOURCE_admission=None)
(D/"PREPARATION.json").write_bytes(enc(report))
print(json.dumps({k:report[k]for k in ("runtime","baseline","factory","model","deterministic_proof","full395_graph_equal","original38652_prefix_equal")},sort_keys=True))
