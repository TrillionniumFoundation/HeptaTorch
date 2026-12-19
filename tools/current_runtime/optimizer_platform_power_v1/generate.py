#!/usr/bin/env python3
"""Generate an HIA implementation of the finite beta**u32 Arm FMA operation graph.
Tables and algorithm: Arm optimized-routines v23.01, MIT option; see official-arm/LICENSE.
"""
import argparse,hashlib,importlib.util,json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parent
def module(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
M=module(R/'constants.py','powcompat_constants')
G=module(R/'frozen/pow192-generate.py','original_pow192_generator')
Fn=G.Fn
MASK=(1<<64)-1;ONE=0x3ff0000000000000
def fp(f,x):return f.const(M.word(x))
def add(f,a,b):return f.call('add64',a,b)
def sub(f,a,b):return f.call('sub64',a,b)
def mul(f,a,b):return f.call('mul64',a,b)
def neg(f,a):return f.bit('xor',a,1<<63)
def fma(f,a,b,c):return f.call('native_elu_fma64',a,b,c)
def table(name,values):
 f=Fn(name,['u64']);index=f.start[0]
 def node(lo,hi,x):
  if hi-lo==1:f.ret(f.const(values[lo]));return
  mid=(lo+hi)//2;left='n%d_%d'%(lo,mid);right='n%d_%d'%(mid,hi)
  f.branch(f.cmp('lt',x,mid),left,[x],right,[x])
  a,=f.block(left,['u64']);node(lo,mid,a)
  a,=f.block(right,['u64']);node(mid,hi,a)
 node(0,len(values),index);return f
def logarithm():
 f=Fn('powcompat_log',['mutbuf','u64']);scratch,ix=f.start
 tmp=f.sub(ix,0x3fe6955500000000);i=f.bit('and',f.shr(tmp,45),127);ku=f.shr(tmp,52)
 k=f.sel(f.cmp('ne',f.bit('and',tmp,1<<63),0),f.sub(ku,4096),ku)
 kd=f.call('integer_i64_to_f64',k);iz=f.sub(ix,f.bit('and',tmp,0xfff0000000000000))
 inv=f.call('powcompat_invc',i);lc=f.call('powcompat_logc',i);lt=f.call('powcompat_logtail',i)
 r=fma(f,iz,inv,fp(f,-1.0));t1=fma(f,kd,fp(f,M.LNHI),lc);t2=add(f,t1,r)
 lo1=fma(f,kd,fp(f,M.LNLO),lt);lo2=add(f,sub(f,t1,t2),r)
 ar=mul(f,fp(f,M.A[0]),r);ar2=mul(f,r,ar);ar3=mul(f,r,ar2)
 hi=add(f,t2,ar2);lo3=fma(f,ar,r,neg(f,ar2));lo4=add(f,sub(f,t2,hi),ar2)
 u1=fma(f,r,fp(f,M.A[2]),fp(f,M.A[1]));u2=fma(f,r,fp(f,M.A[4]),fp(f,M.A[3]))
 u3=fma(f,r,fp(f,M.A[6]),fp(f,M.A[5]));u4=fma(f,ar2,u3,u2);co=fma(f,ar2,u4,u1)
 lo=fma(f,ar3,co,add(f,add(f,add(f,lo1,lo2),lo3),lo4));y=add(f,hi,lo);tail=add(f,sub(f,hi,y),lo)
 f.call('pow192_put',scratch,f.const(8),tail);f.ret(y);return f
def exponential():
 f=Fn('powcompat_exp',['u64','u64']);x,xt=f.start;ab=f.bit('and',f.shr(x,52),2047)
 f.branch(f.cmp('lt',ab,969),'tiny',[x],'size',[x,xt,ab])
 x,=f.block('tiny',['u64']);f.ret(add(f,fp(f,1.0),x))
 x,xt,ab=f.block('size',['u64']*3);f.branch(f.cmp('ge',ab,1033),'huge',[x],'reduce',[x,xt,ab])
 x,=f.block('huge',['u64']);negative=f.cmp('ne',f.bit('and',x,1<<63),0);f.ret(f.sel(negative,f.const(0),f.const(0x7ff0000000000000)))
 x,xt,ab=f.block('reduce',['u64']*3)
 kround=fma(f,fp(f,M.INV),x,fp(f,M.SHIFT));kd=sub(f,kround,fp(f,M.SHIFT))
 r=add(f,fma(f,kd,fp(f,M.NL),fma(f,kd,fp(f,M.NH),x)),xt)
 i=f.bit('and',kround,127);sbits=f.add(f.call('powcompat_expscale',i),f.shl(kround,45));tail=f.call('powcompat_exptail',i)
 r2=mul(f,r,r);c23=fma(f,r,fp(f,M.C[1]),fp(f,M.C[0]));c45=fma(f,r,fp(f,M.C[3]),fp(f,M.C[2]))
 t=fma(f,mul(f,r2,r2),c45,fma(f,r2,c23,add(f,tail,r)))
 f.branch(f.cmp('ge',ab,1032),'special',[t,sbits,kround],'normal',[t,sbits])
 t,s=f.block('normal',['u64']*2);f.ret(fma(f,s,t,s))
 t,s,k=f.block('special',['u64']*3);f.branch(f.cmp('ne',f.bit('and',k,0x80000000),0),'underflow',[t,s],'overflow',[t,s])
 t,s=f.block('overflow',['u64']*2);scale=f.sub(s,1009<<52);f.ret(mul(f,fp(f,float.fromhex('0x1p1009')),fma(f,scale,t,scale)))
 t,s=f.block('underflow',['u64']*2);scale=f.add(s,1022<<52);product=mul(f,scale,t);y=add(f,scale,product)
 f.branch(f.cmp('lt',f.bit('and',y,0x7fffffffffffffff),ONE),'subnormal_round',[scale,product,y],'scale_down',[y])
 scale,product,y=f.block('subnormal_round',['u64']*3)
 one=f.sel(f.cmp('ne',f.bit('and',y,1<<63),0),fp(f,-1.0),fp(f,1.0))
 lo=add(f,sub(f,scale,y),product);hi=add(f,one,y);lo=add(f,add(f,sub(f,one,hi),y),lo);y=sub(f,add(f,hi,lo),one)
 y=f.sel(f.cmp('eq',f.bit('and',y,0x7fffffffffffffff),0),f.bit('and',scale,1<<63),y);f.jump('scale_down',y)
 y,=f.block('scale_down',['u64']);f.ret(mul(f,fp(f,float.fromhex('0x1p-1022')),y));return f
def power():
 f=Fn('powcompat_power',['mutbuf','u64','u64']);s,b,n=f.start
 extent=f.cast(f.op('buffer.len',[s],'usize'),'u64');f.branch(f.cmp('ge',extent,16),'validate',[s,b,n],'small',[])
 f.block('small');f.ret(f.const(3))
 s,b,n=f.block('validate',['mutbuf','u64','u64']);mag=f.bit('and',b,0x7fffffffffffffff)
 badtype=f.cmp('gt',mag,ONE);negv=f.op('bool.and',[f.cmp('ne',f.bit('and',b,1<<63),0),f.cmp('ne',mag,0)],'bool')
 bad=f.op('bool.or',[f.op('bool.or',[badtype,negv],'bool'),f.cmp('gt',n,0xffffffff)],'bool')
 f.branch(bad,'invalid',[],'choose',[s,b,n,mag])
 f.block('invalid');f.ret(f.const(2))
 s,b,n,mag=f.block('choose',['mutbuf','u64','u64','u64']);f.branch(f.cmp('eq',n,0),'one',[s],'nonzero',[s,b,n,mag])
 s,=f.block('one',['mutbuf']);f.jump('write',s,f.const(ONE))
 s,b,n,mag=f.block('nonzero',['mutbuf','u64','u64','u64']);f.branch(f.cmp('eq',mag,0),'zero',[s],'normality',[s,b,n])
 s,=f.block('zero',['mutbuf']);f.jump('write',s,f.const(0))
 s,b,n=f.block('normality',['mutbuf','u64','u64']);f.branch(f.cmp('eq',f.shr(b,52),0),'normalize',[s,b,n],'evaluate',[s,b,n])
 s,b,n=f.block('normalize',['mutbuf','u64','u64']);ix=f.sub(mul(f,b,fp(f,float.fromhex('0x1p52'))),52<<52);f.jump('evaluate',s,ix,n)
 s,b,n=f.block('evaluate',['mutbuf','u64','u64']);hi=f.call('powcompat_log',s,b);lo=f.call('pow192_get',s,f.const(8));y=f.call('integer_i64_to_f64',n)
 ehi=mul(f,y,hi);elo=fma(f,y,lo,fma(f,y,hi,neg(f,ehi)));out=f.call('powcompat_exp',ehi,elo);f.jump('write',s,out)
 s,out=f.block('write',['mutbuf','u64']);f.call('pow192_put',s,f.const(0),out);f.ret(f.const(0));return f
def rounded():
 f=Fn('powcompat_round',['mutbuf','u64']);s,offset=f.start;f.ret(f.call('pow192_get',s,f.const(0)));return f
def header():
 f=Fn('powcompat_header',['mutbuf','u64','u64']);o,status,count=f.start;total=f.add(f.bin('int.mul.wrap',count,32),40)
 for at,v in enumerate([f.const(int.from_bytes(b'HTPWCR01','little')),f.const(1),status,count,total]):f.call('pow192_put',o,f.const(at*8),v)
 f.ret(total);return f
def run():
 f=Fn('powcompat_run',['readbuf','mutbuf','mutbuf']);r,o,s=f.start;n=f.call('powcompat_frame',r)
 f.branch(f.cmp('eq',n,MASK),'bad',[o],'capacity',[r,o,s,n])
 o,=f.block('bad',['mutbuf']);f.ret(f.call('powcompat_header',o,f.const(100),f.const(0)))
 r,o,s,n=f.block('capacity',['readbuf','mutbuf','mutbuf','u64']);need=f.add(f.bin('int.mul.wrap',n,32),40);extent=f.cast(f.op('buffer.len',[o],'usize'),'u64')
 f.branch(f.cmp('gt',need,extent),'small',[o],'begin',[r,o,s,n])
 o,=f.block('small',['mutbuf']);f.ret(f.call('powcompat_header',o,f.const(3),f.const(0)))
 r,o,s,n=f.block('begin',['readbuf','mutbuf','mutbuf','u64']);end=f.call('powcompat_header',o,f.const(0),n);f.jump('loop',r,o,s,n,end,f.const(0))
 r,o,s,n,end,i=f.block('loop',['readbuf','mutbuf','mutbuf','u64','u64','u64']);f.branch(f.cmp('lt',i,n),'case',[r,o,s,n,end,i],'done',[end])
 r,o,s,n,end,i=f.block('case',['readbuf','mutbuf','mutbuf','u64','u64','u64'])
 at=f.add(f.bin('int.mul.wrap',i,16),32);beta=f.call('pow192_getr',r,at);exponent=f.call('pow192_getr',r,f.add(at,8))
 status=f.call('powcompat_power',s,beta,exponent);got=f.call('powcompat_round',s,f.const(0));got=f.sel(f.cmp('eq',status,0),got,f.const(0))
 at=f.add(f.bin('int.mul.wrap',i,32),40)
 for offset,v in enumerate([beta,exponent,status,got]):f.call('pow192_put',o,f.add(at,offset*8),v)
 f.jump('loop',r,o,s,n,end,f.add(i,1))
 end,=f.block('done',['u64']);f.ret(end);return f
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--parent',type=Path,required=True);ap.add_argument('--packet-basis',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();a.output.mkdir(exist_ok=False)
 bodies={m.group(1):m.group(0) for m in re.finditer(r'^fn (\w+)\(.*?(?=^fn |\Z)',a.parent.read_text(),re.M|re.S)}
 funcs=[table('powcompat_'+name,[M.word(x[j]) for x in M.LOG]) for j,name in enumerate(('invc','logc','logtail'))]
 funcs.extend([table('powcompat_exptail',M.EW[::2]),table('powcompat_expscale',M.EW[1::2]),logarithm(),exponential(),power(),rounded()])
 own={f.name:f.text() for f in funcs};(a.output/'functions').mkdir()
 for n,b in own.items():(a.output/'functions'/(n+'.hepta')).write_text(b)
 frame=(a.packet_basis/'pow192_frame.hepta').read_text().replace('pow192_frame','powcompat_frame').replace(str(int.from_bytes(b'HTPOW192','little')),str(int.from_bytes(b'HTPWCF01','little')))
 step=(a.packet_basis/'step.hepta').read_text().replace('pow192_header','powcompat_header').replace('pow192_run','powcompat_run')
 packet={'powcompat_frame':frame,'powcompat_header':header().text(),'powcompat_run':run().text(),'step':step,'close':(a.packet_basis/'close.hepta').read_text(),'pow192_getr':(a.packet_basis/'pow192_getr.hepta').read_text()}
 all_bodies={**bodies,**own,**packet};roots=set(own)|set(packet);closure=set();queue=list(roots)
 while queue:
  n=queue.pop()
  if n in closure:continue
  assert n in all_bodies,n;closure.add(n)
  queue.extend(re.findall(r'call\([^()]*\) \{"function":"([^"]+)"\}',all_bodies[n]))
 source='hia-asm.v1 hepta.hia.program.v8 powcompat_v1\nexports(step,close)\n'+''.join(all_bodies[n] for n in sorted(closure))
 (a.output/'powcompat.hepta').write_text(source)
 B=module(R/'frozen/basis-dense-builder.py','powcompat_full_parser')
 C=module(R/'frozen/basis-source-checker.py','powcompat_full_checker')
 S=module(R/'frozen/basis-ssa-slot-checker.py','powcompat_full_ssa')
 parsed=B.parse_source(source.encode(),unit=True)
 for name,b in parsed['definitions'].items():C.check_function(name,b)
 slots=S.inspect_source(source.encode(),B,unit=True);records=[]
 for n in sorted(closure):
  raw=all_bodies[n].encode();records.append(dict(name=n,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),new=n in own or n in packet))
 report=dict(status='PASS_SOURCE_GRAMMAR_AND_SSA',functions=len(closure),new_core_functions=len(own),highest_ssa=max(x['highest_ssa_slot'] for x in slots),source=dict(bytes=len(source.encode()),sha256=hashlib.sha256(source.encode()).hexdigest()),bodies=records,HIA_native_executed=False,fixed_Torch_qualified=False)
 (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='bodies'},sort_keys=True))
if __name__=='__main__':main()
