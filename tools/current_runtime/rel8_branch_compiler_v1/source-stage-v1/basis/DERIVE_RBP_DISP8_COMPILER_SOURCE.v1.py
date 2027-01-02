#!/usr/bin/env python3
"""Derive only RBP MOV64 disp8 encoding from the exact current MOV32 ABI3 source."""
from pathlib import Path
from types import FunctionType
import argparse,ast,hashlib,importlib.util,json,re,sys,time
sys.dont_write_bytecode=True
EXPECTED={
 "fixed-heptatorch/tools/current_runtime/build.py":(18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"),
 "mov32-source-v2/compiler/authoring.txt":(100542,"c390b9fd2d574678e092ad574ca6944e7d46ea99afb76e3792af0b9bcf6ceef3"),
 "mov32-source-v2/compiler/source.hepta":(491392,"74008f4fbdf48128788ce1403c5db5e4210c4dad349fd4cd1594ff655767dce8"),
 "mov32-source-v2/compiler/functions.json":(3225,"f2269c179e48a66d6a030ed305c9872872ad4fa6fd5d09aed1fb5a64143ae1b7"),
 "mov32-source-v2/REPORT.json":(68879,"083ffc5a0c0b522d47f77e8fe0d731c7f4cfe5728714062b185419978f9c637b"),
 "fixed-heptatorch/tools/stack_budget/bootstrap.py":(8948,"8708f964de9c8812f94485e9841dede00d52af1c17225a496da2665a2e141f2b"),
 "controls/RECOVER_ORIGINAL_ABI3_COMPILER_SOURCE.py":(8947,"58b9cc2f545a7cbb2989acd67fe340df1c2932a79dbe1676e2cffc8d10fda48b"),
 "controls/FIXED_UPSTREAM34.json":(8010,"5a91880c43263999099914126195d5d7959bd859a3dd40266741e4310adb1092"),
}
OLD="    emit(o, w, 128 + reg * 8 + base)\n    emit4(o, w, disp)"
NEW="    d = disp & 4294967295\n    if base == 5 and reg <= 7 and (opcode == 137 or opcode == 139):\n        if d <= 127 or d >= 4294967168:\n            emit(o, w, 64 + reg * 8 + base)\n            emit(o, w, d & 255)\n            return 0\n    emit(o, w, 128 + reg * 8 + base)\n    emit4(o, w, disp)"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,raw,name):
 m=importlib.util.module_from_spec(importlib.util.spec_from_loader(name,loader=None));m.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True),m.__dict__);return m
def fnmap(raw):
 text=raw.decode();nodes=ast.parse(text).body
 assert all(isinstance(n,ast.FunctionDef) for n in nodes)
 return {n.name:ast.get_source_segment(text,n) for n in nodes}
def hiamap(raw):
 matches=list(re.finditer(rb"^(fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n.*?^end\n)",raw,re.M|re.S))
 assert raw[:matches[0].start()]==b"hia-asm.v1 hepta.hia.program.v8 selfhost\n"
 assert all(not raw[a.end():b.start()].strip() for a,b in zip(matches,matches[1:]))
 assert not raw[matches[-1].end():].strip()
 d={m.group(2).decode():m.group(1) for m in matches};assert len(d)==len(matches)
 return d
