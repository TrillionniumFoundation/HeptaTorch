"""Preserve all complete current and exploratory source proofs as exact carriers."""
import base64,hashlib,json,os,stat,time,zlib
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source")
SPECS=json.loads("[{\"directory\":\"total-scalar-identities-v1/actual-v1\",\"report\":{\"bytes\":174646,\"sha256\":\"63403aa325f07230ad0554666621b8be0262bdff268d3b8d90e2c22a66177e39\"},\"report_key\":\"complete_source_relation\",\"proof_name\":\"COMPLETE_SOURCE_RELATION.json.zlib\",\"proof\":{\"compressed\":{\"bytes\":2981009,\"path\":\"COMPLETE_SOURCE_RELATION.json.zlib\",\"sha256\":\"a0805e5aacd65acafea8d7b6a750f30f011ab43bb606cb5193dd1b7022167b8b\"},\"decoded\":{\"bytes\":32443152,\"sha256\":\"23905fdc3fb3084cbdd26473b14ef0bd71dedce3be890edaeb5ec44b1cd6d7d7\"}}},{\"directory\":\"total-scalar-identities-v1/census-v1\",\"report\":{\"bytes\":1409,\"sha256\":\"dd6dab0fa1d484379c46905ced5cc85bd7289ead3138471317735f0b117ed1df\"},\"report_key\":\"complete_relation\",\"proof_name\":\"COMPLETE_CENSUS.json.zlib\",\"proof\":{\"compressed\":{\"bytes\":2532367,\"sha256\":\"91347488f4c3c40bcb9553072e5be9a90a286b39d986fb11ec0f00e7ee3fb594\"},\"decoded\":{\"bytes\":29579297,\"sha256\":\"1b6f54b45a0fca173bc2264c15b600e0a53730d17bef75a7a64904543ca69505\"}}},{\"directory\":\"total-scalar-identities-v1/fixtures-v2\",\"report\":{\"bytes\":881,\"sha256\":\"33d127b293ec75efacdef0305e29d234ecdcd2c6639ce33e95dce84757ed1491\"},\"report_key\":\"complete_proof\",\"proof_name\":\"COMPLETE_PROOF.json.zlib\",\"proof\":{\"compressed\":{\"bytes\":32116,\"sha256\":\"a806cacbe318b2b4059695a1aa9ce216a6161906a97cf32f5c1a09b299030c22\"},\"decoded\":{\"bytes\":637946,\"sha256\":\"dad42d8f6a44deed0c3b33fcfcd6ce0aa87b96a96d1c3c8693cb5fe6249064d7\"}}},{\"directory\":\"interblock-constants-v1/census-v2\",\"report\":{\"bytes\":1296,\"sha256\":\"863d512c5b260b495e0dd4e5dd5783089ae31d4535800e74bddf3e766f358df5\"},\"report_key\":\"complete_relation\",\"proof_name\":\"COMPLETE_CENSUS.json.zlib\",\"proof\":{\"compressed\":{\"bytes\":270334,\"sha256\":\"892e471957352ea12c58599db4cc481ad8bce1aea56f122c37f66a15986fef6a\"},\"decoded\":{\"bytes\":1275407,\"sha256\":\"b818af87f8a1950c530b346c7af19b4b9feaa9eefe8aa2174869024d59b44607\"}}},{\"directory\":\"interblock-constants-v1/fixtures-v1\",\"report\":{\"bytes\":1817,\"sha256\":\"98bf62cd83e05ff937d9d8c8668697ca8601bfeec85fb4d95cb3bd6e704dee1e\"},\"report_key\":\"complete_proof\",\"proof_name\":\"COMPLETE_PROOF.json.zlib\",\"proof\":{\"compressed\":{\"bytes\":7204,\"sha256\":\"03849f1cb5228b3471c80e7bf1cb334178742cf27bc8283e101a05f3e9cb144a\"},\"decoded\":{\"bytes\":66873,\"sha256\":\"40678151e824e58d2682a335e601bbc31e42fea276e3f8e09f03a68b2d7929bb\"}}},{\"directory\":\"dead-forward-parameters-v1/census-v1\",\"report\":{\"bytes\":1325,\"sha256\":\"3ed40e534884a802fe02d9d85192692575c06f5819a0fac82d92219434f1ae19\"},\"report_key\":\"complete_relation\",\"proof_name\":\"COMPLETE_CENSUS.json.zlib\",\"proof\":{\"compressed\":{\"bytes\":279904,\"sha256\":\"eac91cd76b8aa31bd4e6702752cabef42022c9935dba0242f2745f652617712a\"},\"decoded\":{\"bytes\":1434545,\"sha256\":\"76696bce60ad2dfa9a8808ff578d2ecadd5b23f464e6042578eb7c4be8ace611\"}}},{\"directory\":\"dead-forward-parameters-v1/fixtures-v1\",\"report\":{\"bytes\":1701,\"sha256\":\"09e75fd38dcb58876bdad217d12c7cc71fac8a9fc01c84bde8f5fa3bf7fdbeba\"},\"report_key\":\"complete_proof\",\"proof_name\":\"COMPLETE_PROOF.json.zlib\",\"proof\":{\"compressed\":{\"bytes\":5964,\"sha256\":\"5110c1e53b6401879a93e3ccff4cdd885234f3f7b6f223b439cf96ed6781f9cc\"},\"decoded\":{\"bytes\":49045,\"sha256\":\"20467625b578075463eba1c5d82b1b915277e4c8c701f308d6284176cd984f3f\"}}},{\"directory\":\"exact-block-coalescing-v1/census-v1\",\"report\":{\"bytes\":1322,\"sha256\":\"a891dc6db3eb46176cb98bc738c2a75df12742b27ddadeb73f9486150d5f5ed9\"},\"report_key\":\"complete_relation\",\"proof_name\":\"COMPLETE_CENSUS.json.zlib\",\"proof\":{\"compressed\":{\"bytes\":333873,\"sha256\":\"36e1605f1730a55137671e8102a8ecb0f8f47827560e93d8fb5fa37d511c7192\"},\"decoded\":{\"bytes\":1989749,\"sha256\":\"96444f0b2228d2063b5ead98156f58771514681a1a0c08cbdc0565cf238ce357\"}}}]")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def fields(s):return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def read(p,want):
 assert not p.is_symlink()
 with p.open("rb")as f:
  first=fields(os.fstat(f.fileno()));assert stat.S_ISREG(first["st_mode"]);b=f.read();last=fields(os.fstat(f.fileno()))
 assert first==last==fields(p.stat())and{ k:pin(b)[k]for k in("bytes","sha256")}=={k:want[k]for k in("bytes","sha256")}
 return b,first
