#!/usr/bin/env python3
"""Exact portable custody for the unchanged Add92 and inherited88 predicates."""
import argparse,ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE_COMMIT="adfc57a00296a053633b4cb16ab9113978d3e09a"
SOURCE_SHA="150d612de44a8566c9f08519375e1d4412b5d197b903d99618a3d297f6f8b3b4"
NATIVE_SHA="57329d5a9792f9823943f136e8727f89ba7fa26723f5ccf741c324f1e3c0e10a"
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"complete ordinary single-link input")
 raw=p.read_bytes();z=p.lstat()
 need(all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable complete input")
 return raw
def identity(p):raw=read(p);return dict(bytes=len(raw),sha256=sha(raw))
def dump(p,data):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);need(not p.exists(),"new explicit evidence")
 p.write_text(json.dumps(data,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def derive(original,changes):
 current=original;edits=[]
 for label,before,after,count in changes:
  before,after=before.encode(),after.encode()
  need(current.count(before)==count and count>0,"exact adapter context "+label)
  if before==after:continue
  cursor=0
  for _ in range(count):
   at=current.index(before,cursor);edits.append((at,before,after,label))
   current=current[:at]+after+current[at+len(before):];cursor=at+len(after)
 inverse=current
 for at,before,after,label in reversed(edits):
  need(inverse[at:at+len(after)]==after,"exact inverse bytes "+label)
  inverse=inverse[:at]+before+inverse[at+len(after):]
 need(inverse==original,"whole complete original source inverse");ast.parse(current)
 return current,dict(original_sha256=sha(original),derived_sha256=sha(current),whole_original_source_inverse=True,
  edits=[dict(offset=a,before=b.decode(),after=c.decode(),purpose=d)for a,b,c,d in edits])
def adapt(out,name,changes,proofs,frozen=None):
 path=out/name;original=read(path);current,proof=derive(original,changes)
 frozen=frozen or "frozen/ci-original-"+name.replace("/","-")
 target=out/frozen;target.parent.mkdir(parents=True,exist_ok=True);need(not target.exists(),"new frozen original")
 target.write_bytes(original);target.chmod(0o400)
 path.chmod(0o600);path.write_bytes(current);path.chmod(0o400);proofs[name]=proof
 return proof
def copytree(source,out):
 need(not out.exists(),"new isolated CI source");out.mkdir(parents=True);records={}
 for p in sorted(source.rglob("*")):
  need(not p.is_symlink(),"ordinary complete source tree")
  if p.is_dir():continue
  rel=p.relative_to(source);target=out/rel;target.parent.mkdir(parents=True,exist_ok=True)
  target.write_bytes(read(p));target.chmod(stat.S_IMODE(p.stat().st_mode));records[rel.as_posix()]=identity(p)
 return records
def verify_population(repo):
 raw=read(HERE/"source-population.json");scope=json.loads(raw)
 need(scope["source_commit"]==SOURCE_COMMIT and scope["source_sha256"]==SOURCE_SHA and scope["native_sha256"]==NATIVE_SHA,"fixed complete Add source scope")
 records={}
 for name,wanted in scope["files"].items():
  p=repo/name;body=read(p);git=hashlib.sha1(b"blob "+str(len(body)).encode()+b"\0"+body).hexdigest()
  need(len(body)==wanted["bytes"]and git==wanted["git_blob_sha1"],"entire fixed Git source "+name)
  records[name]=identity(p)
 return dict(manifest=identity(HERE/"source-population.json"),files=records)
def adapt_build_readers(out,parent_gate,context,proofs):
 parent_raw=read(parent_gate/"build_binding.py");parent_proof=json.loads(read(parent_gate/"ci-derivation.json"))
 need(parent_proof["adapters"]["build_binding.py"]["derived_sha256"]==sha(parent_raw)
  and parent_proof["adapters"]["build_binding.py"]["original_sha256"]=="2846ac8d32a14faff68eb42baf83a67bd32199e2863f2ef403709d92b9121c12"
  and parent_proof["all_whole_original_source_inverses"],"whole proven independent mixed2230 CI reader")
 (out/"frozen/ci-parent-build-binding2230.py").write_bytes(parent_raw)
 (out/"frozen/ci-parent-derivation2230.json").write_bytes(read(parent_gate/"ci-derivation.json"))
 context["failed_parent_context"]["parent_reader"]=identity(out/"frozen/ci-parent-build-binding2230.py")
 old=read(out/"frozen/build_binding2280.py")
 before='    module=types.ModuleType("Add2280_frozen_depth2230_reader");module.__file__=str(HERE/"prior_build_binding_v3.py")\n'
 after='    path=HERE/"frozen/ci-parent-build-binding2230.py";raw=path.read_bytes()\n    need(support.sha(raw)==_CI_CONTEXT["parent_reader"]["sha256"],"whole independent CI mixed2230 reader")\n'+before
 changes=[
  ("explicit failed-parent CI context",'HERE=Path(__file__).resolve().parent\n',
   'HERE=Path(__file__).resolve().parent\n_CI_CONTEXT=globals().get("_CI_CONTEXT") or json.loads((HERE/"ci-context.json").read_bytes())["failed_parent_context"]\n',1),
  ("first original failed Add cold build",'FIRST_NATIVE=Path("/home/qian-qi/heptatorch-1b03-cross-add2280-build-v2/cold-a/native")','FIRST_NATIVE=Path(_CI_CONTEXT["first_native"])',1),
  ("second original failed Add cold build",'SECOND_NATIVE=Path("/home/qian-qi/heptatorch-1b03-cross-add2280-build-v3/cold-a/native")','SECOND_NATIVE=Path(_CI_CONTEXT["second_native"])',1),
  ("complete independent mixed parent pair",'PARENT_BINARY=Path("/home/qian-qi/heptatorch-1b03-cross217220-depth2230-v3/cold-a/native/heptatorch")','PARENT_BINARY=Path(_CI_CONTEXT["parent_binary"])',1),
  ("retain frozen original then bind entire CI reader",before,after,1),
  ("supply original mixed CI context",'    return module\n','    module._CI_CONTEXT=_CI_CONTEXT["parent_context"]\n    return module\n',1),
  ("full Add build report CI proof",'_ADD_PROOF=ADD_PROOF,_ADD_BUILDER_SHA=BUILDER_SHA,_FIRST_NATIVE=FIRST_NATIVE,_SECOND_NATIVE=SECOND_NATIVE)',
   '_ADD_PROOF=ADD_PROOF,_ADD_BUILDER_SHA=BUILDER_SHA,_FIRST_NATIVE=FIRST_NATIVE,_SECOND_NATIVE=SECOND_NATIVE,_CI_CONTEXT=_CI_CONTEXT)',1)]
 derived,proof=derive(old,changes)
 (out/"frozen/ci-build-binding2280.py").write_bytes(derived);proofs["frozen/ci-build-binding2280.py"]=proof
 context["failed_parent_reader"]=identity(out/"frozen/ci-build-binding2280.py")
 before=' m=types.ModuleType("Add2281_original2280_binding");m.__file__=str(HERE/"original_build_binding2280.py")\n'
 after=' path=HERE/"frozen/ci-build-binding2280.py";raw=path.read_bytes()\n need(support.sha(raw)==_CI_CONTEXT["failed_parent_reader"]["sha256"],"whole CI2280 reader with complete original inverse")\n'+before+' m.__dict__["_CI_CONTEXT"]=_CI_CONTEXT["failed_parent_context"]\n'
 adapt(out,"build_binding.py",[
  ("explicit actual2281 CI context",'HERE=Path(__file__).resolve().parent\n','HERE=Path(__file__).resolve().parent\n_CI_CONTEXT=json.loads((HERE/"ci-context.json").read_bytes())\n',1),
  ("first independent fixed Add native",'FIRST_NATIVE=Path("/home/qian-qi/heptatorch-1b03-cross-add2281-build-a-v1/cold-a/native")','FIRST_NATIVE=Path(_CI_CONTEXT["first_native"])',1),
  ("second independent fixed Add native",'SECOND_NATIVE=Path("/home/qian-qi/heptatorch-1b03-cross-add2281-build-b-v1/cold-a/native")','SECOND_NATIVE=Path(_CI_CONTEXT["second_native"])',1),
  ("retain full original failed reader then bind CI source",before,after,1),
  ("full GC build report CI proof",'_GC_PROOF=GC_PROOF,_GC_BUILDER_SHA=BUILDER_SHA,_FIRST_NATIVE=FIRST_NATIVE,_SECOND_NATIVE=SECOND_NATIVE)',
   '_GC_PROOF=GC_PROOF,_GC_BUILDER_SHA=BUILDER_SHA,_FIRST_NATIVE=FIRST_NATIVE,_SECOND_NATIVE=SECOND_NATIVE,_CI_CONTEXT=_CI_CONTEXT)',1)],proofs)
def reference_changes(prefix,manifest,source,raw_manifest,count,copied_count):
 return [
  ("fresh actual private interpreter",json.dumps("/data/heptatorch-1b03-original35/private-v2"),json.dumps(str(prefix)),1),
  ("fresh whole manifest",json.dumps("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json"),json.dumps(str(manifest)),1),
  ("fixed recovered source",json.dumps("/data/heptatorch-1b03-owned-sgd2191-v1/source"),json.dumps(str(source)),1),
  ("actual manifest SHA256","95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3",sha(raw_manifest),1)]
def adapt_reference(out,context,proofs,reference_output):
 prefix=Path(context["prefix"]);manifest=Path(context["manifest"]);source=Path(context["recovered_source"])
 count=context["private_files"];copied=context["copied_dependency_and_python_files"]
 old=read(out/"collect_exact.py")
 context["collector_original"]=identity(out/"collect_exact.py")
 header='import hashlib,json,sys\n'
 added='from pathlib import Path\n_CI_CONTEXT=json.loads((Path(__file__).resolve().parent/"ci-context.json").read_bytes())\n_CI_ORIGINAL=(Path(__file__).resolve().parent/"frozen/ci-original-collect_exact.py").read_bytes()\nif hashlib.sha256(_CI_ORIGINAL).hexdigest()!=_CI_CONTEXT["collector_original"]["sha256"]:raise AssertionError("whole frozen collector before portable adapter")\nif sys.argv[1]!=Path(__file__).read_text():raise AssertionError("actual complete file-executed collector argv")\n'
 changes=[("bind exact executed and original collectors",header,header+added,1),
  ("verify unchanged original producer ancestry",'_restored=sys.argv[1].split("\\n# EXACT_REFERENCE_BODY\\n",1)[1]',
   '_restored=_CI_ORIGINAL.decode().split("\\n# EXACT_REFERENCE_BODY\\n",1)[1]',1),
  ("fresh full92 reference destination",json.dumps("/home/qian-qi/heptatorch-1b03-cross-add224-reference92-v1"),json.dumps(str(reference_output)),1)]
 changes+=reference_changes(prefix,manifest,source,read(manifest),count,copied)
 changes+=[("actual entire private census","17482",str(count),old.count(b"17482")),
  ("bind complete CI collector inverse in evidence",'report["producer_adaptation"]=dict(_adaptation,whole_original_producer_inverse=True)\n',
   'report["producer_adaptation"]=dict(_adaptation,whole_original_producer_inverse=True)\nreport["ci_collector_adapter"]=_CI_CONTEXT["collector_adapter"]\n',1)]
 context["collector_adapter"]=adapt(out,"collect_exact.py",changes,proofs)
 # Extend the unchanged original reference derivation with explicit actual CI paths/census.
 original_reference=read(out/"frozen/reference_binding2230.py")
 extras=reference_changes(prefix,manifest,source,read(manifest),count,copied)
 extras+=[("entire actual independently installed population","17482",str(count),original_reference.count(b"17482")),
          ("exact copied Python/dependency population","4914",str(copied),1)]
 oldcheck='    expected={"report.json","producer.py","payload.json","quiet.stdout","quiet.stderr",'
 newcheck='    need(outer["ci_collector_adapter"]==_CI_CONTEXT["collector_adapter"],"whole exact executed CI collector source inverse")\n'+oldcheck
 # This addition runs after all original 92-scope edits, preserving their source inverse.
 triples=[(before,after,count)for _,before,after,count in extras]+[(oldcheck,newcheck,1)]
 extension='    changes += '+repr(triples)+'\n'
 adapt(out,"reference_binding.py",[
  ("explicit CI reference context","import types\n","import json,types\n",1),
  ("same complete source context",'HERE=Path(__file__).resolve().parent\n','HERE=Path(__file__).resolve().parent\n_CI_CONTEXT=json.loads((HERE/"ci-context.json").read_bytes())\n',1),
  ("all original transformations plus actual CI installation",'    derived=raw\n',extension+'    derived=raw\n',1),
  ("accurate whole actual private claim","all17482_private_files_all12567_wheel_members_all4914_python_dependency_predicates_unchanged",
   "all_actual_private_files_all12567_wheel_members_all_copied_python_dependency_predicates_unchanged",1),
  ("bind exact executing collector inverse context",'    exec(compile(raw,str(path)+":actual-terminal-Add92","exec",dont_inherit=True,optimize=0),module.__dict__)',
   '    module.__dict__["_CI_CONTEXT"]=_CI_CONTEXT\n    exec(compile(raw,str(path)+":actual-terminal-Add92","exec",dont_inherit=True,optimize=0),module.__dict__)',1)],proofs)
def extend_producers(out,proofs):
 extra=("frozen/ci-original-build_binding.py","frozen/ci-original-collect_exact.py","frozen/ci-original-reference_binding.py",
  "frozen/ci-original-execution_support.py","frozen/ci-build-binding2280.py","frozen/ci-parent-build-binding2230.py",
  "frozen/ci-parent-derivation2230.json","ci-context.json","ci-derivation.json")
 before='REFERENCE_FILES=("reference-observations.jsonl","reference-report.json","reference-recipes.jsonl")'
 adapt(out,"execution_support.py",[("retain every original producer and bind all CI sources",before,
  'PRODUCERS=tuple(PRODUCERS)+'+repr(extra)+'\n'+before,1)],proofs)
 return extra

def restore(derived,proof):
 need(sha(derived)==proof["derived_sha256"],"complete derived source identity")
 raw=derived
 for edit in reversed(proof["edits"]):
  at=edit["offset"];before=edit["before"].encode();after=edit["after"].encode()
  need(raw[at:at+len(after)]==after,"whole recorded inverse bytes")
  raw=raw[:at]+before+raw[at+len(after):]
 need(sha(raw)==proof["original_sha256"],"complete original restored hash")
 return raw
def inherited_source(repo,out,gc,parent_gate,gc_context,gc_proofs,population):
 originals=copytree(repo/"tests/cross_family_add_inherited88_v2",out);proofs={}
 # The unchanged inherited88 binding already delegates full build custody to add_binding.
 originals_add={n[12:]:fact for n,fact in originals.items()if n.startswith("add_binding/")}
 wanted=("build_binding.py","artifact_adapter.py")
 extra=("frozen/ci-original-build_binding.py","frozen/ci-build-binding2280.py",
  "frozen/ci-parent-build-binding2230.py","frozen/ci-parent-derivation2230.json")
 for name in wanted+extra:
  target=out/"add_binding"/name;target.parent.mkdir(parents=True,exist_ok=True)
  if target.exists():target.chmod(0o600)
  target.write_bytes(read(gc/name));target.chmod(0o400)
 need(restore(read(out/"add_binding/build_binding.py"),gc_proofs["build_binding.py"])
  ==read(repo/"tests/cross_family_add_inherited88_v2/add_binding/build_binding.py"),"whole original inherited nested GC reader inverse")
 dump(out/"add_binding/ci-context.json",gc_context)
 dump(out/"add_binding/ci-derivation.json",dict(build_reader=gc_proofs["build_binding.py"],
  failed_parent_reader=gc_proofs["frozen/ci-build-binding2280.py"],
  inherited_original_nested_sources=originals_add,
  no_original88_numerical_or_Owner_predicate_changed=True))
 ref_original=read(out/"reference_binding.py");parent_ref=read(parent_gate/"reference_binding.py")
 parent_proof=json.loads(read(parent_gate/"ci-derivation.json"))["adapters"]["reference_binding.py"]
 need(restore(parent_ref,parent_proof)==ref_original,"whole identical original88 reference reader")
 (out/"frozen/ci-original-reference_binding.py").write_bytes(ref_original)
 (out/"reference_binding.py").chmod(0o600);(out/"reference_binding.py").write_bytes(parent_ref);(out/"reference_binding.py").chmod(0o400)
 proofs["reference_binding.py"]=parent_proof
 extras=("frozen/ci-original-reference_binding.py","frozen/ci-original-execution_support.py","ci-context.json","ci-derivation.json",
  "add_binding/ci-context.json","add_binding/ci-derivation.json")+tuple("add_binding/"+x for x in extra)
 last=' if not _name.startswith("__"):globals()[_name]=_value\n'
 extension='\n_module.PRODUCERS=tuple(_module.PRODUCERS)+'+repr(extras)+'\nPRODUCERS=_module.PRODUCERS\n'
 adapt(out,"execution_support.py",[("bind every original88 producer plus complete CI nested custody",last,last+extension,1)],proofs)
 context=dict(schema="heptatorch.cross-family-add.ci.inherited88-context.v1",
  source_commit=SOURCE_COMMIT,source_population=population,
  parent_reference_context=json.loads(read(parent_gate/"ci-context.json")),
  complete_GC_build_context=gc_context,full_original88_cases_unchanged=True,
  source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA)
 dump(out/"ci-context.json",context)
 changed={"reference_binding.py","execution_support.py","add_binding/build_binding.py"}
 for name,fact in originals.items():
  if name not in changed:need(identity(out/name)==fact,"whole original inherited88 source "+name)
 dump(out/"ci-derivation.json",dict(schema="heptatorch.cross-family-add.ci.inherited88-derivation.v1",
  status="PASS_EXACT_CI_CUSTODY_DERIVATION_ONLY",original_files=originals,adapters=proofs,
  nested_build_reader=gc_proofs["build_binding.py"],source_population=population,
  all_whole_original_source_inverses=True,all_original88_numerical_owner_release_rollback_predicates_unchanged=True,
  native_cases=88,expected_backwards=500,expected_late_rollbacks=500,
  native_runtime_executed=False,reference_executed=False,full_pytorch_rewrite_complete=False))
 return dict(original_files=len(originals),extra_producers=len(extras))
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in("repository","source","parent-gate","mixed-build-root","add-build-root","gc-build-root",
  "parent-inventory","prefix","manifest","reference-output","output","inherited-output","evidence"):
  p.add_argument("--"+name,type=Path,required=True)
 a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B")
 repo=a.repository.resolve(strict=True);population=verify_population(repo)
 source=a.source.resolve(strict=True);parent_gate=a.parent_gate.resolve(strict=True)
 prefix=a.prefix.resolve(strict=True);manifest=a.manifest.resolve(strict=True)
 raw_manifest=read(manifest);rows=json.loads(raw_manifest);count=len(rows)+1;copied=count-12567-1
 need(isinstance(rows,dict)and copied>0 and (prefix/"strict-oracle.lock").is_file(),"complete actual independently installed private prefix")
 parent_context=json.loads(read(parent_gate/"ci-context.json"))
 need(parent_context["manifest_identity"]==identity(manifest)and parent_context["private_files"]==count
  and parent_context["actual_parent_inventory"]==identity(a.parent_inventory),"same whole independent reference and parent population")
 build_contexts={}
 for name,helper,build_root in(("failed2280","build.py",a.add_build_root),("fixed2281","build_gc.py",a.gc_build_root)):
  b=module(HERE/helper,"ci_"+name+"_source");_,_,_,proof=b.derive(repo,a.parent_inventory)
  root=build_root.resolve(strict=True)
  for suffix in("cold-a","cold-b"):
   r=json.loads(read(root/suffix/"report.json"))
   need(r["status"]=="PASS_CURRENT_NATIVE_BUILD_ONLY"and r["ci_parent_inventory_adapter"]==proof,"both actual complete "+name+" builds")
  build_contexts[name]=dict(build_adapter=proof,first_native=str(root/"cold-a/native"),
   second_native=str(root/"cold-b/native"),actual_parent_inventory=identity(a.parent_inventory))
 old=build_contexts["failed2280"];old.update(parent_binary=str(a.mixed_build_root.resolve(strict=True)/"cold-a/native/heptatorch"),parent_context=parent_context)
 context=dict(schema="heptatorch.cross-family-add.ci.complete-context.v1",
  source_commit=SOURCE_COMMIT,source_population=population,**build_contexts["fixed2281"],
  failed_parent_context=old,prefix=str(prefix),manifest=str(manifest),
  manifest_identity=identity(manifest),private_files=count,copied_dependency_and_python_files=copied,
  recovered_source=str(source),source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,
  full_original92_numerical_owner_rollback_release_predicates_unchanged=True)
 out=a.output.absolute();originals=copytree(repo/"tests/cross_family_add_v2",out);proofs={}
 adapt_build_readers(out,parent_gate,context,proofs)
 adapt_reference(out,context,proofs,a.reference_output.absolute())
 extra=extend_producers(out,proofs);dump(out/"ci-context.json",context)
 for name,fact in originals.items():
  if name not in proofs:need(identity(out/name)==fact,"complete unchanged original Add92 source "+name)
 report=dict(schema="heptatorch.cross-family-add.ci.complete-source-derivation.v1",
  status="PASS_EXACT_CI_CUSTODY_DERIVATION_ONLY",original_files=originals,adapters=proofs,
  source_population=population,all_whole_original_source_inverses=True,
  all_original92_numerical_owner_release_rollback_and_denominator_predicates_unchanged=True,
  native_cases=92,expected_backwards=452,expected_late_rollbacks=452,
  native_runtime_executed=False,reference_executed=False,full_pytorch_rewrite_complete=False)
 dump(out/"ci-derivation.json",report)
 inheritance=inherited_source(repo,a.inherited_output.absolute(),out,parent_gate,context,proofs,population)
 a.evidence.mkdir(parents=True,exist_ok=True)
 dump(a.evidence/"add-reference-payload.json",{n:read(out/n).decode()for n in("cases.py","reference.py","snapshot.py")})
 dump(a.evidence/"add-source-population.json",population)
 print(json.dumps(dict(status=report["status"],original92_sources=len(originals),inherited88_sources=inheritance["original_files"],
  extra92_producers=len(extra),extra88_producers=inheritance["extra_producers"],private_files=count,
  source_only=True,source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA)))
if __name__=="__main__":main()
