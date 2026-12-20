"""Restore all NG3951 cold-build originals and verify the original readers."""
from pathlib import Path
import argparse,base64,hashlib,io,json,lzma,os,stat,sys,tarfile,types

ARCHIVES={
 "complete-originals.tar.xz":{"bytes":3217688,"sha256":"d0da06ad0b974098954f6b85f8959b241c11db8106ce3ba29e94906e50d55e5c"},
 "external-inputs.tar.xz":{"bytes":1155844,"sha256":"0a9caf7a37647506ad7bc309ff1787a9b78e23dbe9bdfc6b9bb83b007c3eba2d"},
 "metadata.json.xz":{"bytes":294624,"sha256":"40652bbe2be379acf57ed697fcd97fc98b97c28ea3b647e77b40cb46073000e3"}}
RAW_TAR={"bytes":291307520,"sha256":"5150271913e91f7ac9f9300fa91373f69798cf38f9f8e1bb658c4b5da5fd3b8d"}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def safe(name):
 p=Path(name);assert p.parts and not p.is_absolute() and ".." not in p.parts and p.as_posix()==name
 return p
def read(p,want=None):
 assert p.resolve(strict=True)==p
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
 b=p.read_bytes();t=p.lstat()
 attrs=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
 assert tuple(getattr(s,k)for k in attrs)==tuple(getattr(t,k)for k in attrs)
 if isinstance(want,str):assert pin(b)["sha256"]==want,str(p)
 elif want is not None:assert pin(b)=={k:want[k]for k in("bytes","sha256")},str(p)
 return b
def stream_identity(blob):
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);h=hashlib.sha256();size=0
 for offset in range(0,len(blob),65536):
  assert not decoder.eof;data=blob[offset:offset+65536]
  while True:
   b=decoder.decompress(data,max_length=1024*1024);h.update(b);size+=len(b);data=b""
   if decoder.eof or decoder.needs_input:break
 assert decoder.eof and not decoder.unused_data
 return dict(bytes=size,sha256=h.hexdigest())
def reconstruct(package,manifest,name):
 out=bytearray()
 rows=sorted((r for r in manifest["parts"]if r["path"].startswith(name+"/")),key=lambda r:r["offset"])
 for row in rows:
  encoded=read(package/"transport"/safe(row["path"]),row)
  b=base64.b64decode(encoded,validate=True)
  assert base64.b64encode(b)==encoded and pin(b)==row["decoded"] and row["offset"]==len(out)
  out.extend(b)
 blob=bytes(out);assert pin(blob)==ARCHIVES[name];return blob
def restore(blob,index,out):
 out.mkdir(parents=True,exist_ok=False)
 expected={r["path"]:r for r in index["members"]};seen=set();mapping={};size=0
 assert len(expected)==len(index["members"])==index["member_count"]
 with tarfile.open(fileobj=io.BytesIO(blob),mode="r:xz")as tar:
  for member in tar:
   assert member.isfile() and member.name in expected and member.name not in seen
   row=expected[member.name];b=tar.extractfile(member).read()
   assert pin(b)=={k:row[k]for k in("bytes","sha256")} and member.mode==row["mode"]
   p=out/safe(member.name);p.parent.mkdir(parents=True,exist_ok=True)
   with p.open("xb")as f:f.write(b)
   os.chmod(p,member.mode);assert read(p,row)==b and stat.S_IMODE(p.stat().st_mode)==member.mode
   assert row["source"]not in mapping;mapping[row["source"]]=p;seen.add(member.name);size+=len(b)
 assert seen==set(expected) and size==index["original_bytes"]
 return mapping
def inverse(old,new,proof):
 assert pin(old)==proof["before"] and pin(new)==proof["after"] and proof["whole_file_inverse"]
 current=old
 for row in proof["replacements"]:
  before,after=row["before"].encode(),row["after"].encode()
  assert row["count"]==1 and current.count(before)==1;current=current.replace(before,after,1)
 assert current==new
 for row in reversed(proof["replacements"]):
  before,after=row["before"].encode(),row["after"].encode()
  assert current.count(after)==1;current=current.replace(after,before,1)
 assert current==old

