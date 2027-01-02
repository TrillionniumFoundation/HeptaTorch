#!/usr/bin/env python3
"""Add a scoped F32 rank-N sum derivative while preserving the a79 forward ABI.

The contribution allocator, scalar-seed rules, retained scalar capture, complete
leaf accumulation bodies, view backward, and command cleanup are existing HIA.
No numerical operation is implemented by this Python source constructor.
"""
import argparse
import hashlib
import importlib.util
import json
import re
from pathlib import Path

PARENT = {'bytes':16319537,'sha256':'a79df63b3cced8f984d7b64284a66887917775521b783c0f1b6b2e82b547358a'}
GENERATOR = Path(__file__).resolve().parents[1] / 'GENERATE_PATCH.v3.py'
GENERATOR_PIN = {'bytes':18142,'sha256':'cf2db6c9d8c9a80d454d022c470ea33d63bfbe810c9a90a559a490222e8b276b'}
PREFIX = 'sum32_rankn_'
HIGH = 'normalization_cast_high_r46_v1'
INTERFACE = 'layernorm_interface_r46_v1'

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    if isinstance(raw, str): raw = raw.encode()
    return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),
            'git_blob_sha':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()}

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()

def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        need(stream.write(raw)==len(raw), 'whole exclusive write')
    need(path.read_bytes()==raw, 'whole readback')

def one(text, before, after):
    need(text.count(before)==1, 'unique full edit '+before[:60])
    result=text.replace(before, after)
    need(result.count(after)==1 and result.replace(after,before)==text, 'full edit inverse')
    return result

need({k:pin(GENERATOR.read_bytes())[k] for k in GENERATOR_PIN}==GENERATOR_PIN,
     'complete frozen H emitter before import')
spec=importlib.util.spec_from_file_location('_frozen_rankn_H',GENERATOR)
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
H=module.H

def parent_valid():
    h=H(PREFIX+'parent_v2',[('s','mutbuf'),('node','u64')])
    s,n=h.block('entry');z=h.c(0);limit=h.read(s,h.c(8));status=h.read(s,z)
    bounds=h.both(h.cmp('gt',n,z),h.cmp('lt',n,limit))
    h.branch(h.both(bounds,h.cmp('eq',status,z)),'fields',[s,n],'no',[])
    s,n=h.block('fields');p=h.call('dptr',s,n);r=h.read(s,p);dt=h.read(s,p,576);req=h.read(s,p,32);kind=h.read(s,p,40)
    ranks=h.both(h.cmp('ge',r,h.c(5)),h.cmp('le',r,h.c(64)))
    scope=h.both(ranks,h.both(h.cmp('eq',dt,h.c(0)),h.cmp('eq',req,h.c(1))))
    h.branch(scope,'kind',[s,n,kind],'no',[])
    s,n,k=h.block('kind',[('s','mutbuf'),('node','u64'),('kind','u64')])
    h.branch(h.cmp('eq',k,h.c(0)),'leaf',[s,n],'view',[s,n])
    s,n=h.block('leaf');h.ret(h.call('scanad3845_leaf',s,n))
    s,n=h.block('view');h.ret(h.call('stridedretain60025_view_valid',s,n))
    h.block('no',[]);h.ret(h.c(0));return h.text()

def output_parent():
    h=H(PREFIX+'output_parent_v2',[('s','mutbuf'),('node','u64')])
    s,n=h.block('entry');z=h.c(0);limit=h.read(s,h.c(8));status=h.read(s,z)
    bounds=h.both(h.cmp('gt',n,z),h.cmp('lt',n,limit))
    h.branch(h.both(bounds,h.cmp('eq',status,z)),'fields',[s,n],'no',[])
    s,n=h.block('fields');p=h.call('dptr',s,n);r=h.read(s,p);dt=h.read(s,p,576);req=h.read(s,p,32);kind=h.read(s,p,40);parent=h.read(s,p,48)
    z=h.c(0);scalar=h.both(h.cmp('eq',r,z),h.cmp('eq',dt,z));tracked=h.both(h.cmp('eq',req,h.c(1)),h.cmp('eq',kind,h.c(7)))
    prior=h.both(h.cmp('gt',parent,z),h.cmp('lt',parent,n))
    h.branch(h.both(h.both(scalar,tracked),prior),'parent',[s,n,parent],'no',[])
    sig=[('s','mutbuf'),('node','u64'),('parent','u64')]
    s,n,p=h.block('parent',sig);pv=h.call(PREFIX+'parent_v2',s,p)
    h.branch(h.cmp('eq',pv,h.c(1)),'output',[s,n,p],'no',[])
    s,n,p=h.block('output',sig);v=h.call('valid',s,n)
    h.branch(h.cmp('eq',v,h.c(1)),'yes',[p],'no',[])
    (p,)=h.block('yes',[('parent','u64')]);h.ret(p)
    h.block('no',[]);h.ret(h.c(0));return h.text()

