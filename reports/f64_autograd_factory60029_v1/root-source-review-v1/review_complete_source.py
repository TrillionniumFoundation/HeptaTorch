"""Independent complete-source/reverse-call review of F64 factory60029."""
import ast,gzip,hashlib,importlib.util,json,re,stat
from pathlib import Path
ROOT=Path("/tmp/heptatorch-factory3485-root-review-c10d-v38")
PARENT=Path("/workspace/scratch/c10d27f434b9/portable3478-int64-argument-v2/repository/tools/current_runtime/typed_overlap_training3478_int64_argument_v1/out/aggregate.hepta")
GIT={
 "source.py":"8aa0c636cbb407ed485aa74ff13d114250f580be",
 "fixture_routes.py":"3545456c7bb6d6facfdcad0896f2c8afe61c8139",
 "source_relations.py":"07eec215e1657663b5b88754fa7a79b185de3bf6",
 "dispatch_domain.py":"2462af836fcd781a575c4a15a3ad2af517c15987",
}
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
def need(b,msg):
 if not b:raise ValueError(msg)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 before=p.lstat();need(stat.S_ISREG(before.st_mode) and not p.is_symlink(),"regular complete source")
 b=p.read_bytes();after=p.lstat()
 fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
 need(all(getattr(before,k)==getattr(after,k) for k in fields),"same physical source")
 need(len(b)==before.st_size,"full source length")
 return b,dict(zip(fields,(getattr(before,k) for k in fields)))
def bodies(b):
 need(b.startswith(HEADER),"whole header")
 out={};offset=len(HEADER)
 for m in re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",b,re.M|re.S):
  n=m[1].decode();need(n not in out and m.start()==offset,"all top-level bytes, no duplicate")
  out[n]=m[0];offset=m.end()
 need(offset==len(b) and HEADER+b"".join(out.values())==b,"all complete source bytes consumed")
 return out
