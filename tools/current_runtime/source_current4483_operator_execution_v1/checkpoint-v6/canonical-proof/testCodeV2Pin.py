import ast,base64,copy,hashlib,json,os,resource,signal,sys,time,types,zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(20)
t=time.monotonic_ns();raw=base64.b64decode("".join(sys.argv[1:]),validate=True)
need(pin(raw)==dict(bytes=443195,sha256="da76c992b3fef669ec87ea97814bbdc34cf8428a38ef6107080ecda346ca9082"),"all exact frozen whole test inputs")
q=json.loads(raw);root=Path("/tmp/heptatorch-source-canonical-proof-regression-v2");root.mkdir(parents=True,exist_ok=False)
def put(path,data):
 path=Path(path);need(type(data)is bytes,"actual binary output")
 with path.open("xb")as f:f.write(data);f.flush();os.fsync(f.fileno())
 need(path.read_bytes()==data,"all actual output bytes")
 return dict(path=str(path),**pin(data))
def read(path,want=None):
 b=Path(path).read_bytes()
 if want is not None:need(pin(b)=={k:want[k]for k in("bytes","sha256")},"whole requested actual bytes")
 return b
def module(source,name):
 m=types.ModuleType(name);m.__file__=str(root/(name+".py"));sys.modules[name]=m;exec(compile(source,m.__file__,"exec"),m.__dict__);return m
bridge=module(q["query_utf8"],"_actual_new_bridge")
primitive=module(q["primitive_utf8"],"_original_primitive")
proof=q["fixed_word_proof_utf8"].encode();need(pin(proof)==bridge.WORD_PROOF,"entire fixed original proof")
theorem=primitive.loads(proof);need(primitive.canonical(theorem)==proof,"original exact canonical format")
old=ast.parse(q["original_main_utf8"]);nodes={x.name:x for x in old.body if isinstance(x,ast.FunctionDef)}
selected=ast.Module(body=[nodes[n]for n in("need","pin","enc","packed")],type_ignores=[])
original=types.ModuleType("_whole_original_packed");original.__dict__.update(json=json,hashlib=hashlib,zlib=zlib,put=put)
exec(compile(selected,"original_full_main_function_nodes","exec"),original.__dict__)
page=q["actual_failed_zlib"];failed=base64.b64decode(page["data_base64"],validate=True)
need(page["offset"]==0 and page["next_offset"]==page["size"]==37888 and page["eof"]is True
 and hashlib.sha256(failed).hexdigest()==page["chunk_sha256"]=="85099e06b527e7a5c6384507fbdb49e35eed9d7e5a3f340db711c47011bdca1f","entire original actually failed compressed body")
oldrow=original.packed(root/"ORIGINAL_PRETTY.zlib",theorem)
need(read(oldrow["compressed"]["path"])==failed and oldrow["decoded"]!=bridge.WORD_PROOF,
 "original production packed reproduces all37888 actual failing bytes and wrong canonical pin")
newrow=bridge.pack_exact_primitive_proof(root/"NEW_CANONICAL.zlib",theorem,primitive,put,read)
need(newrow["decoded"]==bridge.WORD_PROOF and bridge.unpack_full(newrow,read)==proof and set(newrow)=={"compressed","decoded"},"actual original reader canonical positive")
results=[]
def refuse(name,fn):
 try:fn()
 except (AssertionError,zlib.error,KeyError,ValueError)as e:results.append(dict(name=name,rejected=True,type=type(e).__name__,message=str(e)));return
 raise AssertionError("accepted negative "+name)
for name,mutate in(
 ("changed_schema",lambda v:v.__setitem__("schema","wrong")),
 ("extra_field",lambda v:v.__setitem__("unobserved_extra",True)),
 ("missing_equivalences",lambda v:v.pop("equivalences")),
 ("changed_semantic_mutants",lambda v:v.__setitem__("semantic_mutants",[]))):
 v=copy.deepcopy(theorem);mutate(v)
 refuse(name,lambda v=v,name=name:bridge.pack_exact_primitive_proof(root/(name+".zlib"),v,primitive,put,read))
for name,value in(("pretty_encoder",original.enc(theorem)),("missing_final_LF",proof[:-1]),("extra_final_LF",proof+b"\n")):
 fake=types.SimpleNamespace(canonical=lambda v,value=value:value)
 refuse(name,lambda fake=fake,name=name:bridge.pack_exact_primitive_proof(root/(name+".zlib"),theorem,fake,put,read))
for name,mutate in(
 ("wrong_decoded_hash",lambda r:r["decoded"].__setitem__("sha256","0"*64)),
 ("zero_decoded_bytes",lambda r:r["decoded"].__setitem__("bytes",0)),
 ("original128MiB_plus_one",lambda r:r["decoded"].__setitem__("bytes",134217729)),
 ("one_less_decoded_byte",lambda r:r["decoded"].__setitem__("bytes",len(proof)-1)),
 ("extra_packed_field",lambda r:r.__setitem__("extra",None))):
 r=copy.deepcopy(newrow);mutate(r);refuse(name,lambda r=r:bridge.unpack_full(r,read))
zdata=read(newrow["compressed"]["path"])
for name,data in(("trailing_data",zdata+b"x"),("second_stream",zdata+zdata),("truncated_checksum",zdata[:-1]),("changed_stream",zdata[:10]+bytes([zdata[10]^1])+zdata[11:])):
 r=dict(compressed=put(root/(name+".zlib"),data),decoded=dict(bridge.WORD_PROOF))
 refuse(name,lambda r=r:bridge.unpack_full(r,read))
need(len(results)==16,"all16 exact actual refusal variants")
need(not any((root/(n+".zlib")).exists()for n in("changed_schema","extra_field","missing_equivalences","changed_semantic_mutants","pretty_encoder","missing_final_LF","extra_final_LF")),"canonical input mismatches rejected before output write")
report=dict(schema="heptatorch.fixed-actual-canonical-serialization-regression-result.v1",status="PASS_EXACT_37888_FAILURE_REPRODUCTION_AND_FIXED230857_CANONICAL_OUTPUT",
 whole_inputs=pin(raw),whole_query=pin(q["query_utf8"].encode()),whole_primitive=pin(q["primitive_utf8"].encode()),whole_original_main=pin(q["original_main_utf8"].encode()),
 actual_failed_pretty_body=pin(failed),original_packed_decoded=oldrow["decoded"],fixed_canonical_decoded=bridge.WORD_PROOF,
 new_output=newrow,refusals=results,positive_cases=1,negative_cases=16,source_model_executed=False,SOURCE_executed=False,
 original_packed_main_function_reused_unchanged=True,original_unpack_two_fields_and128MiB_reused_unchanged=True,
 native_executed=False,full_SOURCE_admission=None,elapsed_ns=time.monotonic_ns()-t,
 limits=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS))))
put(root/"REPORT.json",enc(report));signal.alarm(0);print(enc(report).decode(),end="",flush=True)
