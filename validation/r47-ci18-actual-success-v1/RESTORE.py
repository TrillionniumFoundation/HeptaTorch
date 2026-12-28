"""Restore all 144 complete original CI18 records without executing them."""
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
 files={n:read(here/relative(n),e)for n,e in manifest["files"].items()};I=parse(files["RECORDS_INDEX.json"]);offset=0;chunks=[]
 for e in I["parts"]:
  b=files[e["name"]];need(pin(b)==ident(e)and e["offset"]==offset and b.endswith(b"\n")and b"\n"not in b[:-1],"one complete record part")
  chunks.append(b[:-1]);offset+=len(b)-1
 need(offset==I["base64_bytes"],"complete encoded archive");packed=base64.b64decode(b"".join(chunks),validate=True);need(pin(packed)==I["compressed"],"whole compressed archive")
 z=zlib.decompressobj();raw=z.decompress(packed,I["decoded"]["bytes"]+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==I["decoded"],"bounded complete record decoding")
 A=parse(raw);need(A["schema"]=="r47.ci18.complete-selected-records.v1"and len(A["files"])==I["logical_file_count"]==144 and set(A["files"])==set(I["logical_files"]),"complete144 set")
 out.mkdir(parents=True)
 for n,e in A["files"].items():
  b=e["whole_utf8"].encode();need(pin(b)==ident(e)==I["logical_files"][n],"entire original record")
  p=out/"original"/relative(n);p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(b)
  need(read(p)==b,"restored original byte equality")
 R=parse((out/"original"/"FINAL_REPORT.json").read_bytes());need(R["identity"]["run_id"]=="52205933235"and len(R["stages"])==18 and all(r["status"]=="PASS"for r in R["stages"]),"recorded original outcome")
 result=dict(status="PASS_EXACT_144_RECORD_RESTORATION_ONLY",records=144,bytes=sum(e["bytes"]for e in I["logical_files"].values()),decoded=I["decoded"],new_source_execution=False,new_native_execution=False,full_artifact_payloads_replayed=False)
 (out/"RESTORATION_REPORT.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n");print(json.dumps(result,sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())
