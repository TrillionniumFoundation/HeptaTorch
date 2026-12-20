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

def selected():
    h=H('f64permview_valid_v1','s:mutbuf,node:u64')
    result=h.call('f64permview_plain_v1','s','node')
    h.branch(h.eq(result,h.c(1)),'parent(s,node)')
    h.block('parent','ps:mutbuf,pn:u64')
    parent=h.field('ps','pn',48)
    h.ret(h.call('f64mmad2806_previous_f64ad_node_valid','ps',parent))
    return h.finish()

def source_admit():
    h=H('f64permview_source_v1','s:mutbuf,node:u64')
    result=h.call('f64leafviewad_previous_leaf_valid_v1','s','node')
    h.branch(h.eq(result,h.c(1)),'layout(s,node)')
    h.block('layout','ls:mutbuf,ln:u64')
    checks=[h.eq(h.field('ls','ln',off),h.c(0)) for off in (408,664)]
    checks.append(h.eq(h.call('is_dense','ls','ln'),h.c(1)))
    good=h.all(checks);h.ret(h.op('select',(good,h.c(1),h.c(0))))
    return h.finish()

def relation():
    h=H('f64permview_relation_v1','s:mutbuf,node:u64');z=h.c(0)
    checks=[h.eq(h.field('s','node',off),h.c(want)) for off,want in
            ((32,1),(40,44),(56,0),(72,1),(80,0),(88,0),(280,0),(296,0),(408,1),(664,1))]
    parent=h.field('s','node',48)
    checks += [h.op('compare.gt',(parent,z),'bool'),h.op('compare.lt',(parent,'node'),'bool'),h.eq(h.field('s','node',640),parent)]
    h.branch(h.all(checks),f'parent(s,node,{parent})')
    h.block('parent','ps:mutbuf,pn:u64,pp:u64')
    good=h.call('f64ad_geometry','ps','pp')
    h.branch(h.eq(good,h.c(1)),'layout(ps,pn,pp)')
    h.block('layout','ls:mutbuf,ln:u64,lp:u64')
    checks=[h.eq(h.field('ls','lp',off),h.c(want)) for off,want in ((32,1),(40,0),(408,0),(664,0))]
    rank=h.field('ls','ln',0);count=h.field('ls','ln',8)
    checks += [h.eq(rank,h.field('ls','lp',0)),h.eq(count,h.field('ls','lp',8)),h.op('compare.le',(count,h.c(256)),'bool')]
    checks += [h.eq(h.field('ls','ln',232),h.field('ls','lp',232)),h.eq(h.call('is_dense','ls','lp'),h.c(1))]
    checks += [h.eq(h.call('to_view_base_node','ls','ln'),'lp')]
    checks += [h.op('compare.le',(h.field('ls','ln',656),h.call('tversion','ls','ln')),'bool')]
    zero=h.c(0);h.branch(h.all(checks),f'axis(ls,ln,lp,{rank},{zero},{zero})')
    h.block('axis','axs:mutbuf,axn:u64,axp:u64,axrank:u64,axi:u64,axmask:u64')
    more=h.op('compare.lt',('axi','axrank'),'bool');zero=h.c(0)
    h.branch(more,f'search(axs,axn,axp,axrank,axi,axmask,{zero})','yes()')
    h.block('search','ss:mutbuf,sn:u64,sp:u64,srank:u64,si:u64,smask:u64,sj:u64')
    more=h.op('compare.lt',('sj','srank'),'bool');h.branch(more,'match(ss,sn,sp,srank,si,smask,sj)')
    h.block('match','ms:mutbuf,mn:u64,mp:u64,mrank:u64,mi:u64,mmask:u64,mj:u64')
    one=h.c(1);bit=h.op('int.shl.checked',(one,'mj'))
    unused=h.eq(h.op('bit.and',('mmask',bit)),h.c(0))
    eight=h.c(8);vi=h.op('int.mul.wrap',('mi',eight));pi=h.op('int.mul.wrap',('mj',eight))
    vd=h.op('int.add.wrap',(h.c(96),vi));pd=h.op('int.add.wrap',(h.c(96),pi))
    vs=h.op('int.add.wrap',(h.c(128),vi));ps=h.op('int.add.wrap',(h.c(128),pi))
    matched=h.all([unused,h.eq(h.field('ms','mn',vd),h.field('ms','mp',pd)),h.eq(h.field('ms','mn',vs),h.field('ms','mp',ps))])
    ni=h.op('int.add.wrap',('mi',one));nj=h.op('int.add.wrap',('mj',one));mask=h.op('bit.or',('mmask',bit))
    h.branch(matched,f'axis(ms,mn,mp,mrank,{ni},{mask})',f'search(ms,mn,mp,mrank,mi,mmask,{nj})')
    h.block('yes','');h.ret(h.c(1));return h.finish()