def expand_seed():
    h=H(PREFIX+'expand_seed_v2',[('s','mutbuf'),('parent','u64'),('seed','u64')])
    s,p,g=h.block('entry');out=h.call('stridedretain60025_gradient_allocate',s,p)
    h.branch(h.cmp('ne',out,h.c(0)),'prepare',[s,p,g,out],'no',[])
    s,p,g,out=h.block('prepare',[('s','mutbuf'),('parent','u64'),('seed','u64'),('out','u64')])
    d=h.call('dptr',s,p);count=h.read(s,d,8);word=h.call('cumprodad3845_load',s,g,h.c(0),h.c(4));status=h.read(s,h.c(0))
    z=h.c(0);h.branch(h.cmp('eq',status,z),'loop',[s,out,count,word,z],'no',[])
    sig=[('s','mutbuf'),('out','u64'),('count','u64'),('word','u64'),('index','u64')]
    s,out,count,word,i=h.block('loop',sig)
    h.branch(h.cmp('lt',i,count),'write',[s,out,count,word,i],'done',[out])
    s,out,count,word,i=h.block('write',sig);stored=h.call('cumprodad3845_store',s,out,i,h.c(4),word);one_=h.c(1);nxt=h.add(i,one_)
    h.branch(h.cmp('eq',stored,one_),'loop',[s,out,count,word,nxt],'no',[])
    (out,)=h.block('done',[('out','u64')]);h.ret(out)
    h.block('no',[]);h.ret(h.c(0));return h.text()

def backward():
    sig=[('s','mutbuf'),('node','u64'),('seed','u64'),('retain','u64'),('context','u64')]
    h=H(PREFIX+'backward_v2',sig);s,n,g,retain,ctx=h.block('entry')
    h.branch(h.cmp('le',retain,h.c(1)),'scope',[s,n,g,retain],'bad_retain',[s])
    work=[('s','mutbuf'),('node','u64'),('seed','u64'),('retain','u64')]
    s,n,g,retain=h.block('scope',work);parent=h.call(PREFIX+'output_parent_v2',s,n)
    h.branch(h.cmp('ne',parent,h.c(0)),'seed',[s,n,g,retain,parent],'bad_scope',[s])
    sig5=work+[('parent','u64')]
    s,n,g,retain,p=h.block('seed',sig5);incoming=h.call('normalization_cast_seed_r46_v1',s,n,g)
    h.branch(h.cmp('ne',incoming,h.c(0)),'capture',[s,n,incoming,retain,p],'no',[])
    s,n,g,retain,p=h.block('capture',sig5);captured=h.call('normalization_cast_capture_r46_v1',s,n,g,h.c(0))
    h.branch(h.cmp('eq',captured,h.c(1)),'expand',[s,n,g,retain,p],'no',[])
    s,n,g,retain,p=h.block('expand',sig5);expanded=h.call(PREFIX+'expand_seed_v2',s,p,g)
    h.branch(h.cmp('ne',expanded,h.c(0)),'kind',[s,g,retain,p,expanded],'no',[])
    sig6=[('s','mutbuf'),('seed','u64'),('retain','u64'),('parent','u64'),('expanded','u64')]
    s,g,retain,p,e=h.block('kind',sig6);d=h.call('dptr',s,p);kind=h.read(s,d,40)
    h.branch(h.cmp('eq',kind,h.c(0)),'leaf',[s,g,retain,p,e],'view',[s,g,retain,p,e])
    s,g,retain,p,e=h.block('leaf',sig6);result=h.call(PREFIX+'accumulate_v2',s,p,e,h.c(1))
    h.branch(h.cmp('eq',result,h.c(1)),'retire_contribution',[s,g,e],'no',[])
    s,g,retain,p,e=h.block('view',sig6);result=h.call('stridedretain60025_backward',s,p,e,retain)
    h.branch(h.cmp('eq',result,h.c(1)),'retire_contribution',[s,g,e],'no',[])
    s,g,e=h.block('retire_contribution',[('s','mutbuf'),('seed','u64'),('expanded','u64')]);retired=h.call('rankn_cast_ad_retire_gradient_r46_v1',s,e)
    h.branch(h.cmp('eq',retired,h.c(1)),'retire_seed',[s,g],'no',[])
    s,g=h.block('retire_seed',[('s','mutbuf'),('seed','u64')]);h.ret(h.call('rankn_cast_ad_retire_gradient_r46_v1',s,g))
    (s,)=h.block('bad_retain',[('s','mutbuf')]);h.ret(h.call('terror',s,h.c(4)))
    (s,)=h.block('bad_scope',[('s','mutbuf')]);h.ret(h.call('terror',s,h.c(9)))
    h.block('no',[]);h.ret(h.c(0));return h.text()

