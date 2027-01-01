#!/usr/bin/env python3
"""Read every fixed JSON transport byte and every original proof byte without executing models."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,itertools,json,os,stat,time,zlib
EXPECTED={
"COMPLETE_PHASE_CASES.jsonl.gz":(1114130,"40a55d26401d07d9c34b3db62ccb36fd938fe1dd8f5c97f4343340e67025d393","COMPLETE_PHASE_CASES.jsonl",35044226,"31a6e2c3c20297af1bcd7873a8d2e459f10a50b9e175934a22f17e21859bd42f"),
"COMPLETE_PROOF.json.gz":(43001,"89149980bf29cea66a7177e21da7aa5514cb5f942e2029c8dd1fcbc216c82662","COMPLETE_PROOF.json",637693,"164235cdfb6897dad9975b77b22661f39454029b844ca36a2628d7450a9adb80")}
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(ok,msg):
 if not ok:raise ValueError(msg)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode),"regular body")
 with p.open("rb") as f:b=f.read();c=os.fstat(f.fileno())
 d=p.lstat();s=lambda q:{k:getattr(q,k) for k in FIELDS};need(s(a)==s(c)==s(d),"stable entire body")
 return b,{"path":str(p),**pin(b),"nine_fields":s(a)}
def canonical(b):
 def pairs(ps):
  d={}
  for k,v in ps:need(k not in d,"duplicate JSON key");d[k]=v
  return d
 o=json.loads(b,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("nonfinite")))
 need((json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()==b,"canonical whole JSON")
 return o
def same(p,q):return all(p[k]==q[k] for k in ("bytes","sha256","git_blob_sha"))
def expected_cases():
 U32=1<<32;U64=1<<64
 for op,reg,low,high,phase in itertools.product((137,139),range(8),range(256),(0,1,U32-1),(0,1,2)):
  d=low if low<128 else U32-256+low
  yield [op,reg,5,(high<<32)|d],phase,"all4096_short_encoding_classes_three_high32_three_phases"
 for op,reg,base,disp,phase in itertools.product((0,137,139,141,255,U64-1),(0,7,8,U64-1),(0,5,7,U64-1),(0,127,128,0xffffff7f,0xffffff80,0xffffffff,0x80000000,U32+127,U64-1),(0,1,2)):
  yield [op,reg,base,disp],phase,"full_fallback_boundary_controls"
def verify_phase_records(raw):
 need(raw.endswith(b"\n"),"whole JSONL EOF")
 lines=raw.splitlines(keepends=True);need(len(lines)==39456,"all original complete phase cases")
 phases={0:0,1:0,2:0};short=fallback=0
 for i,(line,(args,phase,cohort)) in enumerate(zip(lines,expected_cases(),strict=True)):
  row=json.loads(line);need((json.dumps(row,sort_keys=True,separators=(",",":"))+"\n").encode()==line,"canonical phase row")
  need(row["case"]==i and row["operands"]==args and row["phase"]==phase and row["cohort"]==cohort,"original order and population")
  op,reg,base,disp=args;d=disp&0xffffffff;selected=base==5 and reg<=7 and op in (137,139) and (d<128 or d>=0xffffff80)
  need(row["short"] is selected,"original shortening class")
  code=bytes([72,op&255,(128+reg*8+base)&255])+d.to_bytes(4,"little")
  newer=bytes([72,op,64+reg*8+base,d&255]) if selected else code
  for side,c in (("old",code),("new",newer)):
   o=bytearray([0xa5]*64);w=bytearray([0x5a]*128);w[48]=phase;end=9+len(c) if phase else 9;w[56:60]=end.to_bytes(4,"little")
   if phase==2:o[9:9+len(c)]=c
   expected={"output":pin(bytes(o)),"workspace":pin(bytes(w)),"return":0,"emitted_bytes":c.hex() if phase==2 else None,"end_cursor":end}
   need(row[side]==expected,"complete original result pins and buffer/cursor formula")
  phases[phase]+=1;short+=selected;fallback+=not selected
 return {"records":len(lines),"phases":phases,"short":short,"fallback":fallback,"all_complete_original_order_and_output_pins":True,"model_reexecuted":False}
def main():
 t=time.monotonic();cpu=time.process_time();a=argparse.ArgumentParser();a.add_argument("--transport",type=Path,required=True);a.add_argument("--index-sha256",required=True);a.add_argument("--output",type=Path,required=True);x=a.parse_args()
 root=x.transport.resolve(strict=True);out=x.output.absolute();need(not out.exists(),"new inverse identity");out.mkdir(parents=True)
 ib,ip=read(root/"INDEX.json");need(pin(ib)["sha256"]==x.index_sha256,"fixed whole index");index=canonical(ib)
 need(index["schema"]=="heptatorch.disp8.complete-proofs-transport.v1" and index["part_bytes"]==196608 and index["part_count"]==7,"fixed representation")
 need([i["compressed_name"] for i in index["items"]]==list(EXPECTED),"complete two original bodies")
 bound=[(root/"INDEX.json",ip)];flat=[];results=[]
 for item in index["items"]:
  name=item["compressed_name"];n,h,rname,rn,rh=EXPECTED[name]
  need(item["raw_name"]==rname and item["compressed_original"]["bytes"]==n and item["compressed_original"]["sha256"]==h and item["raw_original"]["bytes"]==rn and item["raw_original"]["sha256"]==rh,"whole expected original pins")
  z=bytearray()
  for record in item["parts"]:
   rel=record["name"];need(PurePosixPath(rel).parts==("parts",f"part-{len(flat):04d}.json"),"safe contiguous original part order")
   pb,pp=read(root/rel);need(same(pp,record),"all complete fixed part bytes")
   part=canonical(pb);need(part["schema"]=="heptatorch.disp8.proof-compressed-part.v1" and part["source_name"]==name and part["offset"]==len(z) and same(part["source"],item["compressed_original"]),"whole part source and offset")
   b=base64.b64decode(part["base64"],validate=True);need(base64.b64encode(b).decode()==part["base64"] and same(pin(b),part["chunk"]),"canonical base64 full chunk")
   need(len(b)==min(196608,n-len(z)) and b,"exact contiguous chunk length");z.extend(b);flat.append(record);bound.append((root/rel,pp))
  z=bytes(z);need((len(z),pin(z)["sha256"])==(n,h) and same(pin(z),item["compressed_original"]),"whole original compressed bytes")
  decoder=zlib.decompressobj(16+zlib.MAX_WBITS);raw=decoder.decompress(z,rn+1)
  need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"single gzip full CRC/ISIZE/EOF with no trailing bytes")
  need((len(raw),pin(raw)["sha256"])==(rn,rh) and same(pin(raw),item["raw_original"]),"whole original decoded bytes")
  if rname.endswith(".jsonl"):scope=verify_phase_records(raw)
  else:
   proof=canonical(raw);domain=proof["domain"];need(domain["full_input_population"]==1<<256 and domain["short_population"]==1<<44,"full original proof population")
   need(sum(r["population"] for r in domain["regions"])==1<<256,"every original domain row")
   need(len(proof["all14_negative_controls"])==14 and all(c["rejected"] is True for c in proof["all14_negative_controls"]),"complete original negative population")
   scope={"all_domain_rows":len(domain["regions"]),"all14_negative_controls_retained":True,"native_or_semantic_checker_executed":False}
  restored=[]
  for filename,b,original in ((name,z,item["compressed_original"]),(rname,raw,item["raw_original"])):
   need(PurePosixPath(filename).name==filename,"safe fixed output basename")
   p=out/filename
   with p.open("xb") as f:f.write(b)
   os.chmod(p,stat.S_IMODE(original["nine_fields"]["st_mode"]));_,q=read(p);need(same(q,original),"whole new physical copy bytes")
   restored.append(q)
  results.append({"original_compressed":item["compressed_original"],"original_raw":item["raw_original"],"restored":restored,"content_checks":scope})
 need(flat==index["parts"],"entire global part population exact")
 for p,old in bound:need(read(p)[1]==old,"whole input parts unchanged")
 report={"schema":"heptatorch.disp8.independent-complete-proof-inverse.v1","status":"PASS","index":ip,"parts":len(flat),"items":results,"compressed_bytes":1157131,"decoded_bytes":35681919,"all_single_gzip_CRC_ISIZE_EOF_SHA_Git_mode_checks":True,"original_physical_identity_inherited":False,"native_or_model_executed":False,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-t}
 b=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with (out/"REPORT.json").open("xb") as f:f.write(b)
 print(json.dumps({"status":"PASS","report":pin(b),"parts":len(flat),"native_or_model_executed":False},sort_keys=True))
if __name__=="__main__":main()