def gradient_map():
    h=H('f64permview_gradient_v1','s:mutbuf,node:u64,gradient:u64')
    good=h.call('f64permview_valid_v1','s','node')
    h.branch(h.eq(good,h.c(1)),'allocate(s,node,gradient)','bad(s)')
    h.block('allocate','als:mutbuf,aln:u64,alg:u64')
    parent=h.field('als','aln',48);count=h.field('als','aln',8)
    result=h.call('f64ad_empty_like','als',parent);zero=h.c(0)
    h.branch(h.op('compare.ne',(result,zero),'bool'),f'loop(als,aln,alg,{parent},{result},{count},{zero})')
    h.block('loop','ls:mutbuf,ln:u64,lg:u64,lp:u64,ly:u64,lc:u64,li:u64')
    more=h.op('compare.lt',('li','lc'),'bool');zero=h.c(0)
    h.branch(more,f'search(ls,ln,lg,lp,ly,lc,li,{zero})','done(ly)')
    h.block('search','ss:mutbuf,sn:u64,sg:u64,sp:u64,sy:u64,sc:u64,si:u64,sj:u64')
    h.branch(h.op('compare.lt',('sj','sc'),'bool'),'match(ss,sn,sg,sp,sy,sc,si,sj)','bad(ss)')
    h.block('match','ms:mutbuf,mn:u64,mg:u64,mp:u64,my:u64,mc:u64,mi:u64,mj:u64')
    same=h.eq(h.call('taddr','ms','mn','mi'),h.call('taddr','ms','mp','mj'))
    nj=h.op('int.add.wrap',('mj',h.c(1)))
    h.branch(same,'copy(ms,mn,mg,mp,my,mc,mi,mj)',f'search(ms,mn,mg,mp,my,mc,mi,{nj})')
    h.block('copy','cs:mutbuf,cn:u64,cg:u64,cp:u64,cy:u64,cc:u64,ci:u64,cj:u64')
    word=h.call('tget','cs','cg','ci');addr=h.call('taddr','cs','cy','cj')
    h.call('typed_store','cs',addr,h.c(8),word)
    clean=h.eq(h.call('getw','cs',h.c(0)),h.c(0));ni=h.op('int.add.wrap',('ci',h.c(1)))
    h.branch(clean,f'loop(cs,cn,cg,cp,cy,cc,{ni})')
    h.block('done','dy:u64');h.ret('dy')
    h.block('bad','bs:mutbuf');h.ret(h.call('terror','bs',h.c(9)))
    return h.finish()

def replace_once(raw,old,new):
    assert raw.count(old)==1,old[:180]
    out=raw.replace(old,new,1)
    assert out.replace(new,old,1)==raw
    return out

def write(path,raw):
    if not isinstance(raw,bytes):raw=(json.dumps(raw,indent=2,sort_keys=True)+'\n').encode()
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:out.write(raw)
    assert path.read_bytes()==raw

