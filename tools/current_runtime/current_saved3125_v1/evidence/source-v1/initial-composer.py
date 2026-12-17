#!/usr/bin/env python3
"""Join whole F64 Saved/seed corrections to the exact current nonleaf/matmul source."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENT=dict(bytes=10198862,sha256="2f459dee64084f28ef26bacbb47f25bab8c6a634d96bb5e9a712372ae287a05d")
BASE=dict(bytes=10173445,sha256="2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17")
SAVED=dict(bytes=10020515,sha256="c141ca5a04e48b3e8cafdaefbb32b7dca699d319b05fa136c5f4ba4161f53393")
SEED=dict(bytes=9219023,sha256="768bf8f6e6c88e9be4d520dd11cd3f6aa0e2d548b41877d1ab216335a6e89a7b")
FUNCTION=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(rb'\{"function":"(\w+)"\}')
TARGET="f64ad_backward"
LOOP="f64savedjoin_canonical_backward"
ALIAS="f64savedjoin_previous_canonical_backward"
LAYOUT="f64savedjoin_seed_layout"
HELPER="f64seedstride_seed"
REUSE=("f64savedfix_accumulate","f64savedfix_accumulate_body","f64savedfix_retained_sum")
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path,expected=None):
 p=Path(path);a=p.lstat()
 need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary complete input "+str(p))
 raw=p.read_bytes();b=p.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable full input")
 need(expected is None or pin(raw)==expected,"whole expected input "+str(p))
 return raw
def module(path,name):
 raw=read(path);s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s)
 sys.modules[name]=m;s.loader.exec_module(m);need(read(path)==raw,"whole imported source unchanged");return m
def functions(raw,count=None):
 rows=list(FUNCTION.finditer(raw));out={x[1].decode():x[0] for x in rows}
 need(len(out)==len(rows)==len(re.findall(rb"^fn ",raw,re.M)),"complete unique function census")
 need(count is None or len(out)==count,"exact function count")
 return out
def edit(raw,before,after,count=1):
 need(before!=after and raw.count(before)==count and after not in raw,"exact whole-body derivation")
 out=raw.replace(before,after)
 need(out.count(after)==count and out.replace(after,before)==raw,"whole-body inverse")
 return out
def rename(raw,before,after):
 return edit(raw,("fn "+before+"(").encode(),("fn "+after+"(").encode())
def closure(bodies,roots):
 todo=list(roots);seen={};external=set()
 while todo:
  n=todo.pop()
  if n in seen or n in external:continue
  if n not in bodies:external.add(n);continue
  seen[n]=pin(bodies[n]);todo.extend(x[1].decode() for x in CALL.finditer(bodies[n]))
 return dict(sorted(seen.items())),sorted(external)
def derive(parent,saved,seed,helper,basis):
 old=functions(parent,3118);d=functions(saved,3061);s=functions(seed,2812)
 need(not any(n.startswith(("f64savedjoin_","f64savedfix_","f64seedstride_")) for n in old),"fresh complete private namespace")
 need(rename(d[ALIAS],ALIAS,TARGET)==old[TARGET],"entire current canonical backward equals full preserved donor loop")
 need(rename(s["f64seedlayout_original_seed"],"f64seedlayout_original_seed","f64ad_seed")==old["f64ad_seed"],"whole current public seed equals original donor fallback")
 need(rename(d["f64clone_contract_matches"],"f64clone_contract_matches","f64inplacead_contract_matches")==old["f64inplacead_contract_matches"],"complete current gradient layout predicate is a declaration-only alias")
 copied=rename(d["f64clone_gradient_copy"],"f64clone_gradient_copy","f64inplacead_gradient_copy")
 copied=edit(copied,b'{"function":"f64clone_contract_matches"}',b'{"function":"f64inplacead_contract_matches"}')
 need(copied==old["f64inplacead_gradient_copy"],"whole current gradient copy is the complete original with two exact names")
 for n in ("f64inplacead_previous_f64ad_accumulate","half_addsub_tensor","half_addsub_f64"):
  need(old[n]==d[n]==s[n],"whole accumulation arithmetic baseline "+n)
 old_seed_lock=json.loads(read(HERE/"basis-seed-lock.json"))
 for name,p in old_seed_lock["complete_original_seed_dependency_closure"].items():
  need(pin(s[name])==p,"all whole original seed dependency bodies")
  if name not in ("f64ad_seed","f64seedlayout_original_seed","typed_descriptor"):
   need(old[name]==s[name],"unchanged current seed dependency "+name)
 need(rename(old["unifiedhalf2876_previous_typed_descriptor"],"unifiedhalf2876_previous_typed_descriptor","typed_descriptor")==s["typed_descriptor"],"whole F64 descriptor remains under current Half wrapper")
 added={n:d[n] for n in REUSE}
 added["f64savedfix_accumulate"]=edit(added["f64savedfix_accumulate"],b'{"function":"f64clone_gradient_copy"}',b'{"function":"f64inplacead_gradient_copy"}')
 added[ALIAS]=d[ALIAS]
 original_loop=rename(old[TARGET],TARGET,LOOP)
 corrected_loop=edit(original_loop,b'{"function":"f64ad_accumulate"}',b'{"function":"f64savedfix_accumulate"}',2)
 need(corrected_loop==d[LOOP],"entire reused corrected loop including original matmul edge")
 added[LOOP]=edit(corrected_loop,b'{"function":"f64ad_seed"}',b'{"function":"f64seedstride_seed"}')
 private_layout=rename(s["f64ad_seed"],"f64ad_seed",LAYOUT)
 added[LAYOUT]=edit(private_layout,b'{"function":"f64seedlayout_original_seed"}',b'{"function":"f64ad_seed"}')
 need(list(functions(helper))==[HELPER],"one complete original singleton helper")
 added[HELPER]=edit(helper,b'{"function":"f64ad_seed"}',b'{"function":"f64savedjoin_seed_layout"}')
 replacement=rename(d["unifiedinplace_canonical_f64ad_backward"],"unifiedinplace_canonical_f64ad_backward",TARGET)
 need(edit(replacement,basis.START_AFTER,basis.START_BEFORE)==old[TARGET],"complete original public backward recovered from selected-root wrapper")
 need(set(added)==set(REUSE)|{LOOP,ALIAS,LAYOUT,HELPER},"all seven exact private helpers")
 need(old[TARGET].count(b'{"function":"f64mmad2806_backward"}')==replacement.count(b'{"function":"f64mmad2806_backward"}')==added[LOOP].count(b'{"function":"f64mmad2806_backward"}')==1,"all original matmul edge dispatches preserved")
 return old,d,s,added,replacement
def validate(parent,saved,seed,helper,source,basis):
 old,d,s,added,replacement=derive(parent,saved,seed,helper,basis);current=functions(source,3125)
 need(set(current)==set(old)|set(added),"entire 3125 population")
 need(current[TARGET]==replacement and all(current[n]==v for n,v in added.items()),"all new whole bodies match complete derivation")
 need(all(current[n]==v for n,v in old.items() if n!=TARGET),"all other3117 original functions unchanged")
 suffix=b"".join(added[n] for n in sorted(added))
 need(source.endswith(suffix),"complete deterministic suffix")
 inverse=source[:-len(suffix)]
 need(inverse.count(replacement)==1,"one complete changed public entry")
 inverse=inverse.replace(replacement,rename(current[ALIAS],ALIAS,TARGET),1)
 need(inverse==parent and FUNCTION.sub(b"",source)==FUNCTION.sub(b"",parent),"entire exact parent and nonfunction envelope restored")
 common=module(ROOT/"tools/current_runtime/common2764_bool_bitwise_v1/compose.py","current_saved_complete_structure")
 structure=common.structural(parent,source)
 checker=module(ROOT/common.CHECKER,"current_saved_complete_functions")
 for n,v in current.items():checker.check_function(n,v)
 parser=module(ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py","current_saved_strict_parser")
 parsed=parser.parse_source(source);previous=parser.parse_source(parent)
 need(parsed["definitions"]==current and previous["definitions"]==old and not parsed["imports"] and not parsed["exports"] and not previous["imports"] and not previous["exports"],"whole strict production envelopes")
 calls=module(ROOT/"tools/current_runtime/rankn_matmul_current3082_v1/basis-call-checker.py","current_saved_original_call_checker")
 external=calls.check_calls({n:b.decode() for n,b in old.items()},{n:b.decode() for n,b in current.items()})
 live,ex=closure(current,[TARGET,*added]);old_seed,seed_ex=closure(old,["f64ad_seed"])
 need(set(ex)<=set(external),"complete exact external ABI")
 return dict(complete_parent_inverse=True,all_other_parent_bodies_unchanged=True,unchanged_parent_functions=3117,
  changed_functions=[TARGET],added_functions=sorted(added),structure=structure,
  strict_source_parser={k:parsed[k] for k in ("functions","blocks","instructions")},
  all3125_function_SSA_checked=True,exact_external_calls=external,complete_dependency_closure=live,complete_external_dependency_closure=ex,
  complete_current_public_seed_dependency_closure=old_seed,complete_current_public_seed_external_closure=seed_ex,
  original_current_public_seed_unchanged=True,current_nonleaf_validators_and_all_matmul_entries_unchanged=True,
  whole_original_saved_loop_inverse=True,whole_original_gradient_copy_name_inverse=True,whole_original_seed_layout_inverse=True,whole_original_singleton_helper_inverse=True)
def compose(parent_path,saved_path,seed_path,base_path):
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"real isolated complete source gate")
 paths=((Path(parent_path),PARENT),(Path(saved_path),SAVED),(Path(seed_path),SEED),(Path(base_path),BASE))
 parent,saved,seed,base=[read(p,expected) for p,expected in paths]
 own_raw=read(HERE/"inputs-lock.json");locked=json.loads(own_raw)
 before={str(ROOT/p):read(ROOT/p,v) for p,v in locked["files"].items()}
 helper=read(HERE/"basis-singleton-helper.hepta",dict(bytes=10223,sha256="fc1cf7dad58cc96e86976839c0704f39f43c6bb84c36d5e6cc734462599cd6b1"))
 need(pin(read(HERE/"compose.py"))==locked["composer"],"whole composer frozen")
 complete=module(ROOT/"tools/current_runtime/f64_elementary_chain3118_v1/compose.py","current_saved_complete_parent_builder")
 reconstructed,parent_report=complete.compose(base_path)
 need(reconstructed==parent and parent_report["complete_parent_inverse"],"whole3118 parent regenerated by unchanged original complete producer")
 basis=module(HERE/"basis-saved-graft.py","current_saved_whole_prior_graft")
 old,donor,seed_bodies,added,replacement=derive(parent,saved,seed,helper,basis)
 need(parent.count(old[TARGET])==1,"unique whole target body")
 source=parent.replace(old[TARGET],replacement,1)+b"".join(added[n] for n in sorted(added))
 proof=validate(parent,saved,seed,helper,source,basis)
 bad=[
  ("whole-selected-root",source.replace(b'  select_square_tag:u64 = const() {"value":51}\n',b'  select_square_tag:u64 = const() {"value":52}\n',1)),
  ("whole-private-addend-priority",source.replace(added["f64savedfix_accumulate_body"],added["f64savedfix_accumulate_body"].replace(b'  v32:u64 = const() {"value":1}\n',b'  v32:u64 = const() {"value":0}\n',1),1)),
  ("whole-public-seed-mutation",source.replace(old["f64ad_seed"],old["f64ad_seed"].replace(b'{"value":1}',b'{"value":2}',1),1)),
  ("whole-singleton-helper-domain",source.replace(added[HELPER],added[HELPER].replace(b'  v189:u64 = const() {"value":1}\n',b'  v189:u64 = const() {"value":2}\n',1),1)),
  ("whole-original-matmul-dispatch",source.replace(added[LOOP],added[LOOP].replace(b'{"function":"f64mmad2806_backward"}',b'{"function":"f64savedfix_accumulate"}',1),1))]
 controls=[]
 for name,corrupt in bad:
  need(corrupt!=source,"actual changed whole-source control")
  try:validate(parent,saved,seed,helper,corrupt,basis)
  except (ValueError,KeyError) as e:controls.append(dict(name=name,status="PASS_EXPECTED_REJECTION",error=str(e)))
  else:raise ValueError("corrupted full source accepted: "+name)
 need(read(HERE/"inputs-lock.json")==own_raw and all(read(p)==raw for p,raw in before.items()),"all entire production inputs unchanged")
 need(all(read(p,expected)==raw for (p,expected),raw in zip(paths,(parent,saved,seed,base))),"all four complete source inputs unchanged")
 report=dict(schema="heptatorch.current-saved3125.source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",
  parent=PARENT,saved_donor=SAVED,seed_parent=SEED,base3112=BASE,source=pin(source),functions=3125,
  complete_parent_inverse=True,complete_current3118_parent_admission=parent_report,complete_source_proof=proof,
  corruption_controls=controls,inputs={p:pin(raw) for p,raw in before.items()},all_complete_inputs_unchanged=True,
  scope=dict(root_operations=[3,6,51],current_public_seed_unchanged=True,all_other_roots_original_public_backward=True,
   all_current_matmul_and_nonleaf_entries_unchanged=True,old3061_clone_chain_not_imported=True,
   native_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False))
 return source,report
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ("parent","saved-donor","seed-parent","base3112","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();source,report=compose(a.parent,a.saved_donor,a.seed_parent,a.base3112)
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(source)
 (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","source","functions","complete_parent_inverse")}),flush=True)
if __name__=="__main__":main()
