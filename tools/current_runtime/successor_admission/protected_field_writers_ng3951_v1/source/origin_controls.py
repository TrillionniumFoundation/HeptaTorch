"""Source controls for typed origins and complete retention of unknown writes."""
import json
import traceback

def lit(name,typ,value):
    return '  '+name+':'+typ+' = const() '+json.dumps({'value':value},separators=(',',':'))+'\n'

def single(middle):
    return ('fn probe(s:mutbuf,b:u64) -> () effects(read,write,trap) entry(b0)\n'
            'block b0(s:mutbuf,b:u64)\n'+middle+
            '  ix:usize = int.cast(addr) {"mode":"wrap"}\n'+lit('z','u8',0)+
            '  _ = buffer.store(s,ix,z)\n  ret()\nend\n').encode()

def fixtures():
    values=[]
    values.append(('nonliteral-224',single(lit('a','u64',128)+lit('d','u64',96)+
        '  n:u64 = int.add.wrap(a,d)\n  addr:u64 = int.add.wrap(b,n)\n'),224))
    values.append(('u8-wrap',single(lit('a','u8',255)+lit('d','u8',1)+
        '  n:u8 = int.add.wrap(a,d)\n  w:u64 = int.cast(n) {"mode":"wrap"}\n  addr:u64 = int.add.wrap(b,w)\n'),0))
    values.append(('u16-wrap',single(lit('a','u16',65535)+lit('d','u16',1)+
        '  n:u16 = int.add.wrap(a,d)\n  w:u64 = int.cast(n) {"mode":"wrap"}\n  addr:u64 = int.add.wrap(b,w)\n'),0))
    values.append(('u32-narrowing',single(lit('a','u64',(1<<32)+224)+
        '  n:u32 = int.cast(a) {"mode":"wrap"}\n  w:u64 = int.cast(n) {"mode":"wrap"}\n  addr:u64 = int.add.wrap(b,w)\n'),224))
    values.append(('u8-narrowing',single(lit('a','u64',300)+
        '  n:u8 = int.cast(a) {"mode":"wrap"}\n  w:u64 = int.cast(n) {"mode":"wrap"}\n  addr:u64 = int.add.wrap(b,w)\n'),44))
    values.append(('u64-wrap',single(lit('a','u64',(1<<64)-1)+lit('d','u64',1)+
        '  n:u64 = int.add.wrap(a,d)\n  addr:u64 = int.add.wrap(b,n)\n'),0))
    for label,op,rhs in [('checked-narrow-overflow','int.add.checked',1),('checked-narrow-shift','int.shl.checked',8)]:
        values.append((label,single(lit('a','u8',255)+lit('d','u8',rhs)+
            '  n:u8 = '+op+'(a,d)\n  w:u64 = int.cast(n) {"mode":"wrap"}\n  addr:u64 = int.add.wrap(b,w)\n'),'opaque'))
    values.append(('separate-read-occurrences',single(
        '  one:u64 = call(s,b) {"function":"getw"}\n  two:u64 = call(s,b) {"function":"getw"}\n  addr:u64 = int.sub.wrap(one,two)\n'),'opaque'))
    loop=('fn probe(s:mutbuf,b:u64,c:bool) -> () effects(read,write,trap) entry(b0)\n'
        'block b0(s:mutbuf,b:u64,c:bool)\n  jump loop(s,b,c)\n'
        'block loop(ls:mutbuf,p:u64,lc:bool)\n  branch lc write(ls,p,lc) done()\n'
        'block write(ws:mutbuf,q:u64,wc:bool)\n  ix:usize = int.cast(q) {"mode":"wrap"}\n'+lit('z','u8',0)+
        '  _ = buffer.store(ws,ix,z)\n'+lit('one','u64',1)+
        '  next:u64 = int.add.wrap(q,one)\n  jump loop(ws,next,wc)\nblock done()\n  ret()\nend\n').encode()
    values.append(('loop-widened-unknown',loop,'widened'))
    join=('fn probe(s:mutbuf,b:u64,c:bool) -> () effects(read,write,trap) entry(b0)\n'
        'block b0(s:mutbuf,b:u64,c:bool)\n  branch c left(s,b) right(s,b)\n'
        'block left(ls:mutbuf,lb:u64)\n'+lit('lo','u64',216)+
        '  la:u64 = int.add.wrap(lb,lo)\n  jump merge(ls,la)\n'
        'block right(rs:mutbuf,rb:u64)\n'+lit('ro','u64',224)+
        '  ra:u64 = int.add.wrap(rb,ro)\n  jump merge(rs,ra)\n'
        'block merge(ms:mutbuf,ma:u64)\n  ix:usize = int.cast(ma) {"mode":"wrap"}\n'+lit('z','u8',0)+
        '  _ = buffer.store(ms,ix,z)\n  ret()\nend\n').encode()
    values.append(('phi-keeps-both-offsets',join,'join'))
    return values

