#!/usr/bin/env python3
"""Execute complete allocation HIA bodies; only byte-buffer operations are modeled.

This is source-domain evidence. It does not grant current-runtime resource or
native qualifications. The integer capacity oracle is independent Python.
"""
import argparse, copy, importlib.util, json, re, struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
MASK=(1<<64)-1
def module(p,name):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
D=module(HERE/'derive.py','growth_derive');P=module(HERE/'basis-focused-checker.py','growth_parser')
class Bytes:
    def __init__(self,size,raw=None):
        self.size=size;self.data={} if raw is None else {i:b for i,b in enumerate(raw) if b};self.writes=[]
    def get(self,i):
        assert 0<=i<self.size,('read bounds',i,self.size)
        return self.data.get(i,0)
    def set(self,i,v):
        assert 0<=i<self.size and 0<=v<=255,('write bounds',i,self.size,v)
        if v:self.data[i]=v
        else:self.data.pop(i,None)
        self.writes.append((i,v))
    def word(self,i,v=None):
        if v is None:return sum(self.get(i+k)<<(8*k) for k in range(8))
        for k in range(8):self.set(i+k,(v>>(8*k))&255)
    def snapshot(self):return self.size,dict(self.data)
class VM:
    def __init__(self,bodies):self.bodies=bodies;self.parsed={};self.steps=0;self.calls={}
    def run(self,name,args,depth=0):
        assert depth<64
        self.calls[name]=self.calls.get(name,0)+1
        if name not in self.parsed:self.parsed[name]=P.parse(self.bodies[name])
        head,blocks,_=self.parsed[name];at=head[4]
        assert len(args)==len(blocks[at]['params'])
        values={n:v for (n,_),v in zip(blocks[at]['params'],args)}
        while True:
            transfer=False
            for line in blocks[at]['body']:
                self.steps+=1;assert self.steps<12000000,'source instruction bound'
                m=re.fullmatch(r'(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?',line)
                if m:
                    var,typ,op,arguments,raw=m.groups();a=[] if not arguments else [values[x] for x in arguments.split(',')];meta={} if not raw else json.loads(raw)
                    if op=='const':v=meta['value']
                    elif op=='call':v=self.run(meta['function'],a,depth+1)
                    elif op=='buffer.len':v=a[0].size
                    elif op=='buffer.load':v=a[0].get(a[1])
                    elif op.startswith('compare.'):
                        v={'eq':lambda:a[0]==a[1],'ne':lambda:a[0]!=a[1],'lt':lambda:a[0]<a[1],'le':lambda:a[0]<=a[1],'gt':lambda:a[0]>a[1],'ge':lambda:a[0]>=a[1]}[op[8:]]()
                    elif op=='bool.and':v=bool(a[0] and a[1])
                    elif op=='bool.or':v=bool(a[0] or a[1])
                    elif op=='bool.not':v=not a[0]
                    elif op=='bit.and':v=a[0]&a[1]
                    elif op=='bit.or':v=a[0]|a[1]
                    elif op=='bit.xor':v=a[0]^a[1]
                    elif op=='int.add.wrap':v=(a[0]+a[1])&MASK
                    elif op=='int.sub.wrap':v=(a[0]-a[1])&MASK
                    elif op=='int.mul.wrap':v=(a[0]*a[1])&MASK
                    elif op in ('int.shl.checked','int.shr.checked'):
                        assert a[1]<64;v=((a[0]<<a[1])&MASK) if op=='int.shl.checked' else a[0]>>a[1]
                    elif op=='int.div.checked':assert a[1];v=a[0]//a[1]
                    elif op=='int.rem.checked':assert a[1];v=a[0]%a[1]
                    elif op=='int.cast':v=a[0]&((1<<(64 if typ=='usize' else int(typ[1:])))-1)
                    elif op=='select':v=a[1] if a[0] else a[2]
                    else:raise ValueError(op)
                    values[var]=v;continue
                m=re.fullmatch(r'_ = buffer\.(store|copy_range|fill_range)\(([^)]*)\)',line)
                if m:
                    a=[values[x] for x in m[2].split(',')]
                    if m[1]=='store':a[0].set(a[1],a[2])
                    elif m[1]=='fill_range':
                        assert a[1]+a[2]<=a[0].size
                        for i in range(a[2]):a[0].set(a[1]+i,a[3])
                    else:
                        assert a[2]+a[4]<=a[0].size and a[3]+a[4]<=a[1].size
                        raw=[a[1].get(a[3]+i) for i in range(a[4])]
                        for i,b in enumerate(raw):a[0].set(a[2]+i,b)
                    continue
                m=re.fullmatch(r'branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)',line)
                if m:target,expressions=(m[2],m[3]) if values[m[1]] else (m[4],m[5])
                else:
                    m=re.fullmatch(r'jump (\w+)\(([^)]*)\)',line)
                    if m:target,expressions=m[1],m[2]
                    else:
                        m=re.fullmatch(r'ret\((\w+)\)',line)
                        if m:return values[m[1]]
                        raise ValueError(line)
                actual=[] if not expressions else [values[x] for x in expressions.split(',')]
                assert len(actual)==len(blocks[target]['params'])
                values={n:v for (n,_),v in zip(blocks[target]['params'],actual)};at=target;transfer=True;break
            assert transfer
