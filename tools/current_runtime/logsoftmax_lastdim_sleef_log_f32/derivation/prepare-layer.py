import hashlib,json,re,struct
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch"
S=R/"tools/current_runtime/logsoftmax_lastdim_reduction_f32";H=R/"tools/current_runtime/logsoftmax_lastdim_sleef_log_f32"
O=Path("/home/qq/heptatorch-work/20261211-1706-logsoftmax-sleef")
sha=lambda b:hashlib.sha256(b).hexdigest()
PARENT="5e83785215e51c75a44b20941acd4c4903513cca2bcbeaa2d61e5622df067ea2"
parent=Path("/home/qq/heptatorch-work/20261211-1706-logsoftmax/candidate.hepta").read_bytes();assert sha(parent)==PARENT
old_project=(S/"project.py").read_bytes();ns={"__file__":str(S/"project.py"),"__name__":"frozen_sum"}
exec(compile(old_project,str(S/"project.py"),"exec"),ns);assert ns["recover_parent"](parent)
H.mkdir(exist_ok=False);O.mkdir(exist_ok=False);(H/"origin").mkdir();(H/"derivation").mkdir()
(H/"derivation"/"project.py").write_bytes(old_project);(O/"parent.hepta").write_bytes(parent)
lines=['fn native_logsoftmax_log_positive(w:u64) -> (u64) effects(read,write,trap) entry(check)','block check(w:u64)'];counter=0
def emit(op,args=(),kind="u64",attrs=None):
 global counter
 name="p"+str(counter);counter+=1
 tail="" if attrs is None else " "+json.dumps(attrs,separators=(",",":"))
 lines.append("  "+name+":"+kind+" = "+op+"("+",".join(args)+")"+tail);return name
def const(x):return emit("const",attrs={"value":x})
def call(name,*args):return emit("call",args,attrs={"function":name})
def number(x):return const(struct.unpack("<I",struct.pack("<f",x))[0])
def add(a,b):return call("addf",a,b)
def sub(a,b):return call("subf",a,b)
def mul(a,b):return call("mulf",a,b)
def neg(a):return call("negf",a)
def fma(a,b,c):return call("fmaf",a,b,c)
word=emit("bit.and",("w",const(0xffffffff)))
above=emit("compare.ge",(word,const(0x3f800000)),"bool");below=emit("compare.lt",(word,const(0x7f800000)),"bool")
admit=emit("bool.and",(above,below),"bool")
lines.append("  branch "+admit+" positive("+word+") inherited("+word+")");lines.append("block positive(d:u64)")
one=number(1.0);minus_one=number(-1.0);two=number(2.0)
scaled=mul("d",number(1.0/0.75));shift=const(23)
expbits=emit("bit.and",(emit("int.shr.checked",(scaled,shift)),const(255)))
exponent=emit("int.sub.wrap",(expbits,const(127)));ef=call("fromu",exponent)
m=emit("int.sub.wrap",("d",emit("int.shl.checked",(exponent,shift))))
lhi=number(0.69314718246459960938);llo=number(-1.904654323148236017e-09)
sh=mul(lhi,ef);sl=fma(llo,ef,fma(lhi,ef,neg(sh)))
def dfadd2(a,b):
 high=add(a,b);v=sub(high,a);low=add(sub(a,sub(high,v)),sub(b,v));return high,low
nx,ny=dfadd2(minus_one,m);dx,dy=dfadd2(one,m)
rec=call("divf",one,dx);xh=mul(nx,rec);u=fma(rec,nx,neg(xh))
v=fma(neg(dy),rec,fma(neg(dx),rec,one));xl=fma(xh,v,fma(ny,rec,u));x2=mul(xh,xh)
t=fma(number(0.3027294874),x2,number(0.3996108174));t=fma(t,x2,number(0.6666694880))
yh=mul(xh,two);yl=mul(xl,two);sumh=add(sh,yh);suml=add(add(add(sub(sh,sumh),yh),sl),yl)
z=mul(mul(x2,xh),t);rh=add(sumh,z);rl=add(add(sub(sumh,rh),z),suml)
result=add(rh,rl);lines.append("  ret("+result+")");lines.append("block inherited(legacy:u64)")
inherited=call("logf","legacy");lines.append("  ret("+inherited+")");lines.append("end")
helper=("\n".join(lines)+"\n").encode();(H/"native_logsoftmax_log_positive.hepta").write_bytes(helper)
defs=ns["bodies"](parent);candidate=parent
for name in ("softmax_group","softmax_forward_group"):
 before=defs[name];old=b'  lr_log:u64 = call(lr_sum) {"function":"logf"}';new=b'  lr_log:u64 = call(lr_sum) {"function":"native_logsoftmax_log_positive"}'
 assert before.count(old)==1;after=before.replace(old,new,1)
 (H/"origin"/(name+".hepta")).write_bytes(before);(H/(name+".hepta")).write_bytes(after)
 assert candidate.count(before)==1;candidate=candidate.replace(before,after,1)
