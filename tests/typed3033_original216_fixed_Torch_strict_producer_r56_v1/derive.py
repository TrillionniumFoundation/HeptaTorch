#!/usr/bin/env python3
"""Freeze the complete strict216 reader to explicit actual native/pure/reference report hashes."""
import sys
AUDIT={"process_attempts":0,"torch_import_attempts":0}
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
  AUDIT["process_attempts"]+=1;raise RuntimeError("reader derivation starts no process")
 if event=="import" and args and (args[0]=="torch" or str(args[0]).startswith("torch.")):
  AUDIT["torch_import_attempts"]+=1;raise RuntimeError("reader derivation imports no Torch")
sys.addaudithook(audit)
import argparse,ast,hashlib,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE="4d8699975dbb49f11f90109bdba7b9e36b031b49e179dad7809e2dfab36113e7"
IMAGE="bfcbbd35a2c7c6a399b0557d6475035dbc236ab260af74ae1a65749e49810143"
BASIS_SHA="0143c8014d4ec547f02190006e50977c3de4f928d4aff2452305cb63ddd07c30"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,sha=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary single-link input")
 b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole source read")
 if sha is not None:need(pin(b)["sha256"]==sha,"explicit externally frozen whole report hash")
 return b
def render54(basis,binding):
 source=basis.decode();changes=[]
 def change(before,after,count=1):
  nonlocal source
  need(source.count(before)==count,"exact complete transformation "+before)
  source=source.replace(before,after);changes.append(dict(before=before,after=after,count=count))
 change('Join all48 F64 matmul AD raw replays to original fixed Torch48, without processes.','Join all54 clone-input F64 matmul AD raw replays to original fixed Torch54, without processes.')
 change('choices=("clone2842tail",)','choices=("cloneinput2846",)')
 old=next(x for x in source.splitlines() if x.startswith("    cfg=json.loads("))
 cfg={"cloneinput2846":dict(functions=3033,source=SOURCE,image=IMAGE,report=binding["native"],pure=binding["pure"])}
 change(old,"    cfg=json.loads("+repr(json.dumps(cfg,separators=(",",":")))+")[a.variant]")
 change('build["units_planned"]==55','build["units_planned"]==57')
 change('heptatorch.f64clone2842-tail48-fixed-Torch.complete-join.v1','heptatorch.f64clone-input2846-original54-fixed-Torch.complete-join.v1')
 change('n["full_scope_cases"]==48','n["full_scope_cases"]==54')
 change('n["frames"]==3848 and n["complete_Owner_endpoints"]==7696 and n["tail_clone_depth"]==2','n["frames"]==7994 and n["complete_Owner_endpoints"]==15988 and n["tail_clone_depth"]==2 and n["input_clone_DAGs"] is True')
 change('"whole completed native48 scope"','"whole completed native54 scope"')
 change('len(census)==14,"whole exact original tail native observer sources"','len(census)==19,"whole exact original clone-input native observer sources"')
 change('pure["status"]=="PASS_ALL48_COMPLETE_F64_AD_RAW_NUMERICAL_METADATA_OWNER_REPLAY" and pure["cases"]==48','pure["status"]=="PASS_ALL54_COMPLETE_F64_CLONE_INPUT_AD_RAW_NUMERICAL_METADATA_OWNER_REPLAY" and pure["cases"]==54')
 change('pure["frames"]==3848 and pure["Owner_endpoints"]==7696 and pure["physical_files"]==1504','pure["frames"]==7994 and pure["Owner_endpoints"]==15988 and pure["physical_files"]=='+str(binding["physical_files"]))
 change('pure["logical_Owner_bytes"]==5346135552','pure["logical_Owner_bytes"]=='+str(binding["logical_Owner_bytes"]))
 change('len(plan["cases"])==48,"entire original48 literal plan"','len(plan["cases"])==54,"entire original54 literal plan"')
 old='dict(bytes=15679,sha256="ef7f367a78f32023a4f868168a48d94d1f274306d70718ac5b4e1e3d36b87c63")'
 change(old,repr(binding["suite"]))
 change('PASS_COMPLETE_FIXED_TORCH48_AND_FULL_CUSTODY','PASS_COMPLETE_FIXED_TORCH54_AND_FULL_CUSTODY')
 change('OBSERVED_ALL48_ACTUAL_FIXED_TORCH_MATMUL','OBSERVED_ALL54_ACTUAL_FIXED_TORCH_MATMUL')
 change('t["cases"]==len(t["rows"])==48','t["cases"]==len(t["rows"])==54')
 change('reference_source="/data/heptatorch-root-f64-matmul-clone-tail48-reference-v1/source/"','reference_source='+repr(binding["reference_source"]))
 change('len(t["inputs"])==12,"entire original reference twelve-source census"','len(t["inputs"])==17,"entire original reference seventeen-source census"')
 change('len({x["name"] for x in t["rows"]})==48,"all original48 literal specs and order exactly equal"','len({x["name"] for x in t["rows"]})==54,"all original54 literal specs and order exactly equal"')
 change('suite["cases"]==48 and suite["native_supported_forward_domain_cases"]==48','suite["cases"]==54 and suite["native_supported_forward_domain_cases"]==54')
 change('t["observed_successes"]==48','t["observed_successes"]==54')
 change('"original complete actual48 and real process flags"','"original complete actual54 and real process flags"')
 change('"every original AD48 input, role and exact ordering"','"every original clone-input AD54 input, role and exact ordering"')
 before='            for i in range(2):compare_snapshot("before/"+str(i),nr["before"][i],tr["before"][i])'
 after=before+'''
            need(spec["input_clone_depth"]==2 and spec["clone_fork"] in ("none","leaf","clone"),"exact original input-clone scope")
            if spec["shared"] and spec["clone_fork"]=="none":expected_input_names=["input_shared_0","input_shared_1"]
            elif spec["shared"] and spec["clone_fork"]=="clone":expected_input_names=["input_shared_0","input_a_0","input_b_0"]
            else:expected_input_names=["input_a_0","input_a_1","input_b_0","input_b_1"]
            need(len(nr["input_clones"])==len(tr["input_clones"])==len(expected_input_names),"complete original input-clone census")
            for name,nc,tc in zip(expected_input_names,nr["input_clones"],tr["input_clones"],strict=True):
                need(set(nc)==set(tc)=={"name","snapshot"} and nc["name"]==tc["name"]==name,"each exact input-clone role and ordering")
                compare_snapshot("input_clones/"+name,nc["snapshot"],tc["snapshot"])'''
 change(before,after)
 change('field_count==9366 and snapshot_count==669 and backwards==144,"all9366 fields in669 tensor snapshots and144 backward cycles"','field_count==19530 and snapshot_count==1395 and backwards==162 and forward_values==279,"all19530 fields in1395 tensor snapshots,162 backward cycles,and279 forward values"')
 change('report.update(rows=rows,cases=48,','report.update(rows=rows,cases=54,')
 change('whole_report_native_frames=3848,whole_report_Owner_endpoints=7696','whole_report_native_frames=7994,whole_report_Owner_endpoints=15988')
 change('PASS_ALL48_F64_CLONE_TAIL9366_EXACT_FIELDS_FULL_OWNER_REPLAY_AND_ORIGINAL_FIXED_TORCH','PASS_ALL54_F64_CLONE_INPUT19530_EXACT_FIELDS_FULL_OWNER_REPLAY_AND_ORIGINAL_FIXED_TORCH',2)
 restored=source
 for e in reversed(changes):
  need(restored.count(e["after"])==e["count"],"exact complete inverse count");restored=restored.replace(e["after"],e["before"])
 need(restored.encode()==basis,"every original strict reader byte restored")
 compile(source,"complete-strict54","exec")
 oldtree=ast.parse(basis);newtree=ast.parse(source)
 old={x.name:x for x in oldtree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
 new={x.name:x for x in newtree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
 need(set(old)==set(new),"unchanged whole declaration census")
 for name in old:
  if name!="main":need(ast.get_source_segment(basis.decode(),old[name])==ast.get_source_segment(source,new[name]),"unchanged whole declaration "+name)
 return source.encode(),changes
def render(basis,binding):
 original54,changes54=render54(basis,binding)
 source=original54.decode();scope=json.loads(read(HERE/"complete-comparison-scope-edits.json"));changes=[]
 for e in scope["edits"]:
  need(source.count(e["before"])==e["count"],"complete exact216 scope change "+e["before"])
  source=source.replace(e["before"],e["after"]);changes.append(e)
 restored=source
 for e in reversed(changes):
  need(restored.count(e["after"])==e["count"],"complete exact216 scope inverse")
  restored=restored.replace(e["after"],e["before"])
 need(restored.encode()==original54,"whole previous54 strict reader restored")
 all_changes=changes54+changes;restored=source
 for e in reversed(all_changes):
  need(restored.count(e["after"])==e["count"],"complete original48 inverse")
  restored=restored.replace(e["after"],e["before"])
 need(restored.encode()==basis,"every byte of complete original48 reader preserved")
 compile(source,"complete-strict216","exec")
 oldtree=ast.parse(basis);newtree=ast.parse(source)
 old={x.name:x for x in oldtree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
 new={x.name:x for x in newtree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
 need(set(old)==set(new),"unchanged whole declaration census")
 for name in old:
  if name!="main":need(ast.get_source_segment(basis.decode(),old[name])==ast.get_source_segment(source,new[name]),"unchanged whole declaration "+name)
 return source.encode(),all_changes
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"true isolated derivation")
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ("native-report","pure-report","reference-suite","output"):p.add_argument("--"+name,type=Path,required=True)
 for name in ("native-report-sha256","pure-report-sha256","reference-suite-sha256"):p.add_argument("--"+name,required=True)
 a=p.parse_args();need(not a.output.exists(),"new output only")
 basis=read(HERE/"basis-tail48-compare.py",BASIS_SHA)
 native=read(a.native_report,a.native_report_sha256);pure=read(a.pure_report,a.pure_report_sha256);suite=read(a.reference_suite,a.reference_suite_sha256)
 n=json.loads(native);q=json.loads(pure);s=json.loads(suite)
 need(n["status"]=="PASS_FINITE_F64_UNARY_INPUT_MATMUL_AD" and n["cases"]==n["full_scope_cases"]==len(n["rows"])==216 and n["failed"]==[] and n["frames"]==31976 and n["complete_Owner_endpoints"]==63952 and n["input_unary_DAGs"] is True,"new complete216 actual scope")
 need(n["source"]==dict(bytes=9933377,sha256=SOURCE) and n["native"]["sha256"]==IMAGE,"fixed source and image")
 need(q["status"]=="PASS_ALL216_COMPLETE_F64_UNARY_INPUT_AD_RAW_NUMERICAL_METADATA_OWNER_REPLAY" and q["cases"]==216 and q["frames"]==31976 and q["Owner_endpoints"]==63952 and q["original_report"]==pin(native) and q["source"]==n["source"] and q["native"]==n["native"] and q["complete_original_case_reports_equal"] is True and q["audit"]==dict(process_attempts=0,torch_import_attempts=0) and q["error"] is None,"same actual complete pure216")
 need(isinstance(q["physical_files"],int) and q["physical_files"]>0 and isinstance(q["logical_Owner_bytes"],int) and q["logical_Owner_bytes"]>0,"complete new pure physical counts")
 need(s["status"]=="PASS_COMPLETE_FIXED_TORCH216_AND_FULL_CUSTODY" and s["cases"]==s["native_supported_forward_domain_cases"]==216 and s["native_declared_unsupported_gradient_cases"]==s["actual_Torch_shape_or_dtype_exceptions"]==0 and s["process"]["exit_code"]==0 and s["entire_before_after_custody_equal"] is True and s["lock_released_before_join"] is True,"new actual reference216 completed")
 fixed_index=pin(read(HERE/"original-reference-source-index.json","4cfb64d64c8ae17d23f9098a591a2b0e8daa16473825bae337a02b81a77929bb"))
 need(s["source_manifest"]==fixed_index,"exact original22 reference source identity")
 paths=[x for x,w in s["inputs"].items() if x.endswith("/source-index.json") and {k:w[k] for k in ("bytes","sha256")}==fixed_index]
 need(len(paths)==1,"one real original source directory")
 binding=dict(native=pin(native),pure=pin(pure),suite=pin(suite),physical_files=q["physical_files"],logical_Owner_bytes=q["logical_Owner_bytes"],reference_source=str(Path(paths[0]).parent)+"/")
 derived,changes=render(basis,binding)
 a.output.mkdir(parents=True,exist_ok=False)
 (a.output/"compare.py").write_bytes(derived);(a.output/"basis-tail48-compare.py").write_bytes(basis)
 for name in ("native-observer-index.json","original-oracle/tests/pytorch_oracle.py","original-oracle/compatibility/pytorch-oracle-lock.json","original-oracle/compatibility/upstream-lock.json"):
  target=a.output/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(read(HERE/name))
 proof=dict(schema="heptatorch.unary-input2846-strict216-whole-source-inverse.v1",basis=pin(basis),derived=pin(derived),changes=changes,whole_inverse=True,all_non_main_declarations_unchanged=True,bindings=binding,all14_fields_retained=True,original11_and_custody_predicates_unchanged=True,expected_fields=78120,expected_snapshots=5580,expected_backward_cycles=648,expected_forward_values=1116,strict_join_executed=False,audit=AUDIT)
 (a.output/"complete-source-inverse.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
 need(read(a.native_report)==native and read(a.pure_report)==pure and read(a.reference_suite)==suite,"all actual reports unchanged")
 need(AUDIT==dict(process_attempts=0,torch_import_attempts=0),"no execution or Torch")
 print(json.dumps(dict(status="PASS_COMPLETE_FROZEN_STRICT216_SOURCE_DERIVATION_ONLY",derived=pin(derived),whole_inverse=True,strict_join_executed=False)),flush=True)
if __name__=="__main__":main()
