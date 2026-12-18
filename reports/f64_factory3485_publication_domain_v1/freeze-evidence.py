"""Freeze the complete observed source-proof outputs into the owned repository tree."""
from pathlib import Path
import gzip,hashlib,io,json,os,re,shutil,stat,tarfile

ROOT=Path(__file__).resolve().parent
REPO=ROOT/"repository"
MOD=REPO/"tools/current_runtime/f64_factory3485_publication_domain_v1"
DEST=REPO/"reports/f64_factory3485_publication_domain_v1"

def ident(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw)
 return ident(raw)
def jsonbytes(value):
 return (json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
def functions(raw):
 return {m[1].decode():(m[0],m.start(),m.end()) for m in re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n',raw,re.M|re.S)}
assert not DEST.exists()
DEST.mkdir(parents=True)
outputs={}
proofs={}
for name in ("actual97bb-v1","actual8d8deb-v1"):
 src=ROOT/name;raw=(src/"report.json").read_bytes();r=json.loads(raw)
 t=json.loads((src/"terminal.json").read_bytes())
 assert t["exit_code"]==0 and not t["timed_out"] and t["stdout_eof"] and t["stderr_eof"] and t["stderr"]["bytes"]==0
 assert r["all_inputs_unchanged"] and r["publication_domain"]["complete_cells"]==952
 assert r["status"]=="PASS_CONDITIONAL_ORIGINAL_PUBLICATION_AND_RETAINED_COMMAND_SOURCE_ONLY"
 z=gzip.compress(raw,mtime=0);assert gzip.decompress(z)==raw
 out=DEST/name;outputs[name]={"original_report":ident(raw),"report_gzip":write(out/"report.json.gz",z)}
 for p in sorted(src.iterdir()):
  assert p.is_file()
  if p.name=="report.json":continue
  write(out/p.name,p.read_bytes())
 proofs[name]=r
for p in sorted((ROOT/"failed-draft-v1").iterdir()):
 write(DEST/"failed-draft-v1"/p.name,p.read_bytes())
for name in ("run-proof.py","run-controls.py"):
 write(DEST/name,(ROOT/name).read_bytes())
src=ROOT/"controls-attempt-v1"
ct=json.loads((src/"terminal.json").read_bytes())
cr=json.loads((src/"actual/report.json").read_bytes())
assert ct["exit_code"]==0 and ct["stderr"]["bytes"]==0 and ct["stdout_eof"] and ct["stderr_eof"]
assert cr["status"]=="PASS_SOURCE_CONTROLS_ONLY" and cr["semantic_rejections"]==17 and cr["whole_source_rejections"]==2
members=[]
bio=io.BytesIO()
with gzip.GzipFile(fileobj=bio,mode="wb",mtime=0) as gz:
 with tarfile.open(fileobj=gz,mode="w",format=tarfile.PAX_FORMAT) as tar:
  for p in sorted(src.rglob("*")):
   assert not p.is_symlink()
   if p.is_dir():continue
   raw=p.read_bytes();rel=p.relative_to(src).as_posix()
   mode=stat.S_IMODE(p.stat().st_mode)
   i=tarfile.TarInfo(rel);i.size=len(raw);i.mode=mode;i.uid=i.gid=0;i.mtime=0;i.uname=i.gname=""
   tar.addfile(i,io.BytesIO(raw))
   members.append(dict(path=rel,mode=mode,**ident(raw)))
packed=bio.getvalue();seen=[]
with tarfile.open(fileobj=io.BytesIO(packed),mode="r:gz") as tar:
 for i in tar:
  assert i.isfile() and i.name not in seen
  raw=tar.extractfile(i).read();e=next(v for v in members if v["path"]==i.name)
  assert i.mode==e["mode"] and ident(raw)=={k:e[k] for k in ("bytes","sha256","git_blob_sha1")}
  seen.append(i.name)
assert seen==[x["path"] for x in members]
outputs["controls"]={"archive":write(DEST/"controls/originals.tar.gz",packed),"members":members}
write(DEST/"controls/members.json",jsonbytes(members))
write(DEST/"controls/report.json",(src/"actual/report.json").read_bytes())
for name in ("request.json","terminal.json","stdout","stderr"):
 write(DEST/"controls"/name,(src/name).read_bytes())
paths={
 "97bb":Path("/tmp/heptatorch-f64-factory3485-canonical800-c10d-v39/comparison-v1/aggregate3485.hepta"),
 "8d8deb":Path("/tmp/heptatorch-factory3485-fe-c10d-v1/candidate-v3/aggregate3485-gc-readonly.hepta"),
 "canonical":Path("/tmp/heptatorch-f64-factory3485-canonical800-c10d-v39/original/tools/current_runtime/source/runtime.hepta")}
allraw={k:p.read_bytes() for k,p in paths.items()};allfn={k:functions(v) for k,v in allraw.items()}
pins=json.loads((MOD/"body-pins.json").read_bytes())["body_pins"]
readers=set(proofs["actual97bb-v1"]["publication_domain"]["complete_unchanged_read_closure"])
names=set(pins)|readers
assert all(allfn["97bb"][n][0]==allfn["8d8deb"][n][0] for n in names)
oldnames={"valid","terror","publish_tensor","entry","command"}|readers
extraction={}
for kind,selected in (("actual",sorted(names)),("canonical",sorted(oldnames))):
 rawkey="97bb" if kind=="actual" else "canonical"
 body=b"".join(allfn[rawkey][n][0] for n in selected)
 gz=gzip.compress(body,mtime=0);assert gzip.decompress(gz)==body
 extraction[kind]={"source":ident(allraw[rawkey]),"combined_bodies":ident(body),
   "gzip":write(DEST/f"source-bodies-{kind}.hepta.gz",gz),
   "functions":[dict(name=n,source_byte_start=allfn[rawkey][n][1],source_byte_end=allfn[rawkey][n][2],**ident(allfn[rawkey][n][0])) for n in selected]}
extraction["both_actual_sources_whole_compared"]={k:ident(allraw[k]) for k in ("97bb","8d8deb")}
extraction["complete_relevant_bodies_unchanged_between_actual_sources"]=sorted(names)
extraction["each_whole_source_proof_ran_independently"]=True
write(DEST/"source-body-custody.json",jsonbytes(extraction))
q=dict(schema="heptatorch.f64-factory3485.publication-domain-observed.v1",
 status="PASS_CONDITIONAL_ORIGINAL_PUBLICATION_SOURCE_ONLY",
 actual_sources={k:ident(v) for k,v in allraw.items()},
 independent_complete_source_runs=2,complete_guard_partitions_per_run=952,
 semantic_control_positive=1,semantic_mutation_rejections=17,whole_source_rejections=2,
 original_unmodified_b122_failure_preserved=True,
 one_publication_call_inverse=True,unchanged_original_entry_and_command_predicates=True,
 all_original_source_inputs_unchanged=True,native_executed=False,Torch_executed=False,
 original35_qualified=False,
 original_domain=dict(opcodes=[0,119],excluded_unary_opcode=3,dtypes=[0,1,2,3],
 node_and_consulted_parent_ranks=[0,4],Owner="Original validated Owner and descriptor bounds are required."),
 complete_terminal_operation="The same actual publish_tensor(state,node) is retained opaquely with its full effects and arbitrary return.",
 outputs=outputs,body_extracts=extraction)
write(DEST/"qualification.json",jsonbytes(q))
records=[]
for prefix in (MOD,DEST):
 for p in sorted(prefix.rglob("*")):
  if not p.is_file():continue
  data=p.read_bytes();records.append(dict(path=p.relative_to(REPO).as_posix(),mode="100644",**ident(data)))
manifest=dict(schema="heptatorch.exact-publication-manifest.v1",files=records,count=len(records),
 total_bytes=sum(x["bytes"] for x in records),native_executed=False,Torch_executed=False)
(ROOT/"publication-manifest.json").write_bytes(jsonbytes(manifest))
print(json.dumps({k:manifest[k] for k in ("count","total_bytes","native_executed","Torch_executed")},sort_keys=True))

