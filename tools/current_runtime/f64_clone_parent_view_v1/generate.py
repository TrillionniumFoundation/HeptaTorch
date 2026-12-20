"""Compose bounded native clone-parent view validation and VJP traversal."""
from pathlib import Path
import ast,hashlib,importlib.util,json,re
W=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-root-recovery-v1')
N=W/'f64-clone-parent-view-v1'
SOURCE=Path('/run/heptatorch-root-source-recovery2-v1/prepared-M/runtime.hepta')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b):
 if not isinstance(b,bytes):b=(json.dumps(b,indent=2,sort_keys=True)+'\n').encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as out:out.write(b)
 assert p.read_bytes()==b
def replace(b,old,new):
 assert b.count(old)==1,old
 out=b.replace(old,new,1);assert out.count(new)==1 and out.replace(new,old,1)==b
 return out
gp=W/'scan-view-integration-v1/f64-permute-v1/generate.py'
mod=importlib.util.module_from_spec(importlib.util.spec_from_file_location('original_hia_source_writer',gp))
exec(compile(gp.read_bytes(),str(gp),'exec'),mod.__dict__);H=mod.H
def parent_valid():
 h=H('f64cloneview_parent_v1','s:mutbuf,node:u64');h.line('  jump bounded(s,node,node)')
 h.block('bounded','bs:mutbuf,bn:u64,bb:u64')
 h.branch(h.op('compare.gt',('bb',h.c(0)),'bool'),'leaf(bs,bn,bb)')
 h.block('leaf','ls:mutbuf,ln:u64,lb:u64')
 h.branch(h.eq(h.call('f64leafviewad_previous_leaf_valid_v1','ls','ln'),h.c(1)),'yes()','clone(ls,ln,lb)')
 h.block('clone','cs:mutbuf,cn:u64,cb:u64')
 h.branch(h.eq(h.call('f64mmad2806_clone_valid','cs','cn'),h.c(1)),'fields(cs,cn,cb)')
 h.block('fields','fs:mutbuf,fnode:u64,fb:u64')
 checks=[h.eq(h.field('fs','fnode',40),h.c(17)),h.eq(h.call('is_dense','fs','fnode'),h.c(1)),
         h.op('compare.le',(h.field('fs','fnode',8),h.c(256)),'bool')]
 parent=h.field('fs','fnode',48)
 checks.extend([h.op('compare.gt',(parent,h.c(0)),'bool'),h.op('compare.lt',(parent,'fnode'),'bool')])
 budget=h.op('int.sub.wrap',('fb',h.c(1)));h.branch(h.all(checks),f'bounded(fs,{parent},{budget})')
 h.block('yes','');h.ret(h.c(1));return h.finish()
def accumulate():
 h=H('f64permview_accumulate_v1','s:mutbuf,node:u64,gradient:u64')
 mapped=h.call('f64permview_gradient_v1','s','node','gradient')
 h.branch(h.op('compare.ne',(mapped,h.c(0)),'bool'),f'retained(s,node,gradient,{mapped})')
 h.block('retained','rs:mutbuf,rn:u64,rg:u64,rm:u64')
 h.branch(h.eq(h.call('f64binaryad_retain','rs','rn','rg'),h.c(1)),'parent(rs,rn,rm)')
 h.block('parent','ps:mutbuf,pn:u64,pg:u64');p=h.field('ps','pn',48);h.line(f'  jump chain(ps,{p},pg,{p})')
 h.block('chain','cs:mutbuf,cn:u64,cg:u64,cb:u64')
 h.branch(h.op('compare.gt',('cb',h.c(0)),'bool'),'kind(cs,cn,cg,cb)')
 h.block('kind','ks:mutbuf,kn:u64,kg:u64,kb:u64');kind=h.field('ks','kn',40)
 h.branch(h.eq(kind,h.c(0)),'leaf(ks,kn,kg)',f'clone(ks,kn,kg,kb,{kind})')
 h.block('clone','vs:mutbuf,vn:u64,vg:u64,vb:u64,vk:u64')
 h.branch(h.eq('vk',h.c(17)),'retain_clone(vs,vn,vg,vb)')
 h.block('retain_clone','rcs:mutbuf,rcn:u64,rcg:u64,rcb:u64')
 h.branch(h.eq(h.call('f64binaryad_retain','rcs','rcn','rcg'),h.c(1)),'previous(rcs,rcn,rcg,rcb)')
 h.block('previous','prs:mutbuf,prn:u64,prg:u64,prb:u64');p=h.field('prs','prn',48)
 ok=h.all([h.op('compare.gt',(p,h.c(0)),'bool'),h.op('compare.lt',(p,'prn'),'bool')])
 budget=h.op('int.sub.wrap',('prb',h.c(1)));h.branch(ok,f'chain(prs,{p},prg,{budget})')
 h.block('leaf','fs:mutbuf,fnode:u64,fg:u64');g=h.call('f64inplacead_gradient_layout','fs','fnode','fg')
 h.branch(h.op('compare.ne',(g,h.c(0)),'bool'),f'assign(fs,fnode,{g})')
 h.block('assign','ass:mutbuf,asn:u64,asg:u64');h.ret(h.call('f64savedfix_accumulate_body','ass','asn','asg'))
 return h.finish()

