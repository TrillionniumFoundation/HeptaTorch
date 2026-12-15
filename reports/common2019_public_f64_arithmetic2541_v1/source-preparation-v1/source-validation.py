import ast,hashlib,json,os,stat,struct,sys,types
from pathlib import Path
p=json.load(sys.stdin);root=Path(p["root"])
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(path,value):
 with path.open("x")as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source validation")
need(not root.exists(),"new own source preparation only");root.mkdir()
for name,text in p["files"].items():
 q=root/name;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(text.encode())
 ast.parse(text,filename=str(q))
dump(root/"request.json",p)
def mod(name,filename):
 m=types.ModuleType(name);m.__file__=str(root/filename)
 exec(compile(p["files"][filename],m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__);return m
derive=mod("public2541_source_derivation","package/derive.py")
derived,proof=derive.derive_run(p["files"]["originals/run.py"].encode())
(root/"derived-run.py").write_bytes(derived);dump(root/"original-run-inverse.json",proof)
inverses={}
for label,current,original,edits in (
 ("source-binding","package/source_binding.py","originals/same5088-source_binding.py",p["source_edits"]),
 ("observed-domain","package/domain.py","originals/same5088-domain.py",p["domain_edits"])):
 inverse=p["files"][current]
 for e in reversed(edits):
  need(e["count"]==1 and inverse.count(e["after"])==1,"complete inverse multiplicity")
  inverse=inverse.replace(e["after"],e["before"],1)
 need(inverse==p["files"][original],"entire predecessor source recovered")
 inverses[label]=dict(original_sha256=sha(inverse.encode()),current_sha256=sha(p["files"][current].encode()),edits=edits,whole_inverse_exact=True)
dump(root/"support-source-inverses.json",inverses)
native=p["files"]["originals/half-logical-native.py"];tree=ast.parse(native)
node=next(n for n in tree.body if isinstance(n,ast.ClassDef)and n.name=="Memory")
memory_text="".join(native.splitlines(True)[node.lineno-1:node.end_lineno])
env={"struct":struct,"BASE":139264,"MASK":(1<<64)-1,"require":need}
exec(compile(memory_text,str(root/"originals/half-logical-native.py")+"#Memory","exec",dont_inherit=True,optimize=0),env)
Memory=env["Memory"];domain=mod("public2541_domain_source_controls","package/domain.py")
BASE=139264;slots=4;pool=2048;start=BASE+144+552*slots
def blank():
 raw=bytearray(start+pool)
 raw[64:72]=b"HTSINT02";raw[BASE:BASE+8]=b"HTOSIN02"
 for off,val in ((8,2),(4096,1<<63),(BASE+8,2),(BASE+16,slots),(BASE+24,pool),(BASE+48,1)):
  struct.pack_into("<Q",raw,off,val)
 for word,value in ((0,2),(5,0),(25,1),(38,1),(72,4)):
  struct.pack_into("<Q",raw,start+672+word*8,value)
 return raw
def row(raw,kind,field,value):
 at=BASE+128+(kind-1)*slots*64
 struct.pack_into("<Q",raw,at+8,1);struct.pack_into("<Q",raw,at+field*8,value)
def descriptor(raw,field,value):struct.pack_into("<Q",raw,start+672+field*8,value)
controls=[]
def check(name,raw,accepted):
 tracker=domain.Domain(Memory);error=None
 try:tracker.observe({"bytes":bytes(raw),"length":len(raw),"pointer":0 if not raw else 1})
 except ValueError as e:error=str(e)
 need((error is None)==accepted,"synthetic source-domain control "+name)
 controls.append(dict(name=name,accepted=accepted,error=error,report=tracker.report()))
check("exact-empty-owner",b"",True)
check("original-inline-rank-and-F64-domain",blank(),True)
x=blank();row(x,4,4,(1<<63)-1);check("Weak-word4-is-not-Saved-offset",x,True)
x=blank();row(x,5,4,(1<<63)-1);row(x,5,5,64);check("Saved-word4-is-not-byte-offset",x,True)
x=blank();row(x,1,4,1073741824);row(x,5,5,1073741824);check("inclusive-original-one-GiB-offsets",x,True)
x=blank();row(x,1,4,1073741825);check("Tensor-table1-word4-over-limit-rejected",x,False)
x=blank();row(x,5,5,1073741825);check("Saved-table5-word5-over-limit-rejected",x,False)
x=blank();row(x,6,4,256);check("rankN-Hold-role-rejected",x,False)
for name,field,value in (("new-typed-dtype",72,5),("extended-rank",0,5),("new-graph-operation",5,81),("encoded-public-count",25,2)):
 x=blank();descriptor(x,field,value);check(name+"-rejected",x,False)
x=blank();descriptor(x,38,0);descriptor(x,0,65);check("dead-descriptor-not-treated-as-live",x,True)
check("truncated-full-owner-rejected",blank()[:-1],False)
dump(root/"domain-controls.json",dict(status="PASS_SYNTHETIC_SOURCE_DOMAIN_CONTROLS",controls=controls,control_count=len(controls),
 original_Memory_class_sha256=sha(memory_text.encode()),synthetic_metadata_only=True,native_executed=False,Torch_executed=False,
 original_complete_Owner_and_numeric_predicates_not_executed=True))
inventory={}
for name,text in p["files"].items():
 raw=(root/name).read_bytes();need(raw==text.encode(),"every staged source remains exact")
 inventory[name]=dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+bytes([0])+raw).hexdigest())
report=dict(status="PASS_SOURCE_ONLY_PUBLIC2541_DERIVATION_AND_DOMAIN_CONTROLS",native_executed=False,Torch_executed=False,
 current_complete_build_binding_not_executed=True,full_current_source_inverse_not_executed=True,
 files=inventory,source_inverse=proof,original_cases=2541,original_protocol_controls=82,original_allocation_recoveries=4,
 synthetic_domain_controls=len(controls),previous_source_binding_whole_inverse_exact=True,
 prior_domain_wrong_Saved_table4_not_executed=True,exact_current_offset_fields={"Tensor":[1,4],"Saved":[5,5]},
 shared_private_prefix_modified=False)
dump(root/"report.json",report)
print(json.dumps({"status":report["status"],"original_cases":2541,"original_protocol_controls":82,
 "synthetic_domain_controls":len(controls),"report_sha256":sha((root/"report.json").read_bytes()),
 "files":inventory},sort_keys=True))
