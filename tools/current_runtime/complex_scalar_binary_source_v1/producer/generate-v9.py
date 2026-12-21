"""Bounded no-AD real Tensor and complex scalar promotion; preserve old real paths."""
from pathlib import Path
import copy,hashlib,json,os,stat,sys,time,types
import re as rx
R=Path('/var/tmp/HeptaTorch-numeric-complex-binary-v1')
B=R/'basis-v1'
OUT=R/'candidate-v9'
SOURCE=B/'candidate/tools/current_runtime/source'
EXPECTED_SOURCE='e09291a55a43f16ae2b3ee6e3a18442c8d3862ded9922267fe41896bcaf4b016'
EXPECTED_MANIFEST='3846566e1010962dc74951e2160e25e8e646232a6d19f0e4ac87b42f8e31a4cd'
def sha(b): return hashlib.sha256(b).hexdigest()
def enc(x): return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1,str(p)
 return dict(dev=str(s.st_dev),ino=str(s.st_ino),mode=stat.S_IMODE(s.st_mode),bytes=s.st_size,mtime_ns=str(s.st_mtime_ns),ctime_ns=str(s.st_ctime_ns),nlink=s.st_nlink)
bound={}
def read(p,expected=None):
 a=physical(p);b=p.read_bytes();assert physical(p)==a
 if expected: assert sha(b)==expected,(str(p),sha(b),expected)
 bound[str(p)]={'physical':a,'bytes':len(b),'sha256':sha(b)};return b
def write(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno());os.fchmod(f.fileno(),mode)
def save(p,x):write(p,enc(x))
started=time.monotonic();assert not OUT.exists()
builder=B/'candidate/tools/current_runtime/build.py'
builder_raw=read(builder,'7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46')
mod=types.ModuleType('exact_builder');mod.__file__=str(builder);exec(compile(builder_raw,str(builder),'exec'),mod.__dict__)
original=read(SOURCE/'runtime.hepta',EXPECTED_SOURCE)
original_manifest=read(SOURCE/'manifest.json',EXPECTED_MANIFEST)
manifest=json.loads(original_manifest);parsed=mod.parse_source(original);F=parsed['definitions']
assert parsed['functions']==3765 and len(manifest['units'])==31 and len(mod.LIMITS)==14
build=json.loads(read(B/'build-original.json','8efaa1787023dc6c3475007b7a68d6318562abb1b9c0fb28bb1db94e4c758313'))
assert build['status']=='PASS_NATIVE_BUILD_ONLY' and build['source_sha256']==EXPECTED_SOURCE and not build['objects_reused'] and build['limits']==mod.LIMITS

class Function:
 def __init__(self,name,params):
  self.name=name;self.params=params;self.lines=[f'fn {name}('+','.join(k+':'+v for k,v in params)+') -> (u64) effects(read,write,trap) entry(start)'];self.counter=0
 def block(self,label,params=None):
  if params is None:params=self.params if label=='start' else []
  names={k:(k if label=='start' else label+'_'+k) for k,v in params}
  self.lines.append('block '+label+'('+','.join(names[k]+':'+v for k,v in params)+')');return names
 def i(self,kind,op,args=(),meta=None):
  self.counter+=1;n='v'+str(self.counter)
  self.lines.append('  '+n+':'+kind+' = '+op+'('+','.join(args)+')'+(' '+json.dumps(meta,separators=(',',':')) if meta else ''));return n
 def c(self,value,kind='u64'):return self.i(kind,'const',(),{'value':value})
 def call(self,name,*args):return self.i('u64','call',args,{'function':name})
 def op(self,op,*args,kind='u64'):return self.i(kind,op,args)
 def eq(self,a,b):return self.op('compare.eq',a,b,kind='bool')
 def ne(self,a,b):return self.op('compare.ne',a,b,kind='bool')
 def le(self,a,b):return self.op('compare.le',a,b,kind='bool')
 def both(self,*conditions):
  x=conditions[0]
  for y in conditions[1:]:x=self.op('bool.and',x,y,kind='bool')
  return x
 def branch(self,cond,yes,ya=(),no='no',na=()):self.lines.append('  branch '+cond+' '+yes+'('+','.join(ya)+') '+no+'('+','.join(na)+')')
 def jump(self,label,args=()):self.lines.append('  jump '+label+'('+','.join(args)+')')
 def ret(self,x):self.lines.append('  ret('+x+')')
 def no(self):self.block('no');self.ret(self.c(0))
 def body(self):return ('\n'.join(self.lines)+'\nend\n').encode()
def rword(f,r,off):return f.call('getr',r,f.c(off))
def field(f,s,p,off,which='getw'):return f.call(which,s,f.op('int.add.wrap',p,f.c(off)))

helpers=[];changes=[];moves=[]
def add(name,unit,body,derivation=None):
 assert name not in F and not any(x['name']==name for x in helpers)
 helpers.append({'name':name,'unit':unit,'body':body.decode(),'sha256':sha(body),'derivation':derivation})
def change(name,body,reason):
 assert name in F and body!=F[name] and not any(x['name']==name for x in changes)
 changes.append({'name':name,'before':F[name].decode(),'after':body.decode(),'before_sha256':sha(F[name]),'after_sha256':sha(body),'reason':reason})