def run(P,I,O,A,definitions,resolutions,exports,out):
    out.mkdir(parents=True,exist_ok=False)
    key=('control.hepta','probe');rows=[]
    def save(path,data):
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb')as target:target.write(data)
    def typed(raw):
        ds=dict(definitions);ds[key]=raw;rs=dict(resolutions);rs[(key,'getw')]=exports['getw']
        return I.function(P,key,raw,ds,rs)
    for label,raw,wanted in fixtures():
        folder=out/label;save(folder/'complete.hepta',raw)
        model=typed(raw);values,fixpoint=O.compute(model);row=A.annotate(I,O,model,set())
        assert len(row['writes'])==1 and not row['writes'][0]['excluded_from_protected_field_obligations']
        ins=[r for r in model['instructions']if r['operation']=='buffer.store'][0]
        actual=values[ins['arguments'][1]]
        if type(wanted)is int:assert actual==O.singleton('parameter:b0:b',wanted)
        elif wanted=='opaque':
            assert actual and all(base and base.startswith('result:')for base,_ in actual)
        elif wanted=='widened':assert actual is None and fixpoint['widened_unknown_nodes']
        elif wanted=='join':assert actual==frozenset((('parameter:b0:b',216),('parameter:b0:b',224)))
        else:raise AssertionError('unknown complete fixture expectation')
        record=dict(name=label,status='PASS_EXPECTED_SOURCE_ORIGINS',source=P.pin(raw),
                    full_typed_model=model,origins=row,expectation=wanted,
                    native_executed=False,no_write_excluded=True)
        save(folder/'report.json',(json.dumps(record,sort_keys=True,indent=2)+'\n').encode())
        rows.append(dict(name=label,status=record['status'],source=P.pin(raw),expectation=wanted))
    base=fixtures()[0][1];join=fixtures()[-1][1];reads=fixtures()[8][1]
    negative=[
        ('mixed-width-result',base,base.replace(b'n:u64 = int.add.wrap',b'n:u8 = int.add.wrap'),'same-width unsigned arithmetic'),
        ('out-of-range-byte',base,base.replace(lit('z','u8',0).encode(),lit('z','u8',256).encode()),'in-range typed constant'),
        ('float-result',base,base.replace(b'a:u64 = const',b'a:f64 = const'),'supported result types'),
        ('unknown-write-primitive',base,base.replace(b'buffer.store(',b'buffer.unreviewed_store('),'unsupported complete SSA operation'),
        ('wrong-phi-operand-type',join,join.replace(b'jump merge(ls,la)',b'jump merge(ls,ls)'),'complete CFG edge types'),
        ('unresolved-call',reads,reads.replace(b'"getw"',b'"unresolved_writer"'),'unresolved_writer')]
    for label,old,raw,wanted in negative:
        assert raw!=old;folder=out/label;save(folder/'original.hepta',old);save(folder/'changed.hepta',raw)
        try:typed(raw)
        except(ValueError,KeyError)as error:
            assert wanted in str(error),(label,repr(error))
            save(folder/'traceback.txt',traceback.format_exc().encode())
            record=dict(name=label,status='PASS_EXPECTED_SOURCE_REJECTION',source=P.pin(raw),
                        error=repr(error),expected_error_contains=wanted,hash_gate_used=False,native_executed=False)
        else:raise AssertionError('accepted invalid typed source '+label)
        save(folder/'report.json',(json.dumps(record,sort_keys=True,indent=2)+'\n').encode());rows.append(record)
    rng_putw=('rng03.hepta','putw');runtime_putw=exports['putw']
    assert rng_putw!=runtime_putw and definitions[rng_putw]!=definitions[runtime_putw]
    targets={resolutions[(caller,'putw')]for caller,callee in resolutions if callee=='putw'}
    assert {rng_putw,runtime_putw}<=targets
    rows.append(dict(name='unit-local-putw-collision',status='PASS_DISTINCT_LINKED_WRITER_TARGETS',
                     targets=[dict(key=list(k),body=P.pin(definitions[k]))for k in sorted(targets)]))
    report=dict(status='PASS_ALL_18_TYPED_ORIGIN_AND_LINKAGE_CONTROLS',cases=rows,
                positive_origins=11,typed_rejections=6,private_symbol_controls=1,
                source33_qualified=False,native_executed=False,global_memory_induction_complete=False)
    assert len(rows)==18
    save(out/'report.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
    return report
