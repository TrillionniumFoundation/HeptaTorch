import ast,hashlib,json,os,pathlib,re,stat,sys,types
q=json.load(sys.stdin);O=pathlib.Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,e=None):
 p=pathlib.Path(path);st=p.lstat();assert stat.S_ISREG(st.st_mode)and st.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 ph={k:str(getattr(st,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 row={**pin(b),"physical":ph};assert str(p)not in watch or watch[str(p)]==row;watch[str(p)]=row;return b
def put(rel,b):
 p=O/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
put("GENERATE.py",q["program"].encode());put("REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
T=pathlib.Path(q["base"]);spraw=read(T/"SOURCE_PROOF.json",dict(bytes=274866,sha256="6d6382c19bcd65d72ffc6a84515a85a9304677f98e46fcd6891774e09a38295f"));src=json.loads(spraw);B=T/"candidate";CL=T/"client14"
assert src["functions"]==4195 and src["unit_count"]==49 and len(src["after"])==67 and len(src["client_after"])==14
before={n:read(B/n,e)for n,e in src["after"].items()};mods0={n:read(CL/n,e)for n,e in src["client_after"].items()}
bp=B/"tools/current_runtime/build.py";bm=types.ModuleType("builder");bm.__file__=str(bp);exec(compile(read(bp),str(bp),"exec"),bm.__dict__)
manifest0=json.loads(before["tools/current_runtime/source/manifest.json"]);runtime0,rows0,summary0=bm.check_sources(manifest0,B/"tools/current_runtime/source",read);old=bm.parse_source(runtime0)["definitions"]
rows={e["name"]:(e,b,p)for e,b,p in rows0};ownership={n:u for u,(e,b,p)in rows.items()if u not in bm.SUPPORT for n in p["definitions"]}
new={};patches={};derivations={}
def body(n):return old[n].decode()
def add(n,t,derivation=None):
 assert n not in old and n not in new and t.startswith("fn "+n+"(")and t.endswith("end\n")
 bm.parse_source(b"hia-asm.v1 hepta.hia.program.v8 delta\n"+t.encode());new[n]=t
 if derivation:derivations[n]=derivation
def edit(n,a,b):
 t=patches.get(n,body(n));assert t.count(a)==1,(n,"anchor",a[:200]);patches[n]=t.replace(a,b,1)

class G:
 def __init__(self,name,args):
  self.name=name;self.i=0;self.lines=[];self.types={};self.labels={}
  self.start={k:k for k,t in args}
  for k,t in args:self.types[k]=t
  aa=",".join(k+":"+t for k,t in args)
  self.lines=["fn "+name+"("+aa+") -> (u64) effects(read,write,trap) entry(start)","block start("+aa+")"]
 def val(self,op,args=(),typ="u64",attrs=None):
  self.i+=1;v="v"+str(self.i);self.types[v]=typ
  line="  "+v+":"+typ+" = "+op+"("+",".join(args)+")"
  if attrs is not None:line+=" "+json.dumps(attrs,separators=(",",":"))
  self.lines.append(line);return v
 def c(self,n):return self.val("const",attrs={"value":n})
 def call(self,n,*a):return self.val("call",a,attrs={"function":n})
 def calc(self,n,*a):return self.val(n,a)
 def cmp(self,n,a,b):return self.val("compare."+n,(a,b),"bool")
 def and_(self,*vs):
  r=vs[0]
  for v in vs[1:]:r=self.val("bool.and",(r,v),"bool")
  return r
 def or_(self,*vs):
  r=vs[0]
  for v in vs[1:]:r=self.val("bool.or",(r,v),"bool")
  return r
 def field(self,s,p,off):return self.call("getw",s,self.calc("int.add.wrap",p,self.c(off)))
 def set(self,s,p,off,v):return self.call("putw",s,self.calc("int.add.wrap",p,self.c(off)),v)
 def blk(self,label,types):
  if isinstance(types,dict):types=[(k,self.types[v])for k,v in types.items()]
  assert label not in self.labels
  e={};params=[]
  for k,t in types:self.i+=1;v="v"+str(self.i);self.types[v]=t;e[k]=v;params.append(v+":"+t)
  self.labels[label]=list(e);self.lines.append("block "+label+"("+",".join(params)+")");return e
 def dst(self,l,e):return l+"("+",".join(e.values())+")"
 def jump(self,l,e={}):self.lines.append("  jump "+self.dst(l,e))
 def branch(self,c,l,e,other,oe={}):self.lines.append("  branch "+c+" "+self.dst(l,e)+" "+self.dst(other,oe))
 def guard(self,c,e,bad="zero",be=None):
  l="g"+str(self.i+1);self.branch(c,l,e,bad,{}if be is None else be);return self.blk(l,e)
 def ret(self,v):self.lines.append("  ret("+v+")")
 def finish(self,bad=True,errors=()):
  if bad:self.blk("zero",[]);self.ret(self.c(0))
  for name,code in errors:
   e=self.blk(name,[("s","mutbuf")]);self.ret(self.call("terror",e["s"],self.c(code)))
  self.lines.append("end");return "\n".join(self.lines)+"\n"
def eq(g,a,n):return g.cmp("eq",a,g.c(n))
def nz(g,a):return g.cmp("ne",a,g.c(0))
def fields_zero(g,s,p,offs):
 a=g.c(0)
 for off in offs:a=g.calc("bit.or",a,g.field(s,p,off))
 return eq(g,a,0)
def okcall(g,name,*args):return eq(g,g.call(name,*args),1)
def retbool(g,c):g.ret(g.val("select",(c,g.c(1),g.c(0))))



P="normalization_cast_"
def name(n):return P+n+"_r46_v1"
def finish(g,**kw):add(g.name,g.finish(**kw))
def real(g,t):return g.or_(eq(g,t,0),eq(g,t,4))
# Conversion is performed by unchanged HIA IEEE helpers. No host arithmetic.
g=G(name("word"),[("sd","u64"),("td","u64"),("word","u64")]);e=dict(g.start)
g.branch(g.cmp("eq",e["sd"],e["td"]),"same",{"word":e["word"]},"convert",e)
a=g.blk("same",{"word":e["word"]});g.ret(a["word"])
a=g.blk("convert",e);g.branch(eq(g,a["sd"],0),"wide",{"word":a["word"]},"narrow",{"word":a["word"]})
a=g.blk("wide",[("word","u64")]);g.ret(g.call("widen32",a["word"]))
a=g.blk("narrow",[("word","u64")]);g.ret(g.call("wrapped_f64_to_f32",a["word"]));finish(g,bad=False)
g=G(name("allocate"),[("s","mutbuf"),("shape","u64"),("dtype","u64"),("requires","u64"),("private","u64")]);e=dict(g.start)
p=g.call("dptr",e["s"],e["shape"]);rank=g.call("getw",e["s"],p);dims=g.calc("int.add.wrap",p,g.c(96))
e["y"]=g.call("typed_descriptor",e["s"],rank,dims,e["requires"],g.c(1),e["dtype"])
e=g.guard(nz(g,e["y"]),e)
g.branch(eq(g,e["private"],1),"private",e,"done",{"y":e["y"]})
a=g.blk("private",e);yp=g.call("dptr",a["s"],a["y"]);g.set(a["s"],yp,200,g.c(0));g.jump("done",{"y":a["y"]})
a=g.blk("done",[("y","u64")]);g.ret(a["y"]);finish(g)
g=G(name("copy_into"),[("s","mutbuf"),("y","u64"),("x","u64"),("neg","u64")]);e=dict(g.start)
xp=g.call("dptr",e["s"],e["x"]);yp=g.call("dptr",e["s"],e["y"]);e["n"]=g.field(e["s"],yp,8);e["sd"]=g.field(e["s"],xp,576);e["td"]=g.field(e["s"],yp,576);e["width"]=g.call("dtype_width",e["td"]);e["i"]=g.c(0)
e=g.guard(g.and_(real(g,e["sd"]),real(g,e["td"]),g.cmp("eq",e["n"],g.field(e["s"],xp,8)),g.cmp("le",e["neg"],g.c(1))),e,bad="invalid",be={"s":e["s"]})
g.jump("loop",e)
a=g.blk("loop",e);g.branch(g.cmp("lt",a["i"],a["n"]),"element",a,"done",{})
a=g.blk("element",e)
w=g.call("tget",a["s"],a["x"],a["i"]);v=g.call(name("word"),a["sd"],a["td"],w);sg=g.val("select",(eq(g,a["td"],0),g.c(2147483648),g.c(9223372036854775808)))
nv=g.calc("bit.xor",v,sg);value=g.val("select",(eq(g,a["neg"],1),nv,v));addr=g.call("taddr",a["s"],a["y"],a["i"]);g.call("typed_store",a["s"],addr,a["width"],value)
a["i"]=g.calc("int.add.wrap",a["i"],g.c(1));g.jump("loop",a)
g.blk("done",[]);g.ret(g.c(1));finish(g,bad=False,errors=(("invalid",2),))
g=G(name("copy"),[("s","mutbuf"),("shape","u64"),("source","u64"),("neg","u64")]);e=dict(g.start);dt=g.call("tensor_dtype",e["s"],e["shape"])
e["y"]=g.call(name("allocate"),e["s"],e["shape"],dt,g.c(0),g.c(1));e=g.guard(nz(g,e["y"]),e)
r=g.call(name("copy_into"),e["s"],e["y"],e["source"],e["neg"]);e=g.guard(eq(g,r,1),e);g.ret(e["y"]);finish(g)
# Whole donor retains its complete row, reference, Storage, Version and extent checks.
raw=body("complex_ad_dense_header_r46_v1");dense=raw.replace("fn complex_ad_dense_header_r46_v1(","fn "+name("dense_header")+"(",1)
for a,b in [('  v360:u64 = const() {"value":7}\n','  v360:u64 = const() {"value":0}\n'),('  v362:u64 = const() {"value":8}\n','  v362:u64 = const() {"value":4}\n')]:assert dense.count(a)==1;dense=dense.replace(a,b,1)
a='  allowed:bool = bool.or(cad_allow21,cad_allow21)\n';b='  cast_axis_offset:u64 = const() {"value":176}\n  cast_axis_word:bool = compare.eq(fi,cast_axis_offset)\n  allowed:bool = bool.or(cad_allow21,cast_axis_word)\n'
assert dense.count(a)==1;dense=dense.replace(a,b,1)
add(name("dense_header"),dense,dict(donor="complex_ad_dense_header_r46_v1",before=pin(raw.encode()),changes="Only dtype set 7/8 -> 0/4 and operation-axis word176 permitted; every original ownership, reserved-field and extent check retained. Axis is separately validated for each admitted operation."))
# Shape equality intentionally excludes dtype, required only by cast edges.
g=G(name("shape_equal"),[("s","mutbuf"),("a","u64"),("b","u64")]);e=dict(g.start);e["ap"]=g.call("dptr",e["s"],e["a"]);e["bp"]=g.call("dptr",e["s"],e["b"]);e["rank"]=g.call("getw",e["s"],e["ap"])
e=g.guard(g.and_(g.cmp("eq",e["rank"],g.call("getw",e["s"],e["bp"])),g.cmp("le",e["rank"],g.c(4)),g.cmp("eq",g.field(e["s"],e["ap"],8),g.field(e["s"],e["bp"],8))),e)
e["i"]=g.c(0);g.jump("loop",e)
a=g.blk("loop",e);g.branch(g.cmp("lt",a["i"],a["rank"]),"dimension",a,"done",{})
a=g.blk("dimension",e);off=g.calc("int.add.wrap",g.c(96),g.calc("int.mul.wrap",a["i"],g.c(8)));aa=g.call("getw",a["s"],g.calc("int.add.wrap",a["ap"],off));bb=g.call("getw",a["s"],g.calc("int.add.wrap",a["bp"],off));a=g.guard(g.cmp("eq",aa,bb),a)
a["i"]=g.calc("int.add.wrap",a["i"],g.c(1));g.jump("loop",a)
g.blk("done",[]);g.ret(g.c(1));finish(g)
# Dense permutation input views are checked against their actual contiguous parent.
g=G(name("permutation"),[("s","mutbuf"),("node","u64"),("parent","u64")]);e=dict(g.start)
e["p"]=g.call("dptr",e["s"],e["node"]);e["q"]=g.call("dptr",e["s"],e["parent"]);e["rank"]=g.call("getw",e["s"],e["p"])
cs=[okcall(g,"valid",e["s"],e["parent"]),g.cmp("eq",e["rank"],g.call("getw",e["s"],e["q"])),okcall(g,"is_contiguous",e["s"],e["parent"])]
for off in (8,576,216,224):cs.append(g.cmp("eq",g.field(e["s"],e["p"],off),g.field(e["s"],e["q"],off)))
cs.append(okcall(g,"complex_ad_metadata_valid_r46_v1",e["s"],e["node"]))
e=g.guard(g.and_(*cs),e);e["i"]=g.c(0);e["mask"]=g.c(0);g.jump("axis",e)
a=g.blk("axis",e);g.branch(g.cmp("lt",a["i"],a["rank"]),"search_start",a,"done",{})
a=g.blk("search_start",e);a["j"]=g.c(0);g.jump("search",a)
a=g.blk("search",[(k,"mutbuf"if k=="s"else"u64")for k in list(e)+["j"]])
a=g.guard(g.cmp("lt",a["j"],a["rank"]),a)
i8=g.calc("int.mul.wrap",a["i"],g.c(8));j8=g.calc("int.mul.wrap",a["j"],g.c(8));bit=g.calc("int.shl.checked",g.c(1),a["j"]);unused=eq(g,g.calc("bit.and",a["mask"],bit),0);conds=[unused]
for off in(96,128):
 lv=g.call("getw",a["s"],g.calc("int.add.wrap",a["p"],g.calc("int.add.wrap",g.c(off),i8)));rv=g.call("getw",a["s"],g.calc("int.add.wrap",a["q"],g.calc("int.add.wrap",g.c(off),j8)));conds.append(g.cmp("eq",lv,rv))
g.branch(g.and_(*conds),"match",a,"next",a)
b=g.blk("next",a);b["j"]=g.calc("int.add.wrap",b["j"],g.c(1));g.jump("search",b)
b=g.blk("match",a);b["mask"]=g.calc("bit.or",b["mask"],g.calc("int.shl.checked",g.c(1),b["j"]));b.pop("j");b["i"]=g.calc("int.add.wrap",b["i"],g.c(1));g.jump("axis",b)
g.blk("done",[]);g.ret(g.c(1));finish(g)
# Local typed chain invariants. This does not change any existing validator.
g=G(name("local"),[("s","mutbuf"),("node","u64")]);e=dict(g.start);e=g.guard(okcall(g,"valid",e["s"],e["node"]),e)
e["p"]=g.call("dptr",e["s"],e["node"]);e["dtype"]=g.field(e["s"],e["p"],576);e["kind"]=g.field(e["s"],e["p"],40)
e=g.guard(g.and_(real(g,e["dtype"]),g.cmp("le",g.call("getw",e["s"],e["p"]),g.c(4)),g.cmp("le",g.field(e["s"],e["p"],32),g.c(1))),e)
e["parent"]=g.field(e["s"],e["p"],48)
view=g.or_(*[eq(g,e["kind"],k)for k in(10,16,44)])
g.branch(view,"view",e,"dense",e)
a=g.blk("view",e);a=g.guard(g.and_(nz(g,a["parent"]),g.cmp("lt",a["parent"],a["node"]),eq(g,g.field(a["s"],a["p"],32),1),eq(g,g.field(a["s"],a["p"],56),0)),a)
g.ret(g.call(name("permutation"),a["s"],a["node"],a["parent"]))
a=g.blk("dense",e);a=g.guard(okcall(g,name("dense_header"),a["s"],a["node"]),a)
g.branch(eq(g,a["kind"],0),"leaf",a,"edge",a)
a=g.blk("leaf",e);retbool(g,fields_zero(g,a["s"],a["p"],[48,56,72,80,176,280,288,296,328]))
a=g.blk("edge",e);a=g.guard(g.and_(nz(g,a["parent"]),g.cmp("lt",a["parent"],a["node"]),eq(g,g.field(a["s"],a["p"],32),1),eq(g,g.field(a["s"],a["p"],72),1),fields_zero(g,a["s"],a["p"],[56,80])),a)
a=g.guard(okcall(g,"valid",a["s"],a["parent"]),a);a["pd"]=g.call("tensor_dtype",a["s"],a["parent"])
a=g.guard(g.and_(real(g,a["pd"]),okcall(g,name("shape_equal"),a["s"],a["node"],a["parent"])),a)
g.branch(eq(g,a["kind"],64162),"cast",a,"same",a)
b=g.blk("cast",a);retbool(g,g.and_(g.cmp("ne",b["dtype"],b["pd"]),fields_zero(g,b["s"],b["p"],[176,280,288,296,328])))
b=g.blk("same",a);b=g.guard(g.cmp("eq",b["dtype"],b["pd"]),b)
g.branch(g.or_(eq(g,b["kind"],6),eq(g,b["kind"],17)),"no_saved",b,"normalization",b)
c=g.blk("no_saved",b);retbool(g,fields_zero(g,c["s"],c["p"],[176,280,288,296,328]))
c=g.blk("normalization",b);rank=g.call("getw",c["s"],c["p"]);bound=g.val("select",(eq(g,rank,0),g.c(1),rank));axis=g.field(c["s"],c["p"],176)
freed=g.field(c["s"],c["p"],328);saved=g.field(c["s"],c["p"],296);sv=g.or_(g.and_(eq(g,freed,0),nz(g,saved)),g.and_(eq(g,freed,1),eq(g,saved,0)))
retbool(g,g.and_(g.or_(eq(g,c["kind"],20),eq(g,c["kind"],21)),g.cmp("lt",axis,bound),fields_zero(g,c["s"],c["p"],[280,288]),sv));finish(g)
# 1 = supported chain without a cast, 2 = supported mixed-dtype chain.
g=G(name("graph"),[("s","mutbuf"),("node","u64")]);e=dict(g.start);e["seen"]=g.c(0);e["budget"]=g.calc("int.add.checked",e["node"],g.c(1));g.jump("loop",e)
a=g.blk("loop",e);a=g.guard(g.and_(nz(g,a["budget"]),okcall(g,name("local"),a["s"],a["node"])),a)
p=g.call("dptr",a["s"],a["node"]);kind=g.field(a["s"],p,40);found=g.val("select",(eq(g,kind,64162),g.c(1),g.c(0)));a["seen"]=g.calc("bit.or",a["seen"],found)
g.branch(eq(g,kind,0),"done",{"seen":a["seen"]},"parent",a)
b=g.blk("parent",a);p=g.call("dptr",b["s"],b["node"]);b["node"]=g.field(b["s"],p,48);b["budget"]=g.calc("int.sub.checked",b["budget"],g.c(1));g.jump("loop",b)
b=g.blk("done",[("seen","u64")]);g.ret(g.calc("int.add.wrap",b["seen"],g.c(1)));finish(g)
g=G(name("forward"),[("s","mutbuf"),("x","u64")]);e=dict(g.start);e=g.guard(okcall(g,"valid",e["s"],e["x"]),e)
p=g.call("dptr",e["s"],e["x"]);e["dt"]=g.field(e["s"],p,576);e=g.guard(g.and_(real(g,e["dt"]),g.cmp("le",g.call("getw",e["s"],p),g.c(4))),e,bad="unsupported",be={"s":e["s"]})
e=g.guard(okcall(g,"to_view_refresh",e["s"],e["x"]),e);p=g.call("dptr",e["s"],e["x"]);req=g.field(e["s"],p,32);disabled=g.call("getw",e["s"],g.c(4080));e["req"]=g.val("select",(eq(g,disabled,0),req,g.c(0)))
g.branch(eq(g,e["req"],0),"allocate",e,"tracked",e)
a=g.blk("tracked",e);a=g.guard(nz(g,g.call(name("graph"),a["s"],a["x"])),a,bad="unsupported",be={"s":a["s"]});g.jump("allocate",a)
a=g.blk("allocate",e);td=g.calc("bit.xor",a["dt"],g.c(4));a["y"]=g.call(name("allocate"),a["s"],a["x"],td,a["req"],g.c(0));a=g.guard(nz(g,a["y"]),a)
a=g.guard(okcall(g,name("copy_into"),a["s"],a["y"],a["x"],g.c(0)),a)
g.ret(g.call("record",a["s"],a["y"],g.c(64162),a["x"],g.c(0)));finish(g,errors=(("unsupported",5),))



# The original F32 allocator owns a count*4 gradient workspace at 160/256.
# Validate the actual Hold->Storage binding before admitting those reserved words.
g=G(name("workspace_valid"),[("s","mutbuf"),("node","u64")]);e=dict(g.start)
p=g.call("dptr",e["s"],e["node"]);e["dtype"]=g.field(e["s"],p,576);e["requires"]=g.field(e["s"],p,32);e["count"]=g.field(e["s"],p,8);e["work"]=g.field(e["s"],p,160);e["hold"]=g.field(e["s"],p,256)
present=g.and_(eq(g,e["dtype"],0),eq(g,e["requires"],1))
g.branch(present,"owned",e,"empty",e)
a=g.blk("empty",e);retbool(g,g.and_(eq(g,a["work"],0),eq(g,a["hold"],0)))
a=g.blk("owned",e);a["row"]=g.call("so_slot_lookup",a["s"],g.c(6),a["hold"]);a=g.guard(nz(g,a["row"]),a)
hr=g.call("so_uget",a["s"],g.calc("int.add.wrap",a["row"],g.c(24)))
storage=g.call("so_uget",a["s"],g.calc("int.add.wrap",a["row"],g.c(16)));a["storage"]=g.call("so_storage_live",a["s"],storage)
a=g.guard(g.and_(eq(g,hr,1),nz(g,a["storage"]),g.cmp("le",a["count"],g.c(16777216))),a)
offset=g.call("so_uget",a["s"],g.calc("int.add.wrap",a["storage"],g.c(16)))
length=g.call("so_uget",a["s"],g.calc("int.add.wrap",a["storage"],g.c(24)))
refs=g.call("so_uget",a["s"],g.calc("int.add.wrap",a["storage"],g.c(40)))
expected=g.calc("int.add.checked",g.c(9223372036854775808),offset)
retbool(g,g.and_(g.cmp("eq",a["work"],expected),g.cmp("eq",length,g.calc("int.mul.checked",a["count"],g.c(4))),nz(g,refs)));finish(g)
dense=new[name("dense_header")]
a='  nadleaf:bool = bool.and(nclear,nrequires)\n'
b='  cast_workspace:u64 = call(ns,nn) {"function":"normalization_cast_workspace_valid_r46_v1"}\n  cast_workspace_one:u64 = const() {"value":1}\n  cast_workspace_valid:bool = compare.eq(cast_workspace,cast_workspace_one)\n  cast_nadleaf:bool = bool.and(nclear,nrequires)\n  nadleaf:bool = bool.and(cast_nadleaf,cast_workspace_valid)\n'
assert dense.count(a)==1;dense=dense.replace(a,b,1)
a='  allowed:bool = bool.or(cad_allow21,cast_axis_word)\n'
b='  cast_axis_allowed:bool = bool.or(cad_allow21,cast_axis_word)\n  cast_work_offset:u64 = const() {"value":160}\n  cast_hold_offset:u64 = const() {"value":256}\n  cast_work_word:bool = compare.eq(fi,cast_work_offset)\n  cast_hold_word:bool = compare.eq(fi,cast_hold_offset)\n  cast_work_pair:bool = bool.or(cast_work_word,cast_hold_word)\n  allowed:bool = bool.or(cast_axis_allowed,cast_work_pair)\n'
assert dense.count(a)==1;dense=dense.replace(a,b,1);new[name("dense_header")]=dense
derivations[name("workspace_valid")]=dict(donor="scalar_previous_typed_descriptor and alloc",scope="Validate F32's real per-descriptor workspace: exact live Hold->Storage identity, exact pointer and count*4 length; F64/untracked require both words zero. No parent validator changed.")

# Dispatch scans only known public graph links; unrelated legacy graphs never
# enter the new validator. A strict local validation follows before execution.
g=G(name("selected"),[("s","mutbuf"),("node","u64")]);e=dict(g.start);e["budget"]=g.calc("int.add.checked",e["node"],g.c(1));g.jump("loop",e)
a=g.blk("loop",e);end=g.call("getw",a["s"],g.c(8));a=g.guard(g.and_(nz(g,a["budget"]),nz(g,a["node"]),g.cmp("lt",a["node"],end)),a)
p=g.call("dptr",a["s"],a["node"]);rank=g.call("getw",a["s"],p);dt=g.field(a["s"],p,576);live=g.field(a["s"],p,304)
a=g.guard(g.and_(g.cmp("le",rank,g.c(4)),real(g,dt),eq(g,live,1)),a)
p=g.call("dptr",a["s"],a["node"]);a["kind"]=g.field(a["s"],p,40);g.branch(eq(g,a["kind"],64162),"found",{},"kind",a)
b=g.blk("kind",a);known=g.or_(*[eq(g,b["kind"],k)for k in(6,10,16,17,20,21,44)]);b=g.guard(known,b)
p=g.call("dptr",b["s"],b["node"]);parent=g.field(b["s"],p,48);b["parent"]=parent
b=g.guard(g.and_(nz(g,parent),g.cmp("lt",parent,b["node"])),b)
n={k:b[k]for k in e};n["node"]=b["parent"];n["budget"]=g.calc("int.sub.checked",b["budget"],g.c(1));g.jump("loop",n)
g.blk("found",[]);g.ret(g.c(1));finish(g)
g=G(name("admit"),[("s","mutbuf"),("node","u64")]);e=dict(g.start);e=g.guard(eq(g,g.call(name("selected"),e["s"],e["node"]),1),e);g.ret(g.call(name("graph"),e["s"],e["node"]));finish(g)


# Adapt only the destination routing of complete existing F32 kernels.
# Each extra output argument is threaded through every original basic block;
# all arithmetic instructions and existing reduction helpers are unchanged.
def with_output(raw,newname,oldname,group=False):
 t=raw.replace("fn "+oldname+"(","fn "+newname+"(",1)
 lines=t.splitlines();h=lines[0];entry=re.search(r" entry\((\w+)\)$",h)[1]
 formal="cast_output_"+entry
 lines[0]=h.replace(") -> (u64)",","+formal+":u64) -> (u64)",1)
 result=[];extra=None
 for i,line in enumerate(lines):
  if i==0:result.append(line);continue
  m=re.match(r"block (\w+)\((.*)\)$",line)
  if m:
   extra="cast_output_"+m[1];line="block "+m[1]+"("+m[2]+(","if m[2]else"")+extra+":u64)"
  elif line.startswith("  branch ")or line.startswith("  jump "):
   line=re.sub(r"(\w+)\(([^()]*)\)",lambda m:m[1]+"("+m[2]+(","if m[2]else"")+extra+")",line)
  elif '"function":"gadd"'in line:
   m=re.fullmatch(r'  (\w+):u64 = call\(([^()]*)\) \{"function":"gadd"\}',line);assert m
   aa=m[2].split(",");assert len(aa)==4
   line="  "+m[1]+':u64 = call('+",".join([aa[0],extra,aa[2],aa[3]])+') {"function":"'+name("f32_store")+'"}'
  elif '"function":"back_softmax_group"'in line:
   line=line.replace(') {"function":"back_softmax_group"}',','+extra+') {"function":"'+name("f32_group")+'"}')
  result.append(line)
 return "\n".join(result)+"\n"
g=G(name("f32_store"),[("s","mutbuf"),("y","u64"),("i","u64"),("word","u64")]);e=dict(g.start);at=g.call("taddr",e["s"],e["y"],e["i"]);g.call("put4",e["s"],at,e["word"]);g.ret(g.c(1));finish(g,bad=False)
for source,dest in(("back_softmax_group","f32_group"),("back_softmax","f32_apply")):
 raw=body(source);t=with_output(raw,name(dest),source);add(name(dest),t,dict(donor=source,before=pin(raw.encode()),routing="One explicit gradient-result node threaded through every block; gadd -> typed native result store. All numerical instructions and all reduction callees remain exact."))
g=G(name("f32_backward"),[("s","mutbuf"),("y","u64"),("gradient","u64")]);e=dict(g.start)
e["result"]=g.call(name("allocate"),e["s"],e["y"],g.c(0),g.c(0),g.c(1));e=g.guard(nz(g,e["result"]),e)
e["contiguous"]=g.call(name("copy"),e["s"],e["y"],e["gradient"],g.c(0));e=g.guard(nz(g,e["contiguous"]),e)
e["p"]=g.call("dptr",e["s"],e["y"]);e["prior"]=g.field(e["s"],e["p"],160);e=g.guard(okcall(g,name("workspace_valid"),e["s"],e["y"]),e,bad="corrupt",be={"s":e["s"]})
gp=g.call("dptr",e["s"],e["contiguous"]);data=g.field(e["s"],gp,16);g.set(e["s"],e["p"],160,data)
e["result_ok"]=g.call(name("f32_apply"),e["s"],e["y"],e["result"]);g.set(e["s"],e["p"],160,e["prior"])
e=g.guard(eq(g,e["result_ok"],1),e);g.ret(e["result"]);finish(g,errors=(("corrupt",9),))
# Exact native dtype-aware gradient accumulation, including retained replacement.
raw=body("f64ad_assign");t=raw.replace("fn f64ad_assign(","fn "+name("assign")+"(",1)
a='  v63:bool = compare.ne(v61,v62)\n'
b='  cast_zero_dtype:u64 = const() {"value":0}\n  cast_not_zero:bool = compare.ne(v61,cast_zero_dtype)\n  cast_not_double:bool = compare.ne(v61,v62)\n  v63:bool = bool.and(cast_not_zero,cast_not_double)\n'
assert t.count(a)==1;t=t.replace(a,b,1);add(name("assign"),t,dict(donor="f64ad_assign",before=pin(raw.encode()),changes="Admit F32 alongside F64; keep all original target, shape/dtype, cycle, gradient UID and native-reference lifetime checks."))
g=G(name("add_word"),[("dtype","u64"),("left","u64"),("right","u64")]);e=dict(g.start);g.branch(eq(g,e["dtype"],0),"f32",e,"f64",e)
a=g.blk("f32",e);g.ret(g.call("addf",a["left"],a["right"]))
a=g.blk("f64",e);g.ret(g.call("half_addsub_f64",a["left"],a["right"],g.c(1),g.c(1)));finish(g,bad=False)
g=G(name("add_into"),[("s","mutbuf"),("y","u64"),("a","u64"),("b","u64")]);e=dict(g.start);p=g.call("dptr",e["s"],e["y"]);e["n"]=g.field(e["s"],p,8);e["dtype"]=g.field(e["s"],p,576);e["width"]=g.call("dtype_width",e["dtype"]);e["i"]=g.c(0);g.jump("loop",e)
a=g.blk("loop",e);g.branch(g.cmp("lt",a["i"],a["n"]),"element",a,"done",{})
a=g.blk("element",e);lv=g.call("tget",a["s"],a["a"],a["i"]);rv=g.call("tget",a["s"],a["b"],a["i"]);value=g.call(name("add_word"),a["dtype"],lv,rv);at=g.call("taddr",a["s"],a["y"],a["i"]);g.call("typed_store",a["s"],at,a["width"],value);a["i"]=g.calc("int.add.wrap",a["i"],g.c(1));g.jump("loop",a)
g.blk("done",[]);g.ret(g.c(1));finish(g,bad=False)
g=G(name("capture"),[("s","mutbuf"),("node","u64"),("gradient","u64"),("layout_copy","u64")]);e=dict(g.start);p=g.call("dptr",e["s"],e["node"]);e["kind"]=g.field(e["s"],p,40)
wanted=g.or_(eq(g,e["kind"],0),okcall(g,"retained_enabled",e["s"],e["node"]));g.branch(wanted,"capture",e,"done",{})
a=g.blk("capture",e);a["prior"]=g.call("gradient_binding",a["s"],a["node"]);g.branch(eq(g,a["prior"],0),"first",a,"existing",a)
b=g.blk("first",a);b["prepared"]=g.call(name("copy"),b["s"],b["node"],b["gradient"],g.c(0));b=g.guard(nz(g,b["prepared"]),b)
# AccumulateGrad materializes a non-contiguous incoming permutation into the
# contiguous leaf layout; its native initial copy increments the gradient version.
g.branch(g.and_(eq(g,b["kind"],0),eq(g,b["layout_copy"],1)),"first_layout",b,"first_assign",b)
c=g.blk("first_layout",b);c=g.guard(okcall(g,"bump_version",c["s"],c["prepared"]),c);g.jump("first_assign",c)
c=g.blk("first_assign",b);g.ret(g.call(name("assign"),c["s"],c["node"],c["prepared"]))
b=g.blk("existing",a);g.branch(eq(g,b["kind"],0),"leaf",b,"retained",b)
c=g.blk("leaf",b);c=g.guard(okcall(g,"version_can_bump",c["s"],c["prior"],g.c(1)),c);c=g.guard(okcall(g,name("add_into"),c["s"],c["prior"],c["prior"],c["gradient"]),c);g.ret(g.call("bump_version",c["s"],c["prior"]))
c=g.blk("retained",b);dt=g.call("tensor_dtype",c["s"],c["node"]);c["prepared"]=g.call(name("allocate"),c["s"],c["node"],dt,g.c(0),g.c(1));c=g.guard(nz(g,c["prepared"]),c)
c=g.guard(okcall(g,name("add_into"),c["s"],c["prepared"],c["prior"],c["gradient"]),c);g.ret(g.call(name("assign"),c["s"],c["node"],c["prepared"]))
g.blk("done",[]);g.ret(g.c(1));finish(g)
# Permutation inverse maps the genuine view addresses into its contiguous parent.
g=G(name("view_backward"),[("s","mutbuf"),("node","u64"),("gradient","u64"),("parent","u64")]);e=dict(g.start);dt=g.call("tensor_dtype",e["s"],e["node"]);e["width"]=g.call("dtype_width",dt)
e["y"]=g.call(name("allocate"),e["s"],e["parent"],dt,g.c(0),g.c(1));e=g.guard(nz(g,e["y"]),e);p=g.call("dptr",e["s"],e["parent"]);e["base"]=g.field(e["s"],p,16);e["n"]=g.field(e["s"],p,8);e["i"]=g.c(0);g.jump("loop",e)
a=g.blk("loop",e);g.branch(g.cmp("lt",a["i"],a["n"]),"element",a,"done",{"y":a["y"]})
a=g.blk("element",e);addr=g.call("taddr",a["s"],a["node"],a["i"]);delta=g.calc("int.sub.checked",addr,a["base"]);j=g.calc("int.div.checked",delta,a["width"]);a=g.guard(g.and_(g.cmp("lt",j,a["n"]),eq(g,g.calc("int.rem.checked",delta,a["width"]),0)),a,bad="corrupt",be={"s":a["s"]})
# Recompute the bounded logical index after the guard because block SSA values are local.
addr=g.call("taddr",a["s"],a["node"],a["i"]);delta=g.calc("int.sub.checked",addr,a["base"]);j=g.calc("int.div.checked",delta,a["width"])
v=g.call("tget",a["s"],a["gradient"],a["i"]);at=g.call("taddr",a["s"],a["y"],j);g.call("typed_store",a["s"],at,a["width"],v);a["i"]=g.calc("int.add.wrap",a["i"],g.c(1));g.jump("loop",a)
a=g.blk("done",[("y","u64")]);g.ret(a["y"]);finish(g,errors=(("corrupt",9),))
g=G(name("step"),[("s","mutbuf"),("node","u64"),("gradient","u64"),("parent","u64"),("kind","u64")]);e=dict(g.start)
isnorm=g.or_(eq(g,e["kind"],20),eq(g,e["kind"],21));g.branch(isnorm,"normalization",e,"view_select",e)
a=g.blk("normalization",e);dt=g.call("tensor_dtype",a["s"],a["node"]);g.branch(eq(g,dt,0),"f32",a,"f64",a)
b=g.blk("f32",a);g.ret(g.call(name("f32_backward"),b["s"],b["node"],b["gradient"]))
b=g.blk("f64",a);b["result"]=g.call("f64norm_backward_r46_v1",b["s"],b["node"],b["gradient"]);b=g.guard(nz(g,b["result"]),b)
rp=g.call("dptr",b["s"],b["result"]);g.set(b["s"],rp,200,g.c(0));g.ret(b["result"])
a=g.blk("view_select",e);isview=g.or_(*[eq(g,a["kind"],k)for k in(10,16,44)]);g.branch(isview,"view",a,"copy",a)
b=g.blk("view",a);g.ret(g.call(name("view_backward"),b["s"],b["node"],b["gradient"],b["parent"]))
b=g.blk("copy",a);neg=g.val("select",(eq(g,b["kind"],6),g.c(1),g.c(0)));g.ret(g.call(name("copy"),b["s"],b["parent"],b["gradient"],neg));finish(g)
# Seed, node and retained data are native typed tensors; no numerical client path.
g=G(name("seed"),[("s","mutbuf"),("node","u64"),("seed","u64")]);e=dict(g.start)
g.branch(eq(g,e["seed"],0),"implicit",e,"explicit",e)
a=g.blk("explicit",e);a=g.guard(okcall(g,"valid",a["s"],a["seed"]),a)
a=g.guard(okcall(g,"gradient_shape_matches",a["s"],a["node"],a["seed"]),a,bad="shape",be={"s":a["s"]})
p=g.call("dptr",a["s"],a["seed"]);a=g.guard(fields_zero(g,a["s"],p,[32,40]),a,bad="shape",be={"s":a["s"]});g.ret(g.call(name("copy"),a["s"],a["node"],a["seed"],g.c(0)))
a=g.blk("implicit",e);p=g.call("dptr",a["s"],a["node"]);a=g.guard(eq(g,g.field(a["s"],p,8),1),a,bad="shape",be={"s":a["s"]});dt=g.call("tensor_dtype",a["s"],a["node"]);a["dtype"]=dt;a["y"]=g.call(name("allocate"),a["s"],a["node"],dt,g.c(0),g.c(1));a=g.guard(nz(g,a["y"]),a)
one=g.val("select",(eq(g,a["dtype"],0),g.c(1065353216),g.c(4607182418800017408)));at=g.call("taddr",a["s"],a["y"],g.c(0));g.call("typed_store",a["s"],at,g.call("dtype_width",a["dtype"]),one);g.ret(a["y"]);finish(g,errors=(("shape",2),))
# Every step captures retained gradients before its Saved/version check, as the
# existing partial engines do, so failures preserve the real executed prefix.
g=G(name("backward"),[("s","mutbuf"),("node","u64"),("seed","u64"),("retain","u64"),("report","u64")]);e=dict(g.start)
e=g.guard(g.cmp("le",e["retain"],g.c(1)),e,bad="flag",be={"s":e["s"]})
e=g.guard(eq(g,g.call(name("graph"),e["s"],e["node"]),2),e,bad="unsupported",be={"s":e["s"]})
e["gradient"]=g.call(name("seed"),e["s"],e["node"],e["seed"]);e.pop("seed");e=g.guard(nz(g,e["gradient"]),e);e["budget"]=g.calc("int.add.checked",e["node"],g.c(1));e["layout_copy"]=g.c(0);g.jump("loop",e)
a=g.blk("loop",e);a=g.guard(nz(g,a["budget"]),a,bad="unsupported",be={"s":a["s"]});p=g.call("dptr",a["s"],a["node"]);a["kind"]=g.field(a["s"],p,40)
g.set(a["s"],a["report"],16,a["kind"]);a=g.guard(okcall(g,name("capture"),a["s"],a["node"],a["gradient"],a["layout_copy"]),a)
g.branch(eq(g,a["kind"],0),"leaf",a,"nonleaf",a)
b=g.blk("leaf",a);oldcount=g.field(b["s"],b["report"],8);g.set(b["s"],b["report"],8,g.calc("int.add.wrap",oldcount,g.c(1)));g.ret(g.c(1))
b=g.blk("nonleaf",a);isnorm=g.or_(eq(g,b["kind"],20),eq(g,b["kind"],21));g.branch(isnorm,"saved",b,"propagate",b)
c=g.blk("saved",b);p=g.call("dptr",c["s"],c["node"]);g.call("putw",c["s"],g.c(4016),c["node"]);c=g.guard(eq(g,g.field(c["s"],p,328),0),c,bad="freed",be={"s":c["s"]});p=g.call("dptr",c["s"],c["node"]);token=g.field(c["s"],p,296);c=g.guard(okcall(g,"graph_saved_check",c["s"],token),c);g.jump("propagate",c)
c=g.blk("propagate",b);p=g.call("dptr",c["s"],c["node"]);c["parent"]=g.field(c["s"],p,48);c["next_gradient"]=g.call(name("step"),c["s"],c["node"],c["gradient"],c["parent"],c["kind"]);c=g.guard(nz(g,c["next_gradient"]),c)
g.branch(eq(g,c["retain"],0),"release_select",c,"next",c)
d=g.blk("release_select",c);isnorm=g.or_(eq(g,d["kind"],20),eq(g,d["kind"],21));g.branch(isnorm,"release",d,"next",d)
d=g.blk("release",c);d=g.guard(okcall(g,"release_backward_saved",d["s"],d["node"]),d);g.jump("next",d)
d=g.blk("next",c);count=g.field(d["s"],d["report"],0);g.set(d["s"],d["report"],0,g.calc("int.add.wrap",count,g.c(1)))
n={k:d[k]for k in e};n["node"]=d["parent"];n["gradient"]=d["next_gradient"];n["budget"]=g.calc("int.sub.checked",d["budget"],g.c(1))
permuted=g.or_(*[eq(g,d["kind"],k)for k in(10,16,44)]);strided=eq(g,g.call("is_contiguous",d["s"],d["node"]),0)
n["layout_copy"]=g.val("select",(g.and_(permuted,strided),g.c(1),g.c(0)))
g.jump("loop",n);finish(g,errors=(("flag",4),("unsupported",5),("freed",5)))
# The original partial executor's exact cleanup/payload machinery is retained.
raw=body("f64partial_dag_command_execute_r46_v1")
t=raw.replace("fn f64partial_dag_command_execute_r46_v1(","fn "+name("command_execute")+"(",1).replace('"function":"f64partial_dag_backward_r46_v1"','"function":"'+name("backward")+'"')
for a,b in [('"value":728','"value":32'),('"value":704','"value":0'),('"value":712','"value":8'),('"value":720','"value":16')]:assert a in t;t=t.replace(a,b)
add(name("command_execute"),t,dict(donor="f64partial_dag_command_execute_r46_v1",before=pin(raw.encode()),changes="Table width 728->32 and three counter offsets704/712/720->0/8/16; native backward implementation replaced; all original owner disposal, status classification, Saved source and 32-byte payload behavior unchanged."))
g=G(name("maybe_partial"),[("s","mutbuf"),("o","mutbuf"),("at","u64"),("handle","u64"),("seedhandle","u64"),("retain","u64"),("count","u64")]);e=dict(g.start)
e["node"]=g.call("rankn_previous_public_node",e["s"],e["handle"]);e=g.guard(nz(g,e["node"]),e)
selected=eq(g,g.call(name("selected"),e["s"],e["node"]),1);g.branch(selected,"seed_select",e,"previous",e)
a=g.blk("previous",e);g.ret(g.c(18446744073709551615))
a=g.blk("seed_select",e);g.branch(eq(g,a["seedhandle"],0),"implicit",a,"explicit",a)
b=g.blk("implicit",a);g.ret(g.call(name("command_execute"),b["s"],b["o"],b["at"],b["node"],g.c(0),b["retain"]))
b=g.blk("explicit",a);b["seed"]=g.call("rankn_previous_public_node",b["s"],b["seedhandle"]);b=g.guard(nz(g,b["seed"]),b);g.ret(g.call(name("command_execute"),b["s"],b["o"],b["at"],b["node"],b["seed"],b["retain"]));finish(g)


g=G(name("direct"),[("s","mutbuf"),("node","u64"),("seedhandle","u64"),("retain","u64")]);e=dict(g.start);e["begin"]=g.call("getw",e["s"],g.c(8));e["table"]=g.call("alloc",e["s"],g.c(32));e["hold"]=g.call("getw",e["s"],g.c(80));e=g.guard(nz(g,e["table"]),e)
for off in(0,8,16):g.set(e["s"],e["table"],off,g.c(0))
g.branch(eq(g,e["seedhandle"],0),"implicit",e,"explicit",e)
a=g.blk("implicit",e);a["seed"]=g.c(0);g.jump("execute",a)
a=g.blk("explicit",e);a["seed"]=g.call("rankn_previous_public_node",a["s"],a["seedhandle"]);a=g.guard(nz(g,a["seed"]),a);g.jump("execute",a)
a=g.blk("execute",[(k,"mutbuf"if k=="s"else"u64")for k in list(e)+["seed"]]);a["ok"]=g.call(name("backward"),a["s"],a["node"],a["seed"],a["retain"],a["table"]);a["status"]=g.call("getw",a["s"],g.c(0));a["failure"]=g.call("getw",a["s"],g.c(4016))
g.call("putw",a["s"],g.c(0),g.c(0));a=g.guard(okcall(g,"f64partial_dispose_r46_v1",a["s"],a["hold"],g.c(0)),a);a=g.guard(okcall(g,"finish_command",a["s"],a["begin"]),a)
g.call("putw",a["s"],g.c(4016),a["failure"]);g.call("putw",a["s"],g.c(0),a["status"]);g.ret(a["ok"]);finish(g)
# Old paths, complete bodies and ABIs remain exact behind narrow new dispatches.
a='fn unary(si:mutbuf,oi:u64,xi:u64) -> (u64) effects(read,write,trap) entry(inplace_route)\n'
b='''fn unary(cast_unary_s:mutbuf,cast_unary_op:u64,cast_unary_x:u64) -> (u64) effects(read,write,trap) entry(cast_entry)
block cast_entry(cast_unary_s:mutbuf,cast_unary_op:u64,cast_unary_x:u64)
  cast_unary_tag:u64 = const() {"value":64162}
  cast_unary_selected:bool = compare.eq(cast_unary_op,cast_unary_tag)
  branch cast_unary_selected cast_execute(cast_unary_s,cast_unary_x) inplace_route(cast_unary_s,cast_unary_op,cast_unary_x)
block cast_execute(cast_execute_s:mutbuf,cast_execute_x:u64)
  cast_execute_result:u64 = call(cast_execute_s,cast_execute_x) {"function":"normalization_cast_forward_r46_v1"}
  ret(cast_execute_result)
'''
edit("unary",a,b)
a='  branch r26 allocate(graph_s,graph_op,graph_x,graph_axis,graph_p,graph_rank,graph_requires) collect(graph_s,graph_op,graph_x,graph_axis,graph_p,graph_rank,graph_requires)\n'
b='''  branch r26 allocate(graph_s,graph_op,graph_x,graph_axis,graph_p,graph_rank,graph_requires) cast_collect(graph_s,graph_op,graph_x,graph_axis,graph_p,graph_rank,graph_requires)
block cast_collect(cast_collect_s:mutbuf,cast_collect_op:u64,cast_collect_x:u64,cast_collect_axis:u64,cast_collect_p:u64,cast_collect_rank:u64,cast_collect_requires:u64)
  cast_collect_state:u64 = call(cast_collect_s,cast_collect_x) {"function":"normalization_cast_admit_r46_v1"}
  cast_collect_two:u64 = const() {"value":2}
  cast_collect_mixed:bool = compare.eq(cast_collect_state,cast_collect_two)
  branch cast_collect_mixed allocate(cast_collect_s,cast_collect_op,cast_collect_x,cast_collect_axis,cast_collect_p,cast_collect_rank,cast_collect_requires) collect(cast_collect_s,cast_collect_op,cast_collect_x,cast_collect_axis,cast_collect_p,cast_collect_rank,cast_collect_requires)
'''
edit("f64norm_forward_r46_v1",a,b)
edit("partial_command",'"function":"f64partial_dag_command_r46_v1"','"function":"normalization_cast_partial_r46_v1"')
a='  branch a3 cad_select(start_s,start_handle,start_seedhandle,start_retain,a1) zero()\n'
b='''  branch a3 cast_backward_select(start_s,start_handle,start_seedhandle,start_retain,a1) zero()
block cast_backward_select(cast_bs:mutbuf,cast_bh:u64,cast_bg:u64,cast_br:u64,cast_bn:u64)
  cast_bstate:u64 = call(cast_bs,cast_bn) {"function":"normalization_cast_graph_r46_v1"}
  cast_btwo:u64 = const() {"value":2}
  cast_bselected:bool = compare.eq(cast_bstate,cast_btwo)
  branch cast_bselected cast_backward_execute(cast_bs,cast_bn,cast_bg,cast_br) cad_select(cast_bs,cast_bh,cast_bg,cast_br,cast_bn)
block cast_backward_execute(cast_bxs:mutbuf,cast_bxn:u64,cast_bxg:u64,cast_bxr:u64)
  cast_bresult:u64 = call(cast_bxs,cast_bxn,cast_bxg,cast_bxr) {"function":"normalization_cast_direct_r46_v1"}
  ret(cast_bresult)
'''
edit("backward_command",a,b)
a='''  gcl_class12:u64 = select(gcl_norm_selected,gcl_norm_class,gcl_class11)
  gcl_prov9:u64 = select(gcl_norm_selected,gcl_kind,gcl_prov8)
'''
b='''  gcl_cast_previous_class:u64 = select(gcl_norm_selected,gcl_norm_class,gcl_class11)
  gcl_cast_previous_prov:u64 = select(gcl_norm_selected,gcl_kind,gcl_prov8)
  gcl_cast_kind:u64 = const() {"value":64162}
  gcl_cast_class:u64 = const() {"value":25}
  gcl_cast_operation:bool = compare.eq(gcl_kind,gcl_cast_kind)
  gcl_cast_selected:bool = bool.and(gcl_norm_inline_f32,gcl_cast_operation)
  gcl_class12:u64 = select(gcl_cast_selected,gcl_cast_class,gcl_cast_previous_class)
  gcl_prov9:u64 = select(gcl_cast_selected,gcl_cast_kind,gcl_cast_previous_prov)
'''
edit("publicinspect_typed_body_v1",a,b)


g=G(name("maybe_direct"),[("s","mutbuf"),("node","u64"),("seedhandle","u64"),("retain","u64")]);e=dict(g.start)
g.branch(eq(g,g.call(name("selected"),e["s"],e["node"]),1),"selected",e,"previous",{})
a=g.blk("selected",e);g.ret(g.call(name("direct"),a["s"],a["node"],a["seedhandle"],a["retain"]))
g.blk("previous",[]);g.ret(g.c(2));finish(g,bad=False)
a='  branch a3 cad_select(start_s,start_handle,start_seedhandle,start_retain,a1) zero()\n'
b='''  branch a3 cast_backward_select(start_s,start_handle,start_seedhandle,start_retain,a1) zero()
block cast_backward_select(cast_bs:mutbuf,cast_bh:u64,cast_bg:u64,cast_br:u64,cast_bn:u64)
  cast_bresult:u64 = call(cast_bs,cast_bn,cast_bg,cast_br) {"function":"normalization_cast_maybe_direct_r46_v1"}
  cast_btwo:u64 = const() {"value":2}
  cast_bfallback:bool = compare.eq(cast_bresult,cast_btwo)
  branch cast_bfallback cad_select(cast_bs,cast_bh,cast_bg,cast_br,cast_bn) cast_backward_return(cast_bresult)
block cast_backward_return(cast_done:u64)
  ret(cast_done)
'''
assert body("backward_command").count(a)==1;patches["backward_command"]=body("backward_command").replace(a,b,1)
g=G("partial_command",[("s","mutbuf"),("o","mutbuf"),("at","u64"),("handle","u64"),("seedhandle","u64"),("retain","u64"),("count","u64")]);e=dict(g.start)
e["result"]=g.call(name("maybe_partial"),*[e[k]for k in("s","o","at","handle","seedhandle","retain","count")])
g.branch(eq(g,e["result"],18446744073709551615),"previous",e,"done",{"result":e["result"]})
a=g.blk("previous",e);g.ret(g.call("f64partial_dag_command_r46_v1",*[a[k]for k in("s","o","at","handle","seedhandle","retain","count")]))
a=g.blk("done",[("result","u64")]);g.ret(a["result"]);patches["partial_command"]=g.finish(bad=False)
# These 39 state-word aliases are exact whole-body copies of getw; only new
# functions rebind them, preserving all original donor functions and modules.
getw_tail=old["getw"].split(b"\n",1)[1]
aliases={n for n,b in old.items()if b.split(b"\n",1)[1]==getw_tail}
assert "getw"in aliases and "r43_local_getw_scan3920v1_21"in aliases
for n,t in list(new.items()):
 new[n]=re.sub(r'"function":"([^"]+)"',lambda m:'"function":"'+("getw"if m[1]in aliases else m[1])+'"',t)
derivations["getw_exact_alias_rebinding"]=dict(aliases=sorted(aliases),whole_body_equal=True,scope="Only added functions; no existing helper or caller changed.")


# Validate the native negation's preserved dense permutation layout.
g=G(name("layout_valid"),[("s","mutbuf"),("node","u64")]);e=dict(g.start);e["p"]=g.call("dptr",e["s"],e["node"]);e["rank"]=g.call("getw",e["s"],e["p"])
e=g.guard(g.and_(g.cmp("le",e["rank"],g.c(4)),okcall(g,"is_dense",e["s"],e["node"])),e);e["i"]=g.c(0);g.jump("dimensions",e)
a=g.blk("dimensions",e);g.branch(g.cmp("lt",a["i"],a["rank"]),"dimension",a,"layout",a)
a=g.blk("dimension",e);off=g.calc("int.add.wrap",g.c(96),g.calc("int.mul.wrap",a["i"],g.c(8)));dim=g.call("getw",a["s"],g.calc("int.add.wrap",a["p"],off));a=g.guard(g.cmp("le",dim,g.c(262144)),a)
a["i"]=g.calc("int.add.wrap",a["i"],g.c(1));g.jump("dimensions",a)
a=g.blk("layout",e);g.branch(okcall(g,"is_contiguous",a["s"],a["node"]),"good",{},"negative",a)
a=g.blk("negative",e);kind=g.field(a["s"],a["p"],40);a["parent"]=g.field(a["s"],a["p"],48)
a=g.guard(g.and_(eq(g,kind,6),nz(g,a["parent"]),g.cmp("lt",a["parent"],a["node"])),a)
a=g.guard(g.and_(okcall(g,"valid",a["s"],a["parent"]),okcall(g,name("shape_equal"),a["s"],a["node"],a["parent"])),a)
a["q"]=g.call("dptr",a["s"],a["parent"]);a["i"]=g.c(0);g.jump("strides",a)
b=g.blk("strides",a);g.branch(g.cmp("lt",b["i"],b["rank"]),"stride",b,"good",{})
b=g.blk("stride",a);off=g.calc("int.add.wrap",g.c(128),g.calc("int.mul.wrap",b["i"],g.c(8)))
lv=g.call("getw",b["s"],g.calc("int.add.wrap",b["p"],off));rv=g.call("getw",b["s"],g.calc("int.add.wrap",b["q"],off));b=g.guard(g.cmp("eq",lv,rv),b)
b["i"]=g.calc("int.add.wrap",b["i"],g.c(1));g.jump("strides",b)
g.blk("good",[]);g.ret(g.c(1));finish(g)
dense=new[name("dense_header")]
a='  branch rvalid contig_start(rs,rp) bad()\n'
b='''  branch rvalid cast_layout_start(rs,rn,rp) bad()
block cast_layout_start(cast_ls:mutbuf,cast_ln:u64,cast_lp:u64)
  cast_contiguous_result:u64 = call(cast_ls,cast_ln) {"function":"is_contiguous"}
  cast_contiguous_one:u64 = const() {"value":1}
  cast_contiguous:bool = compare.eq(cast_contiguous_result,cast_contiguous_one)
  branch cast_contiguous contig_start(cast_ls,cast_lp) cast_neg_layout(cast_ls,cast_ln,cast_lp)
block cast_neg_layout(cast_ns:mutbuf,cast_nn:u64,cast_np:u64)
  cast_layout_result:u64 = call(cast_ns,cast_nn) {"function":"normalization_cast_layout_valid_r46_v1"}
  cast_layout_one:u64 = const() {"value":1}
  cast_layout_ok:bool = compare.eq(cast_layout_result,cast_layout_one)
  branch cast_layout_ok reserved_start(cast_ns,cast_np) bad()
'''
assert dense.count(a)==1;new[name("dense_header")]=dense.replace(a,b,1)
derivations[name("layout_valid")]=dict(scope="Original contiguous layouts plus owned Neg nodes preserving exactly the validated parent dense permutation strides; all rank/dimension/count/Storage/Version bounds remain checked. No existing view validator altered.")
# The Saved query finds only strict new mixed-cast normalization chains.
g=G(name("saved_source_selected"),[("s","mutbuf"),("saved","u64")]);e=dict(g.start);e["end"]=g.call("getw",e["s"],g.c(8))
e=g.guard(g.and_(nz(g,e["saved"]),g.cmp("le",e["end"],g.c(65536))),e);e["node"]=g.c(1);g.jump("scan",e)
a=g.blk("scan",e);g.branch(g.cmp("lt",a["node"],a["end"]),"inspect",a,"zero",{})
a=g.blk("inspect",e);p=g.call("dptr",a["s"],a["node"]);live=g.field(a["s"],p,304);dt=g.field(a["s"],p,576);kind=g.field(a["s"],p,40);token=g.field(a["s"],p,296)
candidate=g.and_(eq(g,live,1),real(g,dt),g.or_(eq(g,kind,20),eq(g,kind,21)),g.cmp("eq",token,a["saved"]))
g.branch(candidate,"selected",a,"next",a)
a=g.blk("selected",e);g.branch(eq(g,g.call(name("selected"),a["s"],a["node"]),1),"validate",a,"next",a)
a=g.blk("validate",e);g.branch(eq(g,g.call(name("graph"),a["s"],a["node"]),2),"found",a,"next",a)
a=g.blk("found",e);g.ret(g.call("dptr",a["s"],a["node"]))
a=g.blk("next",e);a["node"]=g.calc("int.add.wrap",a["node"],g.c(1));g.jump("scan",a);finish(g)
# Strict mixed-cast lookup preserves the complete original Saved fallback.
g=G(name("saved_source"),[("s","mutbuf"),("saved","u64")]);e=dict(g.start);e["selected"]=g.call(name("saved_source_selected"),e["s"],e["saved"])
g.branch(nz(g,e["selected"]),"selected",{"value":e["selected"]},"previous",{"s":e["s"],"saved":e["saved"]})
a=g.blk("selected",[("value","u64")]);g.ret(a["value"])
a=g.blk("previous",[("s","mutbuf"),("saved","u64")]);g.ret(g.call("f64partial_saved_failure_source_r46_v1",a["s"],a["saved"]));finish(g,bad=False)
derivations[name("saved_source")]=dict(scope="Strict mixed-cast selection followed by the complete original Saved lookup, unchanged ABI and original whole fallback body.",original="f64partial_saved_failure_source_r46_v1",original_owner=ownership["f64partial_saved_failure_source_r46_v1"])
edit("runtime_saved_failure_command_v1",'"function":"f64partial_saved_failure_source_r46_v1"','"function":"normalization_cast_saved_source_r46_v1"')
a='  branch named capacity(ko,ks,kat,kop,kp,kr,ke,kc,tag) empty(ko,ks,kat,kop)\n'
b='''  branch named capacity(ko,ks,kat,kop,kp,kr,ke,kc,tag) cast_f32_normalization(ko,ks,kat,kop,kp,kr,ke,kc,kind)
block cast_f32_normalization(cfo:mutbuf,cfs:mutbuf,cfat:u64,cfop:u64,cfp:u64,cfr:u64,cfe:u64,cfc:u64,cfkind:u64)
  cf20:u64 = const() {"value":20}
  cf21:u64 = const() {"value":21}
  cfsoft:bool = compare.eq(cfkind,cf20)
  cflog:bool = compare.eq(cfkind,cf21)
  cfnorm:bool = bool.or(cfsoft,cflog)
  cfsofttag:u64 = const() {"value":276}
  cflogtag:u64 = const() {"value":277}
  cftag:u64 = select(cfsoft,cfsofttag,cflogtag)
  branch cfnorm capacity(cfo,cfs,cfat,cfop,cfp,cfr,cfe,cfc,cftag) empty(cfo,cfs,cfat,cfop)
'''
edit("runtime_saved_failure_command_v1",a,b)

mods1=dict(mods0);client_changes=[]
def replace_ast(rel,qualified,transform):
 text=mods1[rel].decode();tree=ast.parse(text);parts=qualified.split(".");nodes=tree.body
 for part in parts:
  matches=[n for n in nodes if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==part]
  assert len(matches)==1,(rel,qualified)
  node=matches[0];nodes=getattr(node,"body",[])
 lines=text.splitlines(keepends=True);original="".join(lines[node.lineno-1:node.end_lineno]);changed=transform(original);assert original!=changed and text.count(original)==1
 final=text.replace(original,changed,1);assert final.replace(changed,original,1)==text
 mods1[rel]=final.encode();client_changes.append(dict(module=rel,node=qualified,before=put("client-functions/"+qualified+".before.py",original.encode()),after=put("client-functions/"+qualified+".after.py",changed.encode()),whole_inverse=True))
def functional(t):
 a='    if dtype is not None and dtype is not float32 and not (dtype is float64 and tensor.dtype is float64):\n'
 b='    if dtype is not None and dtype not in (float32, float64):\n'
 assert t.count(a)==1;t=t.replace(a,b,1)
 a='        if metadata.dtype is float64 and dtype is float32:\n            raise NotImplementedError("native normalization dtype conversion is not yet supported")\n'
 assert t.count(a)==1;t=t.replace(a,"",1)
 a='        if operation == 65563:\n'
 b='''        if dtype is not None and dtype is not metadata.dtype:
            # Tensor values and their derivatives remain entirely in HIA.
            # Softmin negates the original dtype before its conversion.
            temporaries = []
            try:
                if not is_grad_enabled() and metadata.requires_grad:
                    detached = tensor.detach()
                    temporaries.append(detached)
                    handle = session._handle(detached)
                if operation == 65563:
                    negative = session._wrap(session.native.command(3, 6, handle))
                    temporaries.append(negative)
                    handle = session._handle(negative)
                converted = session._wrap(session.native.command(3, 64162, handle))
                temporaries.append(converted)
                result = session._wrap(session.native.command(
                    21, 20 if operation == 65563 else operation,
                    session._handle(converted), dimension))
                result._native_normalization_cast_backward = True
                return result
            finally:
                for temporary in reversed(temporaries):
                    temporary.release()
        if operation == 65563:
'''
 assert t.count(a)==1;return t.replace(a,b,1)
replace_ast("heptatorch/_functional.py","_normalization_f32",functional)
def backward(t):
 a='            partial = (original_partial or getattr(self, "_native_selfmul_partial_backward", False)\n'
 b='            partial = (original_partial or getattr(self, "_native_selfmul_partial_backward", False)\n                       or getattr(self, "_native_normalization_cast_backward", False)\n'
 assert t.count(a)==1;t=t.replace(a,b,1)
 a='        if semantic_error == 5 and self.dtype is float64:\n'
 b='        if semantic_error == 5 and (self.dtype is float64 or getattr(self, "_native_normalization_cast_backward", False)):\n'
 assert t.count(a)==1;return t.replace(a,b,1)
replace_ast("heptatorch/_tensor.py","Tensor.backward",backward)

def saved_message(t):
 a='''            if self.dtype is not float64:
                raise ProtocolError("invalid native typed Saved failure dtype")
            dtype_name = "DoubleTensor"
'''
 b='''            if self.dtype is float64:
                dtype_name = "DoubleTensor"
            elif (self.dtype is float32 and tag in (276, 277)
                  and getattr(self, "_native_normalization_cast_backward", False)):
                dtype_name = "FloatTensor"
            else:
                raise ProtocolError("invalid native typed Saved failure dtype")
'''
 assert t.count(a)==1;return t.replace(a,b,1)
replace_ast("heptatorch/_tensor.py","Tensor._saved_failure_message",saved_message)
rel="heptatorch/_tensor.py";text=mods1[rel].decode()
a='class LogSoftmaxBackward0(_NativeGradNode):\n    pass\n\n\n';b=a+'class ToCopyBackward0(_NativeGradNode):\n    __slots__ = ()\n\n\n'
assert text.count(a)==1;text=text.replace(a,b,1)
a='    21: LogSoftmaxBackward0,\n';b=a+'    25: ToCopyBackward0,\n'
assert text.count(a)==1;text=text.replace(a,b,1);mods1[rel]=text.encode()
put("client-functions/ToCopyBackward0.new.py",b'class ToCopyBackward0(_NativeGradNode):\n    __slots__ = ()\n')
client_map_before=next(n for n in ast.parse(mods0[rel]).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="_GRAD_NODE_TYPES"for t in n.targets))
client_map_after=next(n for n in ast.parse(mods1[rel]).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="_GRAD_NODE_TYPES"for t in n.targets))
client_changes.append(dict(module=rel,node="_GRAD_NODE_TYPES",before=put("client-functions/grad-node-types.before.py",ast.get_source_segment(mods0[rel].decode(),client_map_before).encode()),after=put("client-functions/grad-node-types.after.py",ast.get_source_segment(mods1[rel].decode(),client_map_after).encode()),whole_inverse=True))

# Explicit slot is part of the complete Tensor declaration; wrappers have no dict.
rel="heptatorch/_tensor.py";text=mods1[rel].decode()
cl=next(n for n in ast.parse(text).body if isinstance(n,ast.ClassDef)and n.name=="Tensor")
slot=next(n for n in cl.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="__slots__"for t in n.targets))
slot_before=ast.get_source_segment(text,slot)
anchor='"_native_reduction_dtype", "__weakref__"'
assert slot_before.count(anchor)==1
slot_after=slot_before.replace(anchor,'"_native_reduction_dtype", "_native_normalization_cast_backward", "__weakref__"',1)
assert text.count(slot_before)==1
mods1[rel]=text.replace(slot_before,slot_after,1).encode()
client_changes.append(dict(module=rel,node="Tensor.__slots__",before=put("client-functions/Tensor.__slots__.before.py",slot_before.encode()),after=put("client-functions/Tensor.__slots__.after.py",slot_after.encode()),whole_inverse=True))

# Complete 14-file inverse is reconstructed, not assumed from selected methods.
reverse_client=dict(mods1)
for change in reversed(client_changes):
 rel=change["module"];af=pathlib.Path(change["after"]["path"]).read_bytes();be=pathlib.Path(change["before"]["path"]).read_bytes()
 assert reverse_client[rel].count(af)==1;reverse_client[rel]=reverse_client[rel].replace(af,be,1)
extra=b'class ToCopyBackward0(_NativeGradNode):\n    __slots__ = ()\n\n\n'
assert reverse_client["heptatorch/_tensor.py"].count(extra)==1
reverse_client["heptatorch/_tensor.py"]=reverse_client["heptatorch/_tensor.py"].replace(extra,b"",1)
assert reverse_client==mods0
for rel,b in mods1.items():compile(b,rel,"exec");put("client14/"+rel,b)
for rel,b in reverse_client.items():put("reverse-client14/"+rel,b)



# Keep the complete owner-validation dependency closure below the release unit.
guard_donors=("complex_ad_binding_count_r46_v1","complex_ad_metadata_valid_r46_v1","complex_ad_reference_counts_r46_v1","complex_ad_retired_token_r46_v1","complex_ad_tensor_row_valid_r46_v1")
guard_names={n:n.replace("complex_ad_","normalization_cast_guard_",1)for n in guard_donors}
for original,rebound in guard_names.items():
 raw=body(original);t=raw.replace("fn "+original+"(","fn "+rebound+"(",1)
 for a,b in guard_names.items():t=t.replace('"function":"'+a+'"','"function":"'+b+'"')
 undo=t.replace("fn "+rebound+"(","fn "+original+"(",1)
 for a,b in guard_names.items():undo=undo.replace('"function":"'+b+'"','"function":"'+a+'"')
 assert undo==raw
 add(rebound,t,dict(donor=original,before=pin(raw.encode()),complete_whole_inverse=True,changes="Only whole-function name and exact five-guard dependency rebinding; no original body or owner moved."))
for n,t in list(new.items()):
 for a,b in guard_names.items():t=t.replace('"function":"'+a+'"','"function":"'+b+'"')
 new[n]=t
# At final native collection a retired cast has zero incoming references.
# Only this exact new kind may enter that terminal state; all original retired
# token/generation/refcount/extent checks remain in the whole donor validator.
n=guard_names["complex_ad_tensor_row_valid_r46_v1"];t=new[n]
a='  v119:bool = compare.ne(v117,v118)\n'
b='''  cast_has_incoming:bool = compare.ne(v117,v118)
  cast_kind_offset:u64 = const() {"value":40}
  cast_kind_at:u64 = int.add.wrap(v86,cast_kind_offset)
  cast_kind_value:u64 = call(v82,cast_kind_at) {"function":"getw"}
  cast_kind_tag:u64 = const() {"value":64162}
  cast_terminal_kind:bool = compare.eq(cast_kind_value,cast_kind_tag)
  v119:bool = bool.or(cast_has_incoming,cast_terminal_kind)
'''
assert t.count(a)==1;new[n]=t.replace(a,b,1)
derivations[n]["terminal_collection"]=dict(before=a,after=b,only_new_kind=64162,all_other_retired_checks_unchanged=True)
# The common F64 history audit admits only the fully checked new mixed-cast
# graph. This also serves the unchanged global Owner audit and unchanged release.
# All old history geometry and binary-DAG checks remain as the exact fallback.
assert ownership["f64history_audit_v1"]==ownership["f64history_release_v1"]
a='block start(s:mutbuf,node:u64)\n'
b='''block start(s:mutbuf,node:u64)
  cast_graph:u64 = call(s,node) {"function":"normalization_cast_graph_r46_v1"}
  cast_mixed:u64 = const() {"value":2}
  cast_selected:bool = compare.eq(cast_graph,cast_mixed)
  branch cast_selected cast_f64_scope(s,node) previous(s,node)
block cast_f64_scope(cfs:mutbuf,cfn:u64)
  cfp:u64 = call(cfs,cfn) {"function":"dptr"}
  cfd_offset:u64 = const() {"value":576}
  cfd_at:u64 = int.add.wrap(cfp,cfd_offset)
  cfd:u64 = call(cfs,cfd_at) {"function":"r43_local_getw_scan3920v1_04"}
  cffour:u64 = const() {"value":4}
  cfdouble:bool = compare.eq(cfd,cffour)
  branch cfdouble cast_f64_accept() previous(cfs,cfn)
block cast_f64_accept()
  cfyes:u64 = const() {"value":1}
  ret(cfyes)
block previous(old_s:mutbuf,old_node:u64)
'''
edit("f64history_audit_v1",a,b)
edit("f64history_audit_v1",'  geometry:u64 = call(s,node) {"function":"f64history_private_geometry_v1"}\n','  geometry:u64 = call(old_s,old_node) {"function":"f64history_private_geometry_v1"}\n')
edit("f64history_audit_v1",'  branch accepted graph(s,node) no()\n','  branch accepted graph(old_s,old_node) no()\n')

# A Saved query distinguishes the independently validated new mixed chain
# from the original local-validator result. Original old-graph validation and
# history classification are retained verbatim for every old path.
g=G(name("saved_valid"),[("s","mutbuf"),("node","u64")]);e=dict(g.start)
g.branch(eq(g,g.call(name("graph"),e["s"],e["node"]),2),"mixed",{},"previous",e)
g.blk("mixed",[]);g.ret(g.c(2))
a=g.blk("previous",e);g.ret(g.call("f64dag_local_valid_v1",a["s"],a["node"]));finish(g,bad=False)
derivations[name("saved_valid")]=dict(scope="Return discriminator 2 only for a complete strict mixed-cast graph; otherwise call the entire unchanged original F64 local validator.",original="f64dag_local_valid_v1",original_owner=ownership["f64dag_local_valid_v1"])
a='''  fv_checked:u64 = call(fvs,fvn) {"function":"f64dag_local_valid_v1"}
  fv_one:u64 = const() {"value":1}
  fv_valid:bool = compare.eq(fv_checked,fv_one)
  branch fv_valid f64_source_history(fvo,fvs,fvat,fvop,fvp,fvr,fve,fvc,fvt,fvn) empty(fvo,fvs,fvat,fvop)
'''
b='''  fv_checked:u64 = call(fvs,fvn) {"function":"normalization_cast_saved_valid_r46_v1"}
  fv_mixed:u64 = const() {"value":2}
  fv_cast:bool = compare.eq(fv_checked,fv_mixed)
  branch fv_cast capacity(fvo,fvs,fvat,fvop,fvp,fvr,fve,fvc,fvt) cast_saved_previous(fvo,fvs,fvat,fvop,fvp,fvr,fve,fvc,fvt,fvn,fv_checked)
block cast_saved_previous(cso:mutbuf,css:mutbuf,csat:u64,csop:u64,csp:u64,csr:u64,cse:u64,csc:u64,cst:u64,csn:u64,cscheck:u64)
  csone:u64 = const() {"value":1}
  csvalid:bool = compare.eq(cscheck,csone)
  branch csvalid f64_source_history(cso,css,csat,csop,csp,csr,cse,csc,cst,csn) empty(cso,css,csat,csop)
'''
edit("runtime_saved_failure_command_v1",a,b)

# Native assembly uses function-wide SSA identifiers, including block parameters.
for ssa_name,ssa_body in {**patches,**new}.items():
 seen_identifiers=set()
 for ssa_line in ssa_body.splitlines():
  if ssa_line.startswith("block "):
   ssa_args=ssa_line.split("(",1)[1].rsplit(")",1)[0]
   ssa_defs=[part.split(":",1)[0]for part in ssa_args.split(",")if part]
  elif " = "in ssa_line and not ssa_line.lstrip().startswith("_"):
   ssa_defs=[ssa_line.strip().split(":",1)[0]]
  else:ssa_defs=[]
  for ssa_id in ssa_defs:
   assert ssa_id not in seen_identifiers,(ssa_name,"duplicate SSA identifier",ssa_id)
   seen_identifiers.add(ssa_id)
# New native CFGs retain explicit reachable original validation blocks.
for check_name,check_body in new.items():
 blocks={};current=None
 for line in check_body.splitlines():
  m=re.match(r"block (\w+)\((.*)\)",line)
  if m:current=m[1];assert current not in blocks;blocks[current]=[];continue
  if current and line.strip().startswith(("jump ","branch ")):blocks[current]+=[m[1]for m in re.finditer(r"(\w+)\(([^)]*)\)",line)]
 seen=set();pending=[re.search(r"entry\((\w+)\)",check_body)[1]]
 while pending:
  block=pending.pop();assert block in blocks,(check_name,block)
  if block not in seen:seen.add(block);pending.extend(blocks[block])
 assert seen==set(blocks),(check_name,"unreachable",sorted(set(blocks)-seen))
# Full source-unit import/export regeneration retains every old owner and body.
for n,t in patches.items():
 assert bm.signature(bm.HEADER.match(old[n]))==bm.signature(bm.HEADER.match(t.encode())),("ABI",n)
 bm.parse_source(b"hia-asm.v1 hepta.hia.program.v8 delta\n"+t.encode())
low_stems=("dense_header","shape_equal","permutation","local","graph","selected","admit","workspace_valid","layout_valid","saved_source_selected")
low_names={name(n)for n in low_stems}|set(guard_names.values());assert low_names<=set(new)
forward_names={name(n)for n in("word","allocate","copy_into","copy","forward")};assert forward_names<=set(new)and not forward_names&low_names
units=("normalization_cast_low_r46_v1","normalization_cast_high_r46_v1","normalization_cast_forward_r46_v1")
new_ownership={n:units[0]if n in low_names else units[2]if n in forward_names else units[1]for n in new}
definitions={**old,**{n:t.encode()for n,t in patches.items()},**{n:t.encode()for n,t in new.items()}}
support={n:b for u,(e,raw,p)in rows.items()if u in bm.SUPPORT for n,b in p["definitions"].items()}
allb={**support,**definitions};gen={};prefixes={};details={}
for n in set(new)|set(patches):
 b=definitions[n];head=b.split(b"\n",1)[0];entry=re.search(rb" entry\((\w+)\)$",head)[1];bl=re.search(rb"(?m)^block "+re.escape(entry)+rb"\(([^\n]*)\)$",b);assert bl and bl[1]==bm.HEADER.match(b)[2],(n,"entry formal names")
 for call in re.finditer(rb' = call\(([^()]*)\) \{"function":"([^"]+)"\}',b):
  target=call[2].decode();assert target in allb,(n,target)
  params=bm.HEADER.match(allb[target])[2];actual=call[1].split(b",")if call[1]else[];expected=params.split(b",")if params else[]
  assert len(actual)==len(expected),(n,target,"arity",len(actual),len(expected))
for u,(entry,raw,parsed)in rows.items():
 if u in bm.SUPPORT:gen[u]=raw;continue
 local={n:definitions[n]for n in parsed["definitions"]};need={x.decode()for b in local.values()for x in bm.CALL.findall(b)}-set(local)
 imports=list(parsed["imports"]);removed=[]
 for n in list(imports):
  if n not in need and len(local)+len(imports)+len(need-set(imports))>256:imports.remove(n);removed.append(n)
 added=sorted(need-set(imports));first=min(raw.index(b)for b in parsed["definitions"].values());pre0=raw[:first];pre=pre0;assert pre0+b"".join(parsed["definitions"].values())==raw
 for n in removed:
  rr=list(re.finditer(rb"(?m)^fn "+re.escape(n.encode())+rb"\([^\n]* external\(\)\n",pre));assert len(rr)==1;pre=pre[:rr[0].start()]+pre[rr[0].end():]
 for n in added:
  h=bm.HEADER.match(allb[n]);pre+=b"fn "+h[1]+b"("+h[2]+b") -> ("+h[3]+b") effects("+h[4]+b") external()\n"
 gen[u]=pre+b"".join(local.values());prefixes[u]=(pre0,pre)
 details[u]=dict(definitions=len(local),imports=len(imports)+len(added),signatures=len(local)+len(imports)+len(added),removed_unused_imports=removed,added_imports=added,changed=gen[u]!=raw,definition_order=list(local))
for u in units:
 local={n:definitions[n]for n in new if new_ownership[n]==u};imports=sorted({x.decode()for b in local.values()for x in bm.CALL.findall(b)}-set(local))
 pre=b"hia-asm.v1 hepta.hia.program.v8 "+u.encode()+b"\nexports("+",".join(local).encode()+b")\n"
 for n in imports:
  h=bm.HEADER.match(allb[n]);pre+=b"fn "+h[1]+b"("+h[2]+b") -> ("+h[3]+b") effects("+h[4]+b") external()\n"
 gen[u]=pre+b"".join(local.values());details[u]=dict(definitions=len(local),imports=len(imports),signatures=len(local)+len(imports),removed_unused_imports=[],added_imports=imports,changed=True,new=True,definition_order=list(local))
put("PROJECTION.json",enc(dict(units=details,new_functions=list(new),changed_functions=list(patches),new_ownership=new_ownership,old_owner_moves=[])))
for u,b in gen.items():bm.parse_source(b,unit=True)
runtime=runtime0
for n,t in patches.items():assert runtime.count(old[n])==1;runtime=runtime.replace(old[n],t.encode(),1)
runtime+=b"".join(t.encode()for t in new.values());pr=bm.parse_source(runtime)
after=dict(before);after["tools/current_runtime/source/runtime.hepta"]=runtime
for u,(entry,raw,parsed)in rows.items():after["tools/current_runtime/source/"+entry["path"]]=gen[u]
for u in units:after["tools/current_runtime/source/units/"+u+".hepta"]=gen[u]
manifest=dict(manifest0);manifest.pop("expected_native_sha256",None);manifest["name"]="normalization_dtype_cast_r46_v1"
manifest["runtime"]={**manifest0["runtime"],"sha256":pin(runtime)["sha256"],**{k:pr[k]for k in("functions","blocks","instructions")}};entries=[]
for entry in manifest0["units"]:
 e=dict(entry);u=e["name"]
 if u=="owners":entries.extend(dict(name=v,path="units/"+v+".hepta",sha256=pin(gen[v])["sha256"])for v in units)
 if gen[u]!=rows[u][1]:e.pop("expected_object_sha256",None)
 e["sha256"]=pin(gen[u])["sha256"];entries.append(e)
manifest["units"]=entries;after["tools/current_runtime/source/manifest.json"]=enc(manifest)
C=O/"candidate"
for rel,b in after.items():put("candidate/"+rel,b)
got,qualified,summary=bm.check_sources(manifest,C/"tools/current_runtime/source",read)
assert got==runtime and summary["functions"]==4195+len(new)and summary["units_planned"]==52 and len(after)==70
external=sum(1 for e,raw,p in qualified for b in p["definitions"].values()for x in bm.CALL.findall(b)if x.decode()in p["imports"])
assert external<=32768 and bm.LIMITS==src["limits"]and len(bm.LIMITS)==14
owners_after={n:e["name"]for e,raw,p in qualified if e["name"]not in bm.SUPPORT for n in p["definitions"]}
assert all(owners_after[n]==u for n,u in ownership.items())and{n:owners_after[n]for n in new}==new_ownership
rev=runtime
for n,t in new.items():assert rev.count(t.encode())==1;rev=rev.replace(t.encode(),b"",1)
for n,t in patches.items():assert rev.count(t.encode())==1;rev=rev.replace(t.encode(),old[n],1)
assert rev==runtime0
reverse=dict(after);reverse["tools/current_runtime/source/runtime.hepta"]=rev;reverse["tools/current_runtime/source/manifest.json"]=before["tools/current_runtime/source/manifest.json"];unitproof={}
for u,(entry,raw,parsed)in rows.items():
 rel="tools/current_runtime/source/"+entry["path"]
 if after[rel]==raw:continue
 pd=bm.parse_source(after[rel],unit=True);defs=dict(pd["definitions"])
 for n,t in patches.items():
  if n in defs:assert defs[n]==t.encode();defs[n]=old[n]
 assert set(defs)==set(parsed["definitions"])
 restored=prefixes[u][0]+b"".join(defs[n]for n in parsed["definitions"]);assert restored==raw;reverse[rel]=restored
 unitproof[u]={**details[u],"before":pin(raw),"after":pin(after[rel]),"prefix_before":put("unit-prefixes/"+u+".before",prefixes[u][0]),"prefix_after":put("unit-prefixes/"+u+".after",prefixes[u][1]),"whole_inverse":True}
for u in units:assert reverse.pop("tools/current_runtime/source/units/"+u+".hepta")==gen[u]
assert reverse==before
for rel,b in reverse.items():put("reverse-parent67/"+rel,b)
fp={n:dict(owner=ownership[n],before=put("functions/before/"+n+".hepta",old[n]),after=put("functions/after/"+n+".hepta",t.encode()),whole_inverse=True)for n,t in patches.items()}
np={n:dict(owner=new_ownership[n],body=put("functions/new/"+n+".hepta",t.encode()))for n,t in new.items()}
put("HELPER_DERIVATIONS.json",enc(derivations))
for path,e in list(watch.items()):read(path,e)
inp=put("ALL_INPUTS.json",enc(watch))
clientproof=put("CLIENT14_PROOF.json",enc(dict(status="PASS_SOURCE_ONLY",complete14_inverse=True,changed_modules=[n for n in mods1 if mods1[n]!=mods0[n]],changes=client_changes,added_class="ToCopyBackward0",reserved_public_code=25,before={n:pin(b)for n,b in mods0.items()},after={n:dict(path=str(O/"client14"/n),**pin(b))for n,b in mods1.items()})))
proof=dict(schema="heptatorch.normalization-dtype-cast.source.r46.v1",status="PASS_SOURCE_ONLY",candidate=str(C),client14=str(O/"client14"),parent=dict(path=str(T/"SOURCE_PROOF.json"),**pin(spraw)),before={n:pin(b)for n,b in before.items()},after={n:pin(b)for n,b in after.items()},client_before={n:pin(b)for n,b in mods0.items()},client_after={n:dict(path=str(O/"client14"/n),**pin(b))for n,b in mods1.items()},client14_proof=clientproof,runtime=dict(path=str(C/"tools/current_runtime/source/runtime.hepta"),**pin(runtime)),manifest=dict(path=str(C/"tools/current_runtime/source/manifest.json"),**pin(after["tools/current_runtime/source/manifest.json"])),functions=summary["functions"],unit_count=52,cold_processes_expected=53,source_files=70,external_calls_before=21866,external_calls_after=external,summary=summary,limits=bm.LIMITS,changed_functions=fp,new_functions=np,unit_derivations=unitproof,all_inputs=inp,complete67_parent_inverse=True,complete14_client_inverse=True,whole_runtime_inverse=True,whole_manifest_inverse=True,whole_function_inverse=True,all4195_parent_functions_accounted=True,all_existing_owners_unchanged=True,all_existing_ABIs_preserved=True,all14limits_unchanged=True,old_owner_moves=[],source6_original_preserved=True,stopped_geometry_task_resumed=False,native_computation_only=True,scope="Functional softmax/log_softmax/softmin F32/F64 dtype conversion, rank0..4. Cross-dtype conversion is a genuine 64162 native graph node. Iterative unary-chain AD through real leaves, dense permutation views, negation, clone, normalization and casts. All original paths retained. Fixed534 cases remain unqualified until execution. No full torch.to or arbitrary mixed-DAG claim.",behavior_qualified=False)
rp=put("SOURCE_PROOF.json",enc(proof));print(json.dumps(dict(status=proof["status"],report=rp,functions=proof["functions"],units=52,cold_processes=53,external_calls=external,changed=list(patches),added=list(new),maximum_signatures=max(x["signatures"]for x in details.values()))),flush=True)
