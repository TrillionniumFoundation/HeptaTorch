#!/usr/bin/env python3
"""Publish three previously verified archive volumes and restore all selected original members."""
from pathlib import Path
import argparse,base64,hashlib,json,sys,zlib
READER=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/package-memory-formats1313-source-cold-portable-v1.py")
reader_raw=READER.read_bytes()
assert hashlib.sha256(reader_raw).hexdigest()=="bd11906fdab05cb2ca596b9540db83d5fd60c300f9d086dd2736af48601fc2ea","whole stable reader"
ns={"__name__":"stable_archive_publication_reader","__file__":str(READER)}
exec(compile(reader_raw,str(READER),"exec"),ns)
read,need,sha,git,js=(ns[k]for k in("read","need","sha","git","js"))
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated complete checking")
 ap=argparse.ArgumentParser();ap.add_argument("--seed",type=Path,required=True);ap.add_argument("--expected-seed",required=True);a=ap.parse_args()
 seed_raw,_=read(a.seed);need(sha(seed_raw)==a.expected_seed,"whole seed")
 seed=json.loads(seed_raw);need(seed["schema"]=="heptatorch.math-selected-three-archive-publication.v1","fixed publication schema")
 O=Path(seed["output"]);E=seed["evidence_prefix"];need(O.is_absolute()and not O.exists(),"new destination")
 actual={}
 for row in seed["actual_blobs"]:
  r=row["actual_result"];need(not r.get("isError")and r["structuredContent"]["sha"]==row["git_blob_sha1"],"actual uploaded immutable Git blob")
  actual[row["part"]]=row
 need(set(actual)=={0,1,2},"all three actual uploads")
 originals={};payload={};parts={}
 for row in seed["files"]:
  raw,mode=read(row["source"]);need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"entire pinned selected file")
  path=Path(row["path"]);need(not path.is_absolute()and ".."not in path.parts and str(path)not in payload,"bounded unique Git path")
  if row.get("binary"):
   b=actual[row["part"]];need(b["bytes"]==len(raw)and b["sha256"]==sha(raw)and b["git_blob_sha1"]==git(raw)==row["git_blob_sha1"],"whole binary actual identity")
   parts[row["part"]]=raw
  else:need(raw.decode().encode()==raw,"whole UTF8")
  originals[row["source"]]=(raw,mode);payload[str(path)]=(raw,mode,row.get("binary",False),row["source"])
 combined=b"".join(parts[i]for i in range(3));index=seed["archive_index"]
 need(len(combined)==index["bytes"]and sha(combined)==index["sha256"],"complete assembled archive")
 O.mkdir(parents=True,exist_ok=False)
 def put(path,raw):
  p=O/"payload"/path;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(raw)
  need(read(p)[0]==raw,"complete physical payload");return p
 for path,(raw,mode,binary,source)in payload.items():put(path,raw)
 restore_path=O/"payload"/E/"archive/restore.py";restore_raw,_=read(restore_path)
 need(sha(restore_raw)=="714db0cd25e8d82899e94211bdc1a4b68b39448e6ba06fd3e04e484807f57a38","unchanged original restore program")
 scope={"__name__":"whole_selected_archive_restore","__file__":str(restore_path)}
 exec(compile(restore_raw,str(restore_path),"exec"),scope)
 restored=scope["restore"](restore_path.parent,O/"verified-restoration")
 need(restored==seed["expected_restore"],"all original selected bytes/modes and full CAS census")
 def generated(path,raw):
  need(path not in payload,"new generated path");put(path,raw);payload[path]=(raw,0o600,False,None)
 generated(E+"/archive/STATUS.md",seed["status_content"].encode())
 generated(E+"/archive/after-staging-restoration.json",js(restored))
 self_raw,self_mode=read(Path(__file__).resolve())
 generated(E+"/archive/publication.py",self_raw)
 generated(E+"/archive/publication-inputs.json",seed_raw)
 manifest=[];tree=[]
 for path,(raw,mode,binary,source)in sorted(payload.items()):
  physical=O/"payload"/path;body,physical_mode=read(physical);need(body==raw,"all staged complete bytes")
  digest=git(raw);manifest.append(dict(path=path,bytes=len(raw),sha256=sha(raw),git_blob_sha1=digest,mode="100644",original_mode=mode,physical_mode=physical_mode,physical_path=str(physical),source_path=source,inline_utf8=not binary))
  entry=dict(path=path,mode="100644",type="blob")
  entry.update(dict(sha=digest)if binary else dict(content=raw.decode()))
  tree.append(entry)
 for path,(raw,mode)in originals.items():need(read(path)==(raw,mode),"all original full bytes and modes unchanged")
 need(read(a.seed)[0]==seed_raw and read(READER)[0]==reader_raw and read(Path(__file__).resolve())[0]==self_raw,"all controls unchanged")
 m=dict(schema="heptatorch.math-selected-three-archive-publication-manifest.v1",files=manifest,three_actual_archive_objects_included=True,selected_restore=restored,large_native_raw_archive_included=False,native_or_Torch_reexecuted=False,full_rewrite_complete=False)
 mr=js(m);tr=js(tree);(O/"manifest.json").write_bytes(mr);(O/"tree-entries.json").write_bytes(tr)
 z=zlib.compress(tr,9);transport=O/"metadata-transport/tree";transport.mkdir(parents=True);chunks=[]
 for i,off in enumerate(range(0,len(z),45000)):
  raw=z[off:off+45000];text=base64.b64encode(raw);name=f"chunk-{i:04d}.txt";(transport/name).write_bytes(text)
  need(base64.b64decode((transport/name).read_bytes(),validate=True)==raw,"whole encoded chunk")
  chunks.append(dict(name=name,bytes=len(raw),sha256=sha(raw),base64_bytes=len(text),base64_sha256=sha(text)))
 need(zlib.decompress(z)==tr,"full transport roundtrip")
 (transport/"index.json").write_bytes(js(dict(name="tree",codec="zlib-deflate",chunk_directory=str(transport),bytes=len(z),sha256=sha(z),original_bytes=len(tr),original_sha256=sha(tr),original_path=str(O/"tree-entries.json"),chunks=chunks)))
 report=dict(status="PASS_THREE_ACTUAL_ARCHIVE_OBJECTS_AND_COMPLETE_SELECTED_RESTORATION",payload_files=len(manifest),binary_objects=3,archive_bytes=len(combined),archive_sha256=sha(combined),restored=restored,manifest_sha256=sha(mr),tree_sha256=sha(tr),original_controls_and_bytes_unchanged=True,Git_mutated=False,native_or_Torch_executed=False)
 (O/"report.json").write_bytes(js(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
