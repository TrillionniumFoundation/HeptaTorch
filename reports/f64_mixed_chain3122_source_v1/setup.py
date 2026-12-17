#!/usr/bin/env python3
import ast,hashlib,json,re,shutil,stat
from pathlib import Path
ROOT=Path("/workspace/scratch/26f138161a0c/heptatorch-f64-mixed3122-r114-v1")
BASIS=Path("/workspace/scratch/26f138161a0c/heptatorch-native-f64chain3118-r113-v2/repository")
PARENT=Path("/tmp/heptatorch-native-f64chain3118-actual-r113-v2/paired/native-first/runtime.hepta")
OLD="tools/current_runtime/f64_elementary_chain3118_v1"
NEW="tools/current_runtime/f64_mixed_chain3122_v1"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
def edits(raw,changes):
 out=raw.decode();rows=[]
 for before,after in changes:
  count=out.count(before);need(count>0 and before!=after and after not in out,"exact source edit "+before)
  out=out.replace(before,after);rows.append(dict(before=before,after=after,count=count))
 inv=out
 for e in reversed(rows):
  need(inv.count(e["after"])==e["count"],"whole inverse count");inv=inv.replace(e["after"],e["before"])
 need(inv.encode()==raw,"complete composer inverse");return out.encode(),rows
raw=PARENT.read_bytes();need(pin(raw)==dict(bytes=10198862,sha256="2f459dee64084f28ef26bacbb47f25bab8c6a634d96bb5e9a712372ae287a05d"),"exact complete parent")
fs={r.group(1).decode():r.group() for r in re.finditer(rb"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n",raw,re.M|re.S)}
need(len(fs)==3118,"whole parent population")
repo=ROOT/"repository";need(not repo.exists(),"fresh isolated source");repo.mkdir()
copied={}
for p in sorted(BASIS.rglob("*")):
 if not p.is_file():continue
 need(not p.is_symlink() and p.stat().st_nlink==1,"ordinary source")
 rel=p.relative_to(BASIS).as_posix();target=repo/(NEW+rel[len(OLD):] if rel.startswith(OLD+"/") else rel);target.parent.mkdir(parents=True,exist_ok=True)
 shutil.copy2(p,target);need(target.read_bytes()==p.read_bytes(),"whole copied dependency");copied[rel]=pin(p.read_bytes())
