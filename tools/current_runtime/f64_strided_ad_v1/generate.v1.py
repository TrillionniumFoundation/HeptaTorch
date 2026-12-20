"""Exact native F64 permutation-view delta; no host arithmetic fallback."""
from pathlib import Path
import argparse, hashlib, json, re

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

class H:
    def __init__(self, name, args):
        self.rows=[f'fn {name}({args}) -> (u64) effects(read,write,trap) entry(start)',f'block start({args})'];self.i=0
    def line(self,text):self.rows.append(text)
    def op(self,name,args=(),typ='u64',attr=None):
        self.i+=1;result='pv'+str(self.i)
        suffix='' if attr is None else ' '+json.dumps(attr,separators=(',',':'))
        self.line(f'  {result}:{typ} = {name}({",".join(args)}){suffix}');return result
    def c(self,value):return self.op('const',attr={'value':value})
    def call(self,name,*args):return self.op('call',args,attr={'function':name})
    def field(self,s,node,offset):
        return self.call('cumprodad3845_field',s,node,self.c(offset) if isinstance(offset,int) else offset)
    def eq(self,a,b):return self.op('compare.eq',(a,b),'bool')
    def all(self,values):
        result=values[0]
        for value in values[1:]:result=self.op('bool.and',(result,value),'bool')
        return result
    def block(self,label,args):self.line('block '+label+'('+args+')')
    def branch(self,condition,yes,no='no()'):self.line('  branch '+condition+' '+yes+' '+no)
    def ret(self,value):self.line('  ret('+value+')')
    def finish(self):
        self.block('no','');self.ret(self.c(0));self.line('end')
        return ('\n'.join(self.rows)+'\n').encode()

def relation():
    h=H('f64permview_relation_v1','s:mutbuf,node:u64');z=h.c(0)
    checks=[h.eq(h.field('s','node',off),h.c(want))for off,want in ((32,1),(40,44),(56,0),(72,1),(80,0),(88,0),(280,0),(296,0),(408,1),(664,1))]
    parent=h.field('s','node',48)
    checks += [h.op('compare.gt',(parent,z),'bool'),h.op('compare.lt',(parent,'node'),'bool'),h.eq(h.field('s','node',640),parent)]
    h.branch(h.all(checks),f'parent(s,node,{parent})')
    h.block('parent','ps:mutbuf,pn:u64,pp:u64');good=h.call('f64ad_geometry','ps','pp')
    h.branch(h.eq(good,h.c(1)),'layout(ps,pn,pp)')
    h.block('layout','ls:mutbuf,ln:u64,lp:u64')
    checks=[h.eq(h.field('ls','lp',off),h.c(want))for off,want in ((32,1),(40,0),(408,0),(664,0))]
    count=h.field('ls','ln',8);parent_count=h.field('ls','lp',8)
    checks += [h.op('compare.le',(count,h.c(256)),'bool'),h.op('compare.le',(parent_count,h.c(256)),'bool')]
    checks += [h.eq(h.call('is_dense','ls','lp'),h.c(1)),h.eq(h.call('to_view_base_node','ls','ln'),'lp')]
    checks += [h.op('compare.le',(h.field('ls','ln',656),h.call('tversion','ls','ln')),'bool')]
    zero=h.c(0);h.branch(h.all(checks),f'outer(ls,ln,lp,{count},{parent_count},{zero})')
    h.block('outer','os:mutbuf,on:u64,op:u64,oc:u64,opc:u64,oi:u64')
    more=h.op('compare.lt',('oi','oc'),'bool');zero=h.c(0)
    h.branch(more,f'inner(os,on,op,oc,opc,oi,{zero})','yes()')
    h.block('inner','ins:mutbuf,inn:u64,inp:u64,inc:u64,inpc:u64,ini:u64,inj:u64')
    h.branch(h.op('compare.lt',('inj','inpc'),'bool'),'match(ins,inn,inp,inc,inpc,ini,inj)')
    h.block('match','ms:mutbuf,mn:u64,mp:u64,mc:u64,mpc:u64,mi:u64,mj:u64')
    same=h.eq(h.call('taddr','ms','mn','mi'),h.call('taddr','ms','mp','mj'))
    one=h.c(1);ni=h.op('int.add.wrap',('mi',one));nj=h.op('int.add.wrap',('mj',one))
    h.branch(same,f'outer(ms,mn,mp,mc,mpc,{ni})',f'inner(ms,mn,mp,mc,mpc,mi,{nj})')
    h.block('yes','');h.ret(h.c(1));return h.finish()

