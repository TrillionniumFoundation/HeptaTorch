"""Read all original failed-source ZIP bytes without changing the failed verdict."""
import base64,gzip,hashlib,io,json,stat,struct,zlib,zipfile
from pathlib import Path
ROOT=Path("/tmp/heptatorch-e891-mode-failure-readback-c10d-v38")
SIZE=2498387
SHA="3449a565670915fe633a546f94f95b0d30ed064e19587ae47e1fc445e4261382"
VERSION="50:51223440:2498387:1797586681059920883:1797586681059920883"
REMOTE="/tmp/heptatorch-e891-ai395-source-mode-failure-c10d-v1/complete-originals.zip"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
before={str(p):p.read_bytes() for p in sorted((ROOT/"intake").glob("chunks-*.json"))}
need(len(before)==5,"all five complete intake batches")
data=bytearray();chunks=[];raw_count=0
for p,b in before.items():
 for item in json.loads(b):
  r=item["result"];need(r.get("isError") is False,"actual successful bounded binary read")
  texts=[x["text"] for x in r["content"] if x["type"]=="text"];need(len(texts)==1,"one whole original binary response")
  j=json.loads(texts[0]);offset=len(data)
  need(item["offset"]==j["offset"]==offset and j["size"]==SIZE and j["version"]==VERSION and j["path"]==REMOTE,"all39 chunks from same exact version and contiguous offsets")
  chunk=base64.b64decode(j["data_base64"],validate=True)
  need(len(chunk)==min(65536,SIZE-offset) and hashlib.sha256(chunk).hexdigest()==j["chunk_sha256"],"full chunk size and SHA")
  need(type(j["eof"])is bool and j["eof"]is(offset+len(chunk)==SIZE) and j["next_offset"]==offset+len(chunk),"exact offset and EOF")
  data.extend(chunk);chunks.append(dict(offset=offset,**pin(chunk)));raw_count+=1
raw=bytes(data);need(raw_count==39 and pin(raw)==dict(bytes=SIZE,sha256=SHA),"complete fixed original ZIP")
manifest_raw=(ROOT/"original-custody-manifest.json").read_bytes()
need(pin(manifest_raw)==dict(bytes=12079,sha256="256072e59044041e70cc1e382deda993d5b7015d46bc1d17140a9926c078b11d"),"entire original custody manifest")
manifest=json.loads(manifest_raw);expected={r["archive_path"]:r for r in manifest["members"]}
need(len(expected)==20 and manifest["complete_source_tree_file_count"]==19,"all20 original file roles")
need(raw[-22:-18]==b"PK\x05\x06" and struct.unpack_from("<H",raw,len(raw)-2)[0]==0,"canonical empty-comment EOCD at exact EOF")
eo=struct.unpack_from("<4s4H2IH",raw,len(raw)-22)
need(eo[1:5]==(0,0,20,20) and eo[6]+eo[5]==len(raw)-22,"one disk and exact complete central directory extent")
rows=[];next_local=0
with zipfile.ZipFile(io.BytesIO(raw),"r") as z:
 infos=z.infolist();need(len(infos)==20 and len({x.filename for x in infos})==20 and {x.filename for x in infos}==set(expected),"all expected ZIP members, none omitted or added")
 need(z.start_dir==eo[6] and z.comment==b"","exact central directory offset")
 for x in infos:
  want=expected[x.filename];path=Path(x.filename)
  need(not path.is_absolute() and ".." not in path.parts and not x.is_dir(),"ordinary relative regular member")
  mode=x.external_attr>>16
  need(stat.S_IFMT(mode)==stat.S_IFREG and mode==want["original"]["st_mode"],"complete original regular file mode, including failure0600")
  need(x.header_offset==next_local,"all local ZIP bytes consumed in order")
  h=struct.unpack_from("<4s5H3I2H",raw,x.header_offset)
  need(h[0]==b"PK\x03\x04" and not(h[2]&9) and h[3]==zipfile.ZIP_DEFLATED==x.compress_type,"unencrypted exact deflate member without data descriptor")
  start=x.header_offset+30+h[9]+h[10];finish=start+x.compress_size
  need(raw[x.header_offset+30:x.header_offset+30+h[9]].decode("utf-8"if h[2]&0x800 else"cp437")==x.filename,"complete local filename")
  need(h[6:9]==(x.CRC,x.compress_size,x.file_size) and x.file_size==want["bytes"],"local and central extents/CRC agree")
  d=zlib.decompressobj(-15);b=d.decompress(raw[start:finish],want["bytes"]+1)
  need(d.eof and not d.unused_data and not d.unconsumed_tail and len(b)==want["bytes"],"full deflate stream extent and exact EOF")
  need((zlib.crc32(b)&0xffffffff)==x.CRC and pin(b)=={k:want[k]for k in("bytes","sha256")} and z.read(x)==b,"all original member bytes, independent deflate and standard ZIP read")
  rows.append(dict(path=x.filename,mode=mode,**pin(b)));next_local=finish
 need(next_local==z.start_dir,"no unconsumed bytes before central directory")
need(sum(x["bytes"]for x in rows)==14742372,"full20 original raw byte census")
failed_tree=[x for x in rows if x["path"].startswith("failed-source-tree/")]
need(len(failed_tree)==19 and sum(x["bytes"]for x in failed_tree)==14607703==manifest["raw_source_bytes"],"complete19 failed source tree bytes; parent report is a separate original")
critical=next(x for x in rows if x["path"]=="failed-source-tree/parent-composed/aggregate.hepta")
need(critical["mode"]==0o100600 and critical["sha256"]=="a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1","exact failed-mode original source retained")
for p,b in before.items():need(Path(p).read_bytes()==b,"all original intake bytes unchanged")
need((ROOT/"original-custody-manifest.json").read_bytes()==manifest_raw,"entire original custody unchanged")
with (ROOT/"complete-originals.zip").open("xb") as f:f.write(raw)
need((ROOT/"complete-originals.zip").read_bytes()==raw,"whole local ZIP readback")
intake=enc({p.rsplit("/",1)[1]:json.loads(b) for p,b in before.items()})
packed=gzip.compress(intake,compresslevel=9,mtime=0);need(gzip.decompress(packed)==intake,"whole original MCP intake gzip inverse")
(ROOT/"original-intake.json.gz").write_bytes(packed)
report=dict(schema="heptatorch.e891.mode-failure.complete-root-readback.v1",
 status="PASS_ALL20_ORIGINAL_FAILED_SOURCE_FILES_READBACK_ONLY",archive=pin(raw),
 original_custody_manifest=pin(manifest_raw),original_read_version=VERSION,
 chunk_count=39,complete_chunk_pins=chunks,members=rows,files=20,raw_bytes=14742372,failed_source_tree_bytes=14607703,
 all_ZIP_CRC_and_EOF_pass=True,all_members_match_original_modes_and_SHA=True,
 original_failed_source_mode=0o600,original_failed_job=manifest["failed_job"],original_failed_exit_code=1,
 failed_source_qualified=False,source_reexecuted=False,native_or_Torch_executed=False,
 original_intake=dict(uncompressed=pin(intake),compressed=pin(packed)),
 scope="Complete fixed original archive and failure-byte preservation; does not change the original source execution failure.")
(ROOT/"complete-readback.json").write_bytes(enc(report))
print(json.dumps({k:report[k]for k in("status","archive","files","raw_bytes","chunk_count","original_failed_exit_code","failed_source_qualified","original_intake")},sort_keys=True),flush=True)
