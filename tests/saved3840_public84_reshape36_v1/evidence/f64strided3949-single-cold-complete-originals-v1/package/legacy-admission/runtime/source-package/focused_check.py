#!/usr/bin/env python3
"""Execute complete HIA census bodies over a bounded, zero-filled word model.

Only getw/putw/so_uget/so_uput are memory primitives. Every validator,
descriptor address, slot lookup and Saved identity body is interpreted.
This is source-domain evidence, not a public-runtime or Owner qualification.
"""
import argparse, copy, hashlib, importlib.util, json, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
MASK = (1 << 64) - 1
HIGH = 1 << 63

def module(path):
    spec = importlib.util.spec_from_file_location('saved3840_basis', path)
    result = importlib.util.module_from_spec(spec); spec.loader.exec_module(result)
    return result

P = module(HERE/'basis-focused-checker.py')
D = module(HERE/'derive.py')

class VM:
    def __init__(self, bodies, words=None, owner=None):
        self.bodies = bodies; self.words = words or {}; self.owner = owner or {}
        self.cache = {}; self.steps = 0; self.writes = []; self.calls = {}
    def run(self, name, args, depth=0):
        assert depth <= 128, 'source interpreter call bound'
        self.calls[name] = self.calls.get(name, 0) + 1
        if name in ('getw', 'so_uget'):
            assert args[0] == 'state' and args[1] % 8 == 0
            return (self.words if name == 'getw' else self.owner).get(args[1], 0)
        if name in ('putw', 'so_uput'):
            assert args[0] == 'state' and args[1] % 8 == 0
            data = self.words if name == 'putw' else self.owner
            data[args[1]] = args[2] & MASK
            self.writes.append((name, args[1], args[2] & MASK))
            return 0
        if name not in self.cache:
            self.cache[name] = P.parse(self.bodies[name])
        head, blocks, types = self.cache[name]
        at = head[4]
        assert len(args) == len(blocks[at]['params'])
        values = {n: v for (n, _), v in zip(blocks[at]['params'], args)}
        while True:
            transferred = False
            for line in blocks[at]['body']:
                self.steps += 1
                assert self.steps <= 1000000, 'source interpreter instruction bound'
                m = re.fullmatch(r'(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?', line)
                if m:
                    name, typ, op, arguments, rawattrs = m.groups()
                    a = [] if not arguments else [values[x] for x in arguments.split(',')]
                    attrs = {} if not rawattrs else json.loads(rawattrs)
                    if op == 'const': v = attrs['value']
                    elif op == 'call': v = self.run(attrs['function'], a, depth+1)
                    elif op.startswith('compare.'):
                        v = {'eq':lambda:a[0]==a[1], 'ne':lambda:a[0]!=a[1],
                             'lt':lambda:a[0]<a[1], 'le':lambda:a[0]<=a[1],
                             'gt':lambda:a[0]>a[1], 'ge':lambda:a[0]>=a[1]}[op[8:]]()
                    elif op == 'bool.and': v = bool(a[0] and a[1])
                    elif op == 'bool.or': v = bool(a[0] or a[1])
                    elif op == 'bool.not': v = not a[0]
                    elif op == 'bit.or': v = a[0] | a[1]
                    elif op == 'bit.and': v = a[0] & a[1]
                    elif op == 'bit.xor': v = a[0] ^ a[1]
                    elif op == 'int.add.wrap': v = (a[0]+a[1]) & MASK
                    elif op == 'int.sub.wrap': v = (a[0]-a[1]) & MASK
                    elif op == 'int.mul.wrap': v = (a[0]*a[1]) & MASK
                    elif op in ('int.shl.checked', 'int.shr.checked'):
                        assert 0 <= a[1] < 64
                        v = (a[0] << a[1]) & MASK if op == 'int.shl.checked' else a[0] >> a[1]
                    elif op == 'int.div.checked': assert a[1] != 0; v = a[0] // a[1]
                    elif op == 'int.rem.checked': assert a[1] != 0; v = a[0] % a[1]
                    elif op == 'select': v = a[1] if a[0] else a[2]
                    elif op == 'int.cast': v = a[0] & ((1 << (64 if typ == 'usize' else int(typ[1:]))) - 1)
                    elif op == 'buffer.len': assert a == ['state']; v = 16777216
                    else: raise ValueError('unsupported actual HIA operation '+op)
                    values[name] = v
                    continue
                m = re.fullmatch(r'branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)', line)
                if m:
                    target, expressions = (m[2],m[3]) if values[m[1]] else (m[4],m[5])
                else:
                    m = re.fullmatch(r'jump (\w+)\(([^)]*)\)', line)
                    if m: target, expressions = m[1],m[2]
                    else:
                        m = re.fullmatch(r'ret\((\w+)\)', line)
                        if m: return values[m[1]]
                        raise ValueError('unsupported actual HIA terminator '+line)
                actual = [] if not expressions else [values[x] for x in expressions.split(',')]
                assert len(actual) == len(blocks[target]['params'])
                values = {n:v for (n,_),v in zip(blocks[target]['params'],actual)}
                at = target; transferred = True; break
            assert transferred, 'missing terminator'

