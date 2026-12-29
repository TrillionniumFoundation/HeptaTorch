"""Apply the exact status-5 no-grad diagnostics increment to a pinned b85 client."""
import argparse,hashlib,json,pathlib,stat,os
P=pathlib.Path
EXPECTED={
 "canonical_client14":("c81a75c022e6c583fafd73f881ed6b249305429fb603e4c3571781fafbb01f97","1ed7304379dd47433a7d81a11b3041fea10e7bc202f1043bf1ddf206682d0cd0"),
 "client14":("ba2841acb8146f653db71a3839d704462020e9ea22497c27f9c4f6cd43049982","7ce5711d80040a8dbf5288384ec48fff295f53946385d66797bb2469cf21d115")}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def apply(source,role,spec):
 if role not in EXPECTED:raise ValueError("unsupported client role")
 if not isinstance(source,bytes):raise TypeError("source must be complete UTF-8 bytes")
 if pin(source)["sha256"]!=EXPECTED[role][0]:raise ValueError("whole client preimage differs")
 before=source.decode("utf-8");after=before;part=spec["clients"][role]
 for name in ("backward","physical_backward_metadata"):
  pair=part[name];a=pair["before"]["whole_utf8"];b=pair["after"]["whole_utf8"]
  for side in ("before","after"):
   row=pair[side]
   if pin(row["whole_utf8"].encode())!={k:row[k] for k in ("bytes","sha256")}:raise ValueError("function identity differs")
  if after.count(a)!=1:raise ValueError("function preimage is not unique")
  after=after.replace(a,b,1)
 restored=after
 for name in reversed(("backward","physical_backward_metadata")):
  pair=part[name];a=pair["before"]["whole_utf8"];b=pair["after"]["whole_utf8"]
  if restored.count(b)!=1:raise ValueError("function inverse is not unique")
  restored=restored.replace(b,a,1)
 raw=after.encode()
 if restored!=before or pin(raw)["sha256"]!=EXPECTED[role][1]:raise ValueError("whole client inverse or result differs")
 compile(after,"<patched-client>","exec")
 return raw
def read_regular(path):
 path=P(path)
 if not path.is_absolute() or any(x.is_symlink() for x in (path,*path.parents)):raise ValueError("absolute regular file required")
 with path.open("rb") as f:
  st=os.fstat(f.fileno())
  if not stat.S_ISREG(st.st_mode):raise ValueError("regular file required")
  raw=f.read();last=os.fstat(f.fileno())
 if (st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns)!=(last.st_dev,last.st_ino,last.st_size,last.st_mtime_ns,last.st_ctime_ns):raise ValueError("input changed while reading")
 return raw
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--role",required=True,choices=tuple(EXPECTED))
 parser.add_argument("--input",required=True,type=P)
 parser.add_argument("--output",required=True,type=P)
 args=parser.parse_args()
 if args.output.exists():raise ValueError("output must be a fresh file")
 spec=json.loads((P(__file__).parent/"PATCH_SPEC.json").read_bytes())
 raw=apply(read_regular(args.input),args.role,spec)
 args.output.parent.mkdir(parents=True,exist_ok=True)
 with args.output.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
 print(json.dumps(dict(role=args.role,output=str(args.output.absolute()),**pin(raw),native_validation_pending=True),sort_keys=True))
if __name__=="__main__":main()