here=repo/NEW
basis_compose=(here/"compose.py").read_bytes();(here/"basis-elementary3118-compose.py").write_bytes(basis_compose)
pairs=[
 ('"""Apply the complete F64 elementary-chain increment to the exact unified3112 source."""','"""Apply the complete readonly mixed-chain increment to the exact elementary3118 source."""'),
 ('PARENT=dict(bytes=10173445,sha256="2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17")','PARENT=dict(bytes=10198862,sha256="2f459dee64084f28ef26bacbb47f25bab8c6a634d96bb5e9a712372ae287a05d")'),
 ('"whole fixed unified3112"','"whole fixed elementary3118"'),
 ('"f64_elementary_chain_graft"','"f64_mixed_chain_graft"'),
 ('len(old)==3112,"full parent3112 census"','len(old)==3118,"full parent3118 census"'),
 ('len(after)==3118','len(after)==3122'),
 ('"complete current3118 population"','"complete current3122 population"'),
 ('"all other3109 original bodies unchanged"','"all other3116 original bodies unchanged"'),
 ('readonly_roots += [g.PREFIX+"parent_geometry_valid",g.PREFIX+"local_node_valid",g.PREFIX+"input_valid"]','readonly_roots += ["f64elementary3112_parent_geometry_valid","f64elementary3112_local_node_valid","f64elementary3112_input_valid","f64inplacead_node_valid",g.PREFIX+"step_valid",g.PREFIX+"chain_valid"]\n    readonly_roots=list(dict.fromkeys(readonly_roots))'),
 ('"heptatorch.f64-elementary-chain3118.source.v1"','"heptatorch.f64-mixed-chain3122.source.v1"'),
 ('functions=3118','functions=3122'),
 ('unchanged_parent_functions=3109','unchanged_parent_functions=3116'),
]
new_compose,rows=edits(basis_compose,pairs);(here/"compose.py").write_bytes(new_compose)
dump(here/"composer-inverse.json",dict(schema="heptatorch.f64-mixed-chain3122.composer-whole-inverse.v1",basis=pin(basis_compose),derived=pin(new_compose),edits=rows,complete_inverse=True))
graft=(ROOT/"graft.py").read_bytes();(here/"graft.py").write_bytes(graft)
names=("f64elementary3112_input_valid","f64inplacead_node_valid","f64elementary3112_parent_geometry_valid","f64elementary3112_local_node_valid","f64inplacead_leaf_valid","f64mmad2806_previous_f64ad_node_valid","f64mmad2806_clone_valid","f64ad_geometry","f64ad_binding_valid","gradient_shape_matches","f64ad_saved_valid","f64mmad2806_clone_saved_empty")
dump(here/"original-functions.json",dict(schema="heptatorch.f64-mixed-chain3122.complete-borrowed-functions.v1",parent=pin(raw),functions={n:fs[n].decode() for n in names},pins={n:pin(fs[n]) for n in names}))
original=(here/"basis-paired2806.py").read_bytes()
proof=json.loads((here/"paired-build-inverse.json").read_bytes())
new_after=[
 'PARENT_SHA = "2f459dee64084f28ef26bacbb47f25bab8c6a634d96bb5e9a712372ae287a05d"',
 '== 3118, "complete 3118 parent function census"',
 '"functions": 3118',
 'count == 3122',
 '"f64-mixed-chain3122-v1"',
 '"hiaf64mixed3122"',
 '"provided_exact_3118"',
 '"heptatorch.f64-mixed-chain3122.paired-build.v1"',
 '"PASS_F64_MIXED_CHAIN3122_PAIRED_COLD_BUILD_ONLY"',
 '"FAIL_F64_MIXED_CHAIN3122_BUILD"',
]
need(len(proof["edits"])==len(new_after)==10,"ten explicit original builder scope edits")
builder,bedits=edits(original,[(e["before"],after) for e,after in zip(proof["edits"],new_after,strict=True)])
(here/"paired-build-derived.py").write_bytes(builder)
dump(here/"paired-build-inverse.json",dict(schema="heptatorch.f64-mixed-chain3122.paired-whole-inverse.v1",basis=pin(original),derived=pin(builder),edits=bedits,original_cold_predicates_unchanged=True))
(here/"README.md").write_text("# F64 mixed linear-chain admission3122\n\nExact predecessor: elementary3118 source 2f459dee64084f28ef26bacbb47f25bab8c6a634d96bb5e9a712372ae287a05d.\n\nTwo readonly admission functions change. Two new complete step/chain helpers and two exact whole original aliases are added. Every other3116 original function is byte-identical, and the complete old source is recovered by reversing both replacements and removing the appended helpers.\n\nThe bounded walk admits only full F64 requires-grad leaves and original fully validated tags3/6/51,12–15,17. Every edge retains its original complete geometry, binding, Saved, field, Storage, Version, and strictly descending parent predicates. The elementary node entry remains elementary-only. No two-parent matmul DAG is added; arithmetic, VJP, accumulation, release, SGD and f64ad_step are unchanged.\n\nA new exact3118 normal12 cohort demonstrated all clone/tanh to square/scalar-multiply forward calls returning5 with whole Owner rollback; those original failures remain separately saved. Source/cold success alone does not claim new numerical qualification. Original48 and new mixed-chain reference must qualify the same resulting image.\n\nThe complete actual Library/archive evidence and finite qualification are separate from this source package. Full PyTorch replacement remains open.\n")
for p in repo.rglob("*.py"):ast.parse(p.read_bytes())
lock={str(p.relative_to(repo)):pin(p.read_bytes()) for p in sorted(repo.rglob("*")) if p.is_file() and p!=here/"inputs-lock.json"}
dump(here/"inputs-lock.json",dict(schema="heptatorch.f64-mixed-chain3122.whole-inputs.v1",files=lock))
report=dict(schema="heptatorch.f64-mixed-chain3122.source-setup.v1",parent=pin(raw),copied_basis_files=copied,files={str(p.relative_to(repo)):dict(**pin(p.read_bytes()),mode=stat.S_IMODE(p.stat().st_mode)) for p in sorted(repo.rglob("*")) if p.is_file()},all_python_AST=True,complete_composer_inverse=True,complete_builder_inverse=True)
dump(ROOT/"source-setup.json",report);print(json.dumps(dict(files=len(report["files"]),parent=report["parent"],graft=pin(graft),compose=pin(new_compose)),sort_keys=True),flush=True)