# Component math stays in the existing software-FP object. Width denotes
# component bytes, never the 8/16-byte logical complex element.
name='complex_scalar_lane_v1'
P=[('op','u64'),('width','u64'),('ar','u64'),('ai','u64'),('br','u64'),('bi','u64'),('part','u64')]
f=Function(name,P);p=f.block('start')
f.branch(f.eq(p['width'],f.c(4)),'f_add',[p[x]for x,_ in P],'d_add',[p[x]for x,_ in P])
for tag,suffix,one,mask in [('f','f',1065353216,2147483647),('d','64',4607182418800017408,9223372036854775807)]:
 def values(p):return [p[x]for x,_ in P]
 def put(label):return f.block(tag+'_'+label,P)
 def finish(p,re,im):f.ret(f.i('u64','select',[f.eq(p['part'],f.c(0)),re,im]))
 p=put('add');f.branch(f.eq(p['op'],f.c(1)),tag+'_do_add',values(p),tag+'_sub',values(p))
 p=put('do_add');finish(p,f.call('add'+suffix,p['ar'],p['br']),f.call('add'+suffix,p['ai'],p['bi']))
 p=put('sub');f.branch(f.eq(p['op'],f.c(2)),tag+'_do_sub',values(p),tag+'_mul',values(p))
 p=put('do_sub');finish(p,f.call('sub'+suffix,p['ar'],p['br']),f.call('sub'+suffix,p['ai'],p['bi']))
 p=put('mul');f.branch(f.eq(p['op'],f.c(3)),tag+'_do_mul',values(p),tag+'_div',values(p))
 p=put('do_mul')
 ac=f.call('mul'+suffix,p['ar'],p['br']);bd=f.call('mul'+suffix,p['ai'],p['bi'])
 ad=f.call('mul'+suffix,p['ar'],p['bi']);bc=f.call('mul'+suffix,p['ai'],p['br'])
 finish(p,f.call('sub'+suffix,ac,bd),f.call('add'+suffix,ad,bc))
 p=put('div')
 ac=f.op('bit.and',p['br'],f.c(mask));ad=f.op('bit.and',p['bi'],f.c(mask))
 f.branch(f.op('compare.ge',ac,ad,kind='bool'),tag+'_major_real',values(p),tag+'_major_imag',values(p))
 p=put('major_real')
 ac=f.op('bit.and',p['br'],f.c(mask));ad=f.op('bit.and',p['bi'],f.c(mask))
 f.branch(f.both(f.eq(ac,f.c(0)),f.eq(ad,f.c(0))),tag+'_zero',values(p),tag+'_real_ratio',values(p))
 p=put('zero');finish(p,f.call('div'+suffix,p['ar'],f.c(0)),f.call('div'+suffix,p['ai'],f.c(0)))
 p=put('real_ratio')
 ratio=f.call('div'+suffix,p['bi'],p['br'])
 scale=f.call('div'+suffix,f.c(one),f.call('add'+suffix,p['br'],f.call('mul'+suffix,p['bi'],ratio)))
 re=f.call('mul'+suffix,f.call('add'+suffix,p['ar'],f.call('mul'+suffix,p['ai'],ratio)),scale)
 im=f.call('mul'+suffix,f.call('sub'+suffix,p['ai'],f.call('mul'+suffix,p['ar'],ratio)),scale)
 finish(p,re,im)
 p=put('major_imag')
 ratio=f.call('div'+suffix,p['br'],p['bi'])
 scale=f.call('div'+suffix,f.c(one),f.call('add'+suffix,p['bi'],f.call('mul'+suffix,p['br'],ratio)))
 re=f.call('mul'+suffix,f.call('add'+suffix,f.call('mul'+suffix,p['ar'],ratio),p['ai']),scale)
 im=f.call('mul'+suffix,f.call('sub'+suffix,f.call('mul'+suffix,p['ai'],ratio),p['ar']),scale)
 finish(p,re,im)
add(name,'scan3920v1_05',f.body())



# Address reader preserves every original tget validity, index, Storage-live,
# and full-element extent check. It returns the address only for no-AD complex.
name='complex_element_address_v1'
body=F['tget'].replace(b'fn tget(',('fn '+name+'(').encode(),1)
old=b'  v49:u64 = call(v48) {"function":"dtype_width"}\n'
new=b'''  complex_seven:u64 = const() {"value":7}
  complex_eight:u64 = const() {"value":8}
  complex_first:bool = compare.eq(v48,complex_seven)
  complex_second:bool = compare.eq(v48,complex_eight)
  complex_type:bool = bool.or(complex_first,complex_second)
  complex_requires_offset:u64 = const() {"value":32}
  complex_requires_at:u64 = int.add.wrap(v42,complex_requires_offset)
  complex_requires:u64 = call(v39,complex_requires_at) {"function":"getw"}
  complex_zero:u64 = const() {"value":0}
  complex_no_grad:bool = compare.eq(complex_requires,complex_zero)
  complex_ready:bool = bool.and(complex_type,complex_no_grad)
  branch complex_ready complex_width(v39,v40,v41,v42,v43,v48) b7(v39)
block complex_width(v39c:mutbuf,v40c:u64,v41c:u64,v42c:u64,v43c:u64,v48c:u64)
  v49:u64 = call(v48c) {"function":"dtype_width"}
'''
assert body.count(old)==1;body=body.replace(old,new)
body=body.replace(b'  branch v51 b7(v39) b8(v39,v40,v41,v43,v49)\n',b'  branch v51 b7(v39c) b8(v39c,v40c,v41c,v43c,v49)\n')
old=b'  v122:u64 = call(v111,v117,v116) {"function":"typed_load"}\n  ret(v122)\n'
assert body.count(old)==1;body=body.replace(old,b'  ret(v117)\n')
add(name,'scan3920v1_25',body,{'source':'tget','source_sha256':sha(F['tget']),'all_original_extent_checks':True,'returns_full_complex_element_address':True})

