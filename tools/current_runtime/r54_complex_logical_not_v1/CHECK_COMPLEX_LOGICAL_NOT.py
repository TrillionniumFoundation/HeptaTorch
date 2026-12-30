"""Execute complete modified HIA bodies with explicitly named runtime cuts.

IEEE lanes are independently unpacked to Python floats only in this checker.
No Python numerical path is added to the production HIA or native client.
"""
from pathlib import Path
import hashlib
import importlib.util
import itertools
import json
import random
import struct
import sys
import time

HERE = Path(__file__).resolve().parent
WORK = HERE.parent.parent
ORIGINAL_CHECK = WORK/'precision-logical-not-v1/CHECK_LOGICAL_NOT.py'
sys.path.insert(0,str(ORIGINAL_CHECK.parent))
import HIA_VM as H
spec=importlib.util.spec_from_file_location('original_logical_not_complete_checks',ORIGINAL_CHECK)
Q=importlib.util.module_from_spec(spec)
spec.loader.exec_module(Q)
Q.WIDTH.update({7:8,8:16})
COMMON,FILL,VALUE=Q.COMMON,Q.FILL,Q.VALUE


def need(ok,message):
    if not ok:raise ValueError(message)


def pin(raw):
    return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()


def put(name,raw):
    p=HERE/'checks'/name
    p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists():need(p.read_bytes()==raw,'immutable result differs: '+name)
    else:
        with p.open('xb') as f:f.write(raw)


def sources():
    support=json.loads((HERE/'prepared/SUPPORT_FUNCTIONS.json').read_bytes())
    patch=json.loads((HERE/'prepared/PATCH_WITH_WHOLE_INVERSES.json').read_bytes())
    before={n:r['text'] for n,r in support['functions'].items()}
    after=before.copy()
    for n,r in patch['functions'].items():
        need(before[n]==r['before_utf8'],'whole current parent body')
        after[n]=r['after_utf8']
    need({n for n in before if before[n]!=after[n]}=={COMMON,FILL,VALUE},'three complete changed bodies')
    return before,after,support,patch


def admission(before,after,details=True):
    rows=[]
    domain=list(range(19))+[255,1<<32,H.MASK]
    old={0,1,2,4,5,6,9,10,11,12}
    new=old|{7,8}
    for left,right,sticky in itertools.product(domain,domain,(0,3)):
        b=Q.admission(before,left,right,sticky)
        a=Q.admission(after,left,right,sticky)
        wb=left in old and right in old
        wa=left in new and right in new
        need(b['geometry']==wb and a['geometry']==wa,'exact old/current admission domains')
        need(a['error']==(sticky or (0 if wa else 7)),'exact current format/sticky error')
        need(b['error']==(sticky or (0 if wb else 7)),'exact original format/sticky error')
        if left not in {7,8} and right not in {7,8}:
            need({k:a[k] for k in a if k!='steps'}=={k:b[k] for k in b if k!='steps'},
                 'complete pre-existing admission observations unchanged')
        rows.append({'left':left,'right':right,'sticky':sticky,'before':b,'after':a})
    return {'cases':len(rows),'old_allowed':sorted(old),'current_allowed':sorted(new),
            'public_unary_scope':'The unchanged command forwards one looked-up node twice; this is not a mixed binary contract.',
            **({'rows':rows} if details else {})}


def lane_patterns(bits):
    if bits==32:
        return [0,0x80000000,1,0x80000001,0x007fffff,0x807fffff,
                0x00800000,0x80800000,0x3f000000,0xbf000000,
                0x3f800000,0xbf800000,0x7f7fffff,0xff7fffff,
                0x7f800000,0xff800000,0x7fc00000,0xffc00000,
                0x7f800001,0xff800001,0x7fffffff,0xffffffff]
    return [0,0x8000000000000000,1,0x8000000000000001,
            0x000fffffffffffff,0x800fffffffffffff,
            0x0010000000000000,0x8010000000000000,
            0x3fe0000000000000,0xbfe0000000000000,
            0x3ff0000000000000,0xbff0000000000000,
            0x7fefffffffffffff,0xffefffffffffffff,
            0x7ff0000000000000,0xfff0000000000000,
            0x7ff8000000000000,0xfff8000000000000,
            0x7ff0000000000001,0xfff0000000000001,
            0x7fffffffffffffff,0xffffffffffffffff]


def truth(dtype,raw):
    width=Q.WIDTH[dtype]
    lanes=struct.unpack('<ff' if dtype==7 else '<dd',int(raw).to_bytes(width,'little'))
    return int(not complex(lanes[0],lanes[1]))


