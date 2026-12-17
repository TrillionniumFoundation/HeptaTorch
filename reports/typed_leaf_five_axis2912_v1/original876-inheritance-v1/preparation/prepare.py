#!/usr/bin/env python3
"""Derive only explicit actual-image wrappers; preserve every original 876 population and assertion."""
import ast,gzip,hashlib,importlib.util,json,os,shutil,sys,zipfile
from pathlib import Path
ROOT=Path("/dev/shm/heptatorch-fiveaxis2912-original876-v1")
E=Path("/dev/shm/heptatorch-fiveaxis2912-source-hosted-v1/readback-v1/selected/execution")
BASIS=E/"repository";REPO=ROOT/"repo";COLD=Path("/dev/shm/heptatorch-fiveaxis2912-native-v1")
OLD="tests/typed_leaf_four_axis2895_v1";NEW="tests/typed_leaf_five_axis2904_v1"
OPROD="tools/current_runtime/typed_leaf_four_axis2895_v1";NPROD="tools/current_runtime/typed_leaf_five_axis2904_v1"
BINDING_SHA="a7ed6eae7501ca206b877dbe7b05d1634e377b1ec2df02455e10cb47dd2535d9"
BUILDER_SHA="7adb39a2ce997edb03b5afe3f212fbb477a5c6418e2db47ae816da17c42b4c6a"
SOURCE="d902d868cd0676d6877b9cdfd6f791c38a3934be195bda9b932505112562e033"
NATIVE="9b4a37157ad9bbd072298dc2147d224e3a8dcc25701cfbaae9b257ccc713bdcd"
def need(x,m):
 if not x:raise AssertionError(m)
def ident(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def pin(p):
 with Path(p).open("rb") as f:return {"bytes":Path(p).stat().st_size,"sha256":hashlib.file_digest(f,"sha256").hexdigest()}
def save(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,sort_keys=True,indent=2)+"\n")
def load(p,label,sha=None):
 if sha:need(pin(p)["sha256"]==sha,"complete fixed module")
 spec=importlib.util.spec_from_file_location(label,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def census(r):return {p.relative_to(r).as_posix():pin(p) for p in sorted(r.rglob("*")) if p.is_file()}
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"-I -S -B")
original=census(BASIS);need(len(original)==142,"complete hosted source corpus142")
save(ROOT/"basis142-before.json",original)
shutil.copytree(BASIS,REPO)
need(census(REPO)==original,"all original142 copied exact")
for p in sorted((E/"candidate-producer").iterdir()):
 if p.is_file() and p.name!="compose-draft.py":shutil.copy2(p,REPO/NPROD/p.name)
shutil.copy2(COLD/"repo"/NEW/"binding.py",REPO/NEW/"binding.py")
need(pin(REPO/NEW/"binding.py")=={"bytes":8549,"sha256":BINDING_SHA},"whole2912 binder")
need(pin(REPO/NPROD/"build.py")["sha256"]==BUILDER_SHA,"whole2912 build capture")
COMMON=[
 ("9b5039fc8307ed8f6d407cc3b23502c22355ef6ffe2ca8a49fac2abe94af23d2",BINDING_SHA),
 ("b3fc2d17aa82553a547d3a0c0d36726a6785444ebbb821f2f296d31962129729",BUILDER_SHA),
 ("07f82086b6c68b4617fb8a1bdb686331438f8306f71a4542a8bc66abe1e89da6",SOURCE),
 ("ef8d53ccdbaeb18a9b05e6c181118db970ed6d69d15e6ab17e0c7f763c6e86c9",NATIVE),
 (OLD,NEW),(OPROD,NPROD),
 ("quadleaf2904","pentaleaf2912"),("quad2904","penta2912"),
 ("ACTUAL2904","ACTUAL2912"),("actual2904","actual2912"),("TO2904","TO2912"),
 ("and2904","and2912"),("complete2904","complete2912"),("to2904","to2912"),
 ("hialeafquad2904","hialeafpenta2912"),
 ("typed-leaf-four-axis2904","typed-leaf-five-axis2912"),
 ("functions=2904","functions=2912"),("['functions']==2904","['functions']==2912"),
 ("candidate_version=2904","candidate_version=2912"),("'candidate_version': 2904","'candidate_version': 2912"),
 ("to 2904.","to 2912."),("actual 2904 image.","actual 2912 image."),("published 2904 complete","published 2912 complete"),
]
proofs={}
def derive(name,extra=(),pins=False):
 source=(BASIS/OLD/name).read_text();current=source;edits=[]
 for a,b in [*COMMON,*extra]:
  n=current.count(a)
  if n:
   need(b not in current,"unambiguous literal replacement "+name+" "+a)
   current=current.replace(a,b);edits.append({"before":a,"after":b,"count":n})
 if pins:
  tree=ast.parse(current)
  assignment=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="PINS" for t in n.targets))
  lines=current.splitlines(keepends=True);before="".join(lines[assignment.lineno-1:assignment.end_lineno])
  oldpins=ast.literal_eval(assignment.value)
  newpins={p:pin(REPO/p) for p in oldpins}
  after="PINS="+json.dumps(newpins,indent=2)+"\n"
  need(current.count(before)==1 and after not in current,"exact PINS block")
  current=current.replace(before,after);edits.append({"before":before,"after":after,"count":1})
 inverse=current
 for edit in reversed(edits):
  need(inverse.count(edit["after"])==edit["count"],"whole inverse selector "+name)
  inverse=inverse.replace(edit["after"],edit["before"])
 need(inverse.encode()==(BASIS/OLD/name).read_bytes(),"entire original supervisor inverse "+name)
 ast.parse(current)
 target=REPO/NEW/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(current)
 proof={"schema":"heptatorch.actual2912.original2904.wrapper-inverse.v1","basis_path":OLD+"/"+name,
  "basis_sha256":pin(BASIS/OLD/name)["sha256"],"source_sha256":pin(target)["sha256"],
  "basis":ident(source.encode()),"source":ident(current.encode()),"edits":edits,
  "entire_original_byte_inverse":True,"all_original_numeric_Owner_Version_storage_release_assertions_preserved":True,
  "original_deadlines_unchanged":True,"numeric_executed_by_derivation":False}
 proofs[name]=proof
 return target,proof