name='complex_scalar_binary_forward_v1'
P=[('s','mutbuf'),('op','u64'),('left','u64'),('right','u64')]
f=Function(name,P);p=f.block('start');s,op,left,right=[p[x]for x,_ in P]
v=f.call('valid',s,left);f.branch(f.eq(v,f.c(1)),'right_valid',[s,op,left,right],'zero',[])
p=f.block('right_valid',P);s,op,left,right=[p[x]for x,_ in P]
v=f.call('valid',s,right);f.branch(f.eq(v,f.c(1)),'dtype',[s,op,left,right],'zero',[])
p=f.block('dtype',P);s,op,left,right=[p[x]for x,_ in P]
ld=f.call('tensor_dtype',s,left);rd=f.call('tensor_dtype',s,right)
lc=f.op('bool.or',f.eq(ld,f.c(7)),f.eq(ld,f.c(8)),kind='bool')
rc=f.op('bool.or',f.eq(rd,f.c(7)),f.eq(rd,f.c(8)),kind='bool')
anyc=f.op('bool.or',lc,rc,kind='bool')
Q=P+[('ld','u64'),('rd','u64'),('reverse','u64')]
rev=f.i('u64','select',[lc,f.c(1),f.c(0)])
f.branch(anyc,'admit',[s,op,left,right,ld,rd,rev],'previous',[s,op,left,right])
p=f.block('previous',P);f.ret(f.call('f64binary_broadcast_forward_v1',*[p[x]for x,_ in P]))
p=f.block('admit',Q);s,op,left,right,ld,rd,rev=[p[x]for x,_ in Q]
matches=[]
for a,b in [(0,7),(7,0),(4,8),(8,4)]:matches.append(f.both(f.eq(ld,f.c(a)),f.eq(rd,f.c(b))))
ok=matches[0]
for x in matches[1:]:ok=f.op('bool.or',ok,x,kind='bool')
opok=f.both(f.op('compare.ge',op,f.c(1),kind='bool'),f.le(op,f.c(4)))
f.branch(f.both(ok,opok),'fields',[s,op,left,right,ld,rd,rev],'bad',[s])
p=f.block('fields',Q);s,op,left,right,ld,rd,rev=[p[x]for x,_ in Q]
reverse=f.eq(rev,f.c(1));real=f.i('u64','select',[reverse,right,left]);scalar=f.i('u64','select',[reverse,left,right]);dtype=f.i('u64','select',[reverse,ld,rd])
dp=f.call('dptr',s,real);cp=f.call('dptr',s,scalar)
ok=f.both(f.eq(f.call('getw',s,cp),f.c(0)),f.eq(field(f,s,cp,8),f.c(1)),
 f.eq(field(f,s,dp,32),f.c(0)),f.eq(field(f,s,cp,32),f.c(0)),f.eq(field(f,s,cp,40),f.c(0)))
T=[('s','mutbuf'),('op','u64'),('real','u64'),('scalar','u64'),('dtype','u64'),('reverse','u64'),('dp','u64')]
f.branch(ok,'allocate',[s,op,real,scalar,dtype,rev,dp],'bad',[s])
p=f.block('allocate',T);s,op,real,scalar,dtype,rev,dp=[p[x]for x,_ in T]
rank=f.call('getw',s,dp);shape=f.op('int.add.wrap',dp,f.c(96));out=f.call('typed_descriptor',s,rank,shape,f.c(0),f.c(1),dtype)
U=T+[('out','u64')]
f.branch(f.ne(out,f.c(0)),'layout',[s,op,real,scalar,dtype,rev,dp,out],'zero',[])
p=f.block('layout',U);s,op,real,scalar,dtype,rev,dp,out=[p[x]for x,_ in U]
layout=f.call('integer_pointwise_layout',s,out,real,scalar)
f.branch(f.eq(layout,f.c(1)),'scalar',[s,op,real,scalar,dtype,rev,dp,out],'zero',[])
p=f.block('scalar',U);s,op,real,scalar,dtype,rev,dp,out=[p[x]for x,_ in U]
address=f.call('complex_element_address_v1',s,scalar,f.c(0))
width=f.i('u64','select',[f.eq(dtype,f.c(7)),f.c(4),f.c(8)])
E=U+[('address','u64'),('width','u64')]
f.branch(f.ne(address,f.c(0)),'lanes',[s,op,real,scalar,dtype,rev,dp,out,address,width],'zero',[])
p=f.block('lanes',E);s,op,real,scalar,dtype,rev,dp,out,address,width=[p[x]for x,_ in E]
sr=f.call('typed_load',s,address,width);si=f.call('typed_load',s,f.op('int.add.wrap',address,width),width);count=field(f,s,dp,8)
L=[('s','mutbuf'),('op','u64'),('real','u64'),('out','u64'),('reverse','u64'),('width','u64'),('sr','u64'),('si','u64'),('count','u64'),('i','u64')]
f.jump('loop',[s,op,real,out,rev,width,sr,si,count,f.c(0)])
p=f.block('loop',L);vals=[p[x]for x,_ in L];s,op,real,out,rev,width,sr,si,count,i=vals
f.branch(f.op('compare.lt',i,count,kind='bool'),'element',vals,'done',[s,out])
p=f.block('element',L);s,op,real,out,rev,width,sr,si,count,i=[p[x]for x,_ in L]
word=f.call('tget',s,real,i);reverse=f.eq(rev,f.c(1));zero=f.c(0)
ar=f.i('u64','select',[reverse,sr,word]);ai=f.i('u64','select',[reverse,si,zero])
br=f.i('u64','select',[reverse,word,sr]);bi=f.i('u64','select',[reverse,zero,si])
re=f.call('complex_scalar_lane_v1',op,width,ar,ai,br,bi,zero);im=f.call('complex_scalar_lane_v1',op,width,ar,ai,br,bi,f.c(1))
at=f.call('taddr',s,out,i);f.call('typed_store',s,at,width,re);f.call('typed_store',s,f.op('int.add.wrap',at,width),width,im)
f.jump('loop',[s,op,real,out,rev,width,sr,si,count,f.op('int.add.wrap',i,f.c(1))])
p=f.block('done',[('s','mutbuf'),('out','u64')]);error=f.call('getw',p['s'],f.c(0));f.ret(f.i('u64','select',[f.eq(error,f.c(0)),p['out'],f.c(0)]))
p=f.block('bad',[('s','mutbuf')]);f.ret(f.call('terror',p['s'],f.c(5)))
f.block('zero');f.ret(f.c(0));add(name,'scan3920v1_25',f.body())