def logical_value(vm,dtype,raw,other=None):
    Q.reset(vm)
    if dtype==8:
        low=raw&H.MASK;high=raw>>64
    else:
        low=raw;high=other if other is not None else (raw^0xA5A55A5AA5A55A5A)&H.MASK
    return vm.run(VALUE,[low,high,dtype,1,13,27])


def complex_values(after,random_count=4096,details=True):
    vm=H.VM(after)
    rng=random.Random(0x600260307)
    rows=[];counts={};dig=hashlib.sha256()
    for dtype,bits in ((7,32),(8,64)):
        pairs=list(itertools.product(lane_patterns(bits),repeat=2))
        pairs.extend((rng.getrandbits(bits),rng.getrandbits(bits)) for _ in range(random_count))
        for real,imag in pairs:
            raw=real|(imag<<bits)
            want=truth(dtype,raw)
            got=logical_value(vm,dtype,raw)
            need(got==want and got in (0,1),'both IEEE components exact truth including signed zeros/NaNs')
            if dtype==7:
                need(logical_value(vm,dtype,raw,other=0)==got and logical_value(vm,dtype,raw,other=H.MASK)==got,
                     'complex64 packed word is independent of unused second argument')
            dig.update(struct.pack('<IQQB',dtype,real,imag,got))
            if details and (real,imag) in itertools.product(lane_patterns(bits)[:4],repeat=2):
                rows.append({'dtype':dtype,'real_bits':real,'imag_bits':imag,'result':got})
        counts[str(dtype)]=len(pairs)
    return {'cases':sum(counts.values()),'counts':counts,'exact_digest':dig.hexdigest(),
            'signed_zero_and_subnormal_rows':rows,
            'oracle':'struct.unpack two exact IEEE lanes then Python complex logical truth; no Torch/native execution'}


def preexisting_values(before,after,full=True):
    old,new=H.VM(before),H.VM(after)
    c=Q.load_module(Q.ORIGINAL_CASES,'original_complete_logical_not_words')
    digest=hashlib.sha256();counts={};rng=random.Random(0x60026)
    for dtype in (0,1,2,4,5,6,9,10,11,12):
        if dtype in (9,10,11):
            values=range(1<<(8*Q.WIDTH[dtype])) if full else [0,1,(1<<(8*Q.WIDTH[dtype]-1)),(1<<(8*Q.WIDTH[dtype]))-1]
        elif dtype==12:
            values=sorted({0,1,0x7fffffff,0x80000000,0xffffffff}|({rng.getrandbits(32) for _ in range(4096)} if full else set()))
        else:
            values=c.WORDS[dtype]
        count=0
        for raw in values:
            a=Q.scalar(new,dtype,raw,other=H.MASK,action=1,reserved=13,index=27)
            b=Q.scalar(old,dtype,raw,other=H.MASK,action=1,reserved=13,index=27)
            need(a==b and a in (0,1),'every previous dtype exact scalar result')
            if dtype in Q.INTEGER_FORMAT:need(a==Q.integer_oracle(dtype,raw),'independent integer signed unpack')
            digest.update(struct.pack('<IQQ',dtype,raw,a));count+=1
        counts[str(dtype)]=count
    for dtype,raw in itertools.product((3,13,18,255,H.MASK),(0,1,0x8000,0x80000000,H.MASK)):
        need(Q.scalar(new,dtype,raw)==Q.scalar(old,dtype,raw),'all other helper fallback cases unchanged')
    return {'counts':counts,'cases':sum(counts.values()),'exact_digest':digest.hexdigest(),'invalid_fallback_cases':25}


def make_complex(dtype,shape,strides,offset=0):
    bits=32 if dtype==7 else 64
    pattern=lane_patterns(bits)
    pairs=[(0,0),(0,pattern[1]),(pattern[1],0),(pattern[1],pattern[1]),
           (0,1),(1,0),(pattern[14],0),(0,pattern[16]),(pattern[10],pattern[11])]
    words=[a|(b<<bits) for a,b in pairs]
    recipe=Q.make_small(dtype,shape,strides,offset,words)
    recipe['layout']='complex-fixed-unary'
    return recipe


