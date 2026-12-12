#!/usr/bin/env python3
from pathlib import Path
import ast,hashlib,json,re,stat,sys,types
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
C=B/"continuation-inputs"
BUNDLE=C/"broadcast-shape-native-build-source-bundle-v1.json"
BUNDLE_SHA="9a57a089ba241afbe9097d5bce06d2f6215c98fa02caf403d3006bffb1ea12e8"
N=B/"HeptaTorch/tools/current_runtime/tensor_rankn_broadcast_shape_native_v1"
O=B/"broadcast-shape-native-v1/source-preparation-v1"
WATCH={}
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,digest=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
 raw=p.read_bytes();z=p.lstat()
 need(all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink")),"stable complete input")
 need(len(raw)==a.st_size and(digest is None or sha(raw)==digest),"whole source digest")
 val=(raw,stat.S_IMODE(a.st_mode));need(str(p)not in WATCH or WATCH[str(p)]==val,"unchanged original")
 WATCH[str(p)]=val;return raw
def write(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 p.chmod(0o600);need(p.read_bytes()==raw,"whole written bytes")
def inverse(current,document,original):
 need(document["whole_original_inverse"]and sha(current)==document["current_sha256"]and sha(original)==document["original_sha256"],"whole inverse identities")
 text=current.decode()
 for op in reversed(document["operations"]):
  need(len(op["next_positions"])==op["count"],"complete inverse locations")
  for pos in reversed(op["next_positions"]):
   need(text[pos:pos+len(op["after"])]==op["after"],"exact inverse current bytes")
   text=text[:pos]+op["before"]+text[pos+len(op["after"]):]
 need(text.encode()==original,"entire original controller recovered")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed isolated runtime")
 need(not N.exists()and not O.exists(),"fresh source and admission output")
 material=json.loads(read(BUNDLE,BUNDLE_SHA));need(material["directory"]==str(N),"exact source root")
 files={}
 for row in material["files"]:
  name=row["name"];rel=Path(name);need(not rel.is_absolute()and ".."not in rel.parts and name not in files,"unique relative source")
  raw=row["text"].encode();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"whole bundle file")
  if name.endswith(".py"):ast.parse(raw.decode(),filename=str(N/name))
  files[name]=raw
 need(set(files)=={"harness.hepta","build.py","shape.hepta","derivation.json","original/harness.hepta","original/build.py"},"complete six build source files")
 document=json.loads(files["derivation.json"]);need(len(document["files"])==2,"both whole controller inverses")
 for row in document["files"]:inverse(files[row["name"]],row,files[row["original_name"]])
 need(files["shape.hepta"]==read(C/"rankn-checked-broadcast-shape-v1.hepta","dfee16b7a0338bf7b62e540832a3a64ab4b76d2e9530c11007b299edcdc89403"),"unchanged whole shape helper")
 builder=types.ModuleType("shape_source_builder");builder.__file__=str(N/"build.py")
 exec(compile(files["build.py"],builder.__file__,"exec",dont_inherit=True,optimize=0),builder.__dict__)
 parent=read(builder.PARENT,builder.PARENT_SHA);shape=files["shape.hepta"];harness=files["harness.hepta"]
 source,bodies=builder.compose(parent,shape,harness)
 need(len(bodies)==9 and len(source)<=1048576,"complete bounded native module")
 params=[len(m[1].split(b","))if m[1]else 0 for m in re.finditer(rb"^block \w+\((.*?)\)",source,re.M)]
 instructions=len(re.findall(rb"^  ",source,re.M))
 need(max(params)<=16 and len(params)<=2560 and instructions<=8192,"original compiler source budgets")
 close=re.search(rb"^fn close\(.*?^end\n",harness,re.M|re.S)[0]
 duplicate=harness.replace(b"  minimum:usize =",b'  out_len:usize = const() {"value":32}\n  minimum:usize =',1)
 checks=[
 ("whole-parent-digest",parent[:-1],shape,harness),
 ("whole-shape-digest",parent,shape+b" ",harness),
 ("wrong-entry-function",parent,shape,harness.replace(b"fn step(",b"fn missing(",1)),
 ("missing-complete-close",parent,shape,harness.replace(close,b"",1)),
 ("duplicate-complete-close",parent,shape,harness+close),
 ("missing-helper-call",parent,shape,harness.replace(b'"function":"rankn_checked_broadcast_shape"',b'"function":"rankn_unbound_shape"',1)),
 ("unparsed-trailing-harness",parent,shape,harness+b"unparsed\n"),
 ("same-block-duplicate-SSA",parent,shape,duplicate),
 ("cross-block-duplicate-SSA",parent,shape,harness.replace(b"second_reserved:u64 =",b"out_len:u64 =",1))]
 controls=[]
 for label,pa,sh,ha in checks:
  try:builder.compose(pa,sh,ha)
  except(ValueError,AssertionError,KeyError)as error:controls.append(dict(name=label,rejected=True,error_type=type(error).__name__,reason=str(error)))
  else:raise ValueError("source admission accepted "+label)
 need(len(controls)==9,"all nine original source admission controls")
 N.mkdir(parents=True);O.mkdir(parents=True)
 for name,raw in files.items():write(N/name,raw)
 write(O/"module.hepta",source);write(O/"source-controls.json",js(controls))
 for name,raw in files.items():need(read(N/name)==raw,"final published whole source")
 for p,(raw,mode)in list(WATCH.items()):need(read(p)==raw and WATCH[p][1]==mode,"all original bytes and modes unchanged")
 inventory={p:dict(bytes=len(raw),sha256=sha(raw),mode=mode)for p,(raw,mode)in WATCH.items()}
 write(O/"input-inventory.json",js(inventory))
 report=dict(status="PASS_BROADCAST_SHAPE_NATIVE_SOURCE_ONLY",source_bundle_sha256=BUNDLE_SHA,source_bytes=len(source),source_sha256=sha(source),parent_sha256=builder.PARENT_SHA,shape_sha256=builder.SHAPE_SHA,harness_sha256=sha(harness),builder_sha256=sha(files["build.py"]),source_files=len(files),functions=len(bodies),blocks=len(params),instructions=instructions,max_parameters=max(params),complete_controller_inverses=2,source_admission_negative_controls=len(controls),all_inputs_bytes_and_modes_unchanged=True,compiler_executed=False,native_executed=False,Torch_executed=False,Tensor_ABI_qualification=False,full_pytorch_rewrite_complete=False)
 write(O/"report.json",js(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
