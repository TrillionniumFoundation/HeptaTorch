import ast,base64,copy,gzip,hashlib,json,re,sys,types
from pathlib import Path
WORK_ROOT=Path(__file__).resolve().parent
INPUT=WORK_ROOT.parent/"original33-inputs"
OUT=WORK_ROOT/"out"
OLD_CORPUS=INPUT/"old-corpus"
DISPATCH_PACKAGE=WORK_ROOT.parent/"dispatch13-recovery-v1/original-package.json"
TOOL_ROOT=Path("/workspace/scratch/26f138161a0c/heptatorch-root-recovery-r151/repository/tools/current_runtime/generator131_full35_tools_r151_v1")
TARGET="/data/heptatorch-original35-a38-source33-r150-v1/candidate"
OLD_TARGET="/data/heptatorch-original35-fe3335-integrated-r147-v1/candidate"
NEW_BUILD="/data/heptatorch-int64-lowrank-a38-portable-h-r150-v1/paired/cold/native-first"
NEW_PARTITION="/data/heptatorch-int64-lowrank-a38-portable-h-r150-v1/paired/cold/partition"
NEW_SOURCE="a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569"
NEW_IMAGE="37a0ae3f3efbc56c7343628eefe16fc4e7feaa8ba4e0c40f97f25c65c7bd95b3"
CANONICAL="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
DOMAIN="tools/current_runtime/original35_a38_dispatch_r151_v1"
SUCCESSOR="tools/current_runtime/successor_admission"
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return dict(bytes=len(b),sha256=sha(b))
def encoded(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def load(path,name):
 raw=path.read_bytes();m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def functions(raw,n):
 rows=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",raw,re.M|re.S))
 result={m[1].decode():m[0] for m in rows}
 assert len(rows)==len(result)==n and raw==raw[:rows[0].start()]+b"".join(result.values())
 return result
def replace(raw,before,after):
 if isinstance(before,str):before=before.encode()
 if isinstance(after,str):after=after.encode()
 assert before and raw.count(before)==1 and before!=after
 return raw.replace(before,after,1)
def inverse(before,after,edits,label):
 check=after
 for row in reversed(edits):
  a,b=row["after"].encode(),row["before"].encode()
  assert check.count(a)==1 and row["count"]==1
  check=check.replace(a,b,1)
 assert check==before
 return dict(schema="heptatorch.original35.explicit-a38-source-derivation.r151.v1",
  original_sha256=sha(before),derived_sha256=sha(after),replacements=edits,
  whole_file_inverse_exact=True,label=label,native_execution_performed=False,
  original_case_or_expected_values_modified=False)
def edits_exact(raw,pairs,label):
 old=raw;rows=[]
 for before,after in pairs:
  raw=replace(raw,before,after)
  rows.append(dict(before=before,after=after,count=1))
 return raw,inverse(old,raw,rows,label)
def add_stage(ctx,relative,after,proof):
 before=ctx["derived"][relative]
 assert ctx["journal"]["files"][relative]["derived_sha256"]==sha(before)
 assert proof["original_sha256"]==sha(before) and proof["derived_sha256"]==sha(after)
 ctx["journal"]["files"][relative]["stages"].append(proof)
 ctx["journal"]["files"][relative]["derived_sha256"]=sha(after)
 ctx["derived"][relative]=after
 ctx["proofs"].setdefault(relative,[]).append(proof)
def helper(ctx,relative,raw):
 ctx["overlay"][relative]=raw
 ctx["helpers"][relative]=sha(raw)
def prepare_base():
 assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__
 OUT.mkdir(parents=True,exist_ok=False)
 bundle_raw=(INPUT/"derived-observers.json").read_bytes()
 assert pin(bundle_raw)==dict(bytes=2177233,sha256="3da320249d9d18ebd8741c2e2ed7fadb2808f8f3585d3e073b61f6b48ef57eb9")
 bundle=json.loads(bundle_raw);journal=copy.deepcopy(bundle["derivations"])
 derived={p:s.encode() for p,s in bundle["files"].items() if p in journal["files"]}
 assert len(derived)==52 and all(sha(raw)==journal["files"][p]["derived_sha256"] for p,raw in derived.items())
 ctx=dict(derived=derived,journal=journal,proofs={},overlay={},helpers={},inputs={})
 rewrite=load(INPUT/"rewrite.py","a38_fixed_rewrite")
 ctx["rewrite"]=rewrite
 inspection=json.loads((INPUT/"inspection-report.json").read_bytes())
 translations={
 "07a3ea8703cc5a7ae5b4f79a60678495544ff35cd607396d33a8f2fc12f4ebad":NEW_SOURCE,
 "f54485d093ba3cf23b19719e3d4999ba1df3fd02244729ba8af0e8e5afbe016d":NEW_IMAGE,
 "3335":"3397"}
 for rel,row in inspection["metadata_mentions"].items():
  if rel=="tools/current_runtime/qualification.py":continue
  before=derived[rel];assert sha(before)==row["sha256"]
  lines=before.decode().splitlines(keepends=True);records=[]
  for hit in row["lines"]:
   i=hit["line"]-1;assert lines[i].rstrip("\n")==hit["text"]
   oldline=lines[i];new=oldline
   for old,v in translations.items():new=new.replace(old,v)
   assert new!=oldline and "3335" not in new
   start,end=i,i+1
   current="".join(lines)
   while current.count("".join(lines[start:end]))!=1:
    start=max(0,start-1);end=min(len(lines),end+1)
   old="".join(lines[start:end]);newregion="".join(lines[start:i])+new+"".join(lines[i+1:end])
   assert current.count(old)==1
   lines[i]=new;records.append(dict(before=old,after=newregion,count=1,
    role="explicit source identity, function denominator or schema identity",original_line=hit["line"]))
  after="".join(lines).encode()
  add_stage(ctx,rel,after,inverse(before,after,records,"explicit old3335 to actual3397 profile metadata"))
 cold=WORK_ROOT.parent/"original33-build-bridge"
 qual=(cold/"qualification.py").read_bytes();qinv=json.loads((cold/"qualification-inverse.json").read_bytes())
 proof=dict(qinv,original_sha256=qinv["original"]["sha256"],derived_sha256=qinv["derived"]["sha256"],
  replacements=qinv["edits"],whole_file_inverse_exact=True)
 add_stage(ctx,"tools/current_runtime/qualification.py",qual,proof)
 for name in ("cold_binding.py","cold-identity.json"):
  helper(ctx,SUCCESSOR+"/"+name,(cold/name).read_bytes())
 helper(ctx,SUCCESSOR+"/qualification-a38-inverse.json",(cold/"qualification-inverse.json").read_bytes())
 helper(ctx,SUCCESSOR+"/qualification-basis3335.py",(cold/"basis-qualification3335.py").read_bytes() if (cold/"basis-qualification3335.py").exists() else (INPUT/"qualification.py").read_bytes())
 rel="tests/current_runtime_f64_fixtures.py"
 raw,proof=edits_exact(ctx["derived"][rel],[
  ("CURRENT_PARTITION = '6afb6c6c7d6af8ee10d579b390a7e11a762119917bba6aa50460e68cb0d6b5e8'",
   "CURRENT_PARTITION = 'bdcb9ead97799274133cc422262e206bfe624fbc20e4c398414df5dda39a3654'"),
  ("CURRENT_SHARED_ADMISSION = '1abfb0a19672badd3c78079d21e94d1a4c0196cd784e380eb91d07e456ad8d63'",
   "CURRENT_SHARED_ADMISSION = '"+sha(qual)+"'")],"actual complete cold identity sources")
 add_stage(ctx,rel,raw,proof)
 rel="tests/current_runtime_generator_binding.py"
 before="    builder = loaded(path, read(path, inputs, BUILDER), 'generator131_actual736_builder')\n"
 after=("    builder_raw = read(path, inputs, BUILDER)\n"
  "    cold_path = repository / 'tools/current_runtime/successor_admission/cold_binding.py'\n"
  "    cold = loaded(cold_path, read(cold_path, inputs, '"+sha(ctx["overlay"][SUCCESSOR+"/cold_binding.py"])+"'), 'generator131_actual_a38_cold_producer')\n"
  "    builder, actual_producer_inverse = cold.actual_builder(builder_raw, bind)\n")
 raw,proof=edits_exact(ctx["derived"][rel],[(before,after)],"same actual source partition checker with complete portable producer inverse")
 add_stage(ctx,rel,raw,proof)
 package_raw=DISPATCH_PACKAGE.read_bytes();assert sha(package_raw)=="7c06dfb7dafe33be2202ab3ff5b1bf022e1a98fdc780ae4da7b003a4dd98292d"
 package=json.loads(package_raw)
 for name,text in package["files"].items():
  raw=text.encode();assert pin(raw)==package["pins"][name]
  helper(ctx,DOMAIN+"/"+name,raw)
 ctx["dispatch_package"]=package
 raw64=(WORK_ROOT.parent/"dispatch13-recovery-v1/actual-a38.hepta.gz.base64").read_bytes()
 assert sha(raw64)=="a01520725cf9dc7a3a3e40480535cdfefe6cbb6cb4a94fbfdac5a3f089128340"
 actual=gzip.decompress(base64.b64decode(raw64));assert pin(actual)==dict(bytes=11127081,sha256=NEW_SOURCE)
 baseline=WORK_ROOT.parent/"dispatch13-recovery-v1"
 chunks=b"".join(base64.b64decode((baseline/"parts"/("part-%02d.base64"%i)).read_bytes()) for i in range(35))
 assert sha(chunks)=="9a4d6da6a8fade635e6f5c4500415f1819158c0fb49b58aafe30da2a8776aaa5"
 full=gzip.decompress(chunks);assert sha(full)=="5a3e26c53d036bb9332211388a7bc41a3a03d2bb9719eb9673fddd019cab3ad2"
 canonical=full[10930800:13595017];assert sha(canonical)==CANONICAL
 ctx.update(actual=actual,canonical=canonical,actual_functions=functions(actual,3397),old_functions=functions(canonical,800))
 return ctx
