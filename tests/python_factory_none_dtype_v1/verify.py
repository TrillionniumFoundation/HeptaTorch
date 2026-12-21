"""Restore and independently compare the complete frozen factory observations."""
import argparse, ast, base64, gzip, hashlib, io, json, lzma, os
from pathlib import Path, PurePosixPath
import stat, subprocess, sys, tarfile, time

def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink()
 return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def read(p):
 a=physical(p);b=p.read_bytes();assert physical(p)==a;return b
def safe(name):
 p=PurePosixPath(name)
 assert not p.is_absolute() and p.parts and all(x not in ("",".","..") for x in p.parts)
 assert p.as_posix()==name
 return p
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode)
def load(path):return json.loads(read(path))
def parsed_sdk(raw):
 assert not raw.get("isError",False)
 if raw.get("structuredContent")is not None:return raw["structuredContent"]
 return json.loads("".join(x.get("text","") for x in raw["content"] if x.get("type")=="text"))
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 root=Path(__file__).resolve().parent;out=a.output.absolute()
 assert not out.is_relative_to(root) and not root.is_relative_to(out)
 manifest=load(root/"manifest.json")
 public_before={"manifest.json":dict(**pin(read(root/"manifest.json")),physical=physical(root/"manifest.json"))}
 expected={"manifest.json"}
 for row in manifest["files"]:
  p=root/safe(row["path"]);b=read(p)
  assert pin(b)=={k:row[k] for k in ("bytes","sha256")}
  assert stat.S_IMODE(p.stat().st_mode)==int(row["mode"],8)
  public_before[row["path"]]=dict(**pin(b),physical=physical(p));expected.add(row["path"])
 actual={p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
 assert actual==expected
 archive=load(root/"archive.json");parts=[]
 for row in archive["parts"]:
  encoded=read(root/safe(row["path"]));assert pin(encoded)==row["file"]
  assert encoded.endswith(b"\n")
  part=base64.b64decode(encoded[:-1],validate=True)
  assert base64.b64encode(part)+b"\n"==encoded and pin(part)==row["decoded"]
  parts.append(part)
 compressed=b"".join(parts);assert pin(compressed)==archive["compressed"]
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=268435456)
 tar=decoder.decompress(compressed,max_length=archive["tar"]["bytes"]+1)
 assert decoder.eof and decoder.unused_data==b"" and pin(tar)==archive["tar"]
 index64=read(root/"archive-files.json.gz.b64")
 assert index64.endswith(b"\n")
 zipped=base64.b64decode(index64[:-1],validate=True);assert base64.b64encode(zipped)+b"\n"==index64
 index=json.loads(gzip.decompress(zipped));rows=index["files"]
 assert len(rows)==archive["original_files"] and sum(r["bytes"]for r in rows)==archive["original_bytes"]
 targets={r["path"]:r for r in rows};assert len(targets)==len(rows)
 out.mkdir(parents=True,exist_ok=False);restored=out/"originals";restored.mkdir()
 seen=set()
 with tarfile.open(fileobj=io.BytesIO(tar),mode="r:")as stream:
  for member in stream:
   name=safe(member.name).as_posix()
   assert member.isfile() and name in targets and name not in seen
   row=targets[name];data=stream.extractfile(member).read()
   assert pin(data)=={k:row[k]for k in ("bytes","sha256")}
   assert member.size==row["bytes"] and member.mode==row["mode"]
   save(restored/name,data,row["mode"]);seen.add(name)
 assert seen==set(targets)
 config=load(restored/"source/config.json")
 changed=[]
 for name in config["bindings"]["baseline"]["files"]:
  before=read(restored/"baseline/bindings/python/heptatorch"/name)
  after=read(restored/"candidate/bindings/python/heptatorch"/name)
  assert pin(before)==config["bindings"]["baseline"]["files"][name]
  assert pin(after)==config["bindings"]["candidate"]["files"][name]
  if before!=after:changed.append(name)
 assert changed==["_tensor.py"]
 delta=load(restored/"delta.json")
 old=read(restored/"baseline/bindings/python/heptatorch/_tensor.py")
 new=read(restored/"candidate/bindings/python/heptatorch/_tensor.py")
 assert pin(old)==delta["before"] and pin(new)==delta["after"]
 inverse=new
 for row in reversed(delta["replacements"]):
  needle=row["after"].encode();assert inverse.count(needle)==1
  inverse=inverse.replace(needle,row["before"].encode(),1)
 assert inverse==old
 def methods(b):
  return {c.name+"."+m.name:ast.dump(m,include_attributes=False)
          for c in ast.parse(b).body if isinstance(c,ast.ClassDef)
          for m in c.body if isinstance(m,(ast.FunctionDef,ast.AsyncFunctionDef))}
 am,bm=methods(old),methods(new);assert am.keys()==bm.keys()
 assert sorted(k for k in am if am[k]!=bm[k])==["TensorSession.ones","TensorSession.zeros"]
 jobs=load(restored/"execution-receipts.json")["jobs"]
 assert [j["kind"]for j in jobs]==["prepare","torch","baseline","candidate","compare"]
 for job in jobs:
  status=parsed_sdk(job["status"]);output=parsed_sdk(job["read"])
  assert status["job_id"]==output["job_id"]==parsed_sdk(job["start"])["job"]["id"]
  assert status["exit_code"]==0 and status["state"]=="succeeded"
  assert status["output_complete"] and status["output_durable"] and status["terminal_publication_confirmed"]
  for kind in ("stdout","stderr"):
   s=output[kind];raw=bytes.fromhex(s["bytes_hex"])
   assert s["offset"]==0 and s["next_offset"]==s["size"]==len(raw) and s["eof"]
   assert raw.decode()==s["text"]
   assert status["log_bytes"][kind]["seen"]==status["log_bytes"][kind]["stored"]==len(raw)
  assert output["stderr"]["size"]==0
 request=[sys.executable,"-I","-S","-B",str(root/"compare.py"),"--root",str(restored),"--output",str(out/"comparison")]
 save(out/"comparison-request.json",enc(dict(args=request,native_executed=False,torch_executed=False)))
 started=time.monotonic();p=subprocess.run(request,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60,check=False)
 save(out/"comparison-stdout.bin",p.stdout);save(out/"comparison-stderr.bin",p.stderr)
 terminal=dict(exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,stdout=pin(p.stdout),stderr=pin(p.stderr),elapsed_seconds=time.monotonic()-started)
 save(out/"comparison-terminal.json",enc(terminal))
 assert p.returncode==0 and p.stderr==b""
 report=load(out/"comparison/report.json")
 assert report["status"]=="PASS_FACTORY_PARITY" and read(out/"comparison/report.json")==read(root/"recorded-comparison.json")
 after={name:dict(**pin(read(root/name)),physical=physical(root/name)) for name in public_before}
 assert public_before==after
 result=dict(status="PASS_PORTABLE_FACTORY_REPLAY",public_files=len(expected),original_files=len(rows),
             original_bytes=archive["original_bytes"],candidate_matches=44,baseline_matches=28,
             baseline_differences=16,metadata_fields=484,native_frames=488,paired_wire_bytes=139552,
             public_inputs_unchanged=True,native_executed=False,torch_executed=False,
             default_promoted=False,full_rewrite_complete=False,comparison=terminal)
 save(out/"report.json",enc(result));print(json.dumps(result,sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
