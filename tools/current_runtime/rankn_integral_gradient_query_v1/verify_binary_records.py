"""Recover all 349 recorded binary-regression inputs and outputs. Executes no native image."""
import argparse,base64,hashlib,io,json,os,stat,sys,tarfile,time,zlib
from pathlib import Path,PurePosixPath
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def pin(p):
 assert not p.is_symlink()
 with p.open("rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1;b=f.read();after=os.fstat(f.fileno())
  a=[st.st_dev,st.st_ino,st.st_mode,st.st_nlink,st.st_size,st.st_mtime_ns,st.st_ctime_ns]
  assert a==[after.st_dev,after.st_ino,after.st_mode,after.st_nlink,after.st_size,after.st_mtime_ns,after.st_ctime_ns]
 return dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(st.st_mode),physical=a)
def sdk(p):
 r=json.loads(p.read_bytes());assert not r.get("isError")
 return r["structuredContent"]if r.get("structuredContent")is not None else json.loads("".join(x["text"]for x in r["content"]if x["type"]=="text"))
def safe(n):
 assert n and "\\"not in n and not PurePosixPath(n).is_absolute()and all(x not in ("",".","..")for x in n.split("/"))
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--package",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 R=a.package/"binary-regression";O=a.output;assert not O.exists();O.mkdir(parents=True);at=time.monotonic()
 inputs=sorted(x for x in R.rglob("*")if x.is_file())+[Path(__file__).resolve(),Path(sys.executable).resolve()];before={str(p):pin(p)for p in inputs}
 report=json.loads((R/"transport-report.json").read_bytes());assert report["members"]==349 and report["original_bytes"]==1341753
 chunks=[];version=None;offset=0
 for filename in ["index-000.json","index-65536.json","index-131072.json"]:
  d=sdk(R/"raw"/filename);b=base64.b64decode(d["data_base64"],validate=True)
  assert d["offset"]==offset and d["next_offset"]==offset+len(b)and d["size"]==174443 and sha(b)==d["chunk_sha256"]
  if version is None:version=d["version"]
  assert d["version"]==version;offset+=len(b);assert d["eof"]==(offset==174443);chunks.append(b)
 raw=b"".join(chunks);assert len(raw)==174443 and sha(raw)==report["index"]["sha256"]=="5e32eee3bfba301baba4c7633ead434432c88b26e838dd760fb4c9632293c87c"
 index=json.loads(raw);rows={r["path"]:r for r in index["members"]};assert len(rows)==index["count"]==349 and sum(r["bytes"]for r in rows.values())==1341753
 assert not index["source33_qualified"]and not index["default_promoted"]
 (O/"index.json").write_bytes(raw);archive=bytearray()
 for i,row in enumerate(report["parts"]):
  d=sdk(R/"raw"/("part-%d.json"%i));assert not d["truncated"]and len(d["files"])==1;f=d["files"][0];b=f["text"].encode("ascii")
  assert f["path"]==row["path"]and f["eof"]and len(b)==f["size"]==row["bytes"]and sha(b)==f["sha256"]==row["sha256"]
  assert b.endswith(b"\n")and b.count(b"\n")==1;x=base64.b64decode(b[:-1],validate=True)
  assert base64.b64encode(x)+b"\n"==b and len(x)==row["decoded_bytes"]and sha(x)==row["decoded_sha256"]and len(archive)==row["offset"];archive.extend(x)
 archive=bytes(archive);assert len(archive)==report["archive"]["bytes"]==157805 and sha(archive)==report["archive"]["sha256"]=="c43af89964935b13f913647aceafa3e82cc44e915530815b13d6410101220adf"
 (O/"originals.tar.gz").write_bytes(archive);dec=zlib.decompressobj(31);data=dec.decompress(archive)+dec.flush();assert dec.eof and not dec.unused_data and not dec.unconsumed_tail
 seen=set();ledger=[];end=0
 with tarfile.open(fileobj=io.BytesIO(data),mode="r:")as tar:
  for m in tar:
   safe(m.name);assert m.isfile()and not m.issym()and not m.islnk()and m.name in rows and m.name not in seen;r=rows[m.name]
   b=tar.extractfile(m).read();assert len(b)==m.size==r["bytes"]and m.mode==r["mode"]and sha(b)==r["sha256"]
   p=O/"restored"/m.name;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open("xb")as f:f.write(b)
   p.chmod(m.mode);got=pin(p);assert all(got[k]==r[k]for k in ("bytes","sha256","mode"));ledger.append(dict(path=m.name,**got));seen.add(m.name);end=m.offset_data+((m.size+511)//512)*512
 assert seen==set(rows)and len(data)-end>=1024 and not any(data[end:])
 for row in ledger:assert pin(O/"restored"/row["path"])=={k:row[k]for k in ("bytes","sha256","mode","physical")}
 after={str(p):pin(p)for p in inputs};assert before==after
 result=dict(status="PASS_COMPLETE_BINARY_REGRESSION_RECOVERY",files=349,original_bytes=1341753,archive_sha256=sha(archive),tar_sha256=sha(data),gzip_crc_and_eof_complete=True,all_inputs_physically_unchanged=True,native_executed=False,elapsed_seconds=time.monotonic()-at)
 for n,v in [("report.json",result),("ledger.json",ledger),("inputs-before.json",before),("inputs-after.json",after)]: (O/n).write_bytes(enc(v))
 print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