def unique():
    h=H('f64stridedview_unique_v1','s:mutbuf,node:u64');count=h.field('s','node',8);zero=h.c(0)
    h.line(f'  jump outer(s,node,{count},{zero})')
    h.block('outer','os:mutbuf,on:u64,oc:u64,oi:u64');zero=h.c(0)
    h.branch(h.op('compare.lt',('oi','oc'),'bool'),f'inner(os,on,oc,oi,{zero})','yes()')
    h.block('inner','ins:mutbuf,inn:u64,inc:u64,ini:u64,inj:u64')
    h.branch(h.op('compare.lt',('inj','ini'),'bool'),'match(ins,inn,inc,ini,inj)','next(ins,inn,inc,ini)')
    h.block('match','ms:mutbuf,mn:u64,mc:u64,mi:u64,mj:u64')
    same=h.eq(h.call('taddr','ms','mn','mi'),h.call('taddr','ms','mn','mj'));nj=h.op('int.add.wrap',('mj',h.c(1)))
    h.branch(same,'no()',f'inner(ms,mn,mc,mi,{nj})')
    h.block('next','ns:mutbuf,nn:u64,nc:u64,ni:u64');ni=h.op('int.add.wrap',('ni',h.c(1)))
    h.line(f'  jump outer(ns,nn,nc,{ni})');h.block('yes','');h.ret(h.c(1));return h.finish()
def gradient_map():
    h=H('f64permview_gradient_v1','s:mutbuf,node:u64,gradient:u64')
    good=h.call('f64permview_valid_v1','s','node')
    h.branch(h.eq(good,h.c(1)),'allocate(s,node,gradient)','bad(s)')
    h.block('allocate','als:mutbuf,aln:u64,alg:u64')
    parent=h.field('als','aln',48);count=h.field('als','aln',8);pc=h.field('als',parent,8)
    result=h.call('f64ad_empty_like','als',parent);distinct=h.call('f64stridedview_unique_v1','als','aln');zero=h.c(0)
    h.branch(h.op('compare.ne',(result,zero),'bool'),f'initialize(als,aln,alg,{parent},{result},{count},{pc},{distinct},{zero})')
    h.block('initialize','zs:mutbuf,zn:u64,zg:u64,zp:u64,zy:u64,zc:u64,zpc:u64,zu:u64,zi:u64')
    zero=h.c(0);h.branch(h.op('compare.lt',('zi','zpc'),'bool'),'zero_store(zs,zn,zg,zp,zy,zc,zpc,zu,zi)',f'loop(zs,zn,zg,zp,zy,zc,zpc,zu,{zero})')
    h.block('zero_store','zss:mutbuf,zsn:u64,zsg:u64,zsp:u64,zsy:u64,zsc:u64,zspc:u64,zsu:u64,zsi:u64')
    addr=h.call('taddr','zss','zsy','zsi');h.call('typed_store','zss',addr,h.c(8),h.c(0))
    ni=h.op('int.add.wrap',('zsi',h.c(1)));h.line(f'  jump initialize(zss,zsn,zsg,zsp,zsy,zsc,zspc,zsu,{ni})')
    h.block('loop','ls:mutbuf,ln:u64,lg:u64,lp:u64,ly:u64,lc:u64,lpc:u64,lu:u64,li:u64')
    zero=h.c(0);h.branch(h.op('compare.lt',('li','lc'),'bool'),f'search(ls,ln,lg,lp,ly,lc,lpc,lu,li,{zero})','done(ly)')
    h.block('search','ss:mutbuf,sn:u64,sg:u64,sp:u64,sy:u64,sc:u64,spc:u64,su:u64,si:u64,sj:u64')
    h.branch(h.op('compare.lt',('sj','spc'),'bool'),'match(ss,sn,sg,sp,sy,sc,spc,su,si,sj)','bad(ss)')
    h.block('match','ms:mutbuf,mn:u64,mg:u64,mp:u64,my:u64,mc:u64,mpc:u64,mu:u64,mi:u64,mj:u64')
    same=h.eq(h.call('taddr','ms','mn','mi'),h.call('taddr','ms','mp','mj'));nj=h.op('int.add.wrap',('mj',h.c(1)))
    h.branch(same,'value(ms,mn,mg,mp,my,mc,mpc,mu,mi,mj)',f'search(ms,mn,mg,mp,my,mc,mpc,mu,mi,{nj})')
    h.block('value','vs:mutbuf,vn:u64,vg:u64,vp:u64,vy:u64,vc:u64,vpc:u64,vu:u64,vi:u64,vj:u64')
    word=h.call('tget','vs','vg','vi')
    h.branch(h.eq('vu',h.c(1)),f'store(vs,vn,vg,vp,vy,vc,vpc,vu,vi,vj,{word})',f'accumulate(vs,vn,vg,vp,vy,vc,vpc,vu,vi,vj,{word})')
    h.block('accumulate','acs:mutbuf,acn:u64,acg:u64,acp:u64,acy:u64,acc:u64,acpc:u64,acu:u64,aci:u64,acj:u64,acw:u64')
    before=h.call('tget','acs','acy','acj');value=h.call('rankn_as_strided_vjp_overlap_add',before,'acw',h.c(4))
    h.line(f'  jump store(acs,acn,acg,acp,acy,acc,acpc,acu,aci,acj,{value})')
    h.block('store','cs:mutbuf,cn:u64,cg:u64,cp:u64,cy:u64,cc:u64,cpc:u64,cu:u64,ci:u64,cj:u64,cw:u64')
    addr=h.call('taddr','cs','cy','cj');h.call('typed_store','cs',addr,h.c(8),'cw')
    clean=h.eq(h.call('getw','cs',h.c(0)),h.c(0));ni=h.op('int.add.wrap',('ci',h.c(1)))
    h.branch(clean,f'loop(cs,cn,cg,cp,cy,cc,cpc,cu,{ni})')
    h.block('done','dy:u64');h.ret('dy')
    h.block('bad','bs:mutbuf');h.ret(h.call('terror','bs',h.c(9)))
    return h.finish()