def memory(texts,recipe,name):
    fixture=Q.MemoryFixture(recipe)
    vm=H.VM(texts,fixture.externals(),maximum_steps=12000000)
    value=vm.run(COMMON,[fixture.s,1,1,1])
    need(value==2 and Q.get(fixture.s,0)==0,'complete common/fill success')
    out=fixture.output
    need(out['shape']==recipe['shape'] and out['dtype']==1 and out['requires_grad']==0,
         'original independent detached Bool descriptor/shape')
    words=Q.oracle_words(recipe)
    if recipe['dtype'] in (7,8):expected=[truth(recipe['dtype'],x) for x in words]
    elif recipe['dtype'] in Q.INTEGER_FORMAT:expected=[Q.integer_oracle(recipe['dtype'],x) for x in words]
    else:
        scalar_vm=H.VM(texts)
        expected=[Q.scalar(scalar_vm,recipe['dtype'],x) for x in words]
    actual=[]
    for coordinate in Q.coordinates(out['shape']):
        at=out['base']+sum(x*s for x,s in zip(coordinate,out['strides']))
        actual.append(fixture.s[at])
    need(actual==expected and all(x in (0,1) for x in actual),'physical Bool output versus independent coordinates/two-lane truth')
    need(bytes(fixture.s[8192+672:8192+1344])==fixture.input_before[0],'source descriptor/Owner fields untouched')
    base,raw=fixture.input_storage
    need(bytes(fixture.s[base:base+len(raw)])==raw,'source physical storage untouched')
    loads=[x for x in vm.calls if x['function']=='typed_load']
    if not words:
        need(not loads and not any(x['function']==FILL for x in vm.calls),'empty case performs no element or fill reads')
    elif recipe['dtype']==8:
        need(len(loads)==len(words)*2,'two scalar lanes per complex128 element')
        for a,b in zip(loads[0::2],loads[1::2]):
            need(a['args'][2]==b['args'][2]==8 and b['args'][1]==a['args'][1]+8,
                 'real/imag complete adjacent8-byte lanes, never a16-byte typed load')
    elif recipe['dtype']==7:
        need(len(loads)==len(words)*2 and all(x['args'][2]==8 for x in loads),'complex64 original two packed8-byte reads')
    result={'name':name,'dtype':recipe['dtype'],'shape':recipe['shape'],'strides':recipe['strides'],
            'offset':recipe['offset'],'count':len(actual),'output_strides':out['strides'],
            'result_bytes':pin(bytes(actual)),'steps':vm.steps,'calls':len(vm.calls),
            'byte_loads':len(vm.loads),'byte_stores':len(vm.stores),'source_unchanged':True,
            'allocation_events':[x for x in fixture.events if x[0]!='so_storage_live'],
            'external_boundaries':sorted(fixture.externals())}
    return result,vm


def layouts(before,after,quick=False):
    c=Q.load_module(Q.ORIGINAL_CASES,'original_complete_logical_not_geometry')
    shapes=[('scalar',[],[],0)]+list(c.GEOMETRIES)
    shapes += [('vector%d-step%d'%(n,s),[n],[s],2) for n in (1,17,33,257) for s in (1,2)]
    if quick:shapes=[shapes[0],shapes[1],shapes[-1]]
    rows=[]
    for dtype in (7,8):
        for name,shape,strides,offset in shapes:
            row,_=memory(after,make_complex(dtype,shape,strides,offset),name)
            rows.append(row)
    preserved=[]
    for dtype in (0,1,2,4,5,6,9,10,11,12):
        for name,shape,strides,offset in ([shapes[0]] if quick else [shapes[0],c.GEOMETRIES[0],c.GEOMETRIES[6],c.GEOMETRIES[9]]):
            recipe=Q.make_small(dtype,shape,strides,offset) if dtype in Q.INTEGER_FORMAT else c.make(dtype,shape,strides,offset)
            a,avm=memory(after,recipe,'legacy-'+name)
            b,bvm=memory(before,recipe,'legacy-'+name)
            for key in a:
                if key!='steps':need(a[key]==b[key],'whole legacy allocation/layout/result counts preserved')
            need(avm.calls==bvm.calls and avm.loads==bvm.loads and avm.stores==bvm.stores,
                 'all legacy call arguments and byte access order unchanged')
            preserved.append(a)
    return {'complex_cases':len(rows),'complex_rows':rows,'legacy_cases':len(preserved),'legacy_rows':preserved,
            'scope':'All49 interpreted HIA functions execute. Allocator, storage/private lookup, descriptor validation and Owner publication remain explicitly listed cuts, not native qualification.'}