def command():
    sig=[('r','readbuf'),('o','mutbuf'),('s','mutbuf'),('rec','u64'),('at','u64'),('floor','u64')]
    h=H(PREFIX+'command_v2',sig);r,o,s,rec,at,floor=h.block('entry');op=h.call('getr',r,rec)
    h.branch(h.cmp('eq',op,h.c(63328)),'version',[r,o,s,rec,at,floor],'previous',[r,o,s,rec,at,floor])
    r,o,s,rec,at,floor=h.block('version');v=h.call('getr',r,h.add(rec,h.c(8)))
    h.branch(h.cmp('eq',v,h.c(2)),'format',[r,o,s,rec,at],'previous',[r,o,s,rec,at,floor])
    r,o,s,rec,at,floor=h.block('previous');h.ret(h.call(PREFIX+'command_v1',r,o,s,rec,at,floor))
    work=sig[:-1];r,o,s,rec,at=h.block('format',work);z=h.c(0);combined=z
    for off in (24,32,40,48,56):combined=h.op('bit.or',combined,h.call('getr',r,h.add(rec,h.c(off))))
    h.branch(h.cmp('eq',combined,z),'lookup',[r,o,s,rec,at],'bad',[o,s,at])
    r,o,s,rec,at=h.block('lookup',work);handle=h.call('getr',r,h.add(rec,h.c(16)));n=h.call('rankn_previous_public_node',s,handle);z=h.c(0)
    h.branch(h.cmp('ne',n,z),'admit',[o,s,at,n],'reply',[o,s,at,z])
    osig=[('o','mutbuf'),('s','mutbuf'),('at','u64'),('node','u64')]
    o,s,at,n=h.block('admit',osig);admitted=h.call(PREFIX+'parent_v2',s,n)
    h.branch(h.cmp('eq',admitted,h.c(1)),'forward',[o,s,at,n],'bad',[o,s,at])
    o,s,at,n=h.block('forward',osig);floor=h.read(s,h.c(8));y=h.call(PREFIX+'tensor_v2',s,n);z=h.c(0)
    h.branch(h.cmp('ne',y,z),'publish',[o,s,at,floor,y],'reply',[o,s,at,z])
    o,s,at,floor,y=h.block('publish',[('o','mutbuf'),('s','mutbuf'),('at','u64'),('floor','u64'),('y','u64')]);handle=h.call('publish_tensor',s,y);finished=h.call('finish_command',s,floor);z=h.c(0)
    h.jump('reply',o,s,at,h.sel(h.cmp('ne',finished,z),handle,z))
    o,s,at=h.block('bad',[('o','mutbuf'),('s','mutbuf'),('at','u64')]);h.call('terror',s,h.c(7));h.jump('reply',o,s,at,h.c(0))
    o,s,at,value=h.block('reply',[('o','mutbuf'),('s','mutbuf'),('at','u64'),('value','u64')]);h.ret(h.call('native_softmin_protocol_reply',s,o,at,h.c(63328),value,h.c(0)))
    return h.text()

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--runtime',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    a=parser.parse_args();need(not a.output.exists(),'fresh candidate')
    raw=a.runtime.read_bytes();need({k:pin(raw)[k]for k in PARENT}==PARENT,'complete a79 parent')
    text=raw.decode();matches=list(re.finditer(r'^fn (\w+)\(',text,re.M))
    fs={m[1]:text[m.start():matches[i+1].start() if i+1<len(matches) else len(text)].strip()+'\n' for i,m in enumerate(matches)}
    need(len(fs)==4693,'complete original function population')
    need({k:pin(GENERATOR.read_bytes())[k] for k in GENERATOR_PIN}==GENERATOR_PIN,'frozen H emitter identity')
    bodies={};derivations=[]
    def add(body,unit,origin=None):
        name=re.match(r'fn (\w+)\(',body)[1]
        need(name not in fs and name not in bodies,'new private function')
        bodies[name]={'name':name,'unit':unit,'body':body,'content':pin(body)}
        if origin is not None:derivations.append(origin)
    clones={
        'scanad3845_accumulate':PREFIX+'accumulate_v2',
        'scanad3845_accumulate_leaf':PREFIX+'accumulate_leaf_v2',
        'scanad3845_allocate':PREFIX+'allocate_v2',
        'scanad3845_accumulate_fill':PREFIX+'accumulate_fill_v2',
        'scanad3845_copy':PREFIX+'copy_v2',
        'r43_local_getw_scan3920v1_21':PREFIX+'getw_v2',
    }
    for source,target in clones.items():
        before=fs[source];after=before;edits=[]
        for old,new in clones.items():
            header='fn '+old+'(';callee='"function":"'+old+'"'
            for oldpart,newpart in ((header,'fn '+new+'('),(callee,'"function":"'+new+'"')):
                if oldpart in after:
                    edits.append({'before':oldpart,'after':newpart,'count':after.count(oldpart)})
                    after=after.replace(oldpart,newpart)
        reverse=after
        for e in reversed(edits):reverse=reverse.replace(e['after'],e['before'])
        need(reverse==before,'whole private clone inverse')
        add(after,HIGH,{'kind':'complete-private-clone','source':source,'target':target,'before':before,'after':after,'edits':edits})
    for body in (parent_valid(),output_parent(),expand_seed(),backward()):add(body,HIGH)
    before=fs['normalization_cast_direct_r46_v1'];after=before
    after=one(after,'fn normalization_cast_direct_r46_v1(', 'fn '+PREFIX+'direct_v2(')
    after=one(after,'"function":"normalization_cast_backward_r46_v1"','"function":"'+PREFIX+'backward_v2"')
    add(after,HIGH,{'kind':'complete-direct-wrapper','source':'normalization_cast_direct_r46_v1','before':before,'after':after})
    before=fs['sum32_rankn_tensor_v1'];after=before;edits=[]
    pairs=[
      ('fn sum32_rankn_tensor_v1(', 'fn sum32_rankn_tensor_v2('),
      ('scalar(entry_s,rn5)', 'scalar(entry_s,entry_node,rn5)'),
      ('scalar(sum_s,rn28)', 'scalar(sum_s,sum_node,rn28)'),
      ('block scalar(scalar_s:mutbuf,scalar_bits:u64)', 'block scalar(scalar_s:mutbuf,scalar_parent:u64,scalar_bits:u64)'),
      ('  rn36:u64 = call(scalar_s,rn35,rn35,rn35) {"function":"tnew"}', '  rnb_req:u64 = const() {"value":1}\n  rn36:u64 = call(scalar_s,rn35,rn35,rnb_req) {"function":"tnew"}'),
      ('store(scalar_s,rn36,scalar_bits)', 'store(scalar_s,scalar_parent,rn36,scalar_bits)'),
      ('block store(store_s:mutbuf,store_y:u64,store_bits:u64)', 'block store(store_s:mutbuf,store_parent:u64,store_y:u64,store_bits:u64)'),
      ('  ret(store_y)', '  rnb_kind:u64 = const() {"value":7}\n  rnb_zero:u64 = const() {"value":0}\n  rnb_recorded:u64 = call(store_s,store_y,rnb_kind,store_parent,rnb_zero) {"function":"record"}\n  ret(rnb_recorded)'),
    ]
    for old,new in pairs:after=one(after,old,new);edits.append({'before':old,'after':new})
    add(after,INTERFACE,{'kind':'complete-forward-tensor-clone','source':'sum32_rankn_tensor_v1','before':before,'after':after,'edits':edits})
    add(command(),INTERFACE)
    changed=[]
    name='normalization_cast_maybe_direct_r46_v1';before=fs[name];after=before
    old='branch hok selected(hs,hn,hseed,hretain) previous()'
    new='branch hok selected(hs,hn,hseed,hretain) sum_rankn_check(hs,hn,hseed,hretain)'
    after=one(after,old,new)
    extra='''block sum_rankn_check(sr_s:mutbuf,sr_n:u64,sr_seed:u64,sr_retain:u64)
  sr_parent:u64 = call(sr_s,sr_n) {"function":"sum32_rankn_output_parent_v2"}
  sr_zero:u64 = const() {"value":0}
  sr_selected:bool = compare.ne(sr_parent,sr_zero)
  branch sr_selected sum_rankn_execute(sr_s,sr_n,sr_seed,sr_retain) previous()
block sum_rankn_execute(sx_s:mutbuf,sx_n:u64,sx_seed:u64,sx_retain:u64)
  sx_result:u64 = call(sx_s,sx_n,sx_seed,sx_retain) {"function":"sum32_rankn_direct_v2"}
  ret(sx_result)
'''
    after=one(after,'end\n',extra+'end\n')
    changed.append({'name':name,'unit':HIGH,'before':before,'after':after,'edits':[{'before':old,'after':new},{'before':'end\n','after':extra+'end\n'}]})
    name='command';before=fs[name];old='"function":"sum32_rankn_command_v1"';new='"function":"sum32_rankn_command_v2"';after=one(before,old,new)
    changed.append({'name':name,'unit':'scan3920v1_28','before':before,'after':after,'edits':[{'before':old,'after':new}]})
    for c in changed:
        c['before_content']=pin(c['before']);c['after_content']=pin(c['after'])
    patch={'schema':'heptatorch.f32-rankn-sum.backward.complete-source-patch.v1',
      'parent_runtime':pin(raw),'generator':pin(Path(__file__).read_bytes()),'H_emitter':pin(GENERATOR.read_bytes()),
      'changed':changed,'new_functions':list(bodies.values()),'complete_body_derivations':derivations,
      'scope':{'dtype':'Float32','input_rank':[5,64],'operation':'full-element sum','wire':[63328,2],
        'parent':'original full scanad leaf or original full stridedretain view predicate',
        'view_backward':'original finite/count<=4096 full provider; no wider qualification',
        'forward_v1_preserved':True,'old_backward_success_paths_preserved':True,
        'retained_output':'original scalar capture','leaf_accumulation':'full original bodies with private names',
        'view_accumulation':'full original stridedretain60025_backward',
        'new_native_or_model_execution':False,'higher_order_autograd':False}}
    put(a.output/'COMPLETE_PATCH.json',encode(patch))
    for name,row in bodies.items():put(a.output/'new-functions'/(name+'.hepta'),row['body'].encode())
    for c in changed:
        put(a.output/'changed-functions'/(c['name']+'.before.hepta'),c['before'].encode())
        put(a.output/'changed-functions'/(c['name']+'.after.hepta'),c['after'].encode())
    print(json.dumps({'patch':pin(encode(patch)),'new_functions':len(bodies),'changed_functions':[c['name']for c in changed]}))

if __name__=='__main__':main()
