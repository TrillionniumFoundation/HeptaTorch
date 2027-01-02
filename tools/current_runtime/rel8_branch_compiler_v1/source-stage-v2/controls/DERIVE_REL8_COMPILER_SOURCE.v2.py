#!/usr/bin/env python3
"""Lower the fixed rel8 authoring candidate with the original HIA generator and two-unit parser."""
from pathlib import Path
from types import FunctionType
import argparse,ast,hashlib,importlib.util,json,re,sys,time
sys.dont_write_bytecode=True
EXPECTED_BASIS={
 "compiler/authoring.txt":(100773,"bc717b175eddbf45ee0dcccd9cd00dfa7ddddde37c37bb2575ff63ba4da7ba17"),
 "compiler/source.hepta":(492654,"d4eacb7bbce4d8a370e956cdf8fd40d8239f8c559c05fe4f4b08b15fcd405bcb"),
 "compiler/functions.json":(3225,"f2269c179e48a66d6a030ed305c9872872ad4fa6fd5d09aed1fb5a64143ae1b7"),
 "REPORT.json":(68782,"4d8ba6a5513b2833a3cef2dd6e08f44360da53831f1789291d4be74334288239"),
}
EXPECTED_ORIGINAL={
 "fixed-heptatorch/tools/current_runtime/build.py":(18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"),
 "fixed-heptatorch/tools/stack_budget/bootstrap.py":(8948,"8708f964de9c8812f94485e9841dede00d52af1c17225a496da2665a2e141f2b"),
 "controls/RECOVER_ORIGINAL_ABI3_COMPILER_SOURCE.py":(8947,"58b9cc2f545a7cbb2989acd67fe340df1c2932a79dbe1676e2cffc8d10fda48b"),
 "controls/FIXED_UPSTREAM34.json":(8010,"5a91880c43263999099914126195d5d7959bd859a3dd40266741e4310adb1092"),
}
EXPECTED_CONTROLS={
 "AUTHORING_CANDIDATE.txt":(105593,"6e1833fc0d70649ea1406f2c1af29f5852c3a7f8ec69072fdecedcea9bfa688b"),
 "COMPLETE_AUTHORING_RELATION.json":(279032,"7a1d24f03a123d9f63486a96bf97c259c89ac11da57744bcc700a5dd5392ff34"),
 "FINITE_CHECKER_REPORT.json":(1416,"3dbdce52b05ca6c2eccc9bc067fe7a9326eb7ed4153f8fb9770c98faca0d054b"),
 "FINITE_LAYOUT_PROOF.json":(286297,"501e6e4743f236cfb0c2cdda39c75d5c337c35a1a6723c2f178b8b717e2e4a50"),
 "CHECK_ACTUAL_AUTHORING_REL8.v4.js":(17310,"231c63b2f69d2d199c582de4ff568c228496f6d6fbc17017fd4f9d76d47670b1"),
}
CHANGED=["compile","parse_block","edge","instruction","function_start","relocation","fix_all"]
ADDED=["rel8_block_jump","rel8_false_edge_begin","rel8_false_edge_patch","rel8_prefix_before","rel8_layout","rel8_write"]
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,raw,name):
 m=importlib.util.module_from_spec(importlib.util.spec_from_loader(name,loader=None));m.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True),m.__dict__);return m
def fnmap(raw):
 text=raw.decode();nodes=ast.parse(text).body
 assert all(isinstance(n,ast.FunctionDef) for n in nodes)
 d={n.name:ast.get_source_segment(text,n) for n in nodes};assert len(d)==len(nodes)
 return d
def hiamap(raw):
 matches=list(re.finditer(rb"^(fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n.*?^end\n)",raw,re.M|re.S))
 assert matches and raw[:matches[0].start()]==b"hia-asm.v1 hepta.hia.program.v8 selfhost\n"
 assert all(not raw[a.end():b.start()].strip() for a,b in zip(matches,matches[1:]))
 assert not raw[matches[-1].end():].strip()
 d={m.group(2).decode():m.group(1) for m in matches};assert len(d)==len(matches)
 return d,matches
def scoped(text,e,key1,key2):
 f=fnmap(text.encode())[e["function"]]
 assert f.count(e[key1])==e["occurrences"] and text.count(f)==1
 return text.replace(f,f.replace(e[key1],e[key2]))