def main():
 start=time.monotonic();cpu=time.process_time()
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 root=a.root.resolve(strict=True);out=a.output.absolute();assert not out.exists();out.mkdir(parents=True,exist_ok=False)
 reader_raw=(root/"controls/RECOVER_ORIGINAL_ABI3_COMPILER_SOURCE.py").read_bytes()
 assert (len(reader_raw),sha(reader_raw))==EXPECTED["controls/RECOVER_ORIGINAL_ABI3_COMPILER_SOURCE.py"]
 R=load(root/"controls/RECOVER_ORIGINAL_ABI3_COMPILER_SOURCE.py",reader_raw,"fixed_source_reader")
 raw={};bindings={}
 for rel,want in EXPECTED.items():raw[rel],bindings[rel]=R.read(root/rel,want)
 _,controller=R.read(Path(__file__).resolve())
 index=json.loads(raw["controls/FIXED_UPSTREAM34.json"]);assert len(index["files"])==34
 for row in index["files"]:
  rel="fixed-upstream/"+row["path"];b,q=R.read(root/rel,(row["bytes"],row["sha256"]));assert q["git_blob_sha"]==row["git_blob_sha"];bindings[rel]=q
 parent_report=json.loads(raw["mov32-source-v2/REPORT.json"])
 assert parent_report["status"]=="PASS" and parent_report["whole_128_HIA_ABIs_preserved"] is True
 assert parent_report["changed_authoring_functions"]==["instruction"]
 assert parent_report["candidate_authoring"]["sha256"]==EXPECTED["mov32-source-v2/compiler/authoring.txt"][1]
 assert parent_report["candidate_HIA"]["sha256"]==EXPECTED["mov32-source-v2/compiler/source.hepta"][1]
 before=raw["mov32-source-v2/compiler/authoring.txt"];parent_functions=fnmap(before)
 assert len(parent_functions)==128
 target=parent_functions["mem"]
 assert target.count(OLD)==1
 candidate_fn=target.replace(OLD,NEW)
 assert candidate_fn.replace(NEW,OLD)==target
 text=before.decode();assert text.count(target)==1
 after=text.replace(target,candidate_fn).encode()
 assert after.decode().replace(candidate_fn,target).encode()==before
 candidate_functions=fnmap(after)
 assert list(candidate_functions)==list(parent_functions)
 changed=[n for n in parent_functions if parent_functions[n]!=candidate_functions[n]]
 assert changed==["mem"]
 sys.path.insert(0,str(root/"fixed-upstream"))
 from tools import generate_hia_selfhost as G
 from hepta.hia_agent_assembly import render_assembly,assemble_program
 ns=dict(G.document.__globals__,source_program=lambda:after.decode())
 doc,names=FunctionType(G.document.__code__,ns)(compact=True)
 candidate_hia=render_assembly(doc).encode()
 assert assemble_program(candidate_hia).as_dict()==doc
 old_hia=raw["mov32-source-v2/compiler/source.hepta"]
 old_bodies,new_bodies=hiamap(old_hia),hiamap(candidate_hia)
 old_names=json.loads(raw["mov32-source-v2/compiler/functions.json"])
 assert names==old_names
 assert list(old_bodies)==list(new_bodies)
 target_hia=names["mem"]
 assert [n for n in old_bodies if old_bodies[n]!=new_bodies[n]]==[target_hia]
 for n in old_bodies:
  assert old_bodies[n].split(b"\n")[0]==new_bodies[n].split(b"\n")[0]
 count={"functions":len(doc["functions"]),"blocks":sum(len(f["blocks"]) for f in doc["functions"]),
        "instructions":sum(len(b["ops"]) for f in doc["functions"] for b in f["blocks"]),
        "source_bytes":len(candidate_hia),"maximum_block_parameters":max(len(b["params"]) for f in doc["functions"] for b in f["blocks"])}
 assert count["functions"]==128 and count["blocks"]<=2560 and count["source_bytes"]<=1048576 and count["maximum_block_parameters"]<=16
 assert all(len(f["blocks"])<=256 for f in doc["functions"])
 comp=out/"compiler";comp.mkdir()
 (comp/"authoring.txt").write_bytes(after);(comp/"source.hepta").write_bytes(candidate_hia)
 (comp/"functions.json").write_text(json.dumps(names,indent=2)+"\n")
 original_partition=raw["fixed-heptatorch/tools/stack_budget/bootstrap.py"].decode()
 begin="raw=(S/'compiler/source.hepta').read_bytes();assert sha(raw)==adapt['compiler']['source_sha256']\n"
 end="def compiler_generation(previous,linker,magic,label):\n"
 assert original_partition.count(begin)==original_partition.count(end)==1
 selected=original_partition[original_partition.index(begin):original_partition.index(end)]
 unitroot=out/"partition";unitroot.mkdir()
 env={"__builtins__":__builtins__,"S":out,"O":unitroot,"adapt":{"compiler":{"source_sha256":sha(candidate_hia)}},"sha":sha,"json":json,"re":re}
 exec(compile(selected,str(root/"fixed-heptatorch/tools/stack_budget/bootstrap.py")+"::unchanged_partition","exec"),env)
 partition=env["partition"];assert partition["function_count"]==128
 B=load(root/"fixed-heptatorch/tools/current_runtime/build.py",raw["fixed-heptatorch/tools/current_runtime/build.py"],"original_module_envelope_parser")
 aggregate_envelope=B.parse_source(candidate_hia)
 unit_checks=[];unit_definitions={};unit_imports={}
 for unit in partition["units"]:
  b=(unitroot/(unit["name"]+".hepta")).read_bytes()
  checked=B.parse_source(b,unit=True)
  for name,body in checked["definitions"].items():
   assert name not in unit_definitions and body==new_bodies[name]
   assert checked["signatures"][name]==aggregate_envelope["signatures"][name]
   unit_definitions[name]=body
  for name,signature in checked["imports"].items():
   assert signature==aggregate_envelope["signatures"][name]
   unit_imports.setdefault(name,[]).append(unit["name"])
  unit_checks.append({"name":unit["name"],**R.pin(b),"counts":unit,"whole_original_module_envelope_parser_pass":True,"whole_typed_aggregate_body_equality":True})
 assert len(unit_checks)==2 and unit_definitions==new_bodies
 unchanged=[{"authoring_name":n,"hia_name":names[n],"authoring":R.pin(parent_functions[n].encode()),"HIA":R.pin(old_bodies[names[n]])} for n in parent_functions if n!="mem"]
 relation={"schema":"heptatorch.abi3.rbp-mov64-disp8.complete-relation.v1","old_authoring_complete":before.decode(),
  "new_authoring_complete":after.decode(),"old_HIA_complete":old_hia.decode(),"new_HIA_complete":candidate_hia.decode(),
  "exact_single_authoring_edit":{"function":"mem","old":OLD,"new":NEW,"occurrences":1},
  "old_function":target,"new_function":candidate_fn,"old_HIA_function":old_bodies[target_hia].decode(),"new_HIA_function":new_bodies[target_hia].decode(),
  "all127_other_complete_functions_identical":unchanged,"all128_signatures_unchanged":True,
  "original_partition_statements":selected,"partition":partition,
  "source_to_source_inverse_exact":True,"operand_domain":"All u64 opcode/reg/base/disp inputs; only RBP base5, register0..7, MOV64 opcodes137/139 and sign-extendible low32 displacement are shortened",
  "semantic_obligation":"REX.W MOV64 RBP+disp32 -> the same REX.W/opcode/register/RBP+disp8 only when signed displacement is in [-128,127]; complete fallback bytes unchanged",
  "emitter_scope":"Valid distinct output/workspace buffers with sufficient output capacity; original phase0 discovery, phase1 sizing and phase2 output use the same pure shortening predicate",
  "layout_and_relocations":"Actual emitted cursor and existing relocation rebuilding retained; complete machine validation remains required",
  "preserved_checks":["all original scanner/typing/SSA/CFG/Owner checks","all original source/object/unit/interface/stack caps","original ABI3 linker decoder"],
  "not_claimed":["self-hosting convergence","native compiler qualification","invalid-input compiler error ordering, arbitrary output/workspace aliasing or insufficient output capacity", "full machine and relocation equivalence","whole PyTorch rewrite"]}
 relation_pin=R.write_json(out/"COMPLETE_SOURCE_RELATION.json",relation)
 loaded={}
 up=(root/"fixed-upstream").resolve()
 for m in tuple(sys.modules.values()):
  filename=getattr(m,"__file__",None)
  if filename:
   path=Path(filename).resolve()
   if path.is_relative_to(up):
    rel="fixed-upstream/"+path.relative_to(up).as_posix();_,q=R.read(path);assert q==bindings[rel];loaded[rel]=q
 for rel,old in bindings.items():
  _,new=R.read(root/rel);assert old==new,rel
 _,own_after=R.read(Path(__file__).resolve());assert own_after==controller
 outputs={}
 for path in sorted(out.rglob("*")):
  if path.is_file():_,q=R.read(path);outputs[path.relative_to(out).as_posix()]=q
 report={"schema":"heptatorch.abi3.rbp-mov64-disp8.source-only.v1","status":"PASS","controller":controller,
  "inputs_before_after":bindings,"loaded_upstream_files":loaded,"outputs":outputs,"complete_source_relation":relation_pin,
  "parent_authoring":R.pin(before),"candidate_authoring":R.pin(after),"parent_HIA":R.pin(old_hia),"candidate_HIA":R.pin(candidate_hia),
  "changed_authoring_functions":changed,"changed_HIA_functions":[target_hia],"structure":count,"partition_checks":unit_checks,
  "whole_128_HIA_ABIs_preserved":True,"native_executed":False,"new_compiler_qualified":False,
  "whole_pytorch_rewrite_complete":False,"aggregate_cgroup_qualification":False,
  "elapsed_seconds":time.monotonic()-start,"process_CPU_seconds":time.process_time()-cpu}
 report_pin=R.write_json(out/"REPORT.json",report)
 print(json.dumps({"status":"PASS","report":report_pin,"candidate_HIA":R.pin(candidate_hia),"structure":count,"native_executed":False},sort_keys=True))
if __name__=="__main__":main()
