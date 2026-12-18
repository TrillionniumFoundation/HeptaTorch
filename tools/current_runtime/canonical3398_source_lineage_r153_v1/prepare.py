"""Prepare an isolated complete source-lineage capsule; no HIA/runtime execution."""
import ast,base64,gzip,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
I=ROOT/"inputs"
AUDIT=Path("/dev/shm/heptatorch-audit-dispatch3398-r153-v2")
OLD=Path("/workspace/scratch/26f138161a0c/heptatorch-audit-r151/original33-prepare-v2/out/overlay/tools/current_runtime/successor_admission")
GATES=Path("/workspace/scratch/26f138161a0c/heptatorch-ng6-r151/sub-r153-shared-v2/source")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,"existing input differs: "+str(p))
 else:p.write_bytes(b)
 need(p.read_bytes()==b,"complete copied input: "+str(p))
def save(p,v):put(p,(json.dumps(v,sort_keys=True,indent=2)+"\n").encode())
def copy(p,name,wanted=None):
 b=p.read_bytes()
 if wanted is not None:need(pin(b)==wanted,"original input pin: "+name)
 put(I/name,b)
 return b
admission=json.loads((I/"new-source-admission.json").read_bytes())
for name in ["transition-a38-prepare-inverse.json","source-transition.json","complete-canonical800-a38-inverse.json"]:
 copy(OLD/name,"a38-"+name)
copy(AUDIT/"immediate3398-inverse.json","immediate3398-inverse.json")
copy(AUDIT/"sub3398-a38-whole-inverses.json","sub3398-a38-whole-inverses.json")
copy(GATES.parent/"out/whole-function-inverses.json","direct3398-a38-inverses.json",admission["whole_function_inverses"])
basis=copy(AUDIT/"run.py","basis-audit13-run.py",dict(bytes=19508,sha256="f3906354636feee51bf9e827a5a0f31995a31038d5ba509950f8e48ec80e2638"))
for filename in ("basis-source-checker.py","basis-call-checker.py","basis-dense-parser.py","basis-ssa-slot-checker.py"):
 path=GATES/"gates"/filename
 wanted=[v for k,v in admission["inputs"].items() if k.endswith("/gates/"+filename)]
 need(len(wanted)==1,"one original helper pin")
 copy(path,"gates/"+filename,wanted[0])
