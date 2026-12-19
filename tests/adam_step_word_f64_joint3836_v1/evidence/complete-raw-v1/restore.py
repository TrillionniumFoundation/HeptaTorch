"""Strictly restore an immutable readback archive; preserve original identities as records only."""
import argparse,base64,hashlib,json,os,stat,sys,zlib
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 a=argparse.ArgumentParser();a.add_argument("--index",required=True);a.add_argument("--package",required=True);a.add_argument("--output",required=True);a.add_argument("--index-sha256",required=True);args=a.parse_args()
 ip=Path(args.index);ib=ip.read_bytes();need(pin(ib)["sha256"]==args.index_sha256,"exact index commitment");idx=json.loads(ib);need(idx["schema"]=="heptatorch.complete-original-archive-index.v1","index schema")
 raws=[];offset=0
 for part in idx["parts"]:
  rel=Path(part["path"]);need(not rel.is_absolute()and".."not in rel.parts,"safe exact part path");text=(Path(args.package)/rel).read_bytes()
  need(pin(text)==part["encoded"]and text.endswith(b"\n")and b"\n"not in text[:-1],"whole encoded publication part");b=base64.b64decode(text[:-1],validate=True)
  need(part["offset"]==offset and pin(b)==part["raw"],"entire contiguous original archive part");raws.append(b);offset+=len(b)
 compressed=b"".join(raws);need(pin(compressed)==idx["archive"],"whole archive")
 d=zlib.decompressobj(16+zlib.MAX_WBITS);raw=d.decompress(compressed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==idx["uncompressed"],"whole gzip CRC EOF and raw SHA")
 data=json.loads(raw);need(set(data)=={"schema","files","blobs"}and data["schema"]=="heptatorch.complete-original-deduplicated-files.v1"and data["files"]==idx["files"],"entire original index")
 need(len(data["files"])==idx["file_count"]and len(data["blobs"])==idx["blob_count"],"whole population");need(len({x["path"]for x in data["files"]})==idx["file_count"],"no path aliases")
 need({x["sha256"]for x in data["files"]}==set(data["blobs"]),"exact blob closure");blobs={}
 for sha,text in data["blobs"].items():
  b=base64.b64decode(text,validate=True);need(hashlib.sha256(b).hexdigest()==sha,"entire original blob");blobs[sha]=b
 out=Path(args.output);out.mkdir(parents=True,exist_ok=False);rows=[]
 for row in data["files"]:
  rel=Path(row["path"]);need(not rel.is_absolute()and all(q not in(".","..")for q in rel.parts),"safe original member");b=blobs[row["sha256"]];need(pin(b)=={k:row[k]for k in("bytes","sha256")}and row["nlink"]==1 and row["mode"]in(0o644,0o500,0o755,0o600),"original bytes mode")
  dest=out/"restored"/rel;dest.parent.mkdir(parents=True,exist_ok=True)
  with dest.open("xb")as f:f.write(b)
  dest.chmod(row["mode"]);s=dest.lstat();need(s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row["mode"]and dest.read_bytes()==b,"actual restored bytes/mode");rows.append({"path":row["path"],"bytes":len(b),"sha256":row["sha256"],"mode":row["mode"],"original_physical":row["physical"],"restored_physical":[getattr(s,k)for k in("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")]})
 need(sum(r["bytes"]for r in rows)==idx["materialized_bytes"],"complete materialized size")
 (out/"complete-originals.json.gz").write_bytes(compressed);(out/"archive-index.json").write_bytes(ib)
 for part in idx["parts"]:
  b=compressed[part["offset"]:part["offset"]+part["raw"]["bytes"]];t=base64.b64encode(b)+b"\n";need(pin(b)==part["raw"]and pin(t)==part["encoded"],"entire original publication parts");p=out/part["path"];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(t);p.chmod(0o644)
 report={"schema":"heptatorch.complete-readback-independent-restoration.v1","status":"PASS_WHOLE_GZIP_CRC_EOF_ALL_ORIGINAL_BYTES_AND_MODES","index":pin(ib),"archive":pin(compressed),"uncompressed":pin(raw),"files":len(rows),"blobs":len(blobs),"materialized_bytes":sum(r["bytes"]for r in rows),"physical_identities_inherited":False,"numeric_workloads_executed":False,"Torch_executed":False,"rows":rows}
 (out/"restoration-report.json").write_bytes(enc(report));print(json.dumps({k:v for k,v in report.items()if k!="rows"},sort_keys=True))
if __name__=="__main__":main()