name='complex_export_element_v1'
P=[('s','mutbuf'),('o','mutbuf'),('node','u64'),('index','u64'),('at','u64'),('width','u64')]
f=Function(name,P);p=f.block('start');s,o,node,index,at,width=[p[x]for x,_ in P]
dtype=f.call('tensor_dtype',s,node);newtype=f.op('bool.or',f.eq(dtype,f.c(7)),f.eq(dtype,f.c(8)),kind='bool')
f.branch(newtype,'complex',[s,o,node,index,at,width],'old',[s,o,node,index,at,width])
p=f.block('old',P);s,o,node,index,at,width=[p[x]for x,_ in P]
word=f.call('tget',s,node,index);f.ret(f.call('typed_store',o,at,width,word))
p=f.block('complex',P);s,o,node,index,at,width=[p[x]for x,_ in P]
length=f.i('usize','buffer.len',[o]);length=f.i('u64','int.cast',[length],{'mode':'wrap'})
inside=f.le(at,length)
f.branch(inside,'extent',[s,o,node,index,at,width,length],'bad',[s])
p=f.block('extent',P+[('length','u64')]);s,o,node,index,at,width,length=[p[x]for x,_ in P+[('length','u64')]]
f.branch(f.le(width,f.op('int.sub.wrap',length,at)),'address',[s,o,node,index,at,width],'bad',[s])
p=f.block('address',P);s,o,node,index,at,width=[p[x]for x,_ in P]
addr=f.call('complex_element_address_v1',s,node,index);half=f.op('int.div.checked',width,f.c(2))
f.branch(f.ne(addr,f.c(0)),'copy',[s,o,at,addr,half],'zero',[])
p=f.block('copy',[('s','mutbuf'),('o','mutbuf'),('at','u64'),('addr','u64'),('half','u64')]);s,o,at,addr,half=[p[x]for x in ['s','o','at','addr','half']]
re=f.call('typed_load',s,addr,half);im=f.call('typed_load',s,f.op('int.add.wrap',addr,half),half)
f.call('typed_store',o,at,half,re);f.call('typed_store',o,f.op('int.add.wrap',at,half),half,im);f.ret(f.c(1))
p=f.block('bad',[('s','mutbuf')]);f.ret(f.call('terror',p['s'],f.c(3)))
f.block('zero');f.ret(f.c(0));add(name,'scan3920v1_25',f.body())


# The public command selector reads only documented operand slots, never
# scalar/config words. scalar_peek_public is a pure absent-on-invalid lookup.
name='complex_command_refusal_v1'
P=[('r','readbuf'),('o','mutbuf'),('s','mutbuf'),('rec','u64'),('at','u64')]
f=Function(name,P);p=f.block('start');r,o,s,rec,at=[p[x]for x,_ in P];op=f.call('getr',r,rec)
groups=[(1,[6,8,9,17,18,19,90,91,93,94,99,100,101,102,111,112,113,116]),
        (2,[3,4,20]),(3,[32,57,92]),(4,[147,159,161,193,194,60014])]
mask=f.c(0)
for value,codes in groups:
 selected=f.eq(op,f.c(codes[0]))
 for n in codes[1:]:selected=f.op('bool.or',selected,f.eq(op,f.c(n)),kind='bool')
 mask=f.i('u64','select',[selected,f.c(value),mask])
f.branch(f.eq(op,f.c(96)),'metadata',[r,o,s,rec,at,op],'selected',[r,o,s,rec,at,op,mask])
p=f.block('metadata',P+[('op','u64')]);r,o,s,rec,at,op=[p[x]for x,_ in P+[('op','u64')]]
mode=f.call('getr',r,f.op('int.add.wrap',rec,f.c(16)));mask=f.i('u64','select',[f.ne(mode,f.c(0)),f.c(1),f.c(0)])
f.jump('selected',[r,o,s,rec,at,op,mask])
Q=P+[('op','u64'),('mask','u64')]
p=f.block('selected',Q);r,o,s,rec,at,op,mask=[p[x]for x,_ in Q]
f.branch(f.ne(mask,f.c(0)),'loop',[r,o,s,rec,at,op,mask,f.c(1)],'zero',[])
L=Q+[('position','u64')]
p=f.block('loop',L);r,o,s,rec,at,op,mask,pos=[p[x]for x,_ in L]
f.branch(f.le(pos,f.c(3)),'bit',[r,o,s,rec,at,op,mask,pos],'zero',[])
p=f.block('bit',L);r,o,s,rec,at,op,mask,pos=[p[x]for x,_ in L]
bit=f.op('int.shl.checked',f.c(1),f.op('int.sub.wrap',pos,f.c(1)))
selected=f.ne(f.op('bit.and',mask,bit),f.c(0));f.branch(selected,'lookup',[r,o,s,rec,at,op,mask,pos],'next',[r,o,s,rec,at,op,mask,pos])
p=f.block('lookup',L);r,o,s,rec,at,op,mask,pos=[p[x]for x,_ in L]
arg=f.call('getr',r,f.op('int.add.wrap',rec,f.op('int.mul.wrap',pos,f.c(8))))
node=f.call('scalar_peek_public',s,arg)
f.branch(f.ne(node,f.c(0)),'dtype',[r,o,s,rec,at,op,mask,pos,node],'next',[r,o,s,rec,at,op,mask,pos])
p=f.block('dtype',L+[('node','u64')]);r,o,s,rec,at,op,mask,pos,node=[p[x]for x,_ in L+[('node','u64')]]
dtype=f.call('tensor_dtype',s,node);selected=f.op('bool.or',f.eq(dtype,f.c(7)),f.eq(dtype,f.c(8)),kind='bool')
f.branch(selected,'reject',[o,s,at,op],'next',[r,o,s,rec,at,op,mask,pos])
p=f.block('next',L);r,o,s,rec,at,op,mask,pos=[p[x]for x,_ in L]
f.jump('loop',[r,o,s,rec,at,op,mask,f.op('int.add.wrap',pos,f.c(1))])
p=f.block('reject',[('o','mutbuf'),('s','mutbuf'),('at','u64'),('op','u64')])
f.call('terror',p['s'],f.c(7));f.ret(f.call('native_softmin_protocol_reply',p['s'],p['o'],p['at'],p['op'],f.c(0),f.c(0)))
f.block('zero');f.ret(f.c(0));add(name,'scan3920v1_25',f.body())

