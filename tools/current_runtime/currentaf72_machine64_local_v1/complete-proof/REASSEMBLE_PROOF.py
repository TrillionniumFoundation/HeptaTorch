#!/usr/bin/env python3
"""Restore the complete fixed af72 proof without running a model, toolchain or image."""
import argparse,base64,hashlib,json,pathlib,sys,zlib
EXPECTED_INDEX={"bytes":2729,"sha256":"317d6aa1169d1ae36ee5b14d0424654d03a746e036b22c1bf8459e4e318eb664"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def ident(x):return {k:x[k]for k in ("bytes","sha256")}
def unique(pairs):
 d={}
 for k,v in pairs:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def read(p,row):
 need(p.is_file()and not p.is_symlink(),"ordinary complete carrier")
 b=p.read_bytes();need(ident(pin(b))==ident(row),"whole carrier SHA/bytes")
 if "git_blob_sha"in row:need(pin(b)["git_blob_sha"]==row["git_blob_sha"],"whole carrier Git")
 return b
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--carrier",type=pathlib.Path,required=True);ap.add_argument("--output",type=pathlib.Path,required=True);a=ap.parse_args()
 need(not a.output.exists(),"fresh output")
 index=parse(read(a.carrier/"INDEX.json",EXPECTED_INDEX));need(len(index["parts"])==4,"all four parts")
 parts=[];off=0
 for i,row in enumerate(index["parts"]):
  need(row["index"]==i and row["offset"]==off,"ordered whole offsets")
  x=parse(read(a.carrier/("part-%04d.json"%i),row));b=base64.b64decode(x["base64"],validate=True)
  need(x["index"]==i and x["offset"]==off and ident(pin(b))==ident(x)and len(b)==row["decoded_bytes"]and pin(b)["sha256"]==row["decoded_sha256"],"full decoded part")
  parts.append(b);off+=len(b)
 packed=b"".join(parts);need(pin(packed)==index["compressed"],"full compressed body")
 d=zlib.decompressobj();raw=d.decompress(packed,index["decoded"]["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==index["decoded"],"full zlib checksum and EOF")
 p=parse(raw);need(p["schema"]=="heptatorch.af72.local-machine64.complete-proof.v1"and len(p["units"])==64 and len(p["original_processes"])==65,"complete populations")
 totals={k:sum(u["counts"][k]for u in p["units"])for k in ("functions","blocks","instructions")}
 need(totals=={"functions":4554,"blocks":44779,"instructions":211191},"complete compiled core plus provider population")
 need(sum(u["imported_call_occurrences"]for u in p["units"])==26682,"all64 imported calls")
 need(p["complete_stack"]["maximum_path_bytes"]==468416 and p["complete_stack"]["required_stack_bytes"]==472512,"complete stack")
 need(p["native"]["bytes"]==16777216 and p["native"]["sha256"]=="1d232f655e46de3d7d2a8afdab57995b21e96069adc3abe4e80c3a596b615855","same actual image")
 need(p["hard_resource_qualification"]is False and p["native_executed"]is False and p["full_SOURCE_admission"]is None,"no qualification transfer")
 a.output.mkdir(parents=True,exist_ok=False)
 for n,b in (("COMPLETE64_MACHINE_STACK_PROOF.json",raw),("COMPLETE64_MACHINE_STACK_PROOF.json.zlib",packed)):
  with (a.output/n).open("xb")as f:f.write(b)
  need((a.output/n).read_bytes()==b,"complete restored readback")
 r={"status":"PASS_COMPLETE_FOUR_PART_TRANSPORT_AND_EOF","compressed":pin(packed),"decoded":pin(raw),"compiled_units":64,"compiled_counts":totals,"imported_call_occurrences":26682,"original_processes":65,"runtime_core_counts":{"functions":4524,"blocks":44594,"instructions":210300},"native_or_source_model_executed":False}
 rb=(json.dumps(r,indent=2,sort_keys=True)+"\n").encode()
 (a.output/"REPORT.json").write_bytes(rb);print(rb.decode(),end="")
if __name__=="__main__":main()
