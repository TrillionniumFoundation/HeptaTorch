"""Restore all 46 complete original portable source records without executing them."""
import argparse,base64,hashlib,json,pathlib,zlib
P=pathlib.Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(pairs):
 d={}
 for k,v in pairs:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def relative(n):
 p=pathlib.PurePosixPath(n);need(n and not p.is_absolute()and ".."not in p.parts and p.as_posix()==n,"relative record path");return p
def read(p,expected=None):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"no symbolic links");b=p.read_bytes()
 if expected is not None:need(pin(b)==ident(expected),"whole input identity")
 return b
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=P,required=True);a=ap.parse_args()
 here=P(__file__).absolute().parent;out=a.output.absolute()
 need(not out.exists()and out!=here and here not in out.parents and out not in here.parents,"fresh independent output")
 lock=parse(read(here/"LOCK.json"));manifest=parse(read(here/"MANIFEST.json",lock["manifest"]))
 need({p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}==set(manifest["files"])|{"MANIFEST.json","LOCK.json"},"exact package members")
 files={n:read(here/relative(n),e)for n,e in manifest["files"].items()};need(pin(files["RESTORE.py"])==lock["entry"],"fixed restorer")
 I=parse(files["RECORDS_INDEX.json"]);chunks=[]
 for n,e in sorted(I["parts"].items()):
  b=files[n];need(pin(b)==e and b.endswith(b"\n")and b"\n"not in b[:-1],"whole encoded part");chunks.append(b[:-1])
 packed=base64.b64decode(b"".join(chunks),validate=True);need(pin(packed)==I["compressed"],"whole compressed archive")
 z=zlib.decompressobj();raw=z.decompress(packed,I["decoded"]["bytes"]+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==I["decoded"],"bounded complete decoding")
 A=parse(raw);need(A["schema"]=="r47.portable-half-release.raw-records.v1"and len(A["files"])==I["record_count"]==46 and set(A["files"])==set(I["records"]),"all46 records")
 out.mkdir(parents=True)
 for n,e in A["files"].items():
  b=e["text_utf8"].encode();need(pin(b)==ident(e)==I["records"][n],"whole original record")
  p=out/"original"/relative(n);p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(b)
  need(read(p)==b,"whole restored bytes")
 R=parse(read(out/"original"/"actual-v1"/"FINAL_REPORT.json"));need(R["status"]=="PASS_ACTUAL_THREE_PHASE_PORTABLE_HALF_RELEASE_SOURCE_ONLY"and len(R["stages"])==3,"recorded three phases")
 result=dict(status="PASS_EXACT46_PORTABLE_SOURCE_RECORD_RESTORATION_ONLY",records=46,decoded=I["decoded"],new_source_execution=False,new_native_execution=False)
 (out/"RESTORATION_REPORT.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n");print(json.dumps(result,sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())