# Each active public UA dispatcher has its own admitted command loop. The
# exact old b12 body is retained with a systematic local SSA rename.
for name in ['ua2019_entry','adam_scalar64_ua_entry','adam_scalar65_ua_entry','adam_scalar66_ua_entry','adam_scalar67_ua_entry','publicinspect_ua_entry_v1','publicstorage_ua_entry_v1']:
 old=F[name];start=old.index(b'block b12(');end=old.index(b'\nblock ',start+1)
 block=old[start:end]
 expected=b'block b12(v119:readbuf,v120:mutbuf,v121:mutbuf,v122:mutbuf,v124:u64,v125:u64,v126:u64,v127:u64,v128:u64)'
 assert block.startswith(expected),name
 inherited=rx.sub(rb'\bv[0-9]+\b',lambda m:b'complex_old_'+m[0],block).replace(b'block b12(',b'block complex_original_dispatch(',1)
 prefix=expected+b'''
  complex_index_at:u64 = const() {"value":104}
  complex_index_write:u64 = call(v121,complex_index_at,v126) {"function":"putw"}
  complex_header:u64 = const() {"value":32}
  complex_record_bytes:u64 = const() {"value":64}
  complex_record_delta:u64 = int.mul.wrap(v126,complex_record_bytes)
  complex_record_at:u64 = int.add.wrap(complex_header,complex_record_delta)
  complex_opcode:u64 = call(v119,complex_record_at) {"function":"getr"}
  complex_reply:u64 = call(v119,v120,v121,complex_record_at,v127) {"function":"complex_command_refusal_v1"}
  complex_zero:u64 = const() {"value":0}
  complex_selected:bool = compare.ne(complex_reply,complex_zero)
  branch complex_selected b45(v119,v120,v121,v122,v124,v125,v126,v127,v128,complex_opcode,complex_reply) complex_original_dispatch(v119,v120,v121,v122,v124,v125,v126,v127,v128)
'''
 change(name,old[:start]+prefix+inherited+old[end:],'Guard documented complex operand slots after original framing/capacity; preserve exact original dispatch with local SSA rename.')

# Non-UA command users receive the same bounded check.
name='command';old=F[name]
header=old[:old.index(b'\n')].replace(b'entry(start)',b'entry(complex_guard)')+b'\n'
prefix=b'''block complex_guard(cr:readbuf,co:mutbuf,cs:mutbuf,crec:u64,cat:u64,cfloor:u64)
  cresult:u64 = call(cr,co,cs,crec,cat) {"function":"complex_command_refusal_v1"}
  czero:u64 = const() {"value":0}
  cselected:bool = compare.ne(cresult,czero)
  branch cselected complex_return(cresult) start(cr,co,cs,crec,cat,cfloor)
block complex_return(cend:u64)
  ret(cend)
'''
change(name,header+prefix+old[old.index(b'block start('):],'Same bounded public operand check for other callers of command().')


# DType codes are internal native Tensor codes, independent of Torch enum maps.
name='dtype_width';old=F[name];tail=b'  ret(v28)\n'
new=b'''  complex_seven:u64 = const() {"value":7}
  complex_eight:u64 = const() {"value":8}
  complex_sixteen:u64 = const() {"value":16}
  complex_is64:bool = compare.eq(v9,complex_seven)
  complex_is128:bool = compare.eq(v9,complex_eight)
  complex_width64:u64 = select(complex_is64,complex_eight,v28)
  complex_width128:u64 = select(complex_is128,complex_sixteen,complex_width64)
  ret(complex_width128)
'''
assert old.count(tail)==1;change(name,old.replace(tail,new),'Add7=C64 and8=C128 byte widths; old0..6 exact.')

name='typed_from_wire';old=F[name]
needle=b'  branch v28 b1(v0,v1) b2(v0,v1,v2,v3,v4)\n'
replacement=b'''  complex_seven:u64 = const() {"value":7}
  complex_eight:u64 = const() {"value":8}
  complex_not64:bool = compare.ne(v2,complex_seven)
  complex_not128:bool = compare.ne(v2,complex_eight)
  complex_not1:bool = bool.and(v28,complex_not64)
  complex_not2:bool = bool.and(complex_not1,complex_not128)
  branch complex_not2 b1(v0,v1) b2(v0,v1,v2,v3,v4)
'''
assert old.count(needle)==1;change(name,old.replace(needle,replacement),'Admit two codes to fully checked literal constructor; noAD/rank0 rule below.')
name='scalar_previous_typed_from_wire';old=F[name]
needle=b'  branch v99 b11(v83,v84) b12(v83,v84,v85,v86,v87,v88,v91,v94)\n'
replacement=b'''  branch v99 b11(v83,v84) complex_rank(v83,v84,v85,v86,v87,v88,v91,v94)
block complex_rank(cwr:readbuf,cws:mutbuf,cwt:u64,cwc:u64,cwm:u64,cww:u64,cwrank:u64,cwgrad:u64)
  cwseven:u64 = const() {"value":7}
  cweight:u64 = const() {"value":8}
  cwzero:u64 = const() {"value":0}
  cwis64:bool = compare.eq(cwt,cwseven)
  cwis128:bool = compare.eq(cwt,cweight)
  cwcomplex:bool = bool.or(cwis64,cwis128)
  cwshaped:bool = compare.ne(cwrank,cwzero)
  cwreject:bool = bool.and(cwcomplex,cwshaped)
  branch cwreject complex_rank_bad(cws) b12(cwr,cws,cwt,cwc,cwm,cww,cwrank,cwgrad)
block complex_rank_bad(cwbad:mutbuf)
  cwcode:u64 = const() {"value":7}
  cwresult:u64 = call(cwbad,cwcode) {"function":"terror"}
  ret(cwresult)
'''
assert old.count(needle)==1;change(name,old.replace(needle,replacement),'After complete pointer/rank/flag checks require rank0 for7/8; existing noAD rule remains exact.')