def audit(actual):
 def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
 registered={}
 def bind(p,want=None):
  p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
  b=p.read_bytes()
  if isinstance(want,str):assert hashlib.sha256(b).hexdigest()==want,str(p)
  elif want is not None:assert pin(b)=={k:want[k]for k in("bytes","sha256")},str(p)
  registered[str(p)]=pin(b);return b
 def mod(p):
  m=types.ModuleType("restored_"+p.stem);m.__file__=str(p);exec(compile(bind(p),str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
 r=json.loads(bind(actual/"report.json","67f596d41896e758b8333857472e91ca92e06abb973123eeae45615b075ce578"))
 assert r["status"]=="PASS_COMPLETE_CANONICAL800_AND_NEW_DIRECT_COLD_PAIR"
 assert r["native"]==dict(bytes=13795328,sha256="866b2872d65d328d915a7991456d3b215d32d4651426f5b37ac408d9b5564cac")
 qpath=actual/"candidate/tools/current_runtime/qualification.py"
 inverse(bind(actual/"executed-package/basis/basis-qualification.py"),bind(qpath),json.loads(bind(actual/"qualification-derivation.json")))
 inverse(bind(actual/"executed-package/basis/transition.py"),bind(actual/"transition.py"),json.loads(bind(actual/"transition-derivation.json")))
 q=mod(qpath);admitted=[]
 for name,want in zip(("native-first","native-second"),r["build_reports"]):
  bind(actual/name/"build.json",want)
  got=q.admit_build(actual/name,bind)
  assert got["status"]=="PASS_NATIVE_BUILD_ONLY" and len(got["units"])==31 and len(got["processes"])==32
  assert got["native_sha256"]==r["native"]["sha256"] and got["source_sha256"]==r["source"]["sha256"]
  admitted.append(dict(name=name,build=pin(bind(actual/name/"build.json")),units=len(got["units"]),processes=len(got["processes"])))
 pairs=json.loads(bind(actual/"pair-products.json"))
 assert pairs["actual_compiler_linker_processes"]==64 and len(pairs["products"])==66 and not pairs["object_reuse"]
 for row in pairs["products"]:
  left=actual/"native-first"/row["path"];right=actual/"native-second"/row["path"]
  assert bind(left,row)==bind(right,row)
  assert stat.S_IMODE(left.stat().st_mode)==stat.S_IMODE(right.stat().st_mode)==row["mode"]
 transition=mod(actual/"transition.py")
 canonical=bind(actual/"canonical800.hepta")
 restored,proof=transition.restore(bind(actual/"prepared-NG/runtime.hepta"),canonical,bind(actual/"delta.hepta"),json.loads(bind(actual/"source-transition.json")))
 assert restored==canonical and proof==json.loads(bind(actual/"canonical800-inverse.json",r["canonical_inverse"]))
 assert proof["canonical_functions"]==800 and proof["functions"]==3747 and len(proof["changed_functions"])==133 and len(proof["added_functions"])==2947
 assert not r["numerical_qualification"] and not r["prior_numerical_qualification_transferred"]
 for path,want in list(registered.items()):assert pin(Path(path).read_bytes())==want
 out=dict(status="PASS_RESTORED_ORIGINAL_STRICT_BUILD_READERS_AND_CANONICAL800_INVERSE",actual_report=pin(bind(actual/"report.json")),native=r["native"],source=r["source"],full_source=r["full_source"],builds=admitted,paired_products=66,canonical_functions=800,changed_canonical_functions=133,added_functions=2947,restored_files_read=len(registered),native_executed_by_this_reader=False,physical_identities_transferred=False,numerical_qualification_granted=False,original_reader_source_unchanged=True,archive_raw_tar=dict(bytes=291307520,sha256="5150271913e91f7ac9f9300fa91373f69798cf38f9f8e1bb658c4b5da5fd3b8d"))
 return out

def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument("--package",type=Path,default=Path(__file__).resolve().parent)
 p.add_argument("--restore",type=Path,required=True);p.add_argument("--report",type=Path)
 a=p.parse_args();package=a.package.resolve(strict=True);out=a.restore.absolute()
 assert out.resolve()==out and not out.exists()
 manifest=json.loads(read(package/"transport-parts.json"))
 assert manifest["schema"]=="heptatorch.NG-direct.transport-utf8-parts.v1"
 assert len(manifest["parts"])==len({r["path"]for r in manifest["parts"]})==96
 assert manifest["archives"]==ARCHIVES
 blobs={name:reconstruct(package,manifest,name)for name in ARCHIVES}
 stream_identity(blobs["metadata.json.xz"])
 metadata=json.loads(lzma.decompress(blobs["metadata.json.xz"],format=lzma.FORMAT_XZ))
 assert metadata["schema"]=="heptatorch.NG-direct.transport-metadata.v1" and len(metadata["files"])==16
 for row in metadata["files"]:
  b=base64.b64decode(row["base64"],validate=True)
  assert pin(b)=={k:row[k]for k in("bytes","sha256")}
  assert read(package/"evidence"/safe(row["path"]),row)==b
 index=json.loads(read(package/"evidence/transport/original-index.json","d748eea83a7c71fe6697f4b86f113a0c9f8f428a1355a19b683bc0cdf33da941"))
 extra=json.loads(read(package/"evidence/transport/external-input-index.json","83533d3ae157bc167dc2b5a2199a52b5c42ee9f30709d53c3f0560cb85114583"))
 assert index["member_count"]==479 and index["original_bytes"]==290962449
 assert index["process_success"] and index["complete_member_readback"] and index["complete_population_unchanged"]
 assert extra["member_count"]==84 and extra["original_bytes"]==41282363
 assert extra["registered_input_count"]==393 and len(extra["covered_original_members"])==309
 assert stream_identity(blobs["complete-originals.tar.xz"])==RAW_TAR
 assert pin(blobs["external-inputs.tar.xz"])==extra["archive"]
 assert stream_identity(blobs["external-inputs.tar.xz"])==extra["raw_tar"]
 out.mkdir(parents=True,exist_ok=False)
 primary=restore(blobs["complete-originals.tar.xz"],index,out/"originals")
 external=restore(blobs["external-inputs.tar.xz"],extra,out/"external-inputs")
 assert set(primary).isdisjoint(external);mapping={**primary,**external}
 for row in extra["covered_original_members"]:
  assert primary[row["source"]]==out/"originals"/safe(row["path"]);read(primary[row["source"]],row)
 actual=out/"originals/artifact-0";result=audit(actual)
 inputs={}
 for relative in("inputs.json","prepared-N/source-report.json","prepared-NG/source-report.json"):
  content=json.loads(read(actual/relative));rows=content if relative=="inputs.json"else content["inputs"]
  for spelling,row in rows.items():
   want={k:row[k]for k in("bytes","sha256")}
   assert spelling not in inputs or inputs[spelling]==want;inputs[spelling]=want
 assert len(inputs)==393
 for spelling,want in inputs.items():read(mapping[spelling],want)
 actual_report=json.loads(read(actual/"report.json"))
 assert [r["name"]for r in actual_report["stages"]]==["prepare-N","prepare-NG","source-check","native-first","native-second"]
 for stage in actual_report["stages"]:
  control=actual/"controls"/stage["name"];r=stage["receipt"]
  assert json.loads(read(control/"controller-receipt.json"))==r
  assert r["started"] and r["exit_code"]==0 and r["timeout_seconds"]==1200
  assert r["stdout_EOF"] and r["stderr_EOF"] and r["stderr_bytes"]==0 and not r.get("timed_out")
  assert not r["forced_cleanup"] and not r["cleanup_errors"] and not r["running_descendants_after_cleanup"]
  assert pin(read(control/"runner.stdout"))==dict(bytes=r["stdout_bytes"],sha256=r["stdout_sha256"])
  assert pin(read(control/"runner.stderr"))==dict(bytes=0,sha256=r["stderr_sha256"])
 result.update(schema="heptatorch.NG3951.direct-pair.complete-restored-audit.v1",status="PASS_ALL_ORIGINALS_REGISTERED_INPUTS_AND_ORIGINAL_BUILD_READERS",archives=ARCHIVES,members=563,original_bytes=332244812,registered_inputs=393,complete_original_modes_verified=True,all14_resource_limits_preserved=True,full_rewrite_complete=False,default_runtime_promoted=False)
 if a.report:
  a.report.parent.mkdir(parents=True,exist_ok=True)
  with a.report.open("x")as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
 print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
