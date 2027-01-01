"""Reconstruct all eight fixed compressed proofs from complete canonical carriers."""
import argparse,base64,hashlib,json,re,time,zlib
from pathlib import Path,PurePosixPath
MANIFEST={"bytes":6561,"sha256":"af858500ebac37e9d16766740f9acc7028ecef3297719b975865b914f0e17292"}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def need(x,s):
 if not x:raise ValueError(s)
def exact_read(p,w):
 need(not p.is_symlink(),"no symlink input");b=p.read_bytes();a=pin(b)
 need(all(a[k]==w[k]for k in w),"whole transport input pin");return b
def relative(root,name):
 p=PurePosixPath(name);need(str(p)==name and not p.is_absolute()and ".."not in p.parts and "\\"not in name,"ordinary relative path")
 q=root
 for part in p.parts:q/=part;need(not q.is_symlink(),"no symlink path component")
 return q
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 p=argparse.ArgumentParser();p.add_argument("--transport",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 a.output.mkdir(parents=True,exist_ok=False);start=time.monotonic();manifest=json.loads(exact_read(a.transport/"MANIFEST.json",MANIFEST))
 need(manifest["status"]=="PASS_EXACT_TRANSPORT_ONLY"and len(manifest["proofs"])==8,"fixed eight complete proofs")
 results=[];seen=set()
 for row in manifest["proofs"]:
  name=row["directory"];need(re.fullmatch(r"proof-[0-9]{2}",name)is not None and name not in seen,"unique exact proof directory");seen.add(name)
  directory=relative(a.transport,name);index=json.loads(exact_read(directory/"TRANSPORT.json",row["index"]))
  need(index["role"]==row["role"]and index["compressed"]==row["compressed"]and index["decoded"]==row["decoded"],"whole index role joins")
  need(index["whole_zlib_EOF"]is True and index["part_size"]==196608 and index["exact_decoded_cap"]==row["decoded"]["bytes"],"fixed framing and exact output cap")
  parts=index["parts"];need(len(parts)==row["parts"]and {x.name for x in directory.iterdir()}=={"TRANSPORT.json"}|{p["name"]for p in parts},"all only exact transport members")
  chunks=[];offset=0
  for i,part in enumerate(parts):
   need(part["name"]=="part-%03d.json"%i and type(part["offset"])is int and part["offset"]==offset,"original part order and offset")
   raw=exact_read(directory/part["name"],part["carrier"]);carrier=json.loads(raw)
   need(carrier["schema"]=="heptatorch.exact.binary-part.v1"and type(carrier["offset"])is int and carrier["offset"]==offset,"actual carrier role")
   text=carrier["base64"];need(type(text)is str,"base64 string")
   binary=base64.b64decode(text,validate=True);need(base64.b64encode(binary).decode()==text,"canonical full base64")
   need(pin(binary)==part["raw"]and type(carrier["part_bytes"])is int and carrier["part_bytes"]==len(binary)and
        carrier["part_sha256"]==pin(binary)["sha256"],"all full raw part pins")
   need(len(binary)==min(196608,row["compressed"]["bytes"]-offset),"exact full or final part length")
   chunks.append(binary);offset+=len(binary)
  compressed=b"".join(chunks);need(pin(compressed)==row["compressed"],"whole compressed byte inverse")
  d=zlib.decompressobj();decoded=d.decompress(compressed,row["decoded"]["bytes"]+1)
  need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(decoded)==row["decoded"],"single-stream original decoded EOF and full pin")
  destination=relative(a.output,row["role"]+"/"+row["compressed_name"]);destination.parent.mkdir(parents=True,exist_ok=True)
  with destination.open("xb")as f:need(f.write(compressed)==len(compressed),"whole create-only compressed output")
  need(destination.read_bytes()==compressed,"whole output readback")
  results.append({"role":row["role"],"output":str(destination),"compressed":pin(compressed),"decoded":pin(decoded),"whole_EOF_and_inverse":True})
  del decoded,compressed,chunks
 report={"status":"PASS_ALL8_COMPLETE_PROOF_TRANSPORT_INVERSES","results":results,"elapsed_seconds":time.monotonic()-start,
         "models_executed":False,"native_executed":False,"qualification_inherited":False}
 (a.output/"REPORT.json").write_bytes(enc(report));print(json.dumps({"status":report["status"],"report":pin(enc(report))}))
if __name__=="__main__":main()