name='halfclone2806_global_dtype_audit';old=F[name]
needle=b'  v89:u64 = const() {"value":6}\n'
assert old.count(needle)==1;change(name,old.replace(needle,b'  v89:u64 = const() {"value":8}\n'),'Accept registered7/8 codes; preserve all existing noAD/Saved/retained/owner audit conditions.')

name='binary';old=F[name];needle=b'{"function":"f64binary_broadcast_forward_v1"}'
assert old.count(needle)==1;change(name,old.replace(needle,b'{"function":"complex_scalar_binary_forward_v1"}'),'New matching-precision noAD complex-scalar branch; real fallback delegates unchanged previous function.')

# Dedicated export copies two components; unchanged old read/store path is
# inside the helper for all pre-existing dtypes.
for name in ['view_previous_typed_command','publicinspect_typed_body_v1','publicstorage_typed_body_v1']:
 old=F[name]
 needle=b'''  v1040:u64 = call(v997,v1010,v1039) {"function":"tget"}
  v1041:u64 = call(v996,v1038,v1013,v1040) {"function":"typed_store"}
'''
 replacement=b'''  v1041:u64 = call(v997,v996,v1010,v1039,v1038,v1013) {"function":"complex_export_element_v1"}
'''
 assert old.count(needle)==1,name
 change(name,old.replace(needle,replacement),'Opcode98 copies complete complex element;0..6 use unchanged tget+typed_store inside helper.')

# Old word APIs may not reinterpret C64 even though its logical width is8.
for name,dtype,state,needle,target_args in [
 ('tget','v48','v39',b'  v49:u64 = call(v48) {"function":"dtype_width"}\n',['v39','v40','v41','v42','v43','v48']),
 ('tset','v19','v11',b'  v20:u64 = call(v19) {"function":"dtype_width"}\n',['v11','v12','v13','v14','v16','v19'])]:
 old=F[name];idx=old.index(needle);end=old.index(b'\nblock ',idx)
 block_tail=old[idx:end]
 block_tail=rx.sub(rb'\b('+b'|'.join(x.encode()for x in target_args)+rb')\b',lambda m:b'cw_'+m[0],block_tail)
 types=['mutbuf']+['u64']*(len(target_args)-1)
 head=('  cw7:u64 = const() {"value":7}\n  cw8:u64 = const() {"value":8}\n'
       f'  cw64:bool = compare.eq({dtype},cw7)\n  cw128:bool = compare.eq({dtype},cw8)\n'
       '  cwtype:bool = bool.or(cw64,cw128)\n'
       f'  branch cwtype complex_word_bad({state}) complex_word_old('+','.join(target_args)+')\n'
       'block complex_word_bad(cw_state:mutbuf)\n  cw_error:u64 = const() {"value":7}\n'
       '  cw_result:u64 = call(cw_state,cw_error) {"function":"terror"}\n  ret(cw_result)\n'
       'block complex_word_old('+','.join('cw_'+x+':'+t for x,t in zip(target_args,types))+')\n').encode()
 change(name,old[:idx]+head+block_tail+old[end:],'Refuse complex dtype in legacy one-word Tensor reader/writer before address/value or version mutation.')

# Bound the word primitives themselves. All actual new complex calls pass
# component width4/8; output-buffer callers likewise stay <=8.
for name in ['typed_load','typed_store']:
 old=F[name];first=old.index(b'\n');params=[('v0','mutbuf'),('v1','u64'),('v2','u64')]+([('v3','u64')]if name=='typed_store'else[])
 header=old[:first].replace(b'entry(b0)',b'entry(complex_word_width)')+b'\n'
 names=['cw'+str(i)for i in range(len(params))]
 prefix=('block complex_word_width('+','.join(n+':'+t for n,(_,t)in zip(names,params))+')\n'
         '  cw_limit:u64 = const() {"value":8}\n  cw_ok:bool = compare.le(cw2,cw_limit)\n'
         '  branch cw_ok b0('+','.join(names)+') complex_width_bad(cw0)\n'
         'block complex_width_bad(cw_state:mutbuf)\n  cw_status:u64 = const() {"value":7}\n'
         '  cw_error:u64 = call(cw_state,cw_status) {"function":"terror"}\n  ret(cw_error)\n').encode()
 change(name,header+prefix+old[first+1:],'Enforce one-word byte width<=8 before checked shifts; paired complex code never passes logical width16.')

# The fixed HIA compiler requires declaration names to match entry parameters.
for row in changes:
 if row['name']not in {'command','typed_load','typed_store'}:continue
 body=row['after'].encode();header=body.split(b'\n',1)[0]
 entry=rx.search(rb'\bentry\(([^)]*)\)',header)[1]
 params=rx.search(rb'(?m)^block '+entry+rb'\(([^)]*)\)',body)[1]
 body=rx.sub(rb'^(fn [^(]+\()[^)]*(\))',lambda m:m[1]+params+m[2],body,count=1)
 row['after']=body.decode();row['after_sha256']=sha(body)
# Candidate-only checks supplement the unchanged original builder.
opcode_pattern=rb'(?m)^  [A-Za-z_][A-Za-z0-9_]*(?::[A-Za-z0-9_]+)? = ([A-Za-z_][A-Za-z0-9_.]*)\('
allowed_opcodes=set(rx.findall(opcode_pattern,original))
for row in changes+helpers:
 body=(row['after']if 'after'in row else row['body']).encode()
 assert set(rx.findall(opcode_pattern,body))<=allowed_opcodes,row['name']
 header=body.split(b'\n',1)[0];decl=rx.search(rb'^fn [^(]+\(([^)]*)\)',header)[1]
 entry=rx.search(rb'\bentry\(([^)]*)\)',header)[1];entry_params=rx.search(rb'(?m)^block '+entry+rb'\(([^)]*)\)',body)[1]
 assert decl==entry_params,(row['name'],decl,entry_params)

