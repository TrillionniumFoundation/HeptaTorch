import base64,hashlib,json,lzma,pathlib,shutil
root=pathlib.Path("/tmp/HeptaTorch-adagrad3633-public48-evidence-H-v1");out=root/"transport-v2";out.mkdir(exist_ok=False)
def pinfile(p):
 h=hashlib.sha256();n=0
 with p.open("rb") as f:
  while True:
   b=f.read(1048576)
   if not b:break
   h.update(b);n+=len(b)
 return {"bytes":n,"sha256":h.hexdigest()}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def save(p,o):
 with p.open("x") as f:f.write(json.dumps(o,sort_keys=True,indent=2)+"\n")
oldraw=(root/"transport.json").read_bytes();assert pin(oldraw)=={"bytes":75033,"sha256":"84331a775bc782ab5915d6c2f0cbcf4505ca6d4702c872cf25c6995ccffe1437"};old=json.loads(oldraw)
tar=root/"observations.tar";want={"bytes":123330560,"sha256":"17c845d4f48c875309f1c6b90f80b6f1d19fe83bceb2115c3fcf754fd27126a7"};assert pinfile(tar)==want
xz=out/"observations.tar.xz"
with tar.open("rb") as f,lzma.open(xz,"xb",filters=[{"id":lzma.FILTER_LZMA2,"preset":6,"dict_size":134217728}]) as z:shutil.copyfileobj(f,z,1048576)
h=hashlib.sha256();n=0
with lzma.open(xz,"rb") as z:
 while True:
  b=z.read(1048576)
  if not b:break
  h.update(b);n+=len(b)
assert {"bytes":n,"sha256":h.hexdigest()}==want and pinfile(tar)==want
parts=[];offset=0
with xz.open("rb") as f:
 for i in range(100000):
  b=f.read(48000)
  if not b:break
  name=f"part-{i:04d}.base64";text=base64.b64encode(b)+b"\n"
  with (out/name).open("xb") as w:w.write(text)
  parts.append({"path":name,"offset":offset,"decoded":pin(b),"encoded":pin(text)});offset+=len(b)
result=dict(old);result.update(schema="heptatorch.adagrad3633.complete-original-archive-transport.v2",tar=want,xz=pinfile(xz),parts=parts,part_count=len(parts),previous_transport=pin(oldraw),previous_xz=old["xz"],same_complete_tar_recompressed=True,original_tar_unchanged=True,compression_dictionary_bytes=134217728)
assert offset==result["xz"]["bytes"];save(out/"transport.json",result)
summary={k:result[k] for k in ("status","files","unique_blobs","original_bytes","unique_blob_bytes","comparison_inputs","archive_index","tar","xz","part_count","all_original_files_unchanged","same_complete_tar_recompressed")};summary["transport"]=pinfile(out/"transport.json");save(out/"report.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
