import argparse
import importlib.util
import json
import os
import struct
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
root=HERE.parents[2]
sys.path.insert(0,str(root/'tools/current_runtime/opt_in_half_abs_avx2'))
from qualify import load, pack, sha
import torch
parser=argparse.ArgumentParser(description="Verify bounded transposed half abs against pinned eager Torch")
for name in ("parent", "parent-source", "build", "second-build", "install-report", "output"):
    parser.add_argument("--"+name, type=Path, required=True)
a=parser.parse_args()
assert not sys.flags.optimize and os.environ.get("ATEN_CPU_CAPABILITY")=="avx2"
torch.set_num_threads(1)
assert torch.backends.cpu.get_cpu_capability()=="AVX2" and torch.get_num_threads()==1
spec=importlib.util.spec_from_file_location("transpose_source", HERE/"project.py")
projection=importlib.util.module_from_spec(spec)
spec.loader.exec_module(projection)
source=projection.project(a.parent_source.read_bytes())
assert source==(a.build/"runtime.hepta").read_bytes()==(a.second_build/"runtime.hepta").read_bytes()
native=(a.build/"heptatorch").read_bytes()
assert native==(a.second_build/"heptatorch").read_bytes()
assert sha(a.parent.read_bytes())=="2561f21a761ae9b19ccb83b1e2c646c6be4407aa2a937e7ec32a75c8867b53f2"
objects=[{q.name:sha(q.read_bytes()) for q in p.glob("*.o")} for p in (a.build,a.second_build)]
assert len(objects[0])==16 and objects[0]==objects[1]
rt=root/'tools/current_runtime'
prod=load(rt/'opt_in_integral_prod/qualify.py','tp')
life=load(rt/'opt_in_count_nonzero/lifecycle.py','tl')
count=load(rt/'opt_in_count_nonzero/qualify.py','tc')
keep=load(rt/'opt_in_round_rne/qualify.py','tr')
w=prod.load(root/'tests/integer_tensor_review/wire/protocol.py','tw',prod.WIRE)
prod.bind(root/'tests/half_logical/native.py',prod.OWNER)
sys.path.insert(0,str(root/'tests'))
from half_logical.native import Memory
out=a.output
out.mkdir(parents=True,exist_ok=False)
(out/"oracle").mkdir()
prod.observe(root,out/"oracle",a.install_report,[])
sessions=[w.Session(p,directory=out/label) for p,label in ((a.parent,"prior"),(a.build/"heptatorch","candidate"))]
for s in sessions: count.initialize(prod,w,s,Memory,life)
rows_report=[]
retained=[]
for dt, dtype in ((5,torch.float16),(6,torch.bfloat16)):
 ex=0x7c00 if dt==5 else 0x7f80
 pats=[0x8000,0,ex+1,(ex+1)|0x8000,ex+33,(ex+33)|0x8000,ex,ex|0x8000,1,0x8001]
 for rows, cols in [(2,2),(2,3),(3,2),(2,15),(2,16),(2,17),(3,9),(3,11),(7,7),(15,2),(16,2),(17,2),(31,2),(32,2),(33,2),(11,17),(64,8),(128,256)]:
  n=rows*cols
  cfg=struct.pack('<10Q',2,rows,cols,0,0,1,rows,0,0,0)
  record=None
  inherited=None
  for i,s in enumerate(sessions):
   x=s.run([w.tensor((n,),[0.0]*n)])[0]['value']
   v=s.run([(111,x,w.Payload(cfg),80)])[0]['value']
   h=s.run([(108,v,dt,0,0)])[0]['value']
   m=prod.meta(w,s,h)
   assert m['strides'][:2]==[1,rows],m
   for start in range(0,n,128):
    s.run([(12,h,j,pats[j%len(pats)]) for j in range(start,min(n,start+128))])
   m=prod.meta(w,s,h)
   backing,node=prod.physical(s,Memory,h,m)
   values=[pats[((pc%rows)*cols+pc//rows)%len(pats)] for pc in range(n)]
   assert backing==pack(values), (dt,rows,cols,backing[:20].hex(),pack(values[:10]).hex())
   if n==4:
    s.error([(3,26,h),(3,26,0)], 7 if i==0 else 1)
   if i==0:
    s.error([(3,26,h)],7)
   else:
    ref=torch.frombuffer(bytearray(backing),dtype=dtype).as_strided((rows,cols),(1,rows)).abs()
    y=s.run([(3,26,h)])[0]['value']; ym=prod.meta(w,s,y)
    got,_=prod.physical(s,Memory,y,ym)
    want=bytes(ref.untyped_storage())
    if got!=want:
     gg=list(struct.unpack('<'+'H'*n,got));ww=list(struct.unpack('<'+'H'*n,want))
     bad=[(i,hex(g),hex(x)) for i,(g,x) in enumerate(zip(gg,ww)) if g!=x]
     raise AssertionError((dt,rows,cols,len(bad),bad[:12]))
    assert ym["strides"][:2]==list(ref.stride()) and ym["version"]==ym["storage_offset"]==ym["requires_grad"]==0
    assert ym["storage_id"]!=m["storage_id"] and ym["version_id"]!=m["version_id"]
    assert prod.meta(w,s,h)==m and prod.physical(s,Memory,h,m)[0]==backing
    s.run([(41,x),(41,v),(41,h)])
    x=v=h=None
    logical=b"".join(s.run([(98,y,p,min(1024,n-p))])[0]["payload"] for p in range(0,n,1024))
    assert logical==bytes(ref.contiguous().untyped_storage())
    s.run([(41,y)])
    record={"dtype":dt,"shape":[rows,cols],"words":n,"input_sha256":sha(backing),
            "physical_output_sha256":sha(got),"logical_output_sha256":sha(logical)}
   if x is not None:
    s.run([(41,x),(41,v),(41,h)])
  assert record is not None
  rows_report.append(record)
 # Both images still refuse an actually constructed over-limit transposed half.
 rows,cols=128,257
 cfg=struct.pack("<10Q",2,rows,cols,0,0,1,rows,0,0,0)
 for s in sessions:
  x=s.run([w.tensor((rows*cols,),[0.0]*(rows*cols))])[0]["value"]
  v=s.run([(111,x,w.Payload(cfg),80)])[0]["value"]
  h=s.run([(108,v,dt,0,0)])[0]["value"]
  assert prod.meta(w,s,h)["strides"][:2]==[1,rows]
  s.error([(3,26,h)],7)
  s.run([(41,x),(41,v),(41,h)])
 retained.append([dt,rows,cols])
for s in sessions:
 keep.finish(s,life,Memory)
report={"status":"SCOPED_PASS","native_sha256":sha(native),"source_sha256":sha(source),
        "case_count":len(rows_report),"words":sum(r["words"] for r in rows_report),
        "frames":[s.frames for s in sessions],"objects":objects[0],"retained":retained,
        "canonical_credit":False,"full_pytorch_rewrite_complete":False,"cases":rows_report}
(out/"result.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:v for k,v in report.items() if k not in ("cases","objects")},sort_keys=True))
