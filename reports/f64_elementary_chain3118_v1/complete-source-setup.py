#!/usr/bin/env python3
import ast,hashlib,json,os,pathlib,shutil
P=pathlib.Path
ROOT=P("/dev/shm/heptatorch-f64elementary-chain3118-r105-v1")
REPO=ROOT/"repository"
HERE=REPO/"tools/current_runtime/f64_elementary_chain3118_v1"
OLD=P("/tmp/heptatorch-root-unified3112-r111-v1/repository")
OLDMOD=OLD/"tools/current_runtime/unified3112_v1"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
def copy(src,dst):
 b=src.read_bytes();mode=src.stat().st_mode&0o777
 assert not dst.exists(),str(dst)
 dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b);dst.chmod(mode)
 assert dst.read_bytes()==b and dst.stat().st_mode&0o777==mode
 return dict(original=str(src),path=str(dst),**pin(b),mode=oct(mode))
deps=json.loads((OLDMOD/"build-dependencies.json").read_bytes())
names=list(deps["project_inputs"])
names += ["tools/current_runtime/common2764_bool_bitwise_v1/compose.py",
"tools/current_runtime/f64_autograd_retained_v1/source-checker.py",
"tools/current_runtime/f64_autograd_retained_v1/compose.py",
"tools/current_runtime/unified_isfinite_logical_not_v1/routes_original.py",
"tools/current_runtime/rankn_readonly_validation_v1/compose.py",
"tests/common2019_original35_v1/source-contract.json",
"tools/current_runtime/rankn_matmul_current3082_v1/basis-call-checker.py",
"tools/current_runtime/f64_elementary3089_v1/compose.py"]
rows=[copy(OLD/n,REPO/n) for n in names]
for n in ("build.py","basis-paired2806.py","build-dependencies.json"):
 rows.append(copy(OLDMOD/n,HERE/n))
original=(HERE/"basis-paired2806.py").read_bytes()
assert pin(original)==dict(bytes=13997,sha256="a14402a858115c1e59d4447b2799ee923aece367f50f93dd70157b6dac52e8e3")
edits=[
('PARENT_SHA = "2a58b7e5394e099c45f157e5f653d542652082e539e4be7433a3b070a27516d8"',
 'PARENT_SHA = "2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17"'),
('== 2774, "complete 2774 parent function census"','== 3112, "complete 3112 parent function census"'),
('"functions": 2774','"functions": 3112'),
('count == 2806','count == 3118'),
('"typed-matmul2806-v1"','"f64-elementary-chain3118-v1"'),
('"hiatypedmm"','"hiaf64elemchain3118"'),
('"provided_exact_2774"','"provided_exact_3112"'),
('"heptatorch.typed-matmul2806.paired-build.v1"','"heptatorch.f64-elementary-chain3118.paired-build.v1"'),
('"PASS_TYPED_MATMUL2806_PAIRED_COLD_BUILD_ONLY"','"PASS_F64_ELEMENTARY_CHAIN3118_PAIRED_COLD_BUILD_ONLY"'),
('"FAIL_TYPED_MATMUL2806_BUILD"','"FAIL_F64_ELEMENTARY_CHAIN3118_BUILD"')]
current=original.decode();proof=[]
for a,b in edits:
 assert current.count(a)==1 and b not in current
 current=current.replace(a,b);proof.append(dict(before=a,after=b,count=1))
inverse=current
for e in reversed(proof):
 assert inverse.count(e["after"])==1
 inverse=inverse.replace(e["after"],e["before"])
assert inverse.encode()==original
(HERE/"paired-build-derived.py").write_text(current)
dump(HERE/"paired-build-inverse.json",dict(schema="heptatorch.f64-elementary-chain3118.paired-whole-inverse.v1",
 basis=pin(original),derived=pin(current.encode()),edits=proof,original_cold_predicates_unchanged=True))
rows.append(copy(P("/tmp/heptatorch-root-unified3112-r111-v1/original-process.py"),ROOT/"original-process.py"))
readme="""# F64 elementary AD chains on the complete unified3112 source

This successor addresses the three observed F64 nonleaf-neg failures in the original 48-case normal graph suite. The complete original 3112 native run, its 42 mismatches, all requests, full Owner snapshots and independent pure replay remain separately retained.

Only unary, binary and f64inplacead_node_valid change. The two public arithmetic wrappers change one input-validator call each. A complete local node validator retains every original field, geometry, Saved, binding, Storage and Version predicate. A bounded descending-ID walk validates every elementary parent and ends only at the entire unchanged leaf validator. Three full old bodies remain under explicit aliases; the other 3109 parent functions are byte-identical. New validators perform no writes.

This increment admits chains of neg, scalar multiply and square ending at a supported F64 leaf. It does not reuse runtime qualification from another image. It does not change arithmetic, VJP, accumulation, retain/clear, release, f64ad_step, SGD or other dtype routes. The original 48 numerical/lifecycle observer must execute on the final full HIA and ELF.

The build preserves the complete 13997-byte original paired builder through ten counted literal scope edits and a full inverse. All original source/object/tool/linker comparisons, two cold compiler passes and complete output inventory remain unchanged.
"""
(HERE/"README.md").write_text(readme)
lock={"schema":"heptatorch.f64-elementary-chain3118.complete-inputs.v1","files":{}}
for p in sorted(REPO.rglob("*")):
 if p.is_file():
  if p.suffix==".py":ast.parse(p.read_bytes())
  lock["files"][p.relative_to(REPO).as_posix()]=pin(p.read_bytes())
dump(HERE/"inputs-lock.json",lock)
dump(ROOT/"source-materialization.json",dict(copies=rows,all_whole_bytes_and_modes_equal=True,files=len(lock["files"])+1,
 current_code={p.name:pin(p.read_bytes()) for p in HERE.iterdir() if p.is_file()}))
print(json.dumps(dict(status="PASS_SOURCE_AST_COPY_AND_WHOLE_BUILDER_INVERSE",files=len(lock["files"])+1,root=str(ROOT))))