def construct():
    h=H('f64stridedview_construct_v1','r:readbuf,s:mutbuf,handle:u64,config:u64,minimum:u64,parent:u64')
    out=h.call('public_f64_empty_strided_view','r','s','handle','config','minimum');z=h.c(0)
    h.branch(h.op('compare.ne',(out,z),'bool'),f'fields(s,parent,{out})')
    h.block('fields','fs:mutbuf,fp:u64,fo:u64');pointer=h.call('dptr','fs','fo')
    owner=h.op('int.add.wrap',(pointer,h.c(64)));h.call('putw','fs',owner,'fo')
    req=h.op('int.add.wrap',(pointer,h.c(32)));h.call('putw','fs',req,h.c(1))
    recorded=h.call('record','fs','fo',h.c(44),'fp',h.c(0))
    h.branch(h.op('compare.ne',(recorded,h.c(0)),'bool'),'retain(fs,fp,fo)')
    h.block('retain','rs:mutbuf,rp:u64,ro:u64');retained=h.call('to_view_root_retain','rs','ro','rp')
    h.branch(h.eq(retained,h.c(1)),'validate(rs,ro)')
    h.block('validate','vs:mutbuf,vo:u64');valid=h.call('f64permview_valid_v1','vs','vo')
    h.branch(h.eq(valid,h.c(1)),'done(vo)','unsupported(vs)')
    h.block('done','result:u64');h.ret('result')
    h.block('unsupported','us:mutbuf');h.ret(h.call('terror','us',h.c(5)))
    return h.finish()

def once(raw,old,new):
    assert raw.count(old)==1,old[:160]
    out=raw.replace(old,new,1);assert out.replace(new,old,1)==raw;return out

def write(path,raw):
    if not isinstance(raw,bytes):raw=(json.dumps(raw,indent=2,sort_keys=True)+'\n').encode()
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as f:f.write(raw)
    assert path.read_bytes()==raw
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    raw=a.source.read_bytes();assert pin(raw)['sha256']=='b217d6dd49a0024ace0bfd92a5c908cb6ab5d79228a9e9a76336bb3595bb6e2c'
    f={m[1].decode():m[0]for m in re.finditer(rb'^fn (\w+)\([^\n]*\n.*?^end\n',raw,re.M|re.S)}
    old=b'  branch v47 b4(v27,v28,v29,v30,v31,v32,v33,v47) b5(v27,v28,v29,v30,v31,v32,v33)\n'
    new=b'''  tracked_source:u64 = call(v28,v32) {"function":"f64permview_source_v1"}
  tracked_one:u64 = const() {"value":1}
  tracked_f64:bool = compare.eq(tracked_source,tracked_one)
  branch tracked_f64 tracked_construct(v27,v28,v29,v30,v31,v32) original_requires(v27,v28,v29,v30,v31,v32,v33,v47)
block tracked_construct(tr:readbuf,ts:mutbuf,th:u64,tc:u64,tm:u64,tp:u64)
  tracked_view:u64 = call(tr,ts,th,tc,tm,tp) {"function":"f64stridedview_construct_v1"}
  ret(tracked_view)
block original_requires(v27:readbuf,v28:mutbuf,v29:u64,v30:u64,v31:u64,v32:u64,v33:u64,v47:bool)
  branch v47 b4(v27,v28,v29,v30,v31,v32,v33,v47) b5(v27,v28,v29,v30,v31,v32,v33)
'''
    changes={'to_strided_view':once(f['to_strided_view'],old,new),'f64permview_relation_v1':relation(),'f64permview_gradient_v1':gradient_map()}
    helpers={'f64stridedview_unique_v1':(unique(),16),'f64stridedview_construct_v1':(construct(),27)}
    a.output.mkdir(parents=True,exist_ok=False);edits=[];added=[]
    for name,body in changes.items():
        oldpath='inverses/'+name+'.old.hepta';newpath='inverses/'+name+'.new.hepta';write(a.output/oldpath,f[name]);write(a.output/newpath,body)
        edits.append(dict(function=name,original_file=oldpath,replacement_file=newpath,original=pin(f[name]),replacement=pin(body)))
    for name,(body,unit)in helpers.items():
        assert name not in f;path='helpers/'+name+'.hepta';write(a.output/path,body);added.append(dict(function=name,path=path,identity=pin(body),unit=unit))
    write(a.output/'source-change.json',dict(schema='heptatorch.f64-native-strided-view.delta.v1',previous=pin(raw),edits=edits,new_functions=added,numerical_qualification=False))
    print(json.dumps(dict(status='GENERATED_SOURCE_ONLY',edits=len(edits),new_functions=len(added))))
if __name__=='__main__':main()