# Move two complete unmodified outer entry wrappers into their only caller unit.
# This keeps the original object-byte limit; no runtime body or public condition changes.
for move_name in ['publicstorage_entry_v1','publicinspect_entry_v1']:
 moves.append({'name':move_name,'from':'scan3920v1_27','to':'scan3920v1_28','sha256':sha(F[move_name]),'reason':'Preserve original 1 MiB unit27 object envelope; only unit28 calls these complete wrappers.'})
# Helpers follow the existing import DAG: numerical binary stays with
# binary, addressing stays with its primitive providers, and public helpers
# stay with the public dispatch/typed bodies. No existing body is relocated.
helper_placement={'complex_scalar_lane_v1':'scan3920v1_05','complex_element_address_v1':'scan3920v1_05','complex_scalar_binary_forward_v1':'scan3920v1_19','complex_export_element_v1':'scan3920v1_05','complex_command_refusal_v1':'scan3920v1_27'}
for row in helpers:row['unit']=helper_placement[row['name']]

runtime=original
for row in changes:
 a=row['before'].encode();b=row['after'].encode();assert runtime.count(a)==1;runtime=runtime.replace(a,b)
added=b''.join(row['body'].encode()for row in helpers);runtime+=added
assert b'comparx.'not in runtime
current=mod.parse_source(runtime);assert current['functions']==3765+len(helpers)
inverse=runtime[:-len(added)];assert runtime.endswith(added)
for row in reversed(changes):inverse=inverse.replace(row['after'].encode(),row['before'].encode())
assert inverse==original
for n,b in F.items():
 if n not in {r['name']for r in changes}:assert current['definitions'][n]==b,n
for n in ['entry','native_targeted_grad_command','native_targeted_grad_error_single_request','native_targeted_grad_error_clear_reply','f64ad_seed','f64binaryad_retain','finish_command','gradient_get_public','f64nestedview_overlap_gradient_v1']:
 assert current['definitions'][n]==F[n]

target=copy.deepcopy(manifest);target['name']='complex_scalar_real_binary_noad_v1';target.pop('expected_native_sha256',None)
target['runtime'].update(sha256=sha(runtime),**{k:current[k]for k in ('functions','blocks','instructions')})
files={'runtime.hepta':runtime};unit_deltas=[];envelopes=[];baseline_calls=0;candidate_calls=0
for entry in target['units']:
 relative=entry['path'];old=read(SOURCE/relative,entry['sha256']);po=mod.parse_source(old,unit=True);new=old
 baseline_calls+=sum(n.decode()not in po['definitions']for body in po['definitions'].values()for n in mod.CALL.findall(body))
 for row in changes:new=new.replace(row['before'].encode(),row['after'].encode())
 local=[row for row in helpers if row['unit']==entry['name']]
 moved_out=[row for row in moves if row['from']==entry['name']]
 moved_in=[row for row in moves if row['to']==entry['name']]
 for row in moved_out:
  body=F[row['name']];assert po['definitions'][row['name']]==body
  assert all(('\"function\":\"'+row['name']+'\"').encode()not in other for other in po['definitions'].values())
  assert new.count(body)==1;new=new.replace(body,b'')
  e=rx.search(rb'(?m)^exports\(([^)]*)\)\n',new);assert e
  symbols=e[1].split(b',');assert symbols.count(row['name'].encode())==1;symbols.remove(row['name'].encode())
  new=new.replace(e[0],b'exports('+b','.join(symbols)+b')\n',1)
 for row in moved_in:
  body=F[row['name']];assert row['name']not in po['definitions']
  e=rx.search(rb'(?m)^exports\(([^)]*)\)\n',new);assert e
  new=new.replace(e[0],b'exports('+e[1]+b','+row['name'].encode()+b')\n',1)+body
 if local:
  e=rx.search(rb'(?m)^exports\(([^)]*)\)\n',new);assert e
  new=new.replace(e[0],b'exports('+e[1]+b','+b','.join(row['name'].encode()for row in local)+b')\n',1)+b''.join(row['body'].encode()for row in local)
 missing=[];removed=[]
 if new!=old:
  defs={}
  for m in mod.HEADER.finditer(new):
   if m[5]==b'external()':continue
   end=new.index(b'\nend\n',m.end())+5;defs[m[1].decode()]=new[m.start():end]
  calls={n.decode()for body in defs.values()for n in mod.CALL.findall(body)}
  for m in list(mod.HEADER.finditer(new)):
   if m[5]==b'external()'and (m[1].decode()not in calls or m[1].decode()in defs):removed.append(m[0]);new=new.replace(m[0],b'',1)
  signatures={m[1].decode()for m in mod.HEADER.finditer(new)};missing=sorted(calls-signatures);headers=[]
  for n in missing:
   header=mod.HEADER.match(current['definitions'][n])[0];header=rx.sub(rb'entry\([A-Za-z_][A-Za-z_0-9]*\)\n$',b'external()\n',header);headers.append(header)
  first=next(mod.HEADER.finditer(new)).start();new=new[:first]+b''.join(headers)+new[first:]
 pn=mod.parse_source(new,unit=True);candidate_calls+=sum(n.decode()not in pn['definitions']for body in pn['definitions'].values()for n in mod.CALL.findall(body))
 if new!=old:
  firstold=next(m for m in mod.HEADER.finditer(old)if m[5]!=b'external()').start();firstnew=next(m for m in mod.HEADER.finditer(new)if m[5]!=b'external()').start();inv=new[firstnew:]
  for row in reversed(local):assert inv.count(row['body'].encode())==1;inv=inv.replace(row['body'].encode(),b'')
  for row in reversed(moved_in):assert inv.count(F[row['name']])==1;inv=inv.replace(F[row['name']],b'')
  for row in reversed(changes):inv=inv.replace(row['after'].encode(),row['before'].encode())
  for row in moved_out:
   body=F[row['name']];offset=old.index(body)-firstold;inv=inv[:offset]+body+inv[offset:]
  assert old[:firstold]+inv==old,entry['name']
  entry.pop('expected_object_sha256',None)
  unit_deltas.append({'name':entry['name'],'before_sha256':sha(old),'after_sha256':sha(new),'before_prefix':old[:firstold].decode(),'after_prefix':new[:firstnew].decode(),'added_functions':[row['name']for row in local],'moved_out':moved_out,'moved_in':moved_in,'added_imports':missing,'removed_imports':[h.decode()for h in removed],'complete_inverse':True})
 else:entry['expected_object_sha256']=next(x['object_sha256']for x in build['units']if x['name']==entry['name'])
 entry['sha256']=sha(new);files[relative]=new;envelopes.append({'name':entry['name'],'functions':pn['functions'],'signatures':len(pn['signatures']),'blocks':pn['blocks'],'instructions':pn['instructions'],'bytes':len(new)})
