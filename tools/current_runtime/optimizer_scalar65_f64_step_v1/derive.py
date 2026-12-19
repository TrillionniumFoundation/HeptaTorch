#!/usr/bin/env python3
"""Compose an explicitly versioned F64-parameter/binary64-option Adam path."""
import argparse,difflib,hashlib,importlib.util,json,re,sys
from pathlib import Path
PARENT_SHA='9d55913cb8329170d00cdb3ae1fcaf7653493f78db6aa2fe7457b9c9ef563118'
MATH_SHA='d418862f789d745815f12eeb6ead197ce6bc038c6679a973e2856b0cf8a75792'
MAGIC=int.from_bytes(b'HTOPT065','little')
OLD_MAGIC=int.from_bytes(b'HTOPT064','little')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def rename(body,name):return re.sub(rb'^fn [A-Za-z_][A-Za-z_0-9]*\(',b'fn '+name.encode()+b'(',body,count=1)
def replace_once(body,old,new):
    old=old.encode() if isinstance(old,str) else old;new=new.encode() if isinstance(new,str) else new
    assert body.count(old)==1,(old,body.count(old));return body.replace(old,new,1)
def replace_calls(body,mapping):
    for old,new in mapping.items():
        a=('"function":"'+old+'"').encode();b=('"function":"'+new+'"').encode();assert a in body,old;body=body.replace(a,b)
    return body
def thread_scratch(body,name,threaded_calls):
    """Add one explicit borrowed scratch argument to complete CFG edges."""
    text=rename(body,name).decode();lines=text.splitlines();header=re.fullmatch(r'fn (\w+)\((.*)\) -> (.*) entry\((\w+)\)',lines[0]);assert header
    blocks=set(re.findall(r'^block (\w+)\(',text,re.M));start=header[4]
    lines[0]=f'fn {name}({header[2]},s65_scratch_{start}:mutbuf) -> {header[3]} entry({start})'
    current=None
    for i in range(1,len(lines)):
        line=lines[i];match=re.fullmatch(r'block (\w+)\((.*)\)',line)
        if match:
            current=match[1];args=match[2]+(',' if match[2] else '')+f's65_scratch_{current}:mutbuf';lines[i]=f'block {current}({args})';continue
        if current is None:continue
        if line.startswith('  jump ') or line.startswith('  branch '):
            def edge(m):
                assert m[1] in blocks;return m[1]+'('+m[2]+(',' if m[2] else '')+f's65_scratch_{current})'
            line=re.sub(r'(\w+)\(([^()]*)\)',edge,line)
        match=re.search(r'call\(([^()]*)\) \{"function":"([^"]+)"\}',line)
        if match and match[2] in threaded_calls:
            line=line[:match.start()]+f'call({match[1]},s65_scratch_{current}) '+json.dumps({'function':match[2]},separators=(',',':'))+line[match.end():]
        lines[i]=line
    return ('\n'.join(lines)+'\n').encode()
def full_diff(before,after):
    a=before.decode().splitlines(True);b=after.decode().splitlines(True);ops=difflib.SequenceMatcher(a=a,b=b,autojunk=False).get_opcodes()
    edits=[dict(kind=tag,before_first=i,before_last=j,after_first=k,after_last=l,before=''.join(a[i:j]),after=''.join(b[k:l])) for tag,i,j,k,l in ops if tag!='equal']
    new=a[:]
    for e in reversed(edits):assert ''.join(new[e['before_first']:e['before_last']])==e['before'];new[e['before_first']:e['before_last']]=e['after'].splitlines(True)
    assert ''.join(new).encode()==after
    old=b[:]
    for e in reversed(edits):assert ''.join(old[e['after_first']:e['after_last']])==e['after'];old[e['after_first']:e['after_last']]=e['before'].splitlines(True)
    assert ''.join(old).encode()==before
    return edits