def errors_and_traps(before,after):
    rows=Q.check_common_failures(before,after)['rows']
    for dtype,phase in itertools.product((7,8),('alloc','descriptor','validate')):
        f=Q.MemoryFixture(make_complex(dtype,[3],[1],2),phase)
        vm=H.VM(after,f.externals())
        value=vm.run(COMMON,[f.s,1,1,1])
        want=3 if phase in ('alloc','descriptor') else 9
        need(value==0 and Q.get(f.s,0)==want,'complex exact allocation/descriptor/validation error')
        base,raw=f.input_storage
        need(bytes(f.s[base:base+len(raw)])==raw,'complex failure source storage untouched')
        rows.append({'dtype':dtype,'failure_at':phase,'value':value,'error':want})
    for dtype in (7,8):
        f=Q.MemoryFixture(make_complex(dtype,[3],[1],2))
        Q.word(f.s,139264+200000+64+24,1)
        vm=H.VM(after,f.externals())
        value=vm.run(COMMON,[f.s,1,1,1])
        need(value==0 and Q.get(f.s,0)==9 and not any(x['function']=='typed_store' for x in vm.calls),
             'complex truncated logical storage rejects before any Bool store')
        rows.append({'dtype':dtype,'failure_at':'storage_length_before_offset','value':value,'error':9})
    f=Q.MemoryFixture(make_complex(8,[],[],0))
    # Install the output descriptor before truncating the physical state buffer.
    f.define(2,1,[],[],1048576,0,1)
    trap_base=524288
    original_base,original_raw=f.input_storage
    f.s[trap_base:trap_base+len(original_raw)]=original_raw
    Q.word(f.s,8192+672+16,trap_base)
    f.s=f.s[:trap_base+12]
    vm=H.VM(after,f.externals())
    try:vm.run(FILL,[f.s,1,1,2,1])
    except H.Trap as e:
        need('bounds' in str(e),'actual second-lane byte bounds trap')
        need(not vm.stores,'trap occurs before Bool write')
        tail=[x for x in vm.calls if x['function']=='typed_load']
        need(len(tail)==2 and tail[0]['args'][1:]==[trap_base,8] and tail[1]['args'][1:]==[trap_base+8,8],
             'complete first-lane then partial second-lane load prefix')
        trap={'reason':str(e),'typed_load_prefix':tail,'byte_stores':len(vm.stores)}
    else:raise ValueError('missing physical second-lane trap')
    return {'cases':len(rows),'rows':rows,'second_lane_physical_trap':trap}


def scalar_edges(after):
    vm=H.VM(after)
    rows=[]
    for dtype,width in [(7,8),(8,16)]:
        Q.reset(vm);actual=vm.run('dtype_width',[dtype]);need(actual==width,'unchanged dtype width')
        rows.append({'dtype':dtype,'width':actual})
    f=Q.MemoryFixture(make_complex(8,[],[],0))
    vm=H.VM(after,f.externals())
    out=vm.run('typed_load',[f.s,262144,16])
    need(out==0 and Q.get(f.s,0)==7 and not vm.loads,'shared typed_load16 exact refusal remains')
    return {'dtype_widths':rows,'shared_typed_load16_still_rejects_status7':True}