def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    raw=a.source.read_bytes()
    assert pin(raw)['sha256']=='2248d9d06784e5daadbfb277581bb7aaa69c43b48c8b0cbb0dfad83d4cf4449e'
    f={m[1].decode():m[0] for m in re.finditer(rb'^fn (\w+)\([^\n]*\n.*?^end\n',raw,re.M|re.S)}
    helpers={}
    for body in (relation(),selected(),source_admit(),gradient_map()):
        name=re.match(rb'fn (\w+)',body)[1].decode();helpers[name]=body
    plain=f['f64leafview_plain_state_v1'].split(b'block kind(',1)[0]
    plain=replace_once(plain,b'fn f64leafview_plain_state_v1(',b'fn f64permview_plain_v1(')
    plain+=b'''block kind(kind_s:mutbuf,kind_node:u64,kind_p:u64)
  relation:u64 = call(kind_s,kind_node) {"function":"f64permview_relation_v1"}
  ret(relation)
block no()
  absent:u64 = const() {"value":0}
  ret(absent)
end
'''
    helpers['f64permview_plain_v1']=plain
    changes={}
    b=f['rankn_views_admit']
    old=b'block start(b0:mutbuf,b1:u64)\n'
    new=b'''block start(fps:mutbuf,fpn:u64)
  fpvalid:u64 = call(fps,fpn) {"function":"f64permview_source_v1"}
  fpone:u64 = const() {"value":1}
  fpok:bool = compare.eq(fpvalid,fpone)
  branch fpok yes() original_start(fps,fpn)
block original_start(b0:mutbuf,b1:u64)
'''
    b=replace_once(b,old,new)
    changes['rankn_views_admit']=replace_once(b,b'fn rankn_views_admit(b0:mutbuf,b1:u64)',b'fn rankn_views_admit(fps:mutbuf,fpn:u64)')
    b=f['rankn_views_tensor']
    b=replace_once(b,b'branch created retain(de_s,de_source,output) failed()',b'branch created edge_select(de_s,de_source,output) failed()')
    old=b'block retain(re_s:mutbuf,re_source:u64,re_output:u64)\n'
    new=b'''block edge_select(es:mutbuf,en:u64,eo:u64)
  edge_source:u64 = call(es,en) {"function":"f64permview_source_v1"}
  edge_one:u64 = const() {"value":1}
  edge_tracked:bool = compare.eq(edge_source,edge_one)
  branch edge_tracked edge_record(es,en,eo) retain(es,en,eo)
block edge_record(ers:mutbuf,ern:u64,ero:u64)
  edge_p:u64 = call(ers,ero) {"function":"dptr"}
  edge_req_off:u64 = const() {"value":32}
  edge_req_at:u64 = int.add.wrap(edge_p,edge_req_off)
  edge_req:u64 = const() {"value":1}
  edge_set:u64 = call(ers,edge_req_at,edge_req) {"function":"putw"}
  edge_kind:u64 = const() {"value":44}
  edge_zero:u64 = const() {"value":0}
  edge_recorded:u64 = call(ers,ero,edge_kind,ern,edge_zero) {"function":"record"}
  edge_ok:bool = compare.ne(edge_recorded,edge_zero)
  branch edge_ok retain(ers,ern,ero) failed()
block retain(re_s:mutbuf,re_source:u64,re_output:u64)
'''
    changes['rankn_views_tensor']=replace_once(b,old,new)
    b=f['f64mmad2806_previous_f64ad_node_valid']
    old=b'  branch rc_valid retained_flags(rc_s,rc_node,rc_p,rc_held,rc_end,rc_index,rc_total,rc_requires,rc_child) no()\n'
    new=b'''  branch rc_valid retained_flags(rc_s,rc_node,rc_p,rc_held,rc_end,rc_index,rc_total,rc_requires,rc_child) retained_permutation(rc_s,rc_node,rc_p,rc_held,rc_end,rc_index,rc_total,rc_requires,rc_child)
block retained_permutation(rps:mutbuf,rpn:u64,rpp:u64,rph:u64,rpe:u64,rpi:u64,rpt:u64,rpr:u64,rpc:u64)
  rpvalid:u64 = call(rps,rpi) {"function":"f64permview_plain_v1"}
  rpone:u64 = const() {"value":1}
  rpok:bool = compare.eq(rpvalid,rpone)
  branch rpok retained_flags(rps,rpn,rpp,rph,rpe,rpi,rpt,rpr,rpc) no()
'''
    b=replace_once(b,old,new)
    old=b'  ra_leaf:bool = compare.eq(ra_kind_word,ra_zero)\n'
    new=b'''  ra_plain_leaf:bool = compare.eq(ra_kind_word,ra_zero)
  ra_permute_tag:u64 = const() {"value":44}
  ra_permute:bool = compare.eq(ra_kind_word,ra_permute_tag)
  ra_leaf:bool = bool.or(ra_plain_leaf,ra_permute)
'''
    changes['f64mmad2806_previous_f64ad_node_valid']=replace_once(b,old,new)
    b=f['f64ad_node_valid']
    old=b'  branch sum_view_ok yes() sum_geometry(view_s,view_node,view_node)\n'
    new=b'''  branch sum_view_ok yes() permutation(view_s,view_node)
block permutation(fps:mutbuf,fpn:u64)
  fpvalid:u64 = call(fps,fpn) {"function":"f64permview_valid_v1"}
  fpone:u64 = const() {"value":1}
  fpok:bool = compare.eq(fpvalid,fpone)
  branch fpok yes() sum_geometry(fps,fpn,fpn)
'''
    b=replace_once(b,old,new)
    old=b'  branch sum_previous_ok yes() sum_parent_next(sum_pvs,sum_pvnode,sum_pvremaining)\n'
    new=b'''  branch sum_previous_ok yes() sum_parent_permutation(sum_pvs,sum_pvnode,sum_pvremaining)
block sum_parent_permutation(spps:mutbuf,sppn:u64,sppremaining:u64)
  sppvalid:u64 = call(spps,sppn) {"function":"f64permview_valid_v1"}
  sppone:u64 = const() {"value":1}
  sppok:bool = compare.eq(sppvalid,sppone)
  branch sppok yes() sum_parent_next(spps,sppn,sppremaining)
'''
    changes['f64ad_node_valid']=replace_once(b,old,new)
    b=f['f64ad_chain_check']
    old=b'  cl_selected:bool = compare.eq(cl_op,cl_tag)\n'
    new=b'''  cl_clone:bool = compare.eq(cl_op,cl_tag)
  cl_permute_tag:u64 = const() {"value":44}
  cl_permute:bool = compare.eq(cl_op,cl_permute_tag)
  cl_selected:bool = bool.or(cl_clone,cl_permute)
'''
    changes['f64ad_chain_check']=replace_once(b,old,new)
    b=f['f64mixed3128_linear_step']
    old=b'block start(s:mutbuf,node:u64,gradient:u64,computed:u64)\n'
    new=b'''block start(fps:mutbuf,fpn:u64,fpg:u64,fpc:u64)
  fpvalid:u64 = call(fps,fpn) {"function":"f64permview_valid_v1"}
  fpone:u64 = const() {"value":1}
  fpok:bool = compare.eq(fpvalid,fpone)
  branch fpok permutation(fps,fpn,fpg) original_start(fps,fpn,fpg,fpc)
block permutation(fms:mutbuf,fmn:u64,fmg:u64)
  fmresult:u64 = call(fms,fmn,fmg) {"function":"f64permview_gradient_v1"}
  ret(fmresult)
block original_start(s:mutbuf,node:u64,gradient:u64,computed:u64)
'''
    b=replace_once(b,old,new)
    changes['f64mixed3128_linear_step']=replace_once(b,b'fn f64mixed3128_linear_step(s:mutbuf,node:u64,gradient:u64,computed:u64)',b'fn f64mixed3128_linear_step(fps:mutbuf,fpn:u64,fpg:u64,fpc:u64)')
    a.output.mkdir(parents=True,exist_ok=False)
    edits=[]
    for name,body in changes.items():
        old_path='inverses/'+name+'.old.hepta';new_path='inverses/'+name+'.new.hepta'
        write(a.output/old_path,f[name]);write(a.output/new_path,body)
        edits.append(dict(function=name,original_file=old_path,replacement_file=new_path,original=pin(f[name]),replacement=pin(body)))
    added=[]
    for name,body in helpers.items():
        assert name not in f;path='helpers/'+name+'.hepta';write(a.output/path,body)
        added.append(dict(function=name,path=path,identity=pin(body),unit=16 if name=='f64permview_gradient_v1' else 3))
    write(a.output/'source-change.json',dict(schema='heptatorch.f64-native-permutation-view.delta.v1',previous=pin(raw),edits=edits,new_functions=added,numerical_qualification=False))
    print(json.dumps(dict(status='GENERATED_SOURCE_ONLY',edits=len(edits),new_functions=len(added))))

if __name__=='__main__':main()
