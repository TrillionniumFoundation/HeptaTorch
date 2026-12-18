#!/usr/bin/env python3
"""Verify only frozen existing JSON responses and local binary copies."""
import argparse,base64,hashlib,json,re
from pathlib import Path
def need(ok,label):
 if not ok:raise ValueError(label)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument("--request",type=Path,required=True);a=a.parse_args()
 request_raw=a.request.read_bytes();spec=json.loads(request_raw);root=Path(spec["root"]);seen={str(a.request):pin(request_raw)}
 def read(p,want=None):
  b=p.read_bytes();h=pin(b)
  if want is not None:need(h==want,"whole input "+str(p))
  seen[str(p)]=h;return b
 read(Path(__file__),spec["code"])
 index=json.loads(read(root/"checkpoint07-index.json",spec["index"]))
 need(index["status"]=="COMPLETE_ASSIGNED23_CHUNKS" and index["missing_parts"]==[],"complete assigned index")
 good={};failures=[];response_pins=[]
 for r in index["responses"]:
  need(re.fullmatch(r"part-[0-9]{2}-attempt-[0-9]{2}-response\.json",r["name"]) is not None,"local filename")
  raw=read(root/r["name"],r["response_pin"]);v=json.loads(raw)
  blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest();need(blob==r["blob"],"exact response Git object")
  response_pins.append(dict(part=r["part"],attempt=r["attempt"],blob=blob,pin=pin(raw),status=r["status"]))
  if r["status"]!="COMPLETE_VERIFIED_CHUNK":
   need(r["status"]=="READ_ERROR" and v["isError"] is True,"original failed response retained")
   failures.append(r["part"]);continue
  need(not v.get("isError"),"successful response")
  candidates=[]
  if isinstance(v.get("structuredContent"),dict) and "data_base64" in v["structuredContent"]:candidates.append(v["structuredContent"])
  for c in v.get("content",[]):
   if c.get("type")=="text":
    try:
     q=json.loads(c["text"])
     if isinstance(q,dict) and "data_base64" in q:candidates.append(q)
    except (ValueError,TypeError):pass
  need(candidates and all(x==candidates[0] for x in candidates),"one unambiguous payload")
  d=candidates[0];part=r["part"];need(part in range(3,26) and part not in good,"unique assigned successful part")
  for k in ("path","size","version"):need(d[k]==index["source"][k],"fixed file "+k)
  length=29466 if part==25 else 65536
  need(d["offset"]==r["offset"]==part*65536 and d["next_offset"]==r["next_offset"]==part*65536+length,"exact offset interval")
  need(d["eof"] is r["eof"] and d["eof"] is (part==25),"exact EOF")
  data=base64.b64decode(d["data_base64"],validate=True);h=pin(data)
  need(h["bytes"]==r["chunk_bytes"]==r["requested_bytes"]==length and h["sha256"]==r["chunk_sha256"]==d["chunk_sha256"],"whole decoded chunk")
  local=read(root/r["name"].replace("-response.json",".bin"),h);need(local==data,"whole local binary equality")
  good[part]=(data,dict(part=part,offset=d["offset"],next_offset=d["next_offset"],eof=d["eof"],pin=h,response_blob=blob))
 need(sorted(good)==list(range(3,26)) and len(failures)==11 and len(response_pins)==34,"all23 successes and11 original failures")
 suffix=hashlib.sha256();cursor=196608
 for part in sorted(good):
  data,r=good[part];need(r["offset"]==cursor,"complete contiguous interval");cursor+=len(data);suffix.update(data)
 need(cursor==1667866 and cursor-196608==index["successful_chunk_bytes"]==index["expected_assigned_chunk_bytes"]==1471258,"all assigned bytes")
 for name,want in seen.items():need(pin(Path(name).read_bytes())==want,"all complete local inputs unchanged")
 report=dict(schema="heptatorch.native160.failed-aggregate.local-readback.r157.v1",status="PASS_ALL23_PARTS_AND34_ORIGINAL_RESPONSES",
  source=index["source"],index=spec["index"],parts=[good[p][1] for p in sorted(good)],responses=response_pins,local_inputs=seen,
  successes=23,preserved_failed_responses=11,first_offset=196608,next_offset=cursor,selected_suffix=dict(bytes=1471258,sha256=suffix.hexdigest()),final_eof=True,
  all_local_inputs_unchanged=True,remote_rechecked_by_this_program=False,full_gzip_reconstructed=False,uncompressed_report_reconstructed=False,
  H_requests=0,native_executed=False,Torch_executed=False,observer_executed=False,runtime_qualification=False)
 raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
 with (root/"local-verification-report.json").open("xb") as stream:stream.write(raw)
 print(json.dumps(dict(status=report["status"],report=pin(raw),selected_suffix=report["selected_suffix"]),sort_keys=True),flush=True)
if __name__=="__main__":main()