def ptr(n): return 1048576 + 672*n
def token(kind, index=1, generation=1): return (generation << 32) | (kind << 24) | index
def slot(kind, index=1): return 128 + ((kind-1)*16+index-1)*64

def state():
    w = {0:0, 8:3, 4096:1048576}; o = {16:16}
    for kind,index in [(1,1),(2,1),(2,2),(3,1),(5,1),(5,2),(6,1)]:
        q=slot(kind,index);o[q]=1;o[q+8]=1
    # Data and the runtime-owned 32-byte binary-Saved payload have separate Storage.
    for index,data,size in [(1,8192,4),(2,12288,32)]:
        q=slot(2,index);o[q+16]=data;o[q+24]=size;o[q+40]=1;o[q+48]=1
    q=slot(3);o[q+16]=0;o[q+24]=1
    q=slot(1);o[q+16]=token(2);o[q+24]=token(3);o[q+32]=0;o[q+40]=4;o[q+48]=1
    for index in (1,2):
        q=slot(5,index);o[q+16]=token(2);o[q+24]=token(3);o[q+32]=0;o[q+40]=0;o[q+48]=4;o[q+56]=0
    q=slot(6);o[q+16]=token(2,2);o[q+24]=1
    p=ptr(1)
    for offset,value in {0:0,8:1,16:HIGH+8192,32:1,40:0,64:1,88:2,96:0,192:token(1),208:4,
                         216:token(2),224:token(3),232:0,240:1,304:1,320:1,576:0,600:2}.items():w[p+offset]=value
    p=ptr(2)
    for offset,value in {8:1,32:1,40:3,48:1,56:1,72:1,80:1,280:token(5,1),288:token(5,2),
                         304:1,320:2,576:0,584:token(6),592:HIGH+12288}.items():w[p+offset]=value
    w[HIGH+12288]=1;w[HIGH+12296]=1;w[HIGH+12304]=1;w[HIGH+12312]=1
    return w,o

def evaluate(bodies, words, owner, name='f32savedfill3836_metadata', node=1):
    vm=VM(bodies,copy.deepcopy(words),copy.deepcopy(owner))
    result=vm.run(name,['state',node])
    return result,vm