def define_helpers(Fn):
    class StateFn(Fn):
        def get(self,s,at,read=False):return self.call('getr' if read else 'getw',s,self.const(at) if type(at) is int else at)
        def put(self,s,at,value):return self.call('putw',s,self.const(at) if type(at) is int else at,value)
    result=[]
    f=StateFn('adam_scalar65_abs',['u64']);f.ret(f.bit('and',f.start[0],0x7fffffffffffffff));result.append(f)
    f=StateFn('adam_scalar65_config',['mutbuf','u64','u64','u64','mutbuf']);s,group,kind,n,work=f.start
    beta1=f.get(s,f.add(group,8));status=f.call('pow192_power',work,beta1,n)
    f.branch(f.cmp('eq',status,0),'second',[s,group,kind,n,work],'failed',[s])
    s,group,kind,n,work=f.block('second',['mutbuf','u64','u64','u64','mutbuf']);power1=f.call('pow192_round',work,f.const(0));beta2=f.get(s,f.add(group,16));status=f.call('pow192_power',work,beta2,n)
    f.branch(f.cmp('eq',status,0),'write',[s,group,kind,work,power1],'failed',[s])
    s,group,kind,work,power1=f.block('write',['mutbuf','u64','u64','mutbuf','u64']);power2=f.call('pow192_round',work,f.const(0))
    for i in range(5):f.put(s,2080+i*8,f.get(s,f.add(group,i*8)))
    f.put(s,2120,f.sub(kind,257));one=f.const(0x3ff0000000000000)
    f.put(s,2128,f.call('sub64',one,power1));f.put(s,2136,f.call('sub64',one,power2));f.put(s,2144,f.get(s,f.add(group,48)));f.ret(f.const(2080))
    s,=f.block('failed',['mutbuf']);f.ret(f.call('terror',s,f.const(4)));result.append(f)
    f=StateFn('adam_scalar65_preflight',['mutbuf','u64','mutbuf']);s,blob,work=f.start
    size=f.cast(f.op('buffer.len',[work],'usize'),'u64');f.branch(f.cmp('ge',size,128),'begin',[s,blob],'capacity',[s])
    s,=f.block('capacity',['mutbuf']);f.ret(f.call('terror',s,f.const(3)))
    s,blob=f.block('begin',['mutbuf','u64']);count=f.get(s,f.add(blob,8));f.jump('loop',s,blob,count,f.const(0))
    s,blob,count,i=f.block('loop',['mutbuf','u64','u64','u64']);f.branch(f.cmp('lt',i,count),'parameter',[s,blob,count,i],'done',[])
    s,blob,count,i=f.block('parameter',['mutbuf','u64','u64','u64']);entry=f.call('owned_adam_entry_at',s,blob,i);node=f.get(s,entry);incarnation=f.get(s,f.add(entry,8));valid=f.call('private_tensor',s,node,incarnation)
    f.branch(f.cmp('ne',valid,0),'dtype',[s,blob,count,i,node],'invalid',[s])
    s,blob,count,i,node=f.block('dtype',['mutbuf','u64','u64','u64','u64']);dtype=f.call('tensor_dtype',s,node)
    f.branch(f.cmp('eq',dtype,4),'next',[s,blob,count,i],'unsupported',[s])
    s,blob,count,i=f.block('next',['mutbuf','u64','u64','u64']);f.jump('loop',s,blob,count,f.add(i,1))
    f.block('done');f.ret(f.const(1))
    s,=f.block('invalid',['mutbuf']);f.ret(f.call('terror',s,f.const(9)))
    s,=f.block('unsupported',['mutbuf']);f.ret(f.call('terror',s,f.const(4)));result.append(f)
    f=StateFn('adam_scalar65_step',['mutbuf','u64','mutbuf']);s,handle,work=f.start;wide=f.call('adam_scalar64_handle_format',s,handle)
    f.branch(f.cmp('ne',wide,0),'wide',[s,handle,work],'previous',[s,handle])
    s,handle=f.block('previous',['mutbuf','u64']);f.ret(f.call('owned_adam_step',s,handle))
    s,handle,work=f.block('wide',['mutbuf','u64','mutbuf']);blob=f.call('adam_scalar64_blob',s,handle)
    f.branch(f.cmp('ne',blob,0),'preflight',[s,handle,work,blob],'failed',[])
    s,handle,work,blob=f.block('preflight',['mutbuf','u64','mutbuf','u64']);ok=f.call('adam_scalar65_preflight',s,blob,work)
    f.branch(f.cmp('ne',ok,0),'execute',[s,handle,work],'failed',[])
    s,handle,work=f.block('execute',['mutbuf','u64','mutbuf']);f.ret(f.call('adam_scalar65_step_loop',s,handle,work))
    f.block('failed');f.ret(f.const(0));result.append(f)
    f=StateFn('adam_scalar65_optimizer_command',['readbuf','mutbuf','mutbuf','u64','u64','u64','mutbuf']);r,o,s,at,offset,count,work=f.start;op=f.get(r,at,True)
    enabled=f.op('bool.and',[f.cmp('ge',op,71),f.cmp('le',op,79)],'bool')
    f.branch(enabled,'wide',[r,o,s,at,offset,count,work],'previous',[r,o,s,at,offset,count])
    a=f.block('wide',['readbuf','mutbuf','mutbuf','u64','u64','u64','mutbuf']);f.ret(f.call('adam_scalar65_command',*a))
    a=f.block('previous',['readbuf','mutbuf','mutbuf','u64','u64','u64']);f.ret(f.call('owned_optimizer_command',*a));result.append(f)
    for name,types,returns,selected,previous in [('entry',['readbuf','mutbuf','mutbuf','mutbuf'],['u32'],'adam_scalar65_versioned_entry','adam_scalar65_previous_entry'),('frame_valid',['readbuf'],['u64'],'adam_scalar65_frame_valid','adam_scalar65_previous_frame_valid')]:
        f=StateFn(name,types,returns);args=f.start;size=f.op('buffer.len',[args[0]],'usize');enough=f.op('compare.ge',[size,f.const(8,'usize')],'bool');f.branch(enough,'identify',args,'previous',args)
        args=f.block('identify',types);magic=f.get(args[0],0,True);f.branch(f.cmp('eq',magic,MAGIC),'selected',args,'previous',args)
        args=f.block('selected',types);f.ret(f.call(selected,*args,ty=returns[0]))
        args=f.block('previous',types);f.ret(f.call(previous,*args,ty=returns[0]));result.append(f)
    return {f.name:f.text().encode() for f in result}

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for arg in ('parent','math-source','math-generator','checkers','output'):p.add_argument('--'+arg,type=Path,required=True)
    a=p.parse_args();a.output.mkdir(exist_ok=False,parents=True);(a.output/'functions').mkdir();(a.output/'originals').mkdir()
    parent=a.parent.read_bytes();math_source=a.math_source.read_bytes();assert pin(parent)['sha256']==PARENT_SHA and pin(math_source)['sha256']==MATH_SHA
    B=module(a.checkers/'basis-dense-builder.py','scalar65_dense');C=module(a.checkers/'basis-source-checker.py','scalar65_source');S=module(a.checkers/'basis-ssa-slot-checker.py','scalar65_slots')
    generator=module(a.math_generator,'scalar65_math_generator');basis=B.parse_source(parent);old=basis['definitions'];assert len(old)==3759
    math=B.parse_source(re.sub(rb'^exports\([^\n]+\)\n',b'',math_source,flags=re.M))['definitions']
    added=define_helpers(generator.Fn);clones=[]
    def clone(original,new,body=None):
        assert new not in old and new not in added;before=old[original];after=rename(before,new) if body is None else rename(body,new)
        added[new]=after;clones.append(dict(original=original,derived=new,before=pin(before),after=pin(after),edits=full_diff(before,after)));(a.output/'originals'/(original+'.hepta')).write_bytes(before)
    for n in ['pow192_get','pow192_put','pow192_mul','pow192_round','pow192_underflow','pow192_power']:
        assert n not in old and n not in added;added[n]=math[n]
    clone('entry','adam_scalar65_previous_entry');clone('frame_valid','adam_scalar65_previous_frame_valid')
    frame=replace_once(old['adam_scalar64_frame_valid'],str(OLD_MAGIC),str(MAGIC));clone('adam_scalar64_frame_valid','adam_scalar65_frame_valid',frame)
    ve=replace_calls(old['adam_scalar64_versioned_entry'],{'adam_scalar64_frame_valid':'adam_scalar65_frame_valid','adam_scalar64_ua_entry':'adam_scalar65_ua_entry'});clone('adam_scalar64_versioned_entry','adam_scalar65_versioned_entry',ve)
    ua=replace_calls(old['adam_scalar64_ua_entry'],{'adam_scalar64_frame_valid':'adam_scalar65_frame_valid'})
    ua=replace_once(ua,'call(v366,v367,v368,v391,v374,v372) {"function":"owned_optimizer_command"}','call(v366,v367,v368,v391,v374,v372,v369) {"function":"adam_scalar65_optimizer_command"}')
    clone('adam_scalar64_ua_entry','adam_scalar65_ua_entry',ua)
    command=replace_calls(old['adam_scalar64_command'],{'owned_adam_step':'adam_scalar65_step'})
    command=thread_scratch(command,'adam_scalar65_command',{'adam_scalar65_step'});clone('adam_scalar64_command','adam_scalar65_command',command)
    gradient=replace_once(old['adam_f64_gradient'],'  decay64:u64 = call(decay32) {"function":"widen32"}\n','')
    gradient=re.sub(rb'\bdecay64\b',b'decay32',gradient);gradient=re.sub(rb'\bdecay32\b',b'decay_word',gradient)
    gradient=replace_calls(gradient,{'absf':'adam_scalar65_abs'});clone('adam_f64_gradient','adam_scalar65_gradient',gradient)
    parameter=old['adam_f64_parameter']
    for name,value in [('lr64','v33'),('decay64','v27')]:
        parameter=replace_once(parameter,f'  {name}:u64 = call({value}) {{"function":"widen32"}}\n','');parameter=re.sub(rb'\b'+name.encode()+rb'\b',value.encode(),parameter)
    parameter=replace_calls(parameter,{'absf':'adam_scalar65_abs'});clone('adam_f64_parameter','adam_scalar65_parameter',parameter)
    for original,new in [('adam_f64_element','adam_scalar65_element'),('adam_f64_amsgrad_element4','adam_scalar65_amsgrad_element4')]:
        body,count=re.subn(rb'  (\w+)_carrier32:u64 = ([^\n]+)\n  \1:u64 = call\(\1_carrier32\) \{"function":"widen32"\}\n',lambda m:b'  '+m[1]+b':u64 = '+m[2]+b'\n',old[original]);assert count==6,(original,count)
        body=replace_calls(body,{'adam_f64_gradient':'adam_scalar65_gradient','adam_f64_parameter':'adam_scalar65_parameter'});clone(original,new,body)
    selector=replace_calls(old['owned_amsgrad_element'],{'adam_f64_element':'adam_scalar65_element','adam_f64_amsgrad_element4':'adam_scalar65_amsgrad_element4'});clone('owned_amsgrad_element','adam_scalar65_amsgrad_element',selector)
    ready=replace_once(old['owned_adam_versions_ready'],'  v5:u64 = const() {"value":2}','  v5:u64 = const() {"value":258}')
    ready=replace_calls(ready,{'absf':'adam_scalar65_abs'});clone('owned_adam_versions_ready','adam_scalar65_versions_ready',ready)
    versions=replace_once(old['adam_versions'],'{"value":2147483647}','{"value":9223372036854775807}');clone('adam_versions','adam_scalar65_versions',versions)
    versions=replace_calls(old['owned_amsgrad_versions'],{'adam_versions':'adam_scalar65_versions'});clone('owned_amsgrad_versions','adam_scalar65_amsgrad_versions',versions)
    apply=replace_calls(old['owned_adam_apply'],{'owned_adam_versions_ready':'adam_scalar65_versions_ready','owned_adam_config':'adam_scalar65_config','owned_amsgrad_element':'adam_scalar65_amsgrad_element','owned_amsgrad_versions':'adam_scalar65_amsgrad_versions'})
    marker=b'  v132:u64 = call(v119,v121,v131,v127) {"function":"adam_scalar65_config"}\n';assert apply.count(marker)==1
    start=apply.index(marker)+len(marker);end=apply.index(b'block b13(',start);tail=apply[start:end]
    names={'v119':'s65_ready_state','v123':'s65_ready_parameter','v124':'s65_ready_descriptor','v125':'s65_ready_key','v126':'s65_ready_step','v132':'s65_ready_config'}
    for original,new in names.items():tail=re.sub(rb'\b'+original.encode()+rb'\b',new.encode(),tail)
    guard=b'  s65_config_zero:u64 = const() {"value":0}\n  s65_config_bad:bool = compare.eq(v132,s65_config_zero)\n  branch s65_config_bad s65_config_failed() s65_config_ready(v119,v123,v124,v125,v126,v132)\nblock s65_config_failed()\n  s65_failed_zero:u64 = const() {"value":0}\n  ret(s65_failed_zero)\nblock s65_config_ready(s65_ready_state:mutbuf,s65_ready_parameter:u64,s65_ready_descriptor:u64,s65_ready_key:u64,s65_ready_step:u64,s65_ready_config:u64)\n'
    apply=apply[:start]+guard+tail+apply[end:];apply=thread_scratch(apply,'adam_scalar65_apply',{'adam_scalar65_config'});clone('owned_adam_apply','adam_scalar65_apply',apply)
    loop=replace_calls(old['adam_scalar64_previous_owned_adam_step'],{'owned_adam_apply':'adam_scalar65_apply'});loop=thread_scratch(loop,'adam_scalar65_step_loop',{'adam_scalar65_apply'});clone('adam_scalar64_previous_owned_adam_step','adam_scalar65_step_loop',loop)
    current=dict(old);current['entry']=added.pop('entry');current['frame_valid']=added.pop('frame_valid');assert not(set(current)&set(added));current.update(added)
    source=b'hia-asm.v1 hepta.hia.program.v8 combined_scalar65_storage_v1\n'+b''.join(current.values());(a.output/'aggregate.hepta').write_bytes(source)
    parsed=B.parse_source(source)
    for name,body in parsed['definitions'].items():C.check_function(name,body)
    slots=S.inspect_source(source,B)
    assert all(parsed['definitions'][n]==body for n,body in old.items() if n not in ('entry','frame_valid'))
    restored={n:(rename(parsed['definitions']['adam_scalar65_previous_'+n],n) if n in ('entry','frame_valid') else parsed['definitions'][n]) for n in old}
    assert parent.split(b'\n',1)[0]+b'\n'+b''.join(restored.values())==parent
    definitions=parsed['definitions'];external={}
    for name,body in definitions.items():
        for match in re.finditer(rb'call\(([^()]*)\) \{"function":"([^"]+)"\}',body):
            callee=match[2].decode();count=len(match[1].split(b',')) if match[1] else 0
            if callee in definitions:
                header=definitions[callee].split(b'\n',1)[0];params=header.split(b'(',1)[1].split(b')',1)[0];arity=len(params.split(b',')) if params else 0;assert count==arity,(name,callee,count,arity)
            else:external.setdefault(callee,set()).add(count)
    for name in list(added)+['entry','frame_valid']:(a.output/'functions'/(name+'.hepta')).write_bytes(definitions[name])
    report=dict(schema='heptatorch.scalar65.complete-source.v1',status='PASS_COMPLETE_SOURCE_GRAMMAR_SSA_INVERSES',parent=pin(parent),source=pin(source),math_source=pin(math_source),functions=len(definitions),unchanged_parent_functions=len(old)-2,added_functions=sorted(added),changed_functions=['entry','frame_valid'],highest_ssa_slot=max(x['highest_ssa_slot'] for x in slots),whole_parent_inverse=True,whole_clones=clones,external_calls={k:sorted(v) for k,v in sorted(external.items())},native_executed=False,full_pytorch_rewrite_complete=False)
    (a.output/'derivation.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='whole_clones'},sort_keys=True))

if __name__=='__main__':main()