assert baseline_calls==32640 and candidate_calls<=32768,(baseline_calls,candidate_calls)
for relative in ['units/owners.hepta','units/rng03.hepta']:assert files[relative]==read(SOURCE/relative)
files['manifest.json']=enc(target);virtual=OUT/'tools/current_runtime/source'
def bind(p,expected):
 b=files[str(p.relative_to(virtual))];assert sha(b)==expected;return b

provider={}
for ent in target['units']:
 pu=mod.parse_source(files[ent['path']],unit=True)
 for n in rx.search(rb'(?m)^exports\(([^)]*)\)',files[ent['path']])[1].decode().split(','):
  assert n not in provider,n
  provider[n]=ent['name']
dependencies={}
for ent in target['units']:
 pu=mod.parse_source(files[ent['path']],unit=True)
 dependencies[ent['name']]=sorted({provider[x.decode()]for b in pu['definitions'].values()for x in mod.CALL.findall(b)if x.decode()not in pu['definitions']})
counter=[0];stack=[];on=set();index={};low={};components=[]
def visit(v):
 index[v]=low[v]=counter[0];counter[0]+=1;stack.append(v);on.add(v)
 for w in dependencies[v]:
  if w not in index:visit(w);low[v]=min(low[v],low[w])
  elif w in on:low[v]=min(low[v],index[w])
 if low[v]==index[v]:
  out=[]
  while True:
   w=stack.pop();on.remove(w);out.append(w)
   if w==v:break
  components.append(sorted(out))
for v in sorted(dependencies):
 if v not in index:visit(v)
cycles=[x for x in components if len(x)>1]
diagnostic={'source_sha256':sha(runtime),'manifest_sha256':sha(files['manifest.json']),'external_calls':candidate_calls,'envelopes':envelopes,'unit_deltas':unit_deltas,'dependencies':dependencies,'cycles':cycles,'provider':provider,'helpers':[{k:x[k]for k in ['name','unit','sha256']}for x in helpers],'changed_functions':[x['name']for x in changes],'native_executed':False,'compiler_executed':False}
save(R/'source-diagnostics-v9.json',diagnostic)
print(json.dumps({'source_sha256':sha(runtime),'external_calls':candidate_calls,'cycles':cycles,'placements':{x['name']:provider[x['name']]for x in changes+helpers},'changed_envelopes':[e for e in envelopes if e['name']in {x['name']for x in unit_deltas}]},sort_keys=True),flush=True)

_,_,summary=mod.check_sources(target,virtual,bind)
assert summary['units_planned']==31 and summary['functions']==current['functions']
OUT.mkdir()
for relative,b in sorted(files.items()):write(virtual/relative,b)
write(OUT/'tools/current_runtime/build.py',builder_raw)
write(OUT/'tools/stack_budget/inspect_stack.py',read(B/'candidate/tools/stack_budget/inspect_stack.py','71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'))
for row in changes:
 write(OUT/'delta/before'/(row['name']+'.hepta'),row['before'].encode());write(OUT/'delta/after'/(row['name']+'.hepta'),row['after'].encode())
for row in helpers:write(OUT/'delta/added'/(row['name']+'.hepta'),row['body'].encode())
request={'basis_source_sha256':EXPECTED_SOURCE,'basis_manifest_sha256':EXPECTED_MANIFEST,'changes':changes,'helpers':helpers,'complete_body_moves':moves,'native_dtype_codes':{'7':{'name':'complex64','bytes':8,'component_bytes':4},'8':{'name':'complex128','bytes':16,'component_bytes':8}},'scope':'noAD matching-precision realTensor rank0..4 and complex rank0 scalar','constructor_rank0_only':True,'metadata_opcodes':[13,96],'values_opcode':98,'release_opcode':41,'qualified_global_source33':False}
save(OUT/'source-request.json',request)
for p,want in bound.items():assert physical(Path(p))==want['physical']and sha(Path(p).read_bytes())==want['sha256']
report={'schema':'heptatorch.complex-scalar-real-binary.source.v1','status':'PASS_SOURCE_ENVELOPE_COMPLETE_INVERSES_NATIVE_NOT_RUN','elapsed_seconds':time.monotonic()-started,'source_bytes':len(runtime),'source_sha256':sha(runtime),'manifest_sha256':sha(files['manifest.json']),'functions':current['functions'],'changed_functions':[r['name']for r in changes],'changed_callers':{r['name']:[n for n,b in F.items()if r['name'].encode()in mod.CALL.findall(b)]for r in changes},'added_functions':[r['name']for r in helpers],'limits':mod.LIMITS,'baseline_external_calls':baseline_calls,'external_calls':candidate_calls,'unit_deltas':unit_deltas,'unit_envelopes':envelopes,'inputs':bound,'inputs_physically_unchanged':True,'complete_runtime_inverse':True,'entry_owners_rng_unchanged':True,'summary':summary,'source33_qualified':False,'original35_qualified':False,'global_ownership_qualified':False,'default_promoted':False,'compiler_executed':False,'native_executed':False}
save(OUT/'source-materialization.json',report)
print(json.dumps({k:report[k]for k in ['status','elapsed_seconds','source_bytes','source_sha256','manifest_sha256','functions','changed_functions','added_functions','external_calls']},sort_keys=True))