def check_domains(old, new):
    base_w,base_o=state();rows=[];all_calls=set()
    def check(label,w,o,want,baseline=None):
        result,vm=evaluate(new,w,o)
        assert result==want,(label,result,want)
        assert not vm.writes,(label,'census mutated state',vm.writes)
        if baseline is not None:assert evaluate(old,w,o)[0]==baseline
        all_calls.update(vm.calls)
        rows.append({'name':label,'result':result,'expected':want,'steps':vm.steps,'writes':len(vm.writes)})
    check('two_distinct_Saved_slots_same_parent_two_edges',base_w,base_o,1,0)
    for current in (1,2,4294967295):
        o=copy.deepcopy(base_o);o[slot(3)+16]=current
        check('old_Saved_snapshot_retained_current_version_'+str(current),base_w,o,1,0)
    w=copy.deepcopy(base_w)
    for offset in (88,208,600):w[ptr(1)+offset]=0
    w[ptr(2)+304]=0
    check('zero_incoming_and_zero_Saved',w,base_o,1,1)
    w=copy.deepcopy(base_w);w[ptr(2)+40]=1
    for offset in (280,288,584,592):w[ptr(2)+offset]=0
    w[ptr(1)+600]=0;w[ptr(1)+208]=2
    check('two_graph_edges_without_binary_Saved',w,base_o,1,1)
    # The complete old writer, twice, establishes the additional retains.
    w=copy.deepcopy(base_w);w[ptr(1)+208]=2;w[ptr(1)+600]=0
    creator=VM(new,w,copy.deepcopy(base_o))
    for edge in (0,1):
        assert creator.run('binary_saved_retain_one',['state',HIGH+12288,edge,1,token(5,edge+1)])==1
    assert [creator.words[ptr(1)+x] for x in (88,600,208)]==[2,2,4]
    check('state_after_two_complete_original_binary_saved_retains',creator.words,creator.owner,1,0)
    counters={'writer':'binary_saved_retain_one','calls':2,'before':[2,0,2],'after':[2,2,4],
              'fields':[88,600,208],'writes':creator.writes,'steps':creator.steps}
    # Genuine tracked leaf-view state: root is untracked, older, and retained.
    vw=copy.deepcopy(base_w);vo=copy.deepcopy(base_o);vw[8]=4
    for offset in range(0,672,8):vw[ptr(3)+offset]=vw.get(ptr(1)+offset,0)
    for offset,value in {32:0,64:3,88:0,192:token(1,2),208:0,320:1,600:0}.items():vw[ptr(3)+offset]=value
    for offset in range(0,64,8):vo[slot(1,2)+offset]=vo.get(slot(1)+offset,0)
    vo[slot(1,2)+48]=3
    vw[ptr(1)+320]=2;vw[ptr(2)+320]=3
    vw[HIGH+12296]=2;vw[HIGH+12312]=2
    view_vm=VM(new,vw,vo)
    assert view_vm.run('to_view_root_retain',['state',1,3])==1
    # The existing leaf opt-in flag is the caller's unchanged precondition.
    view_vm.words[ptr(1)+664]=3
    check('genuine_leaf_view_with_two_Saved_and_untracked_root',view_vm.words,view_vm.owner,1,0)
    for current in (1,2):
        o=copy.deepcopy(view_vm.owner);o[slot(3)+16]=current
        check('view_Saved_retained_after_version_'+str(current),view_vm.words,o,1,0)
    # These real writers use the same 600 and 208 counters but are not Saved.
    extra_writers=[]
    for writer in ('dtype_mask_retain','history_accumulator_retain','to_view_root_retain'):
        w=copy.deepcopy(base_w);w[8]=4;w[ptr(3)+304]=1;w[ptr(3)+320]=3
        if writer=='to_view_root_retain':
            w[ptr(3)+408]=1;w[ptr(3)+216]=token(2);w[ptr(3)+224]=token(3)
        vm=VM(new,w,copy.deepcopy(base_o))
        result=vm.run(writer,['state',3,1])
        assert result==1,(writer,result)
        assert [vm.words[ptr(1)+x] for x in (88,600,208)]==[2,3,5]
        check('reject_real_extra_'+writer,vm.words,vm.owner,0)
        masked=copy.deepcopy(vm.words)
        masked[ptr(1)+600]=2;masked[ptr(1)+208]=4
        check('reject_real_extra_'+writer+'_even_with_Saved_only_counters',masked,vm.owner,0)
        if writer=='to_view_root_retain':
            masked[ptr(3)+664]=0
            check('reject_actual_child_root_even_with_bad_flags_and_masked_counts',masked,vm.owner,0)
        extra_writers.append({'writer':writer,'result':result,'counts':[2,3,5],'writes':vm.writes,'steps':vm.steps})
    # 608 is a discriminated field: public reverse snapshots and tagged routes
    # are not private accumulator references. These cases prove only this
    # metadata predicate's role discrimination, not a global-state certificate.
    for public,raw in [(1,1),(0,65537),(0,131073),(0,196609),(1,131073)]:
        w=copy.deepcopy(base_w);w[8]=4
        for field,value in {304:1,320:3,240:public,608:raw,624:1}.items():w[ptr(3)+field]=value
        check('nonretainer_608_public_'+str(public)+'_raw_'+str(raw),w,base_o,1)
    # A dead descriptor is outside the live retain census, even with old bytes.
    w=copy.deepcopy(base_w);w[8]=4
    for field,value in {304:0,640:1,584:1,608:1}.items():w[ptr(3)+field]=value
    check('dead_descriptor_stale_reference_bytes_are_not_live_retains',w,base_o,1)
    # Full graph and Saved recounts reject even arithmetically consistent lies.
    changes=[('wrong_graph_count',{88:1,600:2,208:3}),('wrong_saved_count',{88:2,600:1,208:3}),
             ('phantom_graph_count',{88:3,600:2,208:5}),('phantom_saved_count',{88:2,600:3,208:5}),
             ('understated_total',{208:3}),('overstated_total',{208:5}),
             ('wrapped_sum',{88:MASK,600:3,208:2}),('over_uint32',{88:4294967296,600:2,208:4294967298}),
             ('nonzero_scratch',{616:1})]
    for label,fields in changes:
        w=copy.deepcopy(base_w)
        for offset,value in fields.items():w[ptr(1)+offset]=value
        check(label,w,base_o,0)
    negatives=[('wrong_source_incarnation','w',HIGH+12296,2),
               ('second_source_incarnation','w',HIGH+12312,2),
               ('missing_node_nonzero_incarnation','w',HIGH+12288,0),
               ('target_not_live','w',ptr(1)+304,0),('target_private_hold_missing','w',ptr(1)+240,0),
               ('owner_not_later_than_parent','w',ptr(2)+320,1),
               ('owner_requires_false','w',ptr(2)+32,0),('owner_freed_Saved','w',ptr(2)+328,1),
               ('owner_wrong_kind','w',ptr(2)+40,1),('owner_wrong_dtype','w',ptr(2)+576,4),
               ('missing_first_Saved','w',ptr(2)+280,0),
               ('stale_Saved_generation','o',slot(5),2),('dead_Saved','o',slot(5)+8,0),
               ('wrong_Saved_storage','o',slot(5)+16,token(2,2)),
               ('wrong_Saved_version_identity','o',slot(5)+24,token(3,2)),
               ('wrong_Saved_offset','o',slot(5)+40,4),('copied_Saved_in_binary_table','o',slot(5)+56,1),
               ('wrong_payload_bytes','o',slot(2,2)+24,24),
               ('wrong_payload_pointer','w',ptr(2)+592,HIGH+12296),
               ('dead_payload_hold','o',slot(6)+8,0)]
    for label,kind,address,value in negatives:
        w=copy.deepcopy(base_w);o=copy.deepcopy(base_o)
        (w if kind=='w' else o)[address]=value
        result,vm=evaluate(new,w,o)
        assert result==0,(label,result)
        # Existing binary_saved_base may record the original error 9 on bad identities.
        assert all(name=='putw' and at==0 and value==9 for name,at,value in vm.writes), (label,vm.writes)
        rows.append({'name':label,'result':result,'expected':0,'steps':vm.steps,'writes':vm.writes})
        all_calls.update(vm.calls)
    # A different Version object must be refused even when it is itself live.
    # This distinguishes identity equality from Saved's earlier liveness check.
    w=copy.deepcopy(base_w);o=copy.deepcopy(base_o);q=slot(3,2)
    for offset,value in {0:1,8:1,16:0,24:1}.items():o[q+offset]=value
    o[slot(5)+24]=token(3,2)
    check('wrong_live_Saved_version_object_identity',w,o,0)
    # A different in-bounds Saved offset is distinct from an invalid Storage range.
    w=copy.deepcopy(base_w);o=copy.deepcopy(base_o)
    o[slot(2)+24]=8;o[slot(5)+40]=4
    check('wrong_in_bounds_Saved_offset',w,o,0)
    return {'cases':rows,'constructor_counter_trace':counters,'other_retainer_traces':extra_writers,
            'fully_interpreted_calls':sorted(all_calls),'positive':sum(x['expected']==1 for x in rows),
            'negative':sum(x['expected']==0 for x in rows)}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--parent',type=Path,required=True)
    ap.add_argument('--candidate',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args();parent=a.parent.read_bytes();candidate=a.candidate.read_bytes()
    assert D.pin(parent)==D.PARENT
    old={n:b.decode() for n,b in D.functions(parent).items()};new={n:b.decode() for n,b in D.functions(candidate).items()}
    selected=['f32savedfill3836_metadata','f32savedfill3838_incoming_valid','f32savedfill3840_saved_refs','f32savedfill3840_retained_valid']
    structure={}
    for name in selected:
        h,blocks,types=P.parse(new[name]);calls=P.call_abis(new[name],new)
        structure[name]={'body':D.pin(new[name].encode()),'blocks':len(blocks),'SSA':len(types),'calls':calls}
    domains=check_domains(old,new)
    report={'status':'PASS_FOCUSED_SOURCE_ONLY','parent':D.pin(parent),'candidate':D.pin(candidate),
            'structure':structure,'baseline_Saved_rejected':True,'new_Saved_accepted':True,
            'domains':domains,'word_memory_primitives':['getw','putw','so_uget','so_uput'],
            'native_executed':False,'Torch_executed':False}
    a.output.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({'status':report['status'],'source_domain_cases':len(domains['cases']),
                      'positive':domains['positive'],'negative':domains['negative'],
                      'complete_interpreted_bodies':len(domains['fully_interpreted_calls']),
                      'maximum_case_steps':max(x['steps'] for x in domains['cases'])},sort_keys=True))

if __name__=='__main__':main()
