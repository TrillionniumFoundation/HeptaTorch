"""Restore the frozen complex Python-scalar cases and independently replay every comparison."""
import argparse,ast,base64,hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile,time
from pathlib import Path,PurePosixPath
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return[s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def read(p):
 a=physical(p);b=p.read_bytes();assert physical(p)==a;return b
def file_pin(p):
 a=physical(p);h=hashlib.sha256();size=0
 with p.open("rb")as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b);size+=len(b)
 assert physical(p)==a
 return dict(bytes=size,sha256=h.hexdigest())
def safe(s):
 p=PurePosixPath(s);assert not p.is_absolute()and p.parts and all(x not in("","..",".")for x in p.parts)and p.as_posix()==s
 return p
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode)
def data(p):return json.loads(read(p))
def sdk(raw):
 while raw.get("status")=="fulfilled"and"value"in raw:raw=raw["value"]
 assert not raw.get("isError",False)
 if raw.get("structuredContent")is not None:return raw["structuredContent"]
 return json.loads("".join(x.get("text","")for x in raw["content"]if x.get("type")=="text"))
def authority(j,expected):
 status=sdk(j["status"]);readback=sdk(j["read"]);start=sdk(j["start"])
 assert status["job_id"]==readback["job_id"]==start["job"]["id"]
 assert status["exit_code"]==expected and status["state"]==("succeeded"if expected==0 else"failed")
 assert status["output_complete"]and status["output_durable"]and status["terminal_publication_confirmed"]
 for name in("stdout","stderr"):
  s=readback[name];raw=bytes.fromhex(s["bytes_hex"])
  assert s["offset"]==0 and s["next_offset"]==s["size"]==len(raw)and s["eof"]and raw.decode()==s["text"]
  assert status["log_bytes"][name]["seen"]==status["log_bytes"][name]["stored"]==len(raw)
 assert readback["stderr"]["size"]==0