def negatives(before,after):
    changes=[
        ('left_complex128_wrong_dtype',COMMON,'ln_c128:u64 = const() {"value":8}','ln_c128:u64 = const() {"value":13}','admit'),
        ('right_complex128_wrong_dtype',COMMON,'lr_c128:u64 = const() {"value":8}','lr_c128:u64 = const() {"value":13}','admit'),
        ('left_intersection',COMMON,'bool.or(ln_is_c64,ln_is_c128)','bool.and(ln_is_c64,ln_is_c128)','admit'),
        ('right_intersection',COMMON,'bool.or(lr_is_c64,lr_is_c128)','bool.and(lr_is_c64,lr_is_c128)','admit'),
        ('complex64_real_negative_zero',VALUE,'9223372034707292159','9223372036854775807','value'),
        ('complex64_imag_negative_zero',VALUE,'9223372034707292159','18446744071562067967','value'),
        ('complex128_keep_sign',VALUE,'9223372036854775807','18446744073709551615','value'),
        ('complex128_omit_imag',VALUE,'bit.or(cz_real,cz_imag)','bit.or(cz_real,cz_real)','value'),
        ('complex128_omit_real',VALUE,'bit.or(cz_real,cz_imag)','bit.or(cz_imag,cz_imag)','value'),
        ('wrong_packed_operand',VALUE,'select(cz_wide,cz_both,cz_real)','select(cz_wide,cz_both,cz_imag)','value'),
        ('wrong_mask_selection',VALUE,'select(cz_wide,cz_lane_mask,cz_pair_mask)','select(cz_wide,cz_pair_mask,cz_lane_mask)','value'),
        ('wide_dtype7',FILL,'cx_dtype:u64 = const() {"value":8}','cx_dtype:u64 = const() {"value":7}','memory'),
        ('wide_width16',FILL,'cx_lane:u64 = const() {"value":8}','cx_lane:u64 = const() {"value":16}','memory'),
        ('imag_at_real',FILL,'int.add.wrap(v63,cx_lane)','int.add.wrap(v63,v51)','memory'),
        ('ignore_second_address',FILL,'select(cx_wide,cx_imag,v69)','select(cx_wide,v69,v69)','memory'),
        ('all_scalar_reads8',FILL,'select(cx_wide,cx_lane,v50)','select(cx_wide,cx_lane,cx_lane)','legacy'),
        ('output_non_bool_dtype',COMMON,'dtype:u64 = const() {"value":1}','dtype:u64 = const() {"value":2}','memory'),
        ('non_bool_result',VALUE,'lz_one:u64 = const() {"value":1}','lz_one:u64 = const() {"value":2}','value'),
        ('reverse_zero',VALUE,'compare.eq(lz_raw,lz_zero)','compare.ne(lz_raw,lz_zero)','value'),
    ]
    results=[]
    sigs={n:H.signature(t) for n,t in after.items()}
    for name,fn,old,new,kind in changes:
        need(after[fn].count(old)==1,'unique full mutant site')
        mutant=after.copy();mutant[fn]=mutant[fn].replace(old,new)
        H.validate(H.parse(mutant[fn]),sigs)
        try:
            if kind=='admit':admission(before,mutant,False)
            elif kind=='value':complex_values(mutant,0,False)
            elif kind=='memory':
                for dtype in (7,8):memory(mutant,make_complex(dtype,[9],[1],2),'mutant-complex')
            else:layouts(before,mutant,True)
        except (ValueError,H.Trap) as e:reason=type(e).__name__+': '+str(e)
        else:raise ValueError('semantic mutant survived: '+name)
        results.append({'name':name,'function':fn,'before_span':old,'after_span':new,
                        'complete_mutant_utf8':mutant[fn],'complete_mutant':pin(mutant[fn].encode()),'rejection':reason})
    return results


def main():
    start=time.perf_counter()
    before,after,support,patch=sources()
    sigs={n:H.signature(t) for n,t in after.items()}
    typed={n:H.validate(H.parse(after[n]),sigs) for n in support['interpreted']}
    checks={
        'vm_selfchecks':Q.check_vm(),
        'admission':admission(before,after),
        'complex_values':complex_values(after),
        'all_previous_dtype_values':preexisting_values(before,after),
        'layouts':layouts(before,after),
        'errors_and_traps':errors_and_traps(before,after),
        'unchanged_scalar_boundaries':scalar_edges(after),
        'complete_original_public_command':Q.check_command(after),
        'semantic_negatives':negatives(before,after),
    }
    report={'schema':'r54.logical-not-complex.complete-source-cut-checks.v1',
            'status':'PASS_COMPLETE_HIA_SOURCE_CUT_CHECKS_ONLY',
            'baseline_runtime':support['runtime'],'actual_source_index':patch['actual_source_index'],
            'interpreted_functions':support['interpreted'],'external_boundaries':support['external_boundaries'],
            'typed_cfg':typed,'checks':checks,'elapsed_seconds':time.perf_counter()-start,
            'original_checker':pin(ORIGINAL_CHECK.read_bytes()),'original_vm':pin(Path(H.__file__).read_bytes()),
            'qualification':{'Torch_reference':False,'native':False,'full_SOURCE':False,'full_Owner':False},
            'limits':'Complete HIA bodies execute under named allocator/Owner/storage cuts. No H process, compiler, native image, Torch run or public API run.'}
    put('COMPLETE_RESULT.json',enc(report))
    print(json.dumps({'status':report['status'],'interpreted':len(typed),
        'admission_cases':checks['admission']['cases'],'complex_scalar_cases':checks['complex_values']['cases'],
        'legacy_scalar_cases':checks['all_previous_dtype_values']['cases'],
        'complex_layout_cases':checks['layouts']['complex_cases'],'legacy_layout_cases':checks['layouts']['legacy_cases'],
        'error_cases':checks['errors_and_traps']['cases'],'protocol_cases':checks['complete_original_public_command']['cases'],
        'negative_controls':len(checks['semantic_negatives']),'elapsed':report['elapsed_seconds']},sort_keys=True))


if __name__=='__main__':
    main()