def state(pool,extents,slots=4):
    size=139264+144+552*slots+pool
    b=Bytes(size)
    for at,v in ((0,3616476577615795272),(8,2),(16,slots),(24,pool),(32,len(extents)),(48,1)):b.word(139264+at,v)
    base=139264+128+512*slots
    for i,(offset,length) in enumerate(extents):b.word(base+16*i,offset);b.word(base+16*i+8,length)
    b.writes=[];return b
def oracle(pool,extents,request):
    if request>(1<<30):return 0,3,0,0
    aligned=(request+15)&~15
    if request==0 or any(n>=aligned for _,n in extents):return 1,0,0,0
    tail=next((n for o,n in extents if o+n==pool),0)
    increase=aligned-tail
    assert increase>0
    if increase>(1<<30)-pool:return 0,3,0,0
    wanted=pool+increase;growth=pool
    while growth<wanted:growth*=2
    return 0,3,4,growth
def check(old,new,initial):
    rows=[];calls=set();max_steps=0;changed=0
    def one(label,pool,extents,request):
        nonlocal max_steps,changed
        a=state(pool,extents);b=copy.deepcopy(a);before=a.snapshot()
        vm=VM(new);result=vm.run('storage_capacity',[a,0,request])
        actual=(result,a.word(0),a.word(48),a.word(56));want=oracle(pool,extents,request)
        assert actual==want,(label,pool,extents,request,actual,want)
        original=VM(old);old_result=original.run('storage_capacity',[b,0,request]);old_tuple=(old_result,b.word(0),b.word(48),b.word(56))
        allowed=set(range(0,8))|set(range(48,64))
        assert all(i in allowed for i,_ in a.writes),('unexpected state write',label)
        if actual!=old_tuple:changed+=1
        if request==0 or any(n>=((request+15)&~15) for _,n in extents):assert actual==old_tuple
        calls.update(vm.calls);max_steps=max(max_steps,vm.steps)
        rows.append(dict(name=label,pool=pool,extents=extents,request=request,actual=actual,old=old_tuple,steps=vm.steps))
    for exponent in range(4,31):
        pool=1<<exponent
        shapes=[[],[(0,pool)]]
        if pool>=32:shapes += [[(16,pool-16)],[(0,16)]]
        if pool>=64:shapes += [[(0,16),(32,pool-32)],[(0,16),(32,16)]]
        for j,extents in enumerate(shapes):
            sizes={0,1,15,16,17,pool//2,pool-1,pool,pool+1,1<<30,(1<<30)+1}
            for _,n in extents:sizes.update({max(0,n-1),n,n+1})
            for request in sorted(sizes):one('p%d-layout%d-request%d'%(exponent,j,request),pool,extents,request)
    # Original live geometry allocator followed by descriptor allocation request.
    source=Bytes(len(initial),initial);alloc_vm=VM(old)
    address=alloc_vm.run('alloc',[source,1088]);assert address==(1<<63)
    assert source.word(0)==0 and source.word(139264+24)==131072
    freebase=139264+128+64*512
    assert (source.word(freebase),source.word(freebase+8))==(1088,129984)
    after_geometry=source.snapshot();candidate=copy.deepcopy(source);baseline=copy.deepcopy(source)
    bvm=VM(old);nvm=VM(new);assert bvm.run('storage_capacity',[baseline,2,172032])==0
    assert nvm.run('storage_capacity',[candidate,2,172032])==0
    assert baseline.word(56)==524288 and candidate.word(56)==262144
    before_commit=copy.deepcopy(source)
    migrated=Bytes(139264+144+552*64+262144)
    migration=VM(new);assert migration.run('clone_state',[before_commit,migrated,64,262144])==0
    assert before_commit.snapshot()==after_geometry
    assert migration.run('alloc',[migrated,172032])==(1<<63)+1088
    assert migration.run('alloc',[migrated,4])==(1<<63)+173120
    assert migrated.word(0)==0
    real=dict(before_pool=131072,geometry_allocation=1088,tail=129984,descriptor_request=172032,
      original_growth=baseline.word(56),candidate_growth=candidate.word(56),candidate_owner_bytes=migrated.size,
      complete_original_geometry_allocator_executed=True,complete_original_clone_and_extent_coalescing_executed=True,
      original_source_owner_bytes_unchanged=True,post_migration_two_original_allocations_succeeded=True,
      calls=sorted(set(alloc_vm.calls)|set(nvm.calls)|set(migration.calls)))
    calls.update(real['calls'])
    invalid=[]
    def malformed(label,edit):
        b=state(256,[(16,240)]);edit(b);snap=b.snapshot();writes=len(b.writes);v=VM(new);answer=v.run(D.HELPER,[b,256,256]);assert answer==256,(label,answer)
        assert b.snapshot()==snap and len(b.writes)==writes
        invalid.append(dict(name=label,returned_original_request=answer,state_unchanged=True))
    base=139264+128+4*512
    bad=[('nonpower_slots',lambda b:b.word(139280,6)),('too_many_slots',lambda b:b.word(139280,65537)),
      ('too_few_slots',lambda b:b.word(139280,2)),('different_pool',lambda b:b.word(139288,128)),
      ('count_past_table',lambda b:b.word(139296,6)),('nonpositive_free_extent',lambda b:b.word(base+8,0)),
      ('unaligned_offset',lambda b:b.word(base,17)),('unaligned_size',lambda b:b.word(base+8,239)),
      ('start_past_pool',lambda b:b.word(base,272)),('extent_past_pool',lambda b:b.word(base+8,256)),
      ('overflow_extent',lambda b:b.word(base+8,(1<<64)-16))]
    for label,edit in bad:malformed(label,edit)
    for label,extents in [('overlap',[(0,128),(64,192)]),('unsorted',[(128,128),(16,32)]),('uncoalesced_adjacent',[(0,16),(16,240)])]:
        b=state(256,extents);snap=b.snapshot();v=VM(new);answer=v.run(D.HELPER,[b,256,256]);assert answer==256 and b.snapshot()==snap and not b.writes
        invalid.append(dict(name=label,returned_original_request=answer,state_unchanged=True))
    # A shorter supplied buffer has no permission to discount a free tail.
    b=state(256,[(16,240)]);b.size-=16;v=VM(new);assert v.run(D.HELPER,[b,256,256])==256 and not b.writes
    invalid.append(dict(name='wrong_complete_owner_length',returned_original_request=256,state_unchanged=True))
    return dict(cases=rows,cases_checked=len(rows),capacity_improvements=changed,malformed_fallbacks=invalid,
      maximum_case_steps=max_steps,complete_interpreted_bodies=sorted(calls),actual_constructor_trace=real)
def main():
    a=argparse.ArgumentParser();a.add_argument('--parent',type=Path,required=True);a.add_argument('--candidate',type=Path,required=True);a.add_argument('--initial-owner',type=Path,required=True);a.add_argument('--output',type=Path,required=True);x=a.parse_args()
    parent=x.parent.read_bytes();candidate=x.candidate.read_bytes();derived,old,new=D.derive(parent);assert candidate==derived
    old={n:b.decode() for n,b in old.items()};new={n:b.decode() for n,b in new.items()}
    for n in (D.TARGET,D.HELPER):P.parse(new[n]);P.call_abis(new[n],new)
    initial=x.initial_owner.read_bytes();assert D.pin(initial)==dict(bytes=305808,sha256='78e2d654800a1e993068c28d2775a59ec8a7b23551759ddfb164e5a23d67fa3a')
    domain=check(old,new,initial)
    report=dict(status='PASS_COMPLETE_HIA_SOURCE_DOMAIN_ONLY',parent=D.PARENT,candidate=D.pin(candidate),
      whole_source_and_body_inverse=True,source_domain=domain,native_executed=False,Torch_executed=False,
      original24MiB_resource_control_qualified=False)
    D.save(x.output,D.encode(report));print(json.dumps({k:domain[k] for k in ('cases_checked','capacity_improvements','actual_constructor_trace')},sort_keys=True))
if __name__=='__main__':main()
