"""Freeze forty ordinary F64 binary cases with independent rational Jacobians."""
import hashlib,itertools,json,math,os,pathlib,stat,sys
from fractions import Fraction
R=pathlib.Path("/var/tmp/HeptaTorch-numeric-f64-binary-v1")
OUT=R/"tests/focused40-v1";assert not OUT.exists();OUT.mkdir(parents=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(x):return(json.dumps(x,indent=2,sort_keys=True)+"\n").encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
def pin(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 fields=lambda a:[a.st_dev,a.st_ino,a.st_mode,a.st_nlink,a.st_size,a.st_mtime_ns,a.st_ctime_ns]
 b=p.read_bytes();assert fields(s)==fields(p.lstat())
 return{"bytes":len(b),"sha256":sha(b),"physical":fields(s)}
def shape(a,b):
 rank=max(len(a),len(b));a=[1]*(rank-len(a))+a;b=[1]*(rank-len(b))+b
 assert all(x==y or x==1 or y==1 for x,y in zip(a,b))
 return[y if x==1 else x for x,y in zip(a,b)]
def index(coords,dims):
 selected=coords[len(coords)-len(dims):]if dims else()
 answer=0
 for coord,dim in zip(selected,dims):answer=answer*dim+(0 if dim==1 else coord)
 return answer
def truth(c):
 xshape=c["x_shape"];xs=list(reversed(xshape))if c["transpose_x"]else xshape
 ys=xshape if c["shared"]else c["y_shape"];out=shape(xs,ys);coords=list(itertools.product(*(range(d)for d in out)))
 xv=list(map(Fraction,c["x_values"]));yv=xv if c["shared"]else list(map(Fraction,c["y_values"]))
 assert len(xv)==math.prod(xshape)and len(yv)==math.prod(ys)
 seeds=[Fraction(1)]if c["implicit"]else[Fraction((i+1)*(-1 if i%2 else 1))for i in range(len(coords))]
 assert len(seeds)==len(coords)
 gx=[Fraction(0)for _ in xv];gy=[Fraction(0)for _ in yv];values=[]
 for i,co in enumerate(coords):
  xi=index(co,xs)
  if c["transpose_x"]:
   logical=co[-2:];xi=logical[1]*xshape[1]+logical[0]
  yi=index(co,ys);a,b=xv[xi],yv[yi];g=seeds[i]
  if c["op"]=="add":z=a+b;da=g;db=g
  elif c["op"]=="sub":z=a-b;da=g;db=-g
  elif c["op"]=="mul":z=a*b;da=g*b;db=g*a
  else:z=a/b;da=g/b;db=-g*a/(b*b)
  values.append(z)
  if c["x_requires"]:gx[xi]+=da
  if c["y_requires"]:gy[yi]+=db
 if c["shared"]:gx=[a+b for a,b in zip(gx,gy)]
 return{"output_shape":out,"expected_values":list(map(str,values)),"seed":list(map(str,seeds)),"expected_x_gradient":list(map(str,gx)),"expected_y_gradient":list(map(str,gy))}
cases=[]
for op in["add","sub","mul","div"]:
 base={"op":op,"x_shape":[2,3],"x_values":["1","2","4","8","16","32"],"x_requires":True,"y_shape":[2,3],"y_values":["2","4","8","16","32","64"],"y_requires":True,"transpose_x":False,"shared":False,"implicit":False,"repeat":False,"release":None}
 variants=[
  ("no-grad-left-broadcast",{"x_requires":False,"y_shape":[3],"y_values":["2","4","8"]}),
  ("no-grad-right-broadcast",{"x_shape":[2,1],"x_values":["1","2"],"y_shape":[1,3],"y_values":["2","4","8"],"y_requires":False}),
  ("rank4-broadcast",{"x_shape":[2,1,1,2],"x_values":["1","2","4","8"],"y_shape":[1,3,2,1],"y_values":["2","4","8","16","32","64"]}),
  ("scalar-implicit",{"x_shape":[],"x_values":["3/2"],"y_shape":[],"y_values":["2"],"implicit":True}),
  ("shared-parent",{"shared":True,"y_shape":[2,3],"y_values":["1","2","4","8","16","32"]}),
  ("empty-first",{"x_shape":[0,3],"x_values":[],"y_shape":[1,3],"y_values":["2","4","8"]}),
  ("empty-late-axis257",{"x_shape":[257,0],"x_values":[],"y_shape":[1,1],"y_values":["2"]}),
  ("repeated-backward",{"repeat":True}),
  ("released-parents",{"release":"parents"}),
  ("released-view-chain",{"transpose_x":True,"y_shape":[3,2],"release":"view"})
 ]
 for mode,change in variants:
  c={**base,**change,"id":op+"-"+mode,"mode":mode};c.update(truth(c));cases.append(c)
assert len(cases)==40 and len({c["id"]for c in cases})==40
request=json.load(sys.stdin);runner=request["runner"].encode();assert sha(runner)==request["runner_sha256"]
fixture={"schema":"heptatorch.f64.binary.focused.rational.v1","cases":cases,"total":40,"reference":"Exact Fraction elementwise derivatives and logical broadcast index reduction","torch_executed":False,"scope":{"rank_at_most":4,"elements_at_most":256,"empty_axes_may_exceed_256":True,"ordinary_public_API_only":True}}
raw=encoded(fixture);write(OUT/"cases.json",raw)
assert runner.count(b"FOCUSED_FIXTURE_SHA256_PLACEHOLDER")==1
runner=runner.replace(b"FOCUSED_FIXTURE_SHA256_PLACEHOLDER",sha(raw).encode());write(OUT/"run_focused.py",runner)
copies=[];bindings=R/"tests/runner-v1/work/bindings/python/heptatorch"
for p in sorted(bindings.glob("*.py")):
 before=pin(p);b=p.read_bytes();q=OUT/"work/bindings/python/heptatorch"/p.name;write(q,b)
 assert pin(p)==before
 copies.append({"original":str(p),"copy":str(q),"original_pin":before,"copy_pin":pin(q)})
assert len(copies)==8
report={"status":"PASS_FROZEN_40_RATIONAL_CASES_NATIVE_NOT_RUN","fixture":pin(OUT/"cases.json"),"runner":pin(OUT/"run_focused.py"),"bindings":copies,"generator":pin(pathlib.Path(__file__).resolve()),"total":40,"native_executed":False,"source33_qualified":False,"original35_qualified":False}
write(OUT/"freeze-report.json",encoded(report));print(json.dumps({k:report[k]for k in("status","fixture","runner","total")},sort_keys=True))
