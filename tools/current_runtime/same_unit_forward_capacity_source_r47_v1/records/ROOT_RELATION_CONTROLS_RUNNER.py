import hashlib,json,resource,sys,time,types
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));resource.setrlimit(resource.RLIMIT_CPU,(30,30));q=json.loads("".join(sys.argv[1:]));start=time.monotonic()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
mods={}
for name,raw in q["modules"].items():
 m=types.ModuleType("_root_capacity_"+name);m.__file__="/memory/"+name;exec(compile(raw,m.__file__,"exec"),m.__dict__);mods[name]=m
spec=json.loads(q["spec_raw"]);B=mods["BLOCK_ALPHA.original.py"];T=mods["TRANSFORM.py"];V=mods["VERIFY.py"];C=mods["CONTROLS.py"]
proof=V.verify_spec(spec,B);controls=C.run(spec,B,V,T)
assert proof["instructions_removed"]==708 and proof["blocks_removed"]==27 and proof["ABI_changed"]is False
assert controls["positive_count"]==3 and controls["negative_count"]==15 and all(x["rejected"]for x in controls["negative"])
print(json.dumps(dict(schema="r47.two-forward.root-in-memory-controls.v1",status="PASS_TWO_FORWARDING_RELATIONS_AND_ORIGINAL_MUTATIONS",elapsed_seconds=time.monotonic()-start,spec=pin(q["spec_raw"].encode()),modules={n:pin(r.encode())for n,r in q["modules"].items()},whole_relation_proof=pin(enc(proof)),pairs=[{k:r[k]for k in("canonical_name","duplicate_name","canonical","duplicate","wrapper","normalized","instructions_before","instructions_after","blocks_before","blocks_after","complete_body_after_header_byte_equal")}for r in proof["pairs"]],controls=controls,source_written=False,compiler_executed=False,native_executed=False,new_stack_or_image_qualification=None),sort_keys=True),flush=True)
