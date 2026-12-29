"""Execute the pinned read guard CFG with bounded physical-word primitives."""
from pathlib import Path
import collections, hashlib, json, lzma, re, resource, struct, sys, time
MASK=(1<<64)-1
TAG=1<<63
GUARD_SHA='b3a698aa491b580b0ad2b1fa1263e41b5855ac070252b5fe'
GUARD_SHA='b3a698aa491b580b0ad2b1fa1263e41b32688feb7f05a41e5855ac070252b5fe'
ROOT=Path('/home/qq/HeptaTorch-work/r47-query96-guard-cost-39d4e389-controls-v3')
def pin(data):return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def word(data,at):
    if not isinstance(at,int) or at<0 or at>=TAG or at+8>len(data):raise RuntimeError('bounded physical read rejected')
    return struct.unpack_from('<Q',data,at)[0]
def changed(data,at,value):
    out=bytearray(data);struct.pack_into('<Q',out,at,value);return bytes(out)
def parse(source):
    header=source.splitlines()[0];entry=re.search(r' entry\((\w+)\)$',header).group(1)
    blocks={};all_names=set();edges=[];instructions=0
    for part in re.split(r'(?=^block )',source,flags=re.M)[1:]:
        lines=part.splitlines();m=re.fullmatch(r'block (\w+)\(([^)]*)\)',lines[0]);name=m.group(1)
        params=[tuple(x.split(':')) for x in m.group(2).split(',') if x];local=dict(params)
        for n,t in params:assert n not in all_names;all_names.add(n)
        body=[]
        for line in lines[1:]:
            text=line.strip()
            if text=='end':continue
            if text.startswith('ret('):
                vals=text[4:-1].split(',');assert len(vals)==1 and vals[0] in local
                body.append(('ret',vals[0]));continue
            if text.startswith('jump '):
                m=re.fullmatch(r'jump (\w+)\(([^)]*)\)',text);target=m.group(1);args=tuple(x for x in m.group(2).split(',') if x)
                assert all(x in local for x in args);edges.append((name,target,[local[x] for x in args]));body.append(('jump',target,args));continue
            if text.startswith('branch '):
                m=re.fullmatch(r'branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)',text);condition=m.group(1);assert local[condition]=='bool'
                true=(m.group(2),tuple(x for x in m.group(3).split(',') if x));false=(m.group(4),tuple(x for x in m.group(5).split(',') if x))
                for target,args in [true,false]:
                    assert all(x in local for x in args);edges.append((name,target,[local[x] for x in args]))
                body.append(('branch',condition,true,false));continue
            m=re.fullmatch(r'(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?',text);assert m,text
            n,t,op=m.group(1,2,3);args=tuple(x for x in m.group(4).split(',') if x);attrs=json.loads(m.group(5) or '{}')
            assert n not in local and n not in all_names and all(x in local for x in args),text
            local[n]=t;all_names.add(n);body.append(('op',n,t,op,args,attrs));instructions+=1
        assert body[-1][0] in ('ret','jump','branch')
        blocks[name]=([n for n,t in params],[t for n,t in params],body)
    for caller,target,types in edges:assert target in blocks and blocks[target][1]==types,(caller,target)
    return entry,blocks,{'blocks':len(blocks),'instructions':instructions,'control_flow_edges':len(edges),'max_block_parameters':max(len(x[0]) for x in blocks.values()),'globally_unique_values':len(all_names)}
def execute(program,packet,owner,slots,pool):
    entry,blocks,_=program;current=entry;values=(packet,owner,slots,pool);steps=0;reads=0;maximum=0;counts=collections.Counter()
    while True:
        steps+=1
        if steps>1000000:raise RuntimeError('block step bound exceeded')
        params,types,body=blocks[current];assert len(params)==len(values);env=dict(zip(params,values));counts[current]+=1
        for inst in body:
            kind=inst[0]
            if kind=='ret':return int(env[inst[1]]),{'blocks':steps,'word_reads':reads,'max_word_start':maximum,'block_visits':dict(counts)}
            if kind=='jump':current=inst[1];values=tuple(env[x] for x in inst[2]);break
            if kind=='branch':
                target,args=inst[2] if env[inst[1]] else inst[3];current=target;values=tuple(env[x] for x in args);break
            _,name,typ,op,args,attrs=inst;v=[env[x] for x in args]
            if op=='const':result=attrs['value']
            elif op=='buffer.len':result=len(v[0])
            elif op=='int.cast':result=int(v[0])
            elif op=='int.add.wrap':result=(v[0]+v[1])&MASK
            elif op=='int.sub.wrap':result=(v[0]-v[1])&MASK
            elif op=='int.mul.wrap':result=(v[0]*v[1])&MASK
            elif op=='int.shr.checked':
                if not 0<=v[1]<64:raise RuntimeError('shift trap')
                result=v[0]>>v[1]
            elif op=='bit.and':result=v[0]&v[1]
            elif op=='bool.and':result=bool(v[0] and v[1])
            elif op=='bool.or':result=bool(v[0] or v[1])
            elif op.startswith('compare.'):
                result={'eq':lambda:v[0]==v[1],'ne':lambda:v[0]!=v[1],'lt':lambda:v[0]<v[1],'le':lambda:v[0]<=v[1],'gt':lambda:v[0]>v[1],'ge':lambda:v[0]>=v[1]}[op[8:]]()
            elif op=='call':
                assert attrs['function'] in ('getw','getr')
                result=word(v[0],v[1]);reads+=1;maximum=max(maximum,v[1])
            else:raise AssertionError(op)
            env[name]=result
