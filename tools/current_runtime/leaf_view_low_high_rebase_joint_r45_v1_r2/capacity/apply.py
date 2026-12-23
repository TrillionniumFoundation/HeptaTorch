"""Exact aggregate-only clone_valid capacity delta; writes only a fresh output."""
from pathlib import Path
import argparse,hashlib,re
P=Path(__file__).resolve().parent
BASIS="d339b1c362c2af21eb9debe160de056b7e64f1d758eca5a62a646ab69b524422"
PINS={
 "f64mmad2806_clone_valid.original.hepta":(14265,"ed8f0caaef1d859b86e338c1c672eb7dfb95b5cf3221acccb719f51713fb2a37"),
 "f64mmad2806_clone_valid.after.hepta":(7466,"d540c156fe7d820bc4351759b92a1b7ea72c18967392a4abd7aebc208000a38e"),
 "r45_f64_clone_valid_reserved_fields.hepta":(1955,"70b75385ca474906b7afdd990a5c6c6caff995942ac3e0f3699f4f7b38362414")}
sha=lambda value:hashlib.sha256(value).hexdigest()
def read(name):
 raw=(P/name).read_bytes();assert(len(raw),sha(raw))==PINS[name];return raw
def transform(raw,reverse=False):
 old=read("f64mmad2806_clone_valid.original.hepta")
 new=read("f64mmad2806_clone_valid.after.hepta")
 helper=read("r45_f64_clone_valid_reserved_fields.hepta")
 if reverse:
  assert raw.count(new)==1 and raw.endswith(helper) and raw.count(helper)==1
  result=raw[:-len(helper)].replace(new,old,1)
  assert len(result)==13299700 and sha(result)==BASIS
 else:
  assert len(raw)==13299700 and sha(raw)==BASIS and raw.count(old)==1 and raw.endswith(b"\n")
  assert b"fn r45_f64_clone_valid_reserved_fields("not in raw
  result=raw.replace(old,new,1)+helper
  assert transform(result,True)==raw
 return result
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--input-runtime",required=True,type=Path)
 parser.add_argument("--output-runtime",required=True,type=Path)
 parser.add_argument("--reverse",action="store_true")
 args=parser.parse_args();raw=args.input_runtime.read_bytes()
 result=transform(raw,args.reverse)
 with args.output_runtime.open("xb")as stream:stream.write(result)
 assert args.input_runtime.read_bytes()==raw and args.output_runtime.read_bytes()==result
 print(sha(result))
if __name__=="__main__":main()
