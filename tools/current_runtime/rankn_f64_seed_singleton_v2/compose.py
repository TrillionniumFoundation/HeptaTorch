#!/usr/bin/env python3
"""Whole-source admission for the exact2812 private seed singleton successor."""
import argparse,hashlib,importlib.util,json,re,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENT_IDENTITY=dict(bytes=9219023,sha256="768bf8f6e6c88e9be4d520dd11cd3f6aa0e2d548b41877d1ab216335a6e89a7b")
PARENT=PARENT_IDENTITY["sha256"]
BASE="tools/current_runtime/rankn_f64_saved_fix_v1"
BASE_COMPOSER=dict(bytes=13338,sha256="e7a3315e4a8554c4ff6ae68f2d6d355df3c0546c8faae0b28791c909c54a391d")
COMMON="tools/current_runtime/common2764_bool_bitwise_v1/compose.py"
COMMON_IDENTITY=dict(bytes=17145,sha256="f0f665a343d022cfdd7ce4d5a7ad3f21fea991da62126979fbd0addbb6444194")
PARSER="tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"
PARSER_IDENTITY=dict(bytes=18770,sha256="6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead")
TARGET="f64savedfix_backward"
PREFIX="f64seedstride_"
ALIAS=PREFIX+"previous_backward"
OWN=("compose.py","emit.py","build.py","build-origin.json","build-derivation.json","kernels.hepta","emission.json","source-lock.json","composer-origin.json")
FUNCTION=re.compile(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(rb'\{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}')
PROTECTED=("command","command_argument","f64ad_seed","f64ad_empty_like","typed_descriptor",
 "f64seedversion_original_seed","f64ad_backward","f64ad_accumulate","f64savedfix_accumulate",
 "f64savedfix_accumulate_body","f64savedfix_retained_sum","f64savedfix_constant_retain",
 "tensor_row_release","record","record_body","release_backward_saved","graph_node_release","graph_collect_since")
def need(ok,message):
 if not ok:raise ValueError(message)
def identity(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path,expected=None):
 p=Path(path).absolute();a=p.lstat()
 need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary entire source "+str(p))
 raw=p.read_bytes();b=p.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input "+str(p))
 need(expected is None or identity(raw)==expected,"entire fixed source "+str(p))
 return raw
def module(path,name):
 before=read(path);spec=importlib.util.spec_from_file_location(name,path)
 value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
 need(read(path)==before,"whole imported module unchanged");return value
def functions(raw):
 items=list(FUNCTION.finditer(raw));out={m[1].decode():m[0] for m in items}
 need(len(items)==len(out)==len(re.findall(rb"^fn ",raw,re.M)),"complete unique function census")
 return out
def closure(bodies,roots,allowed):
 pending=list(roots);found={};external=set()
 while pending:
  name=pending.pop()
  if name in found:continue
  if name not in bodies:
   need(name in allowed,"explicit external native dependency "+name);external.add(name);continue
  body=bodies[name];found[name]=identity(body);pending.extend(m[1].decode() for m in CALL.finditer(body))
 return dict(sorted(found.items())),sorted(external)
def source_paths(repository=None):
 root=ROOT if repository is None else Path(repository).resolve(strict=True)
 lock=json.loads(read(HERE/"source-lock.json"))
 return tuple(sorted({HERE/n for n in OWN}|{root/p for p in lock["producer_files"]}))
def inverse(source,lock):
 bodies=functions(source);suffix=b"".join(bodies[n] for n in lock["added_functions"])
 need(suffix and source.endswith(suffix),"complete sorted native suffix")
 original=bodies[ALIAS].replace(("fn "+ALIAS+"(").encode(),("fn "+TARGET+"(").encode(),1)
 need(identity(original)==lock["original_body"],"complete declaration-only private loop alias")
 restored=source[:-len(suffix)]
 need(restored.count(bodies[TARGET])==1,"one whole selected backward")
 restored=restored.replace(bodies[TARGET],original,1)
 need(identity(restored)==PARENT_IDENTITY,"every original2812 parent byte restored")
 return restored
def composer_origin(root):
 proof=json.loads(read(HERE/"composer-origin.json"))
 original=read(root/proof["original_path"],proof["original"]);raw=read(HERE/"compose.py",proof["effective"])
 text=raw.decode()
 for row in reversed(proof["edits"]):
  need(text.count(row["after"])==row["occurrences"],"whole original composer API inverse cardinality")
  text=text.replace(row["after"],row["before"])
 need(text.encode()==original and proof["complete_original_file_inverse"] is True,"all original source-checker bytes restored")
 return proof
def builder_origin(root):
 proof=json.loads(read(HERE/"build-origin.json"))
 original=read(root/proof["original_path"],proof["original"]);raw=read(HERE/"build.py",proof["effective"])
 text=raw.decode()
 for row in reversed(proof["edits"]):
  need(text.count(row["after"])==row["occurrences"],"whole previous builder inverse occurrence")
  text=text.replace(row["after"],row["before"])
 need(text.encode()==original and proof["complete_original_file_inverse"] is True,"all previous builder bytes restored")
 return proof
def check(parent,source,kernels,lock,root,common):
 old,current,authored=functions(parent),functions(source),functions(kernels)
 need(identity(parent)==PARENT_IDENTITY and len(old)==2812,"exact complete compiled2812 parent")
 need(len(current)==2814 and set(current)==set(old)|{ALIAS,PREFIX+"seed"},"one private helper and one complete alias")
 need(set(authored)=={TARGET,ALIAS,PREFIX+"seed"},"complete exact authored inventory")
 need(all(current[n]==raw for n,raw in authored.items()),"all full authored function bodies")
 need(all(current[n]==raw for n,raw in old.items() if n!=TARGET),"all other complete original bodies unchanged")
 need([n for n in old if old[n]!=current[n]]==[TARGET],"one exact private backward call site")
 need(inverse(source,lock)==parent,"whole actual parent inverse")
 need(identity(source)==lock["source"] and identity(kernels)==lock["kernels"],"entire frozen successor identities")
 before=b'{"function":"f64ad_seed"}';after=b'{"function":"f64seedstride_seed"}'
 need(old[TARGET].count(before)==1 and current[TARGET].count(after)==1 and current[TARGET].replace(after,before,1)==old[TARGET],"whole private loop with exactly one seed-call specialization")
 need(all(current[n]==old[n] for n in PROTECTED),"public seed, data kernels, Saved, lifetime and old fallback bodies unchanged")
 commands={n:identity(raw) for n,raw in old.items() if n=="command" or n.endswith("_command")}
 need(all(current[n]==old[n] for n in commands),"every public command and complete u64 route unchanged")
 parser=module(root/PARSER,"f64seedstride_original_strict_parser")
 read(root/PARSER,PARSER_IDENTITY)
 previous,parsed=parser.parse_source(parent),parser.parse_source(source)
 need(previous["definitions"]==old and parsed["definitions"]==current and not previous["imports"] and not previous["exports"] and not parsed["imports"] and not parsed["exports"],"whole original strict source grammar and unchanged limits")
 structural=common.structural(parent,source)
 checker=module(root/common.CHECKER,"f64seedstride_original_complete_checker")
 allowed=checker.external(old)
 actual,external=closure(current,[TARGET,ALIAS,PREFIX+"seed"],allowed)
 seed_closure,seed_external=closure(old,["f64ad_seed","f64ad_empty_like","typed_descriptor"],allowed)
 need(actual==lock["actual_dependency_closure"] and external==lock["actual_external_closure"],"whole current native dependency closure")
 need(seed_closure==lock["complete_original_seed_dependency_closure"] and seed_external==lock["complete_original_seed_external_closure"],"whole original seed allocator and geometry closure")
 need(identity(old["f64seedversion_original_seed"])==dict(bytes=2063,sha256="a346e6cb761d4a251108cefe4c2be518d57d91f172fa5029d7cc827599b33fd3"),"complete original seed-copy core returns the newly allocated result")
 need(identity(old["f64ad_empty_like"])==dict(bytes=1184,sha256="4ec339c36d27d6274ac2d59ac6d2ba5b786c4f9d1d7555b82f110177a662e355"),"complete original private own-storage F64 allocation core")
 seed_names=[n for n in old if n in ("f64ad_seed","f64seedlayout_original_seed","f64seedversion_original_seed","f64ad_empty_like","typed_descriptor","f64ad_previous_typed_descriptor","scalar_previous_typed_descriptor")]
 return dict(complete_parent_inverse=True,complete_private_loop_inverse=True,changed_functions=[TARGET],added_functions=[ALIAS,PREFIX+"seed"],
  complete_structural_checker=structural,strict_parser={k:{field:p[field] for field in ("functions","blocks","instructions")} for k,p in (("parent",previous),("source",parsed))},
  complete_actual_dependency_closure=actual,complete_external_dependency_closure=external,
  complete_original_seed_dependency_closure=seed_closure,complete_original_seed_external_closure=seed_external,
  complete_original_seed_allocator_bodies={n:dict(body=old[n].decode(),**identity(old[n])) for n in seed_names},
  original_seed_allocation_chain="The exact seed copy core first calls empty_like; empty_like creates an own-storage typed descriptor and returns that result or zero. The complete enclosing seed wrappers are retained above. The new helper additionally checks actual result Tensor/Storage/Version separation from both public source objects before any stride write.",
  protected_original_bodies={n:identity(old[n]) for n in PROTECTED},complete_original_commands=commands,
  only_singleton_stride_metadata_written=True,no_user_seed_alias_can_be_written=True,
  all_original_numerical_Version_reference_count_and_allocator_bodies_unchanged=True,no_new_public_opcode=True)
def compose_bytes(parent,repository=None):
 root=ROOT if repository is None else Path(repository).resolve(strict=True)
 need(isinstance(parent,bytes) and identity(parent)==PARENT_IDENTITY,"entire exact original2812 source")
 captured={}
 def capture(path,expected=None):
  p=Path(path).absolute();raw=read(p,expected)
  need(captured.setdefault(str(p),raw)==raw,"one full physical input identity");return raw
 lock=json.loads(capture(HERE/"source-lock.json"))
 need(lock["schema"]=="heptatorch.f64-seed-singleton.source-lock.v1" and lock["source_ready"] is True,"explicit complete source lock")
 original_composer_proof=composer_origin(root)
 for name in OWN:
  if name!="source-lock.json":capture(HERE/name)
 for path,pin in lock["producer_files"].items():capture(root/path,pin)
 for name,key in (("compose.py","composer"),("emit.py","emitter"),("build.py","builder"),("emission.json","emission")):
  need(identity(captured[str(HERE/name)])==lock[key],"entire frozen producer "+name)
 capture(root/BASE/"compose.py",BASE_COMPOSER)
 base=module(root/BASE/"compose.py","f64seedstride_complete_original2812_composer")
 base_lock=json.loads(read(root/BASE/"source-lock.json"))
 ancestor=base.inverse(parent,base_lock)
 regenerated,parent_admission=base.compose_bytes(ancestor,root)
 need(regenerated==parent,"entire original2812 source regenerated under all unchanged prior predicates")
 common=module(root/COMMON,"f64seedstride_complete_original_structure")
 read(root/COMMON,COMMON_IDENTITY);capture(root/PARSER,PARSER_IDENTITY)
 emitter=module(HERE/"emit.py","f64seedstride_frozen_native_emitter")
 source,kernels,emission=emitter.generate(parent,root)
 need(kernels==captured[str(HERE/"kernels.hepta")] and emission==json.loads(captured[str(HERE/"emission.json")]),"entire fixed native kernels and emission regenerated")
 origin=builder_origin(root);builder=module(HERE/"build.py","f64seedstride_fixed_builder")
 effective,derivation=builder.derive(root)
 need(derivation==json.loads(captured[str(HERE/"build-derivation.json")]),"whole original image16 builder inverse")
 proof=check(parent,source,kernels,lock,root,common)
 bodies=functions(source);helper=bodies[PREFIX+"seed"]
 bad=[
  ("missing-complete-old-loop-alias",source.replace(bodies[ALIAS],b"",1)),
  ("bypass-private-seed",source.replace(bodies[TARGET],bodies[TARGET].replace(b'{"function":"f64seedstride_seed"}',b'{"function":"f64ad_seed"}',1),1)),
  ("rename-selected-metadata-write-block",source.replace(helper,helper.replace(b'block copy(',b'block invalid_copy(',1),1)),
  ("alter-explicit-bound",source.replace(helper,helper.replace(b'"value":256}',b'"value":257}',1),1)),
  ("alter-public-seed",source.replace(bodies["f64ad_seed"],bodies["f64ad_seed"].replace(b'"value":0}',b'"value":1}',1),1))]
 controls=[]
 for name,candidate in bad:
  need(candidate!=source,"real entire-source corruption "+name)
  rebound=dict(lock,source=identity(candidate))
  try:check(parent,candidate,kernels,rebound,root,common)
  except (ValueError,KeyError) as exc:controls.append(dict(name=name,status="PASS_EXPECTED_REJECTION",error=str(exc),complete_candidate_identity_rebound=True))
  else:raise ValueError("corrupted source accepted "+name)
 for path,raw in captured.items():need(read(path)==raw,"all complete original physical input bytes unchanged")
 return source,dict(schema="heptatorch.f64-seed-singleton.source-admission.v1",status="PASS_COMPLETE_SOURCE_ONLY",
  parent_source=PARENT_IDENTITY,source=identity(source),source_sha256=identity(source)["sha256"],functions=len(bodies),
  complete_emission=emission,complete_source_proof=proof,complete_original2812_admission=parent_admission,
  complete_original_source_checker_inverse=original_composer_proof,
  complete_previous_builder_inverse=origin,complete_original_native_driver=derivation,
  corruption_controls=controls,inputs={path:identity(raw) for path,raw in sorted(captured.items())},
  all_inputs_unchanged=True,native_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def compose(parent_path,expected_parent_sha256=PARENT_IDENTITY["sha256"],repository=None):
 need(expected_parent_sha256==PARENT_IDENTITY["sha256"],"fixed complete actual2812 parent")
 path=Path(parent_path).absolute();parent=read(path,PARENT_IDENTITY)
 source,report=compose_bytes(parent,repository)
 need(read(path)==parent,"whole physical parent unchanged")
 report["inputs"][str(path)]=identity(parent);report["inputs"]=dict(sorted(report["inputs"].items()))
 return source,report
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 p.add_argument("--parent",type=Path,required=True);p.add_argument("--expected-parent-sha256",default=PARENT_IDENTITY["sha256"])
 p.add_argument("--repository",type=Path,default=ROOT);p.add_argument("--output",type=Path,required=True)
 a=p.parse_args();source,report=compose(a.parent,a.expected_parent_sha256,a.repository)
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(source)
 (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+chr(10))
 print(json.dumps({k:report[k] for k in ("status","source","functions")}),flush=True)
if __name__=="__main__":main()
