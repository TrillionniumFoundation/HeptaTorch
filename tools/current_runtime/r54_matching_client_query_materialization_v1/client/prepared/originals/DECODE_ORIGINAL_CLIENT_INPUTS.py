"""Decode exact archived original inputs locally; no models or H process."""
import base64, hashlib, json, os, zlib
from pathlib import Path
ROOT = Path(__file__).parent / "source-inputs"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(name,raw):
 p=ROOT/name
 if p.exists():need(p.is_file()and not p.is_symlink()and p.read_bytes()==raw,"same existing immutable bytes")
 else:
  with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw,"whole local output reread");return dict(path=str(p),**pin(raw))
def unpack(raw,expected):
 d=zlib.decompressobj();b=d.decompress(raw,expected["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(b)==expected,"complete single zlib stream and decoded identity");return b
def main():
 before_raw=(ROOT/"CURRENT28_FILE_INFO_BEFORE.raw.json").read_bytes();after_raw=(ROOT/"CURRENT28_FILE_INFO_AFTER.raw.json").read_bytes()
 before,after=json.loads(before_raw),json.loads(after_raw)
 need(before==after,"original metadata version and identity retained")
 expected=dict(bytes=227587,sha256="0cf257c1ab15caf685caa8c4cef83cea618d932365d55e116dcf678fdc4b896b")
 need(before["size"]==expected["bytes"]and before["sha256"]==expected["sha256"],"fixed complete current28 original")
 parts=[];offset=0;receipts=[]
 for number in range(4):
  raw=(ROOT/("CURRENT28_BINARY_READ_%d.raw.json"%number)).read_bytes();row=json.loads(raw);body=base64.b64decode(row["data_base64"],validate=True)
  need(row["path"]==before["path"]and row["version"]==before["version"]and row["size"]==expected["bytes"],"one immutable original file")
  need(row["offset"]==offset and row["next_offset"]==offset+len(body)and row["chunk_sha256"]==pin(body)["sha256"],"every complete consecutive chunk")
  need(row["eof"]is(number==3),"only final chunk EOF");parts.append(body);receipts.append(dict(number=number,raw_mcp=pin(raw),chunk=pin(body),offset=offset));offset+=len(body)
 compressed=b"".join(parts);need(pin(compressed)==expected,"whole compressed original reconstructed")
 decoded=unpack(compressed,dict(bytes=1208418,sha256="252e193ea41e812ee779ebedcdd7d9d3f8729ef4a5ec80cd58e2d7f7887e2a8f"))
 outputs=[put("CURRENT28_SOURCE_RELATION.original.json.zlib",compressed),put("CURRENT28_SOURCE_RELATION.original.json",decoded)]
 envelope_raw=(ROOT/"PRIOR47_MODEL.zlib_base64.json").read_bytes();envelope=json.loads(envelope_raw);packed=base64.b64decode(envelope["data_base64"],validate=True)
 need(pin(packed)=={k:envelope["compressed"][k]for k in("bytes","sha256")},"entire prior47 compressed model")
 body=unpack(packed,dict(bytes=14845600,sha256="99edce9a95781a382e4bd72fac2c22015212d4c8e6ecb67a81d821d47241698a"))
 outputs.append(put("PRIOR47_COMPLETE_MODEL.original.json",body))
 result=dict(schema="r54.matching-inspection.original-client-input-archive.v1",status="PASS_COMPLETE_ORIGINAL_INPUT_BYTES_ONLY",raw_mcp_preserved=True,original_file_info=pin(before_raw),whole_original_current28=expected,receipts=receipts,original_prior47_envelope=pin(envelope_raw),outputs=outputs,models_executed=False,H_process_started=False)
 print(json.dumps(put("DECODE_REPORT.json",enc(result)),sort_keys=True))
if __name__=="__main__":main()
