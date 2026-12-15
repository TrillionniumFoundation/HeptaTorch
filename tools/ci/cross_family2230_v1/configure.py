#!/usr/bin/env python3
"""Derive portable CI custody around the unchanged complete mixed88 numerical gate."""
import argparse,ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PINS={"build_binding.py":"2846ac8d32a14faff68eb42baf83a67bd32199e2863f2ef403709d92b9121c12",
 "reference_binding.py":"89ebfd9c9890024d5f6510fb965fdb526fc0d669da477f384756c2d367fa977a",
 "execution_support.py":"7e6bfaaa147711f9193507628737010a9a6725806b8c1c624b6d94edbe9bfa9e"}
PRODUCER_SHA="b1b28f07e27c4efffc4fd90d612d0b35d2c9f5c5a86aee1634d6e82594c63089"
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"complete ordinary input")
 b=p.read_bytes();z=p.lstat()
 need(all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable complete input")
 return b
def identity(p):b=read(p);return dict(bytes=len(b),sha256=sha(b))
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def derive(original,changes):
 current=original;edits=[]
 for label,before,after,count in changes:
  before,after=before.encode(),after.encode()
  need(current.count(before)==count and count>0,"exact adaptation context: "+label)
  if before==after:continue
  cursor=0
  for _ in range(count):
   at=current.index(before,cursor);edits.append((at,before,after,label))
   current=current[:at]+after+current[at+len(before):];cursor=at+len(after)
 inverse=current
 for at,before,after,label in reversed(edits):
  need(inverse[at:at+len(after)]==after,"exact inverse bytes: "+label)
  inverse=inverse[:at]+before+inverse[at+len(after):]
 need(inverse==original,"whole complete source inverse")
 ast.parse(current)
 return current,dict(original_sha256=sha(original),derived_sha256=sha(current),
  whole_original_source_inverse=True,edits=[dict(offset=a,before=b.decode(),after=c.decode(),purpose=d)for a,b,c,d in edits])
def adapt_gate(repo,source,prefix,manifest,raw_manifest,count,copied_count,out,a,context,copied):
 proofs={}
 def adapt(name,changes):
  original=read(out/name);derived,proof=derive(original,changes)
  frozen=out/"frozen"/("ci-original-"+name);need(not frozen.exists(),"new explicit original CI source")
  frozen.write_bytes(original);frozen.chmod(stat.S_IMODE((out/name).stat().st_mode))
  (out/name).chmod(0o600);(out/name).write_bytes(derived);(out/name).chmod(0o400);proofs[name]=proof
 added_inventory=("      ('INVENTORY_SHA=\"499e9ac4f78af56889bbcdba01ad7ea414d2d8a9401df22b703ad10be655e825\"',"
                  "'INVENTORY_SHA=\"'+_CI_CONTEXT['actual_parent_inventory']['sha256']+'\"'),\n")
 old_full='        full=json.loads((outer/"report.json").read_bytes())\n'
 new_full=old_full+'        need(full["ci_parent_inventory_adapter"]==_CI_CONTEXT["build_adapter"],"whole actual CI parent-inventory adapter")\n'
 added_check="      ("+repr(old_full)+","+repr(new_full)+"),\n"
 adapt("build_binding.py",[
  ("actual recorded CI context",'HERE=Path(__file__).resolve().parent\n','HERE=Path(__file__).resolve().parent\n_CI_CONTEXT=json.loads((HERE/"ci-context.json").read_bytes())\n',1),
  ("exact CI inventory and additive builder proof",'    changes=[\n','    changes=[\n'+added_inventory+added_check,1),
  ("bind the same CI context into complete original reader",
   'module.__dict__.update(_DEPTH_PROOF=DEPTH_PROOF,_DEPTH_BUILDER_SHA=BUILDER_SHA)',
   'module.__dict__.update(_DEPTH_PROOF=DEPTH_PROOF,_DEPTH_BUILDER_SHA=BUILDER_SHA,_CI_CONTEXT=_CI_CONTEXT)',1)])
 original=read(out/"reference_binding.py")
 changes=[
  ("fresh private interpreter",json.dumps("/data/heptatorch-1b03-original35/private-v2"),json.dumps(str(prefix)),1),
  ("fresh complete private manifest",json.dumps("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json"),json.dumps(str(manifest)),1),
  ("fixed recovered custodian source",json.dumps("/data/heptatorch-1b03-owned-sgd2191-v1/source"),json.dumps(str(source)),1),
  ("actual full manifest identity","95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3",sha(raw_manifest),1),
  ("exact complete independently installed file count","17482",str(count),original.count(b"17482")),
  ("exact copied dependency and Python count","4914",str(copied_count),1)]
 adapt("reference_binding.py",changes)
 extra='''\n# Include every CI adapter source, the entire original sources and the exact context.\n_CI_EXTRA=("frozen/ci-original-build_binding.py","frozen/ci-original-reference_binding.py",\n "frozen/ci-original-execution_support.py","ci-context.json","ci-derivation.json")\n_module.PRODUCERS=tuple(_module.PRODUCERS)+_CI_EXTRA\nPRODUCERS=_module.PRODUCERS\n'''
 last='    if not _name.startswith("__"):globals()[_name]=_value\n'
 adapt("execution_support.py",[("extend the complete staged producer population",last,last+extra,1)])
 frozen=HERE/"frozen/reference_producer.py";producer=read(frozen);need(sha(producer)==PRODUCER_SHA,"whole original actual-Torch88 custody wrapper")
 changes=[
  ("fresh output directory",json.dumps("/data/heptatorch-1b03-cross217220-reference88-v1"),json.dumps(str(a.reference_output.absolute())),1),
  ("fresh independently installed interpreter",json.dumps("/data/heptatorch-1b03-original35/private-v2"),json.dumps(str(prefix)),1),
  ("fresh full manifest",json.dumps("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json"),json.dumps(str(manifest)),1),
  ("fixed recovered complete source",json.dumps("/data/heptatorch-1b03-owned-sgd2191-v1/source"),json.dumps(str(source)),1),
  ("actual whole copy manifest","95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3",sha(raw_manifest),1),
  ("exact entire independently copied file count","17482",str(count),producer.count(b"17482")),
  ("retain actual file-executed driver source",'.write_text(sys.argv[1])','.write_bytes(Path(__file__).read_bytes())',1)]
 current,proof=derive(producer,changes);proofs["reference-driver.py"]=proof
 a.evidence.mkdir(parents=True,exist_ok=True);driver=a.evidence/"reference-driver.py";need(not driver.exists(),"new actual reference driver");driver.write_bytes(current)
 payload={n:read(out/n).decode()for n in("cases.py","reference.py","snapshot.py")}
 dump(a.evidence/"reference-payload.json",payload)
 for name,wanted in copied.items():
  if name not in PINS:need(identity(out/name)==wanted,"unchanged original complete source "+name)
 report=dict(schema="heptatorch.cross2230.ci.portable-custody-derivation.v1",
  status="PASS_EXACT_CI_CUSTODY_DERIVATION_ONLY",original_source_commit=context["original_source_commit"],
  original_files=copied,adapters=proofs,all_whole_original_source_inverses=True,
  original_numerical_Owner_rollback_release_and_denominator_predicates_unchanged=True,
  actual_private_files=count,actual_parent_artifacts=527,native_cases=88,expected_backwards=500,
  native_runtime_executed=False,reference_executed=False,full_pytorch_rewrite_complete=False)
 dump(out/"ci-derivation.json",report)
 print(json.dumps(dict(status=report["status"],original_files=len(copied),private_files=count,parent_artifacts=527,source_only=True)))
 return report
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in("repository","source","build-root","parent-inventory","prefix","manifest","reference-output","output","evidence"):
  p.add_argument("--"+name,type=Path,required=True)
 a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B")
 repo=a.repository.resolve(strict=True);source=a.source.resolve(strict=True);prefix=a.prefix.resolve(strict=True)
 manifest=a.manifest.resolve(strict=True);raw_manifest=read(manifest);rows=json.loads(raw_manifest)
 need(isinstance(rows,dict)and len(rows)>12567,"complete independently copied CI private manifest")
 count=len(rows)+1;copied_count=count-12567-1
 need((prefix/"strict-oracle.lock").is_file(),"original custodian creates its existing private lock first")
 out=a.output.absolute();need(out==out.resolve()and not out.exists(),"new isolated gate source");out.mkdir(parents=True)
 originals=repo/"tests/cross_family_views_v3";copied={}
 for f in sorted(originals.rglob("*")):
  need(not f.is_symlink(),"ordinary original source tree")
  if f.is_dir():continue
  body=read(f);rel=f.relative_to(originals);target=out/rel;target.parent.mkdir(parents=True,exist_ok=True)
  target.write_bytes(body);target.chmod(stat.S_IMODE(f.stat().st_mode));copied[rel.as_posix()]=identity(f)
 for name,wanted in PINS.items():need(identity(out/name)["sha256"]==wanted,"whole fixed original "+name)
 spec=importlib.util.spec_from_file_location("mixed2230_ci_build_adapter",HERE/"build.py")
 build=importlib.util.module_from_spec(spec);spec.loader.exec_module(build)
 _,_,_,build_proof=build.derive(repo,a.parent_inventory)
 for suffix in("cold-a","cold-b"):
  report=json.loads(read(a.build_root/suffix/"report.json"))
  need(report["status"]=="PASS_CURRENT_NATIVE_BUILD_ONLY"and report["ci_parent_inventory_adapter"]==build_proof,"both actual independent CI builders used the exact full adapter")
 context=dict(schema="heptatorch.cross2230.ci.custody-context.v1",
  original_source_commit="da191c69699db2c4160474cdc623c57910b630bf",
  actual_parent_inventory=identity(a.parent_inventory),build_adapter=build_proof,
  prefix=str(prefix),manifest=str(manifest),manifest_identity=identity(manifest),
  private_files=count,copied_dependency_and_python_files=copied_count,
  checker=str(source/"tests/common2019_base270_v1/reference.py"),
  supervisor=str(source/"tests/current_runtime_process.py"),all_original88_cases_unchanged=True,
  native_image_sha256="528f61f9257ead7ee460830d3176485453d6fd1e7fe51947cad20ff9db62eb76")
 dump(out/"ci-context.json",context)
 adapt_gate(repo,source,prefix,manifest,raw_manifest,count,copied_count,out,a,context,copied)
if __name__=="__main__":main()