def main():
 raw=SOURCE.read_bytes();assert pin(raw)['sha256']=='717caa8457086f975c93eea2e76f7d6fd9c3adc47f0faab13320e4f79c44759b'
 f={m[1].decode():m[0]for m in re.finditer(rb'^fn (\w+)\([^\n]*\n.*?^end\n',raw,re.M|re.S)}
 changes={}
 changes['f64permview_source_v1']=replace(f['f64permview_source_v1'],b'{"function":"f64leafviewad_previous_leaf_valid_v1"}',b'{"function":"f64cloneview_parent_v1"}')
 changes['f64permview_valid_v1']=replace(f['f64permview_valid_v1'],b'{"function":"f64mmad2806_previous_f64ad_node_valid"}',b'{"function":"f64cloneview_parent_v1"}')
 changes['f64permview_relation_v1']=replace(f['f64permview_relation_v1'],
    b'  pv71:bool = compare.eq(pv69,pv70)\n',
    b'  clone_parent_leaf:bool = compare.eq(pv69,pv70)\n'
    b'  clone_parent_tag:u64 = const() {"value":17}\n'
    b'  clone_parent_copy:bool = compare.eq(pv69,clone_parent_tag)\n'
    b'  pv71:bool = bool.or(clone_parent_leaf,clone_parent_copy)\n')
 # Reuse the complete owner-child census; retain the original clone/Saved checks.
 clone=f['f64mmad2806_clone_valid'];previous=f['f64mmad2806_previous_f64ad_node_valid']
 head=previous.split(b'block binding(',1)[0]
 head=replace(head,b'fn f64mmad2806_previous_f64ad_node_valid(',b'fn f64mmad2806_clone_valid(')
 head=replace(head,b'  rg_leaf:bool = compare.eq(rg_kind,rg_zero)\n',
    b'  rg_clone_tag:u64 = const() {"value":17}\n'
    b'  rg_leaf:bool = compare.eq(rg_kind,rg_clone_tag)\n')
 changes['f64mmad2806_clone_valid']=head+b'block binding('+clone.split(b'block binding(',1)[1]
 changes['f64permview_accumulate_v1']=accumulate()
 body=f['f64mmad2806_leaf_base'];block=body[body.index(b'block view_parent('):body.index(b'block original_start(')]
 returned=re.search(rb'^  ret\((\w+)\)\n',block,re.M);assert returned
 source_name=re.match(rb'block view_parent\((\w+):mutbuf',block)[1]
 changes['f64mmad2806_leaf_base']=replace(body,returned[0],b'  jump original_start('+source_name+b','+returned[1]+b')\n')
 assert len(changes)==6
 out=N/'delta-v1';rows=[]
 for name,body in changes.items():
  assert body!=f[name];old='inverses/'+name+'.old.hepta';new='inverses/'+name+'.new.hepta'
  save(out/old,f[name]);save(out/new,body)
  rows.append(dict(function=name,original_file=old,replacement_file=new,original=pin(f[name]),replacement=pin(body)))
 helper=parent_valid();helper_path='helpers/f64cloneview_parent_v1.hepta';save(out/helper_path,helper)
 save(out/'source-change.json',dict(schema='heptatorch.f64-clone-parent-view.source-change.v1',
      previous=pin(raw),edits=rows,new_functions=[dict(function='f64cloneview_parent_v1',path=helper_path,identity=pin(helper),unit=3)],
      source_only=True,native_executed=False,original_limits_unchanged=True,full_pytorch_rewrite_complete=False))
 parent=(W/'f64-matmul-view-ad-v1/prepare.py').read_bytes();prep=parent
 edits=[('926250861e2ee4ec96d0abd0ec469e83229fd713c7d088dd06599d9ce015f4b8','717caa8457086f975c93eea2e76f7d6fd9c3adc47f0faab13320e4f79c44759b'),
        ('d1caba58814172741d56c96c827c67a840384fe3e3ce3e68a91db5b553c0f55e','c0d503bee37beeaaf9db1256f003e257e63a66367b26863f2f94a57475deab52'),
        ('f64_matmul_view_native_v1','f64_clone_parent_view_native_v1'),
        ('heptatorch.f64-native-matmul-view.source.v1','heptatorch.f64-clone-parent-view.source.v1')]
 for old,new in edits:prep=replace(prep,old.encode(),new.encode())
 inverse=prep
 for old,new in reversed(edits):inverse=replace(inverse,new.encode(),old.encode())
 assert inverse==parent;ast.parse(prep);save(N/'prepare.py',prep);save(N/'parent-prepare.py',parent)
 save(N/'prepare-derivation.json',dict(original=pin(parent),derived=pin(prep),replacements=edits,whole_inverse_exact=True))
 print(json.dumps(dict(changed=list(changes),helpers=['f64cloneview_parent_v1'],spec=pin((out/'source-change.json').read_bytes())),sort_keys=True))
if __name__=='__main__':main()