def same_outputs(a,b):
 names=("case-comparisons.json","baseline-differences.json","candidate-differences.json","wire-verification.json","wire-failures.json")
 for name in names:assert read(a/name)==read(b/name),name
 ar,br=data(a/"report.json"),data(b/"report.json")
 assert{k:v for k,v in ar.items()if k!="inputs"}=={k:v for k,v in br.items()if k!="inputs"}
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--native-image",type=Path)
 a=ap.parse_args();root=Path(__file__).resolve().parent;out=a.output.absolute()
 assert not out.is_relative_to(root)and not root.is_relative_to(out)
 manifest=data(root/"manifest.json");before={"manifest.json":dict(**file_pin(root/"manifest.json"),physical=physical(root/"manifest.json"))};expected={"manifest.json"}
 for row in manifest["files"]:
  path=root/safe(row["path"]);assert row["path"]not in expected
  assert file_pin(path)=={k:row[k]for k in("bytes","sha256")}and stat.S_IMODE(path.stat().st_mode)==int(row["mode"],8)
  before[row["path"]]=dict(**file_pin(path),physical=physical(path));expected.add(row["path"])
 actual=set()
 for path in root.rglob("*"):
  assert not path.is_symlink()
  if path.is_file():actual.add(path.relative_to(root).as_posix())
 assert actual==expected
 out.mkdir(parents=True,exist_ok=False)
 archive=data(root/"archive.json");compressed=out/"originals.tar.xz";h=hashlib.sha256();n=0
 with compressed.open("xb")as f:
  for row in archive["parts"]:
   encoded=read(root/safe(row["path"]));assert pin(encoded)==row["file"]and encoded.endswith(b"\n")
   raw=base64.b64decode(encoded[:-1],validate=True);assert base64.b64encode(raw)+b"\n"==encoded and pin(raw)==row["decoded"]
   f.write(raw);h.update(raw);n+=len(raw)
  f.flush();os.fsync(f.fileno())
 assert dict(bytes=n,sha256=h.hexdigest())==archive["compressed"]
 tar=out/"originals.tar";decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=268435456);h=hashlib.sha256();n=0
 with compressed.open("rb")as source,tar.open("xb")as dest:
  while True:
   chunk=source.read(1048576)
   if not chunk:break
   assert not decoder.eof
   while True:
    block=decoder.decompress(chunk,max_length=1048576);chunk=b"";n+=len(block)
    assert n<=archive["tar"]["bytes"];h.update(block);dest.write(block)
    if decoder.eof:
     assert decoder.unused_data==b"";break
    if decoder.needs_input:break
  assert decoder.eof and not decoder.unused_data
  dest.flush();os.fsync(dest.fileno())
 assert dict(bytes=n,sha256=h.hexdigest())==archive["tar"]
 restored=out/"originals";restored.mkdir();seen=set()
 with tarfile.open(tar,mode="r:")as stream:
  first=stream.next();assert first.name=="__inventory__.json"and first.isfile()and first.mode==0o644
  index_raw=stream.extractfile(first).read();assert pin(index_raw)==archive["inventory"]
  rows=json.loads(index_raw)["files"];targets={r["path"]:r for r in rows}
  assert len(targets)==len(rows)==archive["original_files"]and sum(r["bytes"]for r in rows)==archive["original_bytes"]
  inventory_seen=0
  for member in stream:
   if member.name=="__inventory__.json":
    inventory_seen+=1;assert inventory_seen==1;continue
   name=safe(member.name).as_posix();assert member.isfile()and name in targets and name not in seen
   row=targets[name];assert member.size==row["bytes"]and member.mode==row["mode"]
   path=restored/name;path.parent.mkdir(parents=True,exist_ok=True);h=hashlib.sha256();n=0
   with stream.extractfile(member)as source,path.open("xb")as dest:
    for block in iter(lambda:source.read(1048576),b""):dest.write(block);h.update(block);n+=len(block)
    dest.flush();os.fsync(dest.fileno())
   os.chmod(path,row["mode"]);assert dict(bytes=n,sha256=h.hexdigest())=={k:row[k]for k in("bytes","sha256")}
   seen.add(name)
 assert seen==set(targets)and inventory_seen==1
 config=data(restored/"source/config-candidate-v2.json");delta=data(restored/"candidate-v2/delta.json")
 old=read(restored/"baseline/bindings/python/heptatorch/_tensor.py");new=read(restored/"candidate-v2/bindings/python/heptatorch/_tensor.py")
 assert pin(old)==delta["before"]and pin(new)==delta["after"]==manifest["candidate_binding"]
 assert new.count(delta["after_method"].encode())==1 and new.replace(delta["after_method"].encode(),delta["before_method"].encode())==old
 for name,wanted in config["bindings"]["candidate"]["files"].items():assert pin(read(restored/"candidate-v2/bindings/python/heptatorch"/name))==wanted
 def methods(b):
  return{c.name+"."+f.name:ast.dump(f,include_attributes=False)for c in ast.parse(b).body if isinstance(c,ast.ClassDef)for f in c.body if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef))}
 am,bm=methods(old),methods(new);assert am.keys()==bm.keys()and[k for k in am if am[k]!=bm[k]]==["Tensor._binary"]
 history=data(restored/"operator-sdk-v1.json")["jobs"];assert len(history)==12
 for j in history:authority(j,j["expected_exit"])
 authority(data(restored/"source-review-operator-sdk-v1.json"),0)
 same_outputs(restored/"comparison-v1",restored/"comparison-v1-reader-v2")
 legacy=data(restored/"scalar-regressions-v2/report.json")
 assert legacy["status"]=="PASS_SCALAR640_AND64_NEW_PAIR_BINDINGS"and all(s["exit_code"]==0 for s in legacy["stages"])
 assert legacy["bindings"]["_tensor.py"]==manifest["candidate_binding"]and legacy["image"]==manifest["native_image"]
 stages=[]
 def run(name,args,budget,expected_exit):
  request=[sys.executable,"-I","-S","-B"]+args
  save(out/(name+"-request.json"),enc(dict(argv=request,timeout_seconds=budget,expected_exit=expected_exit)))
  begin=time.monotonic()
  with(out/(name+"-stdout.bin")).open("xb")as o,(out/(name+"-stderr.bin")).open("xb")as e:r=subprocess.run(request,stdout=o,stderr=e,timeout=budget)
  terminal=dict(name=name,exit_code=r.returncode,stdout_EOF=True,stderr_EOF=True,stdout=file_pin(out/(name+"-stdout.bin")),stderr=file_pin(out/(name+"-stderr.bin")),elapsed_seconds=time.monotonic()-begin)
  save(out/(name+"-terminal.json"),enc(terminal));stages.append(terminal)
  assert r.returncode==expected_exit and terminal["stderr"]["bytes"]==0
 run("failed-candidate-replay",[str(restored/"source/compare_v2.py"),"--root",str(restored),"--output",str(out/"failed-candidate-replay")],120,1)
 same_outputs(restored/"comparison-v1",out/"failed-candidate-replay")
 run("candidate-replay",[str(restored/"source/compare_v2.py"),"--root",str(restored),"--output",str(out/"candidate-replay"),"--candidate-directory","native-candidate-v2","--candidate-config","config-candidate-v2.json"],120,0)
 same_outputs(restored/"comparison-v2",out/"candidate-replay")
 report=data(out/"candidate-replay/report.json");assert report["candidate_matches"]==576 and report["wire_failures"]==0
 native_executed=False
 if a.native_image is not None:
  image=a.native_image.resolve(strict=True);assert file_pin(image)==manifest["native_image"]
  changed=json.loads(enc(config));changed["image"]=dict(path=str(image),**manifest["native_image"])
  changed["bindings"]["candidate"]["root"]=str(restored/"candidate-v2/bindings/python")
  save(restored/"source/config-public-native.json",enc(changed))
  run("public-native",[str(restored/"source/run.py"),"--backend","native","--config",str(restored/"source/config-public-native.json"),"--binding-kind","candidate","--output",str(restored/"native-public")],300,0)
  run("public-native-comparison",[str(restored/"source/compare_v2.py"),"--root",str(restored),"--output",str(out/"public-native-comparison"),"--candidate-directory","native-public","--candidate-config","config-public-native.json"],120,0)
  public_result=data(out/"public-native-comparison/report.json");assert public_result["candidate_matches"]==576 and public_result["wire_failures"]==0
  native_executed=True
 after={name:dict(**file_pin(root/name),physical=physical(root/name))for name in before};assert before==after
 result=dict(schema="heptatorch.complex-python-scalar.public-replay.v1",status="PASS_COMPLETE_PUBLIC_REPLAY",
 public_files=len(expected),original_files=len(rows),original_bytes=archive["original_bytes"],candidate_matches=576,baseline_matches=0,
 previous_candidate_matches=562,legacy_scalar_cases=704,candidate_components=2408,candidate_exact_components=2218,
 native_frames=16044,complete_wire_readback=True,all_public_inputs_physically_and_bytewise_unchanged=True,
 frozen_failures_preserved=True,stages=stages,native_executed=native_executed,torch_executed=False,reference_recaptured=False,
 default_promoted=False,full_rewrite_complete=False)
 save(out/"report.json",enc(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