copy(GATES/"compose.py","basis-compose.py",next(v for k,v in admission["inputs"].items() if k.endswith("/source/compose.py")))
original=(I/"transition.py").read_bytes()
previous=(I/"transition-a38-prepare.py").read_bytes()
need(pin(original)==dict(bytes=6898,sha256="db7db708330a2c886a7b6c56e6088d65e1ae6d003b9927ec88110ec035c45391"),"whole original transition")
need(pin(previous)==dict(bytes=7232,sha256="b5ff05b997a032df5e6e41175951ec43a94d3ed581af3ee8d02bec9cdb920e8f"),"whole original29 transition")
text=previous.decode()
start=text.index('    need(component_admission["status"]')
end=text.index("    changed = ",start)
before=text[start:end]
object_sha=hashlib.sha256(json.dumps(admission,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
after='''    need(component_admission["schema"] == "heptatorch.f64-two-leaf-subtraction.source-admission.r152.v1"
         and component_admission["status"] == "PASS_FULL3398_SOURCE_AND_COMPLETE_PARENT_INVERSE"
         and component_admission["source"] == {"bytes": len(candidate), "sha256": sha(candidate)}
         and component_admission["functions"] == len(new) == 3398
         and component_admission["whole_parent_inverse_exact"] is True
         and component_admission["all_original_SSA_function_checks"] == len(new)
         and component_admission["strict_original_parser"]["functions"] == len(new)
         and component_admission["original_call_ABI_and_DAG"] == %r
         and component_admission["whole_function_inverses"] == %r
         and component_admission["all_inputs_unchanged"] is True
         and component_admission["audit"] == {"process_attempts": 0, "network_attempts": 0}
         and sha(json.dumps(component_admission, sort_keys=True, separators=(",", ":"),
                            allow_nan=False).encode()) == %r,
         "the whole actual3398 original-SSA/dense-parser/call-ABI/DAG and parent-inverse admission is required")
'''%(admission["original_call_ABI_and_DAG"],admission["whole_function_inverses"],object_sha)
need(text.count(before)==1,"one whole admission block")
derived=text.replace(before,after,1).encode()
need(derived.replace(after.encode(),before.encode(),1)==previous,"whole new-to29 helper inverse")
def body(raw,name):
 tree=ast.parse(raw);node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
 return b"".join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
need(body(original,"restore")==body(previous,"restore")==body(derived,"restore"),"every byte of original restore preserved")
put(ROOT/"transition3398.py",derived)
save(ROOT/"whole-helper-inverse.json",dict(schema="heptatorch.canonical3398.helper-whole-inverse.r153.v1",
 original17=pin(original),previous29=pin(previous),effective=pin(derived),
 complete_previous_file=previous.decode(),complete_effective_file=derived.decode(),
 edits=[dict(before=before,after=after,count=1)],original_restore=pin(body(original,"restore")),
 complete_original_restore_unchanged=True,whole_effective_to_previous_inverse=True,
 actual_component_admission=pin((I/"new-source-admission.json").read_bytes()),
 actual_component_canonical_object_sha256=object_sha,numerical_qualification_transferred=False))
tree=ast.parse(basis);lines=basis.decode().splitlines(keepends=True)
wanted=("need","pin","read","functions","source_prefix","whole_source_bridge")
parts=[]
for name in wanted:
 node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
 parts.append((name,"".join(lines[node.lineno-1:node.end_lineno])))
constants=[]
for n in tree.body:
 if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ("SOURCE","PARENT","A38","CANONICAL"):
  constants.append("".join(lines[n.lineno-1:n.end_lineno]))
bridge=('"""Unchanged pure whole-source bridge extracted from the actual original13 gate."""\n'
        'import hashlib,json,re\nfrom pathlib import Path\nHERE=Path(__file__).resolve().parent/"inputs"\n'
        +"".join(constants)+"\n\n"+"\n\n".join(x[1].rstrip("\n") for x in parts)+"\n")
put(ROOT/"source_bridge.py",bridge.encode())
save(ROOT/"bridge-extraction.json",dict(schema="heptatorch.complete-original-source-bridge-extraction.r153.v1",
 basis=pin(basis),effective=pin(bridge.encode()),functions={n:pin(s.encode()) for n,s in parts},
 whole_function_bodies_unchanged=True,original_top_level_runner_executed=False))
archive={}
pins={"actual3398.hepta":dict(bytes=11133315,sha256="8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d"),
 "actual3397.hepta":dict(bytes=11127081,sha256="a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569"),
 "canonical800.hepta":dict(bytes=2664217,sha256="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")}
for name,wanted in pins.items():
 raw=(AUDIT/name).read_bytes();need(pin(raw)==wanted,"whole original source "+name)
 packed=gzip.compress(raw,compresslevel=9,mtime=0);encoded=base64.b64encode(packed)+b"\n";parts=[]
 for index,start in enumerate(range(0,len(encoded),400000)):
  chunk=encoded[start:start+400000];rel="archives/"+name+".part-%02d.b64"%index
  put(I/rel,chunk);parts.append(dict(path=rel,**pin(chunk)))
 archive[name]=dict(source=pin(raw),gzip=pin(packed),base64=pin(encoded),parts=parts)
save(I/"source-archives.json",archive)
print(json.dumps(dict(status="PREPARED_PURE_SOURCE_INPUTS_AND_EXACT_HELPER_DERIVATION",
 helper=pin(derived),bridge=pin(bridge.encode()),source_archives={k:dict(source=v["source"],parts=len(v["parts"])) for k,v in archive.items()},
 original_restore=pin(body(original,"restore"))),sort_keys=True))