def main():
 out=ROOT/"total-scalar-identities-v1/source-proof-transport-v1";out.mkdir(parents=True,exist_ok=False);start=time.monotonic();rows=[]
 for number,s in enumerate(SPECS):
  evidence=ROOT/s["directory"];rr,rf=read(evidence/"REPORT.json",s["report"]);report=json.loads(rr)
  assert report[s["report_key"]]==s["proof"]and report["status"].startswith("PASS")
  compressed,physical=read(evidence/s["proof_name"],s["proof"]["compressed"]);expected=s["proof"]["decoded"]
  dec=zlib.decompressobj();raw=dec.decompress(compressed,expected["bytes"]+1)
  assert dec.eof and not dec.unused_data and not dec.unconsumed_tail
  assert {k:pin(raw)[k]for k in("bytes","sha256")}==expected
  directory=out/("proof-%02d"%number);directory.mkdir();parts=[]
  for index,offset in enumerate(range(0,len(compressed),196608)):
   chunk=compressed[offset:offset+196608];name="part-%03d.json"%index
   body=enc({"schema":"heptatorch.exact.binary-part.v1","offset":offset,"part_bytes":len(chunk),"part_sha256":hashlib.sha256(chunk).hexdigest(),"base64":base64.b64encode(chunk).decode()})
   with(directory/name).open("xb")as f:assert f.write(body)==len(body)
   assert(directory/name).read_bytes()==body
   parts.append({"name":name,"offset":offset,"raw":pin(chunk),"carrier":pin(body)})
  row={"schema":"heptatorch.complete-source-proof-carriers.v1","role":s["directory"],"original_compressed_path":str(evidence/s["proof_name"]),
       "report":pin(rr),"report_original_nine_fields":rf,"compressed":pin(compressed),"decoded":pin(raw),"original_nine_fields":physical,
       "whole_zlib_EOF":True,"exact_decoded_cap":len(raw),"part_size":196608,"parts":parts}
  index_raw=enc(row);(directory/"TRANSPORT.json").write_bytes(index_raw)
  rows.append({"directory":directory.name,"index":pin(index_raw),"role":s["directory"],"compressed_name":s["proof_name"],"compressed":pin(compressed),"decoded":pin(raw),"parts":len(parts)})
  assert read(evidence/s["proof_name"],s["proof"]["compressed"])[1]==physical
  del raw,compressed
 manifest={"schema":"heptatorch.total-identities-and-explorations-complete-proof-transport.v1","status":"PASS_EXACT_TRANSPORT_ONLY","proofs":rows,
 "native_reexecuted":False,"candidate_qualification_created":False,"elapsed_seconds":time.monotonic()-start}
 (out/"MANIFEST.json").write_bytes(enc(manifest))
 print(json.dumps({"status":manifest["status"],"proofs":len(rows),"parts":sum(x["parts"]for x in rows),"manifest":pin(enc(manifest))}))
if __name__=="__main__":main()