candidate+=helper;project=old_project.decode()
changes=[('Apply AVX2-order exponent summation to the frozen last-axis LogSoftmax path.','Use the fixed AVX2 SLEEF positive logarithm in the last-axis LogSoftmax path.'),('PARENT="4a4b3690548c4d838e5a06f5c18bc4754c21516858ce217931dcd6200fcaf0bf"','PARENT="'+PARENT+'"'),('FUNCTIONS=1235\nCHANGED','FUNCTIONS=1236\nCHANGED'),('ADDED=()','ADDED=("native_logsoftmax_log_positive",)'),('heptatorch.logsoftmax-last-axis-reduction.source.v1','heptatorch.logsoftmax-last-axis-sleef-log.source.v1')]
for before,after in changes:
 assert project.count(before)==1,(before,project.count(before));project=project.replace(before,after,1)
(H/"project.py").write_text(project)
source_files={str(p.relative_to(H)):sha(p.read_bytes()) for p in list((H/"origin").glob("*.hepta"))+list(H.glob("*.hepta"))+[H/"project.py"]}
c=dict(schema="heptatorch.logsoftmax-last-axis-sleef-log.source.v1",parent_source_sha256=PARENT,source_sha256=sha(candidate),parent_functions=1235,functions=1236,changed_functions=["softmax_group","softmax_forward_group"],added_functions=["native_logsoftmax_log_positive"],original_functions_unchanged=1233,source_files=source_files,positive_helper_domain="Float32 finite words >= 1.0; other words call unchanged inherited logf",global_arithmetic_unchanged=True,nonlast_and_softmax_paths_unchanged=True,native_executed=False,full_pytorch_rewrite_complete=False)
(H/"source-contract.json").write_text(json.dumps(c,sort_keys=True,indent=2)+"\n")
newns={"__file__":str(H/"project.py"),"__name__":"sleef_project"};exec(compile(project,str(H/"project.py"),"exec"),newns)
assert newns["construct"](parent)==candidate and newns["recover_parent"](candidate)==parent
(O/"candidate.hepta").write_bytes(candidate)
for name in ("fixture.py","native_driver.hepta","observe_native.py"):
 raw=(S/name).read_bytes()
 if name=="observe_native.py":assert sha(raw)=="1e17a95657269433765721e1734d75b11a4a103a9632096fa1669357e47c3b17"
 (H/name).write_bytes(raw)
coef={str(x):struct.unpack("<I",struct.pack("<f",x))[0] for x in (1.0/0.75,0.69314718246459960938,-1.904654323148236017e-09,0.3027294874,0.3996108174,0.6666694880)}
(H/"derivation.json").write_text(json.dumps({"source":c,"project_replacements":changes,"f32_coefficients":coef,"parent_project_sha256":sha(old_project),"new_helper_sha256":sha(helper),"sleef_submodule_commit":"5a1d179df9cf652951b59010a2d2075372d67f68","pytorch_commit":"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","formula":"xlogf_u1 plus ENABLE_FMA_SP df.h with exact scalar-word operations per AVX2 lane; positive normal subdomain only","reference_executed":False},sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":"PREPARED_POSITIVE_SLEEF_LOG_HIA_SUCCESSOR","source_sha256":sha(candidate),"parent_source_sha256":PARENT,"functions":len(newns["bodies"](candidate)),"helper_bytes":len(helper),"helper_instructions":counter,"parent_inverse":True},sort_keys=True),flush=True)