def graph(f):
 forward={n:sorted(set(x.decode() for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',v))) for n,v in f.items()}
 reverse={n:[] for n in f}
 for n,cs in forward.items():
  for c in cs:
   if c in reverse:reverse[c].append(n)
 return forward,reverse
def write(p,b):
 with p.open("xb") as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,"complete output readback")
raws={};identities={}
for n,oid in GIT.items():
 raws[n],identities[n]=read(ROOT/"inputs"/n)
 need(git(raws[n])==oid,"fixed published whole Git blob "+n);ast.parse(raws[n])
parent,parent_identity=read(PARENT)
need(pin(parent)=={"bytes":11523263,"sha256":"e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921"},"exact complete parent")
spec=importlib.util.spec_from_file_location("root_review_f64_source",ROOT/"inputs/source.py")
producer=importlib.util.module_from_spec(spec);spec.loader.exec_module(producer)
candidate,producer_proof=producer.transform(parent)
need(pin(candidate)=={"bytes":11574785,"sha256":"97bb8f85f8a969287740d79619f76ae28a9ddccd8d38ecb53111063a59b5585c"},"entire fixed3485 source")
old,new=bodies(parent),bodies(candidate)
need(len(old)==3478 and len(new)==3485,"complete function populations")
changed=[n for n in old if old[n]!=new.get(n)]
need(set(changed)=={"command","scalar_previous_typed_from_wire"},"only two original bodies changed")
added=[n for n in new if n not in old]
expected_added=["f64factory60029_previous_command","f64factory60029_previous_scalar_previous_typed_from_wire",
 "f64factory60029_parser","f64factory60029_from_wire","f64factory60029_command",
 "f64factory60029_scalar_typed_command","f64factory60029_typed_command"]
need(added==expected_added and list(new)[:3478]==list(old),"exact new suffix and original ordering")
recovered=HEADER+b"".join(old[n] if n in changed else new[n] for n in list(new)[:3478])
need(recovered==parent,"independent complete inverse")
f64_guard=(b'  f64ad_four:u64 = const() {"value":4}\n'
 b'  f64ad_non_f64:bool = compare.ne(v110,f64ad_four)\n'
 b'  f64ad_non_float:bool = bool.and(v119,f64ad_non_f64)\n')
half_old=b"  halfad_not_float1:bool = bool.and(f64ad_non_float,halfad_not_half)\n"
half_new=b"  halfad_not_float1:bool = bool.and(v119,halfad_not_half)\n"
legacy=old["scalar_previous_typed_from_wire"]
need(legacy.count(f64_guard)==1 and legacy.count(half_old)==1,"unique original F64 exception")
need(new["scalar_previous_typed_from_wire"]==legacy.replace(f64_guard,b"",1).replace(half_old,half_new,1),"exact legacy-only guard restoration; whole rest unchanged")
for n,prior in [("f64factory60029_previous_command","command"),("f64factory60029_previous_scalar_previous_typed_from_wire","scalar_previous_typed_from_wire")]:
 need(new[n].replace(("fn "+n+"(").encode(),("fn "+prior+"(").encode(),1)==old[prior],"whole original historical alias")
forward,reverse=graph(old);newforward,newreverse=graph(new)
chain=["scalar_previous_typed_from_wire","typed_from_wire","view_previous_typed_command",
 "scalar_previous_typed_command","typed_command","ua2019_entry"]
for below,above in zip(chain,chain[1:]):need(reverse[below]==[above],"exclusive complete original reverse caller "+below)
need(newreverse["scalar_previous_typed_from_wire"]==["typed_from_wire"],"legacy parser stays isolated from new explicit parser")
need(newreverse["f64factory60029_parser"]==["f64factory60029_from_wire"],"new parser exact single caller")
need(newreverse["f64factory60029_from_wire"]==["f64factory60029_command"],"new from-wire exact single caller")
for below,above in [("f64factory60029_command","f64factory60029_scalar_typed_command"),
 ("f64factory60029_scalar_typed_command","f64factory60029_typed_command"),
 ("f64factory60029_typed_command","command")]:
 need(newreverse[below]==[above],"new complete wrapper chain "+below)
need(newreverse["f64factory60029_previous_scalar_previous_typed_from_wire"]==[],"historical original parser alias is retained evidence only")
catalog={n:dict(pin(v),parent_unchanged=n in old and old[n]==v,callees=newforward[n],callers=newreverse[n]) for n,v in new.items()}
report=dict(schema="heptatorch.f64factory60029.root-complete-source-review.v1",
 status="PASS_INDEPENDENT_COMPLETE_SOURCE_INVERSE_AND_CALLER_ISOLATION_ONLY",
 reviewed_ref="e81cae5d0a2680ff521609f212de9ca5a12b849f",
 source_inputs={n:dict(pin(b),git_sha1=GIT[n],physical_identity=identities[n]) for n,b in raws.items()},
 parent=dict(pin(parent),physical_identity=parent_identity),candidate=pin(candidate),
 original_functions=3478,candidate_functions=3485,changed_original_functions=changed,
 added_functions=added,unchanged_original_functions=3476,whole_parent_inverse=True,
 original_parser_reverse_call_chain=chain,new_parser_reverse_call_chain=["f64factory60029_parser","f64factory60029_from_wire","f64factory60029_command","f64factory60029_scalar_typed_command","f64factory60029_typed_command","command"],
 exact_legacy_guard_restoration=True,complete_original_Half_BF16_other_parser_bytes_preserved=True,
 whole_historical_aliases_preserved=True,all_source_top_level_bytes_consumed=True,
 scope="Whole source identity, reversible transformation, exclusive parser callers and complete wrapper chain; call graph alone does not prove native numerical equivalence.",
 original_compiler_static_gates_rerun=False,native_built=False,native_executed=False,Torch_executed=False,
 default_runtime_changed=False,qualification_transferred=False,
 original_F64_1124_and_full35_native_populations_still_required=True)
for n,b in raws.items():need(read(ROOT/"inputs"/n)==(b,identities[n]),"entire fixed producer input unchanged")
need(read(PARENT)==(parent,parent_identity),"entire original parent unchanged")
out=ROOT/"actual";out.mkdir(exist_ok=False)
catalog_raw=enc(catalog);catalog_gz=gzip.compress(catalog_raw,compresslevel=9,mtime=0)
need(gzip.decompress(catalog_gz)==catalog_raw,"whole catalog gzip inverse")
report["all3485_function_catalog"]=dict(uncompressed=pin(catalog_raw),compressed=pin(catalog_gz))
write(out/"all3485-function-catalog.json.gz",catalog_gz)
write(out/"source-review.json",enc(report))
write(out/"producer-inverse.json",enc(producer_proof))
print(json.dumps({k:report[k] for k in ("status","parent","candidate","original_functions","candidate_functions","changed_original_functions","unchanged_original_functions","all3485_function_catalog","native_executed")},sort_keys=True),flush=True)