def rebuild_against(template,matches,new_bodies):
 pieces=[];at=0
 for m in matches:
  pieces.extend([template[at:m.start()],new_bodies[m.group(2).decode()]])
  at=m.end()
 pieces.append(template[at:]);return b"".join(pieces)
def main():
 start=time.monotonic();cpu=time.process_time()
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--original-root",type=Path,required=True);p.add_argument("--basis-root",type=Path,required=True)
 p.add_argument("--controls",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 root=a.original_root.resolve(strict=True);basis=a.basis_root.resolve(strict=True);control=a.controls.resolve(strict=True)
 out=a.output.absolute();assert not out.exists();out.mkdir(parents=True,exist_ok=False)
 reader_path=root/"controls/RECOVER_ORIGINAL_ABI3_COMPILER_SOURCE.py";reader_raw=reader_path.read_bytes()
 assert (len(reader_raw),sha(reader_raw))==EXPECTED_ORIGINAL["controls/RECOVER_ORIGINAL_ABI3_COMPILER_SOURCE.py"]
 R=load(reader_path,reader_raw,"unchanged_complete_physical_source_reader")
 raw={};bindings={};paths={}
 for prefix,base,spec in [("basis",basis,EXPECTED_BASIS),("original",root,EXPECTED_ORIGINAL),("controls",control,EXPECTED_CONTROLS)]:
  for rel,want in spec.items():
   key=prefix+"/"+rel;paths[key]=base/rel;raw[key],bindings[key]=R.read(paths[key],want)
 own_raw,own=R.read(Path(__file__).resolve())
 index=json.loads(raw["original/controls/FIXED_UPSTREAM34.json"])
 assert index["repository"]=="TrillionniumFoundation/Hepta" and index["commit"]=="f33d8da316de8fdf27b504371f1a5310997ff548"
 assert len(index["files"])==34 and len({r["path"] for r in index["files"]})==34
 for row in index["files"]:
  rel=row["path"];assert not Path(rel).is_absolute() and ".." not in Path(rel).parts
  key="original/fixed-upstream/"+rel;paths[key]=root/"fixed-upstream"/rel
  _,q=R.read(paths[key],(row["bytes"],row["sha256"]));assert q["git_blob_sha"]==row["git_blob_sha"];bindings[key]=q
 parent=json.loads(raw["basis/REPORT.json"])
 assert parent["status"]=="PASS" and parent["whole_128_HIA_ABIs_preserved"] is True
 assert parent["changed_authoring_functions"]==["mem"]
 assert parent["candidate_authoring"]["sha256"]==EXPECTED_BASIS["compiler/authoring.txt"][1]
 assert parent["candidate_HIA"]["sha256"]==EXPECTED_BASIS["compiler/source.hepta"][1]
 before=raw["basis/compiler/authoring.txt"];after=raw["controls/AUTHORING_CANDIDATE.txt"]
 relation=json.loads(raw["controls/COMPLETE_AUTHORING_RELATION.json"])
 assert relation["fixed_basis"]["complete_utf8"].encode()==before and relation["candidate"]["complete_utf8"].encode()==after
 forward=before.decode()
 for e in relation["edits"]:forward=scoped(forward,e,"before_utf8","after_utf8")
 forward=forward.rstrip()+relation["candidate_append_separator"]+relation["added_helpers_complete_utf8"]
 assert forward.encode()==after
 reverse=forward[:-len(relation["added_helpers_complete_utf8"])-len(relation["candidate_append_separator"])]+relation["original_trailing_whitespace_complete"]
 for e in reversed(relation["edits"]):reverse=scoped(reverse,e,"after_utf8","before_utf8")
 assert reverse.encode()==before
 oldf,newf=fnmap(before),fnmap(after)
 assert len(oldf)==128 and len(newf)==134 and list(newf)==list(oldf)+ADDED
 assert [n for n in oldf if oldf[n]!=newf[n]]==CHANGED
 for n in oldf:assert oldf[n].split("\n")[0]==newf[n].split("\n")[0]
 finite=json.loads(raw["controls/FINITE_CHECKER_REPORT.json"]);proof=json.loads(raw["controls/FINITE_LAYOUT_PROOF.json"])
 assert finite["status"]=="PASS" and finite["fixture_count"]==124 and finite["meaningful_mutants_rejected"]==11
 assert finite["candidate"]["sha256"]==sha(after) and finite["complete_proof"]["sha256"]==sha(raw["controls/FINITE_LAYOUT_PROOF.json"])
 assert finite["checker"]["sha256"]==sha(raw["controls/CHECK_ACTUAL_AUTHORING_REL8.v4.js"])
 assert proof["fixture_count"]==124 and len(proof["mutants"])==11
 assert proof["workspace_bounds"]=={"old_exports_start":1502736,"old_export_count":256,"old_export_record_bytes":48,"old_exports_end":1515024,"new_count":1515024,"new_saved_count":1515032,"new_table_start":1515040,"new_records":16896,"new_record_bytes":32,"new_table_end":2055712,"workspace_bytes":2097152}
 assert all(case["complete_original256_export_records_unchanged"] is True for case in proof["fixtures"])
 assert proof["mutants"][-1]["name"]=="actual v1 overlaps complete256 exports"
 for name,body in proof["source_bodies"].items():assert fnmap(body.encode())[name]==newf[name]
 sys.path.insert(0,str(root/"fixed-upstream"))
 from tools import generate_hia_selfhost as G
 from hepta.hia_agent_assembly import render_assembly,assemble_program
 ns=dict(G.document.__globals__,source_program=lambda:after.decode())
 doc,names=FunctionType(G.document.__code__,ns)(compact=True)
 candidate_hia=render_assembly(doc).encode()
 assert assemble_program(candidate_hia).as_dict()==doc
 old_hia=raw["basis/compiler/source.hepta"]
 old_bodies,old_matches=hiamap(old_hia);new_bodies,new_matches=hiamap(candidate_hia)
 old_names=json.loads(raw["basis/compiler/functions.json"])
 assert {n:names[n] for n in old_names}==old_names and list(names)==list(newf)
 assert len(new_bodies)==134 and list(new_bodies)==list(old_bodies)+[names[n] for n in ADDED]
 changed_hia=[n for n in old_bodies if old_bodies[n]!=new_bodies[n]]
 assert changed_hia==[names[n] for n in CHANGED],changed_hia
 for n in old_bodies:assert old_bodies[n].split(b"\n")[0]==new_bodies[n].split(b"\n")[0]
 old_recovered=rebuild_against(old_hia,old_matches,{n:old_bodies[n] if n in changed_hia else new_bodies[n] for n in old_bodies})
 assert old_recovered==old_hia
 new_recovered=rebuild_against(candidate_hia,new_matches,{n:new_bodies[n] if n in changed_hia or n not in old_bodies else old_bodies[n] for n in new_bodies})
 assert new_recovered==candidate_hia
 structure={"functions":len(doc["functions"]),"blocks":sum(len(f["blocks"]) for f in doc["functions"]),
  "instructions":sum(len(b["ops"]) for f in doc["functions"] for b in f["blocks"]),"source_bytes":len(candidate_hia),
  "maximum_block_parameters":max(len(b["params"]) for f in doc["functions"] for b in f["blocks"])}
 assert structure["functions"]==134 and structure["blocks"]<=2560 and structure["source_bytes"]<=1048576 and structure["maximum_block_parameters"]<=16
 assert all(len(f["blocks"])<=256 for f in doc["functions"])
 comp=out/"compiler";comp.mkdir()
 for name,content in [("authoring.txt",after),("source.hepta",candidate_hia),("functions.json",(json.dumps(names,indent=2)+"\n").encode())]:
  with (comp/name).open("xb") as f:f.write(content)
 original_partition=raw["original/fixed-heptatorch/tools/stack_budget/bootstrap.py"].decode()
 begin="raw=(S/'compiler/source.hepta').read_bytes();assert sha(raw)==adapt['compiler']['source_sha256']\n"
 end="def compiler_generation(previous,linker,magic,label):\n"
 assert original_partition.count(begin)==original_partition.count(end)==1
 selected=original_partition[original_partition.index(begin):original_partition.index(end)]
 unitroot=out/"partition";unitroot.mkdir()
 env={"__builtins__":__builtins__,"S":out,"O":unitroot,"adapt":{"compiler":{"source_sha256":sha(candidate_hia)}},"sha":sha,"json":json,"re":re}
 exec(compile(selected,str(paths["original/fixed-heptatorch/tools/stack_budget/bootstrap.py"])+"::unchanged_partition","exec"),env)
 partition=env["partition"];assert partition["function_count"]==134
 B=load(paths["original/fixed-heptatorch/tools/current_runtime/build.py"],raw["original/fixed-heptatorch/tools/current_runtime/build.py"],"unchanged_original_module_parser")
 assert len(B.LIMITS)==14
 aggregate=B.parse_source(candidate_hia);units=[];union={};imports={}
 for unit in partition["units"]:
  b=(unitroot/(unit["name"]+".hepta")).read_bytes();checked=B.parse_source(b,unit=True)
  for name,body in checked["definitions"].items():
   assert name not in union and body==new_bodies[name] and checked["signatures"][name]==aggregate["signatures"][name]
   union[name]=body
  for name,signature in checked["imports"].items():
   assert signature==aggregate["signatures"][name];imports.setdefault(name,[]).append(unit["name"])
  units.append({"name":unit["name"],**R.pin(b),"counts":unit,"original_full_unit_parser_pass":True})
 assert len(units)==2 and union==new_bodies
 complete={"schema":"heptatorch.rel8.complete-HIA-source-inverse.v1","parent_authoring_complete":before.decode(),"candidate_authoring_complete":after.decode(),
  "parent_HIA_complete":old_hia.decode(),"candidate_HIA_complete":candidate_hia.decode(),"original_function_names":old_names,"new_function_names":names,
  "changed_original_functions":[{"name":n,"HIA_name":names[n],"old_authoring":oldf[n],"new_authoring":newf[n],"old_HIA":old_bodies[names[n]].decode(),"new_HIA":new_bodies[names[n]].decode()} for n in CHANGED],
  "added_functions":[{"name":n,"HIA_name":names[n],"authoring":newf[n],"HIA":new_bodies[names[n]].decode()} for n in ADDED],
  "unchanged121":[{"name":n,"HIA_name":names[n],"authoring":R.pin(oldf[n].encode()),"HIA":R.pin(old_bodies[names[n]])} for n in oldf if n not in CHANGED],
  "all_original128_ABIs_equal":True,"complete_forward_and_inverse_equal":True,"original_partition_statements":selected,"partition":partition,
  "limits":B.LIMITS,"original_caps_unchanged":True,"finite_authoring_proof":R.pin(raw["controls/FINITE_LAYOUT_PROOF.json"]),
  "not_claimed":["bootstrap convergence","native compiler qualification","full runtime machine control-flow/relocation equivalence","invalid compiler input error ordering","insufficient or aliased output/workspace behavior"]}
 relation_pin=R.write_json(out/"COMPLETE_SOURCE_RELATION.json",complete)
 loaded={};up=(root/"fixed-upstream").resolve()
 for m in tuple(sys.modules.values()):
  filename=getattr(m,"__file__",None)
  if filename:
   path=Path(filename).resolve()
   if path.is_relative_to(up):
    key="original/fixed-upstream/"+path.relative_to(up).as_posix()
    _,q=R.read(path);assert q==bindings[key];loaded[key]=q
 for key,old in bindings.items():
  _,new=R.read(paths[key]);assert old==new,key
 _,own_after=R.read(Path(__file__).resolve());assert own_after==own
 outputs={}
 for path in sorted(out.rglob("*")):
  if path.is_file():_,q=R.read(path);outputs[path.relative_to(out).as_posix()]=q
 report={"schema":"heptatorch.rel8.actual-HIA-source-only.v2","status":"PASS","controller":own,"input_bindings_before_after":bindings,
  "loaded_upstream_files":loaded,"outputs":outputs,"complete_source_relation":relation_pin,"parent_authoring":R.pin(before),"candidate_authoring":R.pin(after),
  "parent_HIA":R.pin(old_hia),"candidate_HIA":R.pin(candidate_hia),"changed_original_functions":CHANGED,"added_helpers":ADDED,
  "structure":structure,"partition_checks":units,"original14_limits":B.LIMITS,"whole_original128_ABIs_preserved":True,
  "native_executed":False,"new_compiler_qualified":False,"whole_machine_equivalence_passed":False,"aggregate_cgroup_qualification":False,
  "elapsed_seconds":time.monotonic()-start,"process_CPU_seconds":time.process_time()-cpu}
 report_pin=R.write_json(out/"REPORT.json",report)
 print(json.dumps({"status":"PASS","report":report_pin,"candidate_HIA":R.pin(candidate_hia),"structure":structure,"native_executed":False},sort_keys=True))
if __name__=="__main__":main()
