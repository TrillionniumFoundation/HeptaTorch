"""Restore both original proofs and the fixed49ca relation from complete Git carriers."""
import argparse,base64,hashlib,json,stat,time,zlib
from pathlib import Path,PurePosixPath
SPECS={
 "CF":((4522,"1aa805c5bb450a26aac6b81a557034b10d22e618e149a554d6f3d5e9b2778390"),8,(497216,"0e1098deca152409408e98e6e1299e062ce70c55ac8dde8cd2c0aa1908f188b7"),(3770655,"d01599a5ff033c3ee2868401465cc38e04c6cae07609b98b002979bb99e58787")),
 "CSE":((6980,"37c7cd1f6df982230a19fa7570794101b43c23048b9dc53e1c6dcac1a77cecca"),13,(788771,"2203d3f6c52f3cf6feeac33608a102291a69b7c9a7716d958d4b505929771af6"),(7411088,"ba8fb58d0a0cd9d0d8640feaeeabdb9589d904111e58d71de02a109ff30aeb8a")),
 "COMBINED":((8517,"410ab5bc40c2d43042143733fd2033702b7b4f3c45ff6e289fcff3ac9e044336"),16,(983173,"e9c9f9b40a5da193fab0d143f604af1afd66f25fbffabd4f3a04ff535316434d"),(9489434,"3358258157421b2c90a8540c475ff0ae3b8c411f3b30742f737738914f40d1b7"))}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def want(b,p):assert all(pin(b)[k]==v for k,v in p.items())
def pair(p):return dict(zip(("bytes","sha256"),p))
def rel(root,name):
 p=PurePosixPath(name);assert not p.is_absolute()and str(p)==name and ".."not in p.parts and "\\"not in name
 q=root
 for part in p.parts:q/=part;assert not q.is_symlink()
 return q
def full(p,expected):
 assert not p.is_symlink();s=p.stat();assert stat.S_ISREG(s.st_mode)and s.st_size==expected["bytes"]
 b=p.read_bytes();assert p.stat()==s;want(b,expected);return b
def decode(root,role):
 spec,count,zpin,rpin=SPECS[role]
 base=root/"fixed-source-transport-v1"if role=="COMBINED"else root
 index=base/"TRANSPORT.json"if role=="COMBINED"else base/"relation-transport/TRANSPORT.json"
 encoded=full(index,pair(spec));j=json.loads(encoded);assert len(j["parts"])==count
 if role=="COMBINED":
  assert j["schema"]=="heptatorch.fixed49ca.complete-source-relation-transport.v1"and j["exact_decoded_cap"]==rpin[0]and j["whole_zlib_EOF"]is True
 else:
  assert j["schema"]=="heptatorch.exact.zlib-transport.v1"and j["decoded_exact_cap"]==rpin[0]
  assert j["strict_EOF_required"]is True and j["single_stream_required"]is True
 offset=0;parts=[];seen=set();rows=[]
 for e in j["parts"]:
  assert e["name"]not in seen and e["offset"]==offset;seen.add(e["name"])
  carrier=full(rel(base,e["name"]),e["carrier"]);q=json.loads(carrier)
  assert set(q)=={"schema","offset","part_bytes","part_sha256","base64"}and q["schema"]=="heptatorch.exact.binary-part.v1"
  assert q["offset"]==offset and type(q["part_bytes"])is int and 0<q["part_bytes"]<=65536
  b=base64.b64decode(q["base64"],validate=True);assert base64.b64encode(b).decode()==q["base64"]
  want(b,e["raw"]);assert len(b)==q["part_bytes"]and hashlib.sha256(b).hexdigest()==q["part_sha256"]
  rows.append({"name":e["name"],"offset":offset,"carrier":pin(carrier),"raw":pin(b)});parts.append(b);offset+=len(b)
 z=b"".join(parts);want(z,j["compressed"]);want(z,pair(zpin))
 d=zlib.decompressobj();raw=d.decompress(z,rpin[0]+1)
 assert d.eof and not d.unused_data and not d.unconsumed_tail
 want(raw,j["decoded"]);want(raw,pair(rpin))
 return z,{"role":role,"index":pin(encoded),"all_parts":rows,"compressed":pin(z),"decoded":pin(raw),"strict_EOF":True}
def put(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:assert f.write(b)==len(b)
 assert path.read_bytes()==b
def main():
 a=argparse.ArgumentParser();a.add_argument("--cf-delivery",type=Path,required=True);a.add_argument("--cse-delivery",type=Path,required=True)
 a.add_argument("--combined-delivery",type=Path,required=True);a.add_argument("--output",type=Path,required=True);x=a.parse_args()
 x.output.mkdir(parents=True,exist_ok=False);start=time.monotonic();reads=[]
 for role,root,dest in (("CF",x.cf_delivery,"fixed-relations/FIXED_CF_RELATION.json.zlib"),("CSE",x.cse_delivery,"fixed-relations/FIXED_CSE_RELATION.json.zlib"),("COMBINED",x.combined_delivery,"evidence/COMPLETE_SOURCE_RELATION.json.zlib")):
  z,record=decode(root,role);put(x.output/dest,z);reads.append(record)
 copies=[
  (x.cf_delivery/"controls/CHECK_TOTAL_CONSTANTS_RELATION.py","fixed-relations/CHECK_TOTAL_CONSTANTS_RELATION.py",(12896,"fb6fe79bb13d6462893bab8884b9dacd9933e9edc6c9ed4159d9a34a87337868")),
  (x.cse_delivery/"controls/CHECK_COMMON_TOTAL_VALUES.py","fixed-relations/CHECK_COMMON_TOTAL_VALUES.py",(10945,"40ede8a1b1bdd1907f6fdc52022bc4169a6b7c7f4e0e6c3999078864175d33df")),
  (x.combined_delivery/"actual-v2/REPORT.json","evidence/REPORT.json",(176005,"048aaebc14aa563588ed056befe86c09cb7144adce39a9980151780061bb45eb")),
  (x.combined_delivery/"actual-v2/COMPLETE_PROFILE_INVERSE.json","evidence/COMPLETE_PROFILE_INVERSE.json",(120552,"b54c3834ef74e5c00e4e4eab5b43e8555a1e32942136bd3688268a8015dad44c"))]
 copied=[]
 for p,name,expected in copies:
  b=full(p,pair(expected));put(x.output/name,b);copied.append({"original":str(p),"new_path":name,**pin(b)})
 report={"schema":"heptatorch.fixed49ca.complete37-carrier-input-recovery.v1","status":"PASS","all37_parts_and3_full_decoded_proofs":reads,
         "complete_role_copies":copied,"elapsed_seconds":time.monotonic()-start,
         "model_or_native_executed":False,"prior_physical_identity_inherited":False,"full_SOURCE_admission":False}
 raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();put(x.output/"REPORT.json",raw)
 print(json.dumps({"status":"PASS","report":pin(raw)}))
if __name__=="__main__":main()
