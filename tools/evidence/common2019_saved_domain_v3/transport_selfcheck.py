"""Compare original and indexed transport admission and complete artifact bytes."""
import hashlib,json,os,stat,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
OUT=HERE.parent/"transport-selfcheck"
def need(ok,label):
 if not ok:raise ValueError(label)
def pin(p):
 raw=p.read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(name,expected):
 p=HERE/name;raw=p.read_bytes();need(hashlib.sha256(raw).hexdigest()==expected,"whole explicit transport source")
 m=types.ModuleType(name);m.__file__=str(p);exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
old=load("archive_evidence_original.py","5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796")
new=load("archive_evidence.py","6cb5ba3c4bb60bf639a182d72c499bd9201361912a76957171607e032a606598")
need(not OUT.exists(),"new transport control evidence");OUT.mkdir()
fixture=OUT/"fixture";fixture.mkdir();(fixture/"d").mkdir()
for rel,raw in (("a.txt",b"first\n"),("ab.txt",b"prefix neighbor\n"),("d/b.txt",b"nested\n"),("d/colon:name",b"literal POSIX name\n")):
 p=fixture/rel;p.write_bytes(raw);p.chmod(0o644)
(fixture/"link").symlink_to("d")
before={str(p.relative_to(fixture)):({"target":os.readlink(p)}if p.is_symlink()else pin(p))
 for p in fixture.rglob("*")if p.is_file()or p.is_symlink()}
cases=[
 ("single-file",["fixture/a.txt"],None),
 ("prefix-siblings",["fixture/a.txt","fixture/ab.txt"],None),
 ("whole-directory",["fixture/d"],None),
 ("leaf-link",["fixture/link"],None),
 ("duplicate",["fixture/a.txt","fixture/a.txt"],"ValueError"),
 ("ancestor-first",["fixture/d","fixture/d/b.txt"],"ValueError"),
 ("descendant-first",["fixture/d/b.txt","fixture/d"],"ValueError"),
 ("symlink-parent",["fixture/link/b.txt"],"ValueError")]
results=[]
for label,includes,error_kind in cases:
 results_pair=[]
 for which,module in (("original",old),("indexed",new)):
  output=OUT/(label+"-"+which)
  try:
   manifest=module.pack(output,{"fixture":fixture},includes)
   result=dict(status="ARCHIVED",manifest=manifest,files={p.name:pin(p)for p in sorted(output.iterdir())})
  except BaseException as error:
   result=dict(status="REJECTED",error_type=type(error).__name__,error=str(error))
  results_pair.append(result)
 a,b=results_pair;need(a==b,"exact original/indexed outcome, names, modes, bytes and messages: "+label)
 if error_kind is None:
  need(a["status"]=="ARCHIVED","original accepted transport case")
  for name in ("native-evidence.tar","manifest.json","SHA256SUMS"):
   need((OUT/(label+"-original")/name).read_bytes()==(OUT/(label+"-indexed")/name).read_bytes(),"all original complete artifact bytes")
 else:need(a["status"]=="REJECTED"and a["error_type"]==error_kind,"original full overlap/link refusal")
 results.append(dict(case=label,includes=includes,original_and_indexed=a,entire_original_transport_outcome_equal=True))
after={str(p.relative_to(fixture)):({"target":os.readlink(p)}if p.is_symlink()else pin(p))
 for p in fixture.rglob("*")if p.is_file()or p.is_symlink()}
need(before==after,"all control input bytes and link targets unchanged")
report=dict(schema="heptatorch.evidence.overlap-index.actual-controls.v1",
 status="PASS_ALL_ORIGINAL_TRANSPORT_ADMISSION_AND_BYTE_CONTROLS",
 controls=8,accepted=4,rejected=4,results=results,
 HIA_native_executed=False,Torch_executed=False,numerical_qualification_inferred=False)
(OUT/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=report["status"],controls=8,accepted=4,rejected=4,report=pin(OUT/"report.json")),sort_keys=True),flush=True)