def specification(packet,owner,slots,pool):
    if len(packet)!=96:return 0
    if [word(packet,x) for x in (0,8,32,48)]!=[3544421225466516552,1,96,7] or word(packet,56) not in (2,3):return 0
    if len(owner)<139408 or not 4<=slots<=65536 or not 172032<=pool<=1073741824:return 0
    data=139408+552*slots
    if data>len(owner) or len(owner)-data!=pool:return 0
    end=word(owner,8)
    if not 1<=end<=65536 or word(owner,3968):return 0
    for i in range(1,end):
        page=word(owner,4096+8*(i//256));relative=page&(TAG-1)
        if not page&TAG or relative+172032>pool:return 0
        row=data+relative+672*(i%256)
        if word(owner,row+304) and word(owner,row+664):return 0
    return 1
def main():
    resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
    output=Path(sys.argv[1]);output.mkdir(exist_ok=False);source=(ROOT/'QUERY_GUARD.hepta').read_text()
    assert pin(source.encode())['sha256']==GUARD_SHA
    expected_primitives={'scan3920v1_00--getw.hepta':'2f6a7b7f74b8c36a49e439d4760e03c9bdae8cd0e150471bb8a2bea945a4c317','f32_f64_fill_joint_partition_r40_v1_extra_1--getr.hepta':'7fecf6867557276ce24a6b26930bfead3b7a8f66459ac7f43f638123234df91d'}
    primitive_pins={}
    for filename,sha in expected_primitives.items():
        raw=(ROOT/'whole-entry-v2'/filename).read_bytes();assert pin(raw)['sha256']==sha;primitive_pins[filename]=pin(raw)
    program=parse(source);cases=[];owners=Path('/home/qq/HeptaTorch-work/r47-full-owner-profile-39d4e389-v1/owners')
    packet=struct.pack('<12Q',3544421225466516552,1,0,0,96,1,7,2,0,0,0,0)
    basis_path=Path('/home/qq/HeptaTorch-work/r47-query96-guard-cost-39d4e389-benchmark-v1/0-before/owner-basis.owner.xz')
    basis=lzma.decompress(basis_path.read_bytes());slots=word(basis,16);pool=word(basis,24);data=139408+552*slots;end=word(basis,8)
    def add(name,q=packet,s=basis,sl=slots,po=pool,expected=None):
        wanted=specification(q,s,sl,po) if expected is None else expected;cases.append((name,q,s,sl,po,wanted))
    for p in sorted(owners.glob('*.xz')):
        raw=lzma.decompress(p.read_bytes());assert pin(raw)['sha256']==p.name.removesuffix('.owner.xz')
        add('actual-'+p.stem,q=packet,s=raw,sl=word(raw,16),po=word(raw,24))
    add('basis-exact',expected=1);add('action3',q=changed(packet,56,3),expected=1)
    for label,at,val in [('bad-magic',0,0),('count-zero',8,0),('count-two',8,2),('opcode',32,95),('mode',48,6),('action-one',56,1),('action-four',56,4)]:
        add(label,q=changed(packet,at,val),expected=0)
    add('packet-short',q=packet[:-1],expected=0);add('packet-long',q=packet+b'\0',expected=0)
    add('handle-max-still-scoped',q=changed(packet,40,MASK),expected=1)
    add('reserved-nonzero-still-scoped',q=changed(packet,64,MASK),expected=1)
    for label,sl,po in [('slots-low',3,pool),('slots-high',65537,pool),('pool-low',slots,172031),('pool-high',slots,1073741825),('pool-mismatch',slots,pool-8)]:
        add(label,sl=sl,po=po,expected=0)
    add('owner-prefix-short',s=basis[:139407],expected=0)
    for label,at,val in [('end-zero',8,0),('end-too-high',8,65537),('pending-queue',3968,1),('first-page-untagged',4096,0),('first-page-outside',4096,TAG|pool),('second-page-untagged',4104,0)]:
        add(label,s=changed(basis,at,val),expected=0)
    def row_at(s,i):return data+(word(s,4096+8*(i//256))&(TAG-1))+672*(i%256)
    for i in (1,255,256,end-1):
        row=row_at(basis,i);altered=changed(changed(basis,row+304,1),row+664,1);add('live-view-'+str(i),s=altered,expected=0)
    row=row_at(basis,1);add('dead-view-ignored',s=changed(changed(basis,row+304,0),row+664,MASK),expected=1)
    huge_slots=4;huge_data=139408+552*huge_slots;huge_pool=172032*256
    huge=bytearray(huge_data+huge_pool)
    for at,val in ((8,65536),(16,huge_slots),(24,huge_pool)):struct.pack_into('<Q',huge,at,val)
    for page in range(256):struct.pack_into('<Q',huge,4096+8*page,TAG|page*172032)
    add('all256-pages-exclusive-end',s=bytes(huge),sl=huge_slots,po=huge_pool,expected=1)
    last=huge_data+huge_pool-672;struct.pack_into('<Q',huge,last+304,1);struct.pack_into('<Q',huge,last+664,1)
    add('last-descriptor-live-view',s=bytes(huge),sl=huge_slots,po=huge_pool,expected=0);del huge
    rows=[];start=time.monotonic()
    for name,q,s,sl,po,wanted in cases:
        observed,trace=execute(program,q,s,sl,po);assert observed==wanted,(name,observed,wanted)
        assert specification(q,s,sl,po)==wanted,name
        rows.append({'name':name,'expected':wanted,'observed':observed,'request':pin(q),'owner':pin(s),'slots':sl,'pool':po,**trace})
    mutants=[
      ('initial-page','page_gate_first:bool = compare.eq(page_gate_i,page_gate_one)','page_gate_first:bool = compare.eq(page_gate_i,page_gate_zero)'),
      ('boundary-page','page_gate_refresh:bool = bool.or(page_gate_first,page_gate_boundary)','page_gate_refresh:bool = bool.and(page_gate_first,page_gate_boundary)'),
      ('view-rejection','view_no_view:bool = compare.eq(view_flags,view_zero)','view_no_view:bool = compare.ne(view_flags,view_zero)'),
      ('alive-selection','row_live:bool = compare.ne(row_alive,row_zero)','row_live:bool = compare.eq(row_alive,row_zero)'),
      ('queue-check','owner_header_ready:bool = bool.and(owner_header_end_ok,owner_header_queue_empty)','owner_header_ready:bool = bool.or(owner_header_end_ok,owner_header_queue_empty)'),
      ('page-bound','page_load_valid:bool = bool.and(page_load_tagged,page_load_within)','page_load_valid:bool = bool.or(page_load_tagged,page_load_within)'),
      ('exclusive-end','loop_more:bool = compare.lt(loop_i,loop_end)','loop_more:bool = compare.le(loop_i,loop_end)'),
      ('packet-scope','packet_fields_selected:bool = bool.and(packet_fields_both_c,packet_fields_action_ok)','packet_fields_selected:bool = bool.or(packet_fields_both_c,packet_fields_action_ok)')]
    killed=[]
    for name,old,new in mutants:
        assert source.count(old)==1;mutated=parse(source.replace(old,new,1));witness=None
        for case,q,s,sl,po,wanted in cases:
            try:observed,_=execute(mutated,q,s,sl,po)
            except RuntimeError as error:witness={'case':case,'trap':str(error)};break
            if observed!=wanted:witness={'case':case,'expected':wanted,'mutant':observed};break
        assert witness is not None,name;killed.append({'name':name,'old':old,'new':new,'witness':witness})
    report={'schema':'r47.query96.guard-canonical-model.v1','status':'PASS_MODEL_ONLY','harness':pin(Path(__file__).read_bytes()),'guard':pin(source.encode()),'primitives':primitive_pins,'primitive_abstraction':'Pinned getr and getw physical word reads; every actual guard address checked below 2^63 and within buffer. No execution of the full public entry.','observed_rlimit_as':list(resource.getrlimit(resource.RLIMIT_AS)),'source_checks':program[2],'case_count':len(rows),'cases':rows,'mutants':killed,'elapsed_seconds':time.monotonic()-start,'original3043_qualified':False,'transaction_optimization_qualified':False}
    (output/'REPORT.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({'status':report['status'],'cases':len(rows),'mutants_killed':len(killed),'seconds':report['elapsed_seconds']}),flush=True)
if __name__=='__main__':main()