for name in ["run-four.py","native32.py","native24.py"]:
 target,proof=derive(name)
 save(REPO/NEW/name.replace(".py","-source-inverse.json"),proof)
target,proof=derive("original816/prepare-inputs.py",extra=[("'bytes': 8264","'bytes': 8549")])
save(REPO/NEW/"original816/prepare-source-inverse.json",proof)
preparer_sha=pin(target)["sha256"]
target,proof=derive("original816/run.py",extra=[("75e6cf006b697bb201ff247809874da6fc8767e74e3da99cfdf2b4681a4dc1b4",preparer_sha)])
save(REPO/NEW/"original816/run-source-inverse.json",proof)
target,proof=derive("run-inherited56.py",pins=True)
save(REPO/NEW/"run-inherited56-source-inverse.json",proof)
need(census(BASIS)==original,"original142 source corpus unchanged")
for name in original:
 if name.startswith("tools/current_runtime/typed_leaf_five_axis2904_v1/"):continue
 need(pin(REPO/name)==original[name],"all original non-production corpus bytes unchanged "+name)
builder=load(REPO/NPROD/"build.py","actual2912_capture",BUILDER_SHA)
archive=Path("/workspace/scratch/c10d27f434b9/hole2895-original816-inputs/HeptaTorch_Overlap2848_Original816_CompleteInputs_v2.zip")
need(pin(archive)=={"bytes":854508,"sha256":"39a2cb281d72af2a1d795ae9914b3894e70498329a7a86942ec6429e75eed738"},"whole immutable158 source archive")
restorer=REPO/"tools/ci/typed_leaf_four_axis2904_v1/restore-original816.py"
terminals=[]
terminals.append(builder.run([sys.executable,"-I","-S","-B",str(restorer),"--zip",str(archive),"--bytes","854508","--sha256","39a2cb281d72af2a1d795ae9914b3894e70498329a7a86942ec6429e75eed738","--output",str(ROOT/"original816-basis")],ROOT/"prepare-processes/01-original158",300))
with zipfile.ZipFile(archive) as z:
 names=[x for x in z.namelist() if x.endswith(".manifest.jsonl.gz")];need(len(names)==1,"one original manifest")
 manifest=z.read(names[0]);need(ident(manifest)=={"bytes":5190,"sha256":"de8b87e09e4b79f9509cfe8bb47ca56ac2a71301a003520c8defa68d83733ae1"},"whole immutable manifest")
 (ROOT/"original816-manifest.jsonl.gz").write_bytes(manifest)
terminals.append(builder.run([sys.executable,"-I","-S","-B",str(REPO/NEW/"original816/prepare-inputs.py"),
 "--basis",str(ROOT/"original816-basis"),"--manifest",str(ROOT/"original816-manifest.jsonl.gz"),
 "--binding",str(REPO/NEW/"binding.py"),"--output",str(ROOT/"original816-inputs"),
 "--report",str(ROOT/"original816-source-admission.json")],ROOT/"prepare-processes/02-four-wrappers",300))
admission=json.loads((ROOT/"original816-source-admission.json").read_text())
need(admission["status"]=="PASS_COMPLETE_IMMUTABLE2848_TO2912_ORIGINAL816_SOURCE_ADAPTATION_ONLY" and admission["original_files"]==158 and admission["unchanged_original_files"]==154,"whole original158 with only4 profile wrappers")
fiftysix=load(REPO/NEW/"run-inherited56.py","actual2912_source56")
fiftysix.census(REPO);inverses=fiftysix.inverses(REPO)
binding=load(REPO/NEW/"binding.py","actual2912_inherited_binding",BINDING_SHA)
bound=binding.bind(COLD/"cold/build.json",COLD/"cold/native/heptatorch")
need(bound["functions"]==2912 and bound["objects"]==55 and bound["source_sha256"]==SOURCE and bound["native_sha256"]==NATIVE,"complete frozen actual image")
save(ROOT/"complete-build-binding-preparation.json",bound)
report={"status":"PASS_ACTUAL2912_COMPLETE_ORIGINAL876_PREPARATION_ONLY",
 "old2904_wrapper_count":len(proofs),"entire_old2904_wrapper_inverses":proofs,
 "complete_original56_supervisor_inverses":inverses,"original816_files":158,"original816_unchanged_files":154,
 "original816_changed_files":admission["changed_files"],"all_original_876_numeric_populations_unchanged":True,
 "source_sha256":SOURCE,"native_sha256":NATIVE,"objects":55,"native_processes":56,"outer_inputs":17,
 "complete_original142_corpus_before":original,"all_current_repository_inputs":census(REPO),
 "preparation_terminals":terminals,"new_native_or_Torch_cases_executed":0,"old_UNKNOWN_restarted":False,
 "prior_native_qualification_transferred":False}
save(ROOT/"preparation-report.json",report)
print(json.dumps({k:report[k] for k in ["status","old2904_wrapper_count","original816_files","original816_unchanged_files","objects","new_native_or_Torch_cases_executed"]}))
