"""Apply the exact post-forward diagnostics patch to either pinned client."""
import argparse,hashlib,json,pathlib,stat,os
P=pathlib.Path
EXPECTED={
 "canonical_client14":("8e3c08df798ab13ef42bb77207070bed90f2328dbffb38320b0d17b97b0ba86e","c81a75c022e6c583fafd73f881ed6b249305429fb603e4c3571781fafbb01f97"),
 "client14":("891d550a6ba2d36b1ad6bde7a47a7f359ce7bf09700011977818ad9e931c1caa","ba2841acb8146f653db71a3839d704462020e9ea22497c27f9c4f6cd43049982")}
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
 parser.add_argument("--input-index",required=True,type=P)
 parser.add_argument("--output",required=True,type=P)
 args=parser.parse_args()
 spec=json.loads((P(__file__).parent/"PATCH_SPEC.json").read_bytes())
 index_raw=read_regular(args.input_index.resolve());index=json.loads(index_raw)
 if args.output.exists():raise ValueError("output must be a fresh directory")
 prepared={}
 for role in EXPECTED:
  e=index[role]["heptatorch/_tensor.py"];raw=read_regular(e["path"])
  if pin(raw)!={k:e[k] for k in ("bytes","sha256")}:raise ValueError("indexed client identity differs")
  prepared[role]=apply(raw,role,spec)
 args.output.mkdir(parents=True)
 result=dict(schema="r47.postforward28.client-patch.v1",input_index=dict(path=str(args.input_index.resolve()),**pin(index_raw)),clients={},native_validation_pending=True)
 for role,raw in prepared.items():
  p=args.output/role/"heptatorch"/"_tensor.py";p.parent.mkdir(parents=True)
  with p.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
  result["clients"][role]=dict(path=str(p.resolve()),**pin(raw))
 (args.output/"CLIENT_PATCH_INDEX.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
 print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
