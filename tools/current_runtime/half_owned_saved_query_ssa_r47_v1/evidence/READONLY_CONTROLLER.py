import copy,hashlib,importlib.util,json,pathlib,re,sys,traceback
q=json.loads(sys.argv[1]);D=pathlib.Path(q["input"]);O=pathlib.Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p,e):
 b=p.read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
def put(n,b):
 if not isinstance(b,bytes):b=enc(b)
 (O/n).write_bytes(b);return{"path":str(O/n),**pin(b)}
assert pin(sys.orig_argv[-2].encode())==q["controller"]
put("CONTROLLER.py",sys.orig_argv[-2].encode())
put("REQUEST.json",q)
raw={n:read(D/n,p)for n,p in q["files"].items()}
def module(n):
 spec=importlib.util.spec_from_file_location("exact_"+n,D/(n+".py"));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
T=module("TRANSFORM");V=module("VERIFY_V2");s=json.loads(raw["SPEC.json"])
before=s["whole_before"]["text"].encode();after=T.forward(before,s)
assert T.inverse(after,s)==before
owner=read(pathlib.Path(q["failed_source"]["path"]),q["failed_source"])
assert owner.count(before)==1 and after!=before
proof=V.verify(before,after,s,raw["original-ssa-check.py"],raw["original-stack-profile.json"])
negative=[]
mutations=[
("kind44_guard","ag_half_view:bool = bool.and(ag_half,ax_tmp_29)","ag_half_view:bool = bool.and(ag_half,ax_tmp_30)"),
("rank4_guard","hg_low:bool = compare.le(sg_tmp_60,sg_tmp_76)","hg_low:bool = compare.le(sg_tmp_60,sg_tmp_86)"),
("birth_edge","sg_half_origin(hg_o,hg_s,hg_reply,hg_op,hg_floor,hg_node,hg_p,hg_rank,hg_birth,hg_dtype)","sg_half_origin(hg_o,hg_s,hg_reply,hg_op,hg_floor,hg_node,hg_p,hg_rank,hg_dtype,hg_dtype)")
]
for name,a,b in mutations:
 ss=copy.deepcopy(s);mut=after.decode();assert mut.count(a)==1;mut=mut.replace(a,b,1)
 ss["whole_after"]={"text":mut,**pin(mut.encode())}
 edited=0
 for row in ss["exact_edits"]:
  if a in row["after"]:
   assert row["after"].count(a)==1;row["after"]=row["after"].replace(a,b,1);edited+=1
 assert edited==1 and T.forward(before,ss)==mut.encode()
 try:V.verify(before,mut.encode(),ss,raw["original-ssa-check.py"],raw["original-stack-profile.json"])
 except ValueError as e:negative.append({"name":name,"rejected":True,"error":str(e),"mutant_after":pin(mut.encode())})
 else:raise AssertionError("undetected semantic mutation "+name)
proof["semantic_negative_controls"]=negative
proof["failed_actual_owner"]=q["failed_source"]
proof["parent_native_was_not_reexecuted"]=True
proof["source_gate_executed"]=False
put("PROOF.json",proof)
for n,p in q["files"].items():assert read(D/n,p)==raw[n]
assert read(pathlib.Path(q["failed_source"]["path"]),q["failed_source"])==owner
print(json.dumps({"status":proof["status"],"report":str(O/"PROOF.json"),"report_pin":pin((O/"PROOF.json").read_bytes()),"highest_before":proof["before_declarations"]["highest_slot"],"highest_after":proof["after_declarations"]["highest_slot"],"negative_controls":len(negative),"source_gate_executed":False,"native_executed":False},sort_keys=True))
