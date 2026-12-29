"""Change only transport compression of an already verified raw archive."""
import base64,copy,hashlib,importlib.util,json,os,sys,time,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,s):
 if not v:raise AssertionError(s)
def fixed(e):
 b=Path(e["path"]).read_bytes();need(pin(b)=={k:e[k]for k in("bytes","sha256")},"fixed bytes "+e["path"]);return b
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 with p.open("xb")as f:f.write(b);f.flush()
 need(p.read_bytes()==b,"complete output "+p.name);return dict(path=str(p),**pin(b))
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"isolated flags")
 raw=Path(sys.argv[1]).read_bytes();need(pin(raw)["sha256"]==sys.argv[2],"fixed input identity");q=json.loads(raw)
 need(q["schema"]=="r47.original3043.canonical-level9-transport-inputs.v1","input schema")
 out=Path(sys.argv[3]);need(not out.exists(),"fresh output");out.mkdir(parents=True);start=time.monotonic();cpu=time.process_time()
 old_index=json.loads(fixed(q["original_index"]));old_meta=old_index["archive"];need(old_meta["compressed"]=={k:q["original_archive"][k]for k in("bytes","sha256")}and old_meta["decoded"]==q["decoded"],"original archive exact")
 fixed(q["reader"]);sp=importlib.util.spec_from_file_location("archive_reader",q["reader"]["path"]);v=importlib.util.module_from_spec(sp);sp.loader.exec_module(v)
 with open(q["original_archive"]["path"],"rb")as inp:old_check=v.verify_stream(inp,old_meta)
 de=zlib.decompressobj();co=zlib.compressobj(9);dh=hashlib.sha256();ch=hashlib.sha256();ds=0;cs=0;ap=out/"ORIGINALS.level9.bin.zlib"
 with open(q["original_archive"]["path"],"rb")as inp,ap.open("xb")as dst:
  def write_raw(b):
   nonlocal ds,cs
   ds+=len(b);dh.update(b);need(ds<=q["decoded"]["bytes"],"decoded upper bound");z=co.compress(b)
   if z:dst.write(z);ch.update(z);cs+=len(z)
  while True:
   z=inp.read(65536)
   if not z:break
   pending=z
   while pending:
    b=de.decompress(pending,1048576);pending=de.unconsumed_tail;need(not de.unused_data,"original single stream")
    if b:write_raw(b)
  tail=de.flush()
  if tail:write_raw(tail)
  need(de.eof and not de.unused_data and not de.unconsumed_tail,"original complete stream")
  z=co.flush();dst.write(z);ch.update(z);cs+=len(z);dst.flush();os.fsync(dst.fileno())
 need(dict(bytes=ds,sha256=dh.hexdigest())==q["decoded"],"whole decoded identical to level1")
 meta=copy.deepcopy(old_meta);meta["level"]=9;meta["compressed"]=dict(bytes=cs,sha256=ch.hexdigest())
 need(meta["members"]==old_meta["members"]and meta["member_manifest"]==old_meta["member_manifest"],"all member definitions identical")
 with ap.open("rb")as inp:new_check=v.verify_stream(inp,meta)
 for k in old_check:
  if k!="compressed":need(new_check[k]==old_check[k],"same full decoded validation "+k)
 encoded=base64.b64encode(ap.read_bytes());parts=[]
 for n,offset in enumerate(range(0,len(encoded),61440)):
  name="ORIGINALS.level9.part-%04d.b64"%n;pp=put(out/name,encoded[offset:offset+61440]+b"\n");parts.append(dict(name=name,bytes=pp["bytes"],sha256=pp["sha256"]))
 idx=dict(schema="r47.original3043.canonical-raw-transport.v1",archive=meta,parts=parts,qualification=False,scope=old_index["scope"],original_level1_index=q["original_index"],original_level1_archive=q["original_archive"],transport_only=True)
 ip=put(out/"ARTIFACT_INDEX.json",idx);check=v.verify_transport(out/"ARTIFACT_INDEX.json");need(check==new_check,"portable exact reader")
 vp=put(out/"DEFAULT_READER_REPORT.json",check)
 rp=put(out/"REPORT.json",dict(schema="r47.original3043.canonical-level9-transport-report.v1",status="PASS_LEVEL9_TRANSPORT_WITH_IDENTICAL_COMPLETE_DECODED_ORIGINALS",source_index=q["original_index"],source_archive=q["original_archive"],old_level=1,new_level=9,compressed=meta["compressed"],decoded=meta["decoded"],member_manifest=meta["member_manifest"],members=len(meta["members"]),original_bytes=sum(e["bytes"]for e in meta["members"]),all46_member_bytes_identical=True,original_level1_files_modified=False,index=ip,default_reader=vp,elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,native_executed=False,comparison_executed=False,qualification=False))
 hp=put(out/"HANDOFF.json",dict(status="PASS_LEVEL9_TRANSPORT_WITH_IDENTICAL_COMPLETE_DECODED_ORIGINALS",report=rp,index=ip,default_reader=vp,compressed=meta["compressed"],decoded=meta["decoded"]))
 print(json.dumps(dict(status="PASS_LEVEL9_TRANSPORT_WITH_IDENTICAL_COMPLETE_DECODED_ORIGINALS",report=rp,handoff=hp,compressed=meta["compressed"],decoded=meta["decoded"],parts=len(parts),elapsed_seconds=time.monotonic()-start),sort_keys=True),flush=True)
if __name__=="__main__":main()
