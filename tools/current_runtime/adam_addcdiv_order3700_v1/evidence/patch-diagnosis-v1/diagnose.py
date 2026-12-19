#!/usr/bin/env python3
"""Independently replay parameter tails from immutable actual reference states."""
import argparse, hashlib, json, math, struct, sys
from pathlib import Path

def need(ok, message):
    if not ok: raise ValueError(message)

def pin(raw): return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def f32(value): return struct.unpack('<f', struct.pack('<f', value))[0]
def word(value): return struct.pack('<f', value).hex()
def values(snapshot):
    raw=bytes.fromhex(snapshot['logical_hex'])
    code={0:'f',4:'d'}[snapshot['dtype']]
    need(len(raw)==snapshot['numel']*snapshot['element_size'], 'complete saved tensor data')
    return struct.unpack('<'+code*snapshot['numel'],raw)

def powuf(base, exponent):
    value=f32(1.0)
    while exponent:
        if exponent & 1: value=f32(value*base)
        exponent >>= 1
        if exponent: base=f32(base*base)
    return value

def replay(reference, failed):
    need(reference['cases']==16 and reference['cycles']==128 and reference['snapshots']==3104, 'original16 census')
    need(failed['difference_count']==72 and failed['counters']['replayed_frames']==12512, 'original complete strict FAIL')
    records=[]
    for row in reference['rows']:
        for cycle in row['cycles']:
            options={}
            for group in cycle['groups']:
                words=[int(x,16) for x in group['option_words']]
                need(len(words)==8 and all(0<=x<=0xffffffff for x in words[:5]) and words[7]==0, 'original F32 option ABI')
                decoded=[struct.unpack('<f',struct.pack('<I',x))[0] for x in words[:5]]
                options.update({i:dict(zip(('lr','beta1','beta2','eps','weight_decay'),decoded),amsgrad=bool(words[5]),maximize=bool(words[6])) for i in group['params']})
            for parameter,(before,after) in enumerate(zip(cycle['before'],cycle['after'])):
                if before['gradient'] is None: continue
                opts=options[parameter]
                step=values(after['state']['step'])[0]
                need(step>0 and step==int(step), 'actual positive integer step')
                bc1=f32(1.0-powuf(opts['beta1'],int(step)))
                bc2=f32(1.0-powuf(opts['beta2'],int(step)))
                python_bc1=1.0-opts['beta1']**step
                python_bc2=1.0-opts['beta2']**step
                need(bc1==python_bc1 and bc2==python_bc2, 'this frozen matrix has exact bias corrections; no broader pow-domain claim')
                scalar=f32(opts['lr']/bc1)
                need(word(-scalar)==word(-(opts['lr']/python_bc1)), 'F32 scalar equals fixed Torch Python scalar conversion')
                ps=values(before['parameter']); means=values(after['state']['exp_avg'])
                squares=values(after['state']['max_exp_avg_sq' if opts['amsgrad'] else 'exp_avg_sq'])
                expected=after['parameter']['logical_hex']
                for index,(p,mean,square) in enumerate(zip(ps,means,squares)):
                    denominator=f32(f32(f32(math.sqrt(square))/f32(math.sqrt(bc2)))+opts['eps'])
                    base=p
                    if row['spec']['algorithm']==2:
                        base=f32(p*f32(1.0-opts['lr']*opts['weight_decay']))
                    old=f32(base-f32(f32(opts['lr']*f32(mean/bc1))/denominator))
                    candidate=f32(base+f32(f32((-scalar)*mean)/denominator))
                    actual=expected[index*8:index*8+8]
                    records.append(dict(case=row['name'],cycle=cycle['index'],parameter=parameter,index=index,
                        step=int(step),step_dtype=after['state']['step']['dtype'],before=word(p),base=word(base),
                        exp_avg=word(mean),square_or_maximum=word(square),bias1=word(bc1),bias2=word(bc2),
                        denominator=word(denominator),negative_scalar=word(-scalar),old=word(old),candidate=word(candidate),reference=actual))
    need(len(records)==480, 'every actual parameter update in all16 frozen cases')
    need(all(r['candidate']==r['reference'] for r in records), 'every candidate tail exactly equals actual reference word')
    first={}
    for diff in failed['differences']:
        first.setdefault(diff['where'].split('/')[0],diff)
    joined=[]
    for name,diff in first.items():
        found=[r for r in records if r['case']==name and '/'.join((name,'cycles',str(r['cycle']),'after',str(r['parameter']),'parameter','logical_hex',str(r['index'])))==diff['where']]
        need(len(found)==1 and found[0]['old']==diff['native_hex'] and found[0]['reference']==diff['reference_hex'], 'first actual native divergence reproduced from identical reference state')
        joined.append(dict(diff=diff,replay=found[0]))
    need(len(joined)==8 and all('adamw_' not in r['case'] for r in records if r['old']!=r['reference']), 'original Adam-only failure distribution')
    return dict(schema='heptatorch.adam-addcdiv-order.independent-tail-replay.v1',status='PASS_480_SAVED_STATE_TAILS_ONLY',
        cases=16,cycles=128,parameter_updates=480,candidate_exact=480,candidate_differences=0,
        old_tail_differences=sum(r['old']!=r['reference'] for r in records),original_actual_difference_count=72,
        first_actual_divergences_joined=joined,records=records,
        saved_reference_states_used=True,complete_native_execution_simulated=False,
        native_candidate_executed=False,Torch_executed_here=False,numerical_qualification_granted=False,
        existing_general_powuf_domain_changed=False,nonexact_bias_domain_qualification_granted=False,
        original_reference_changed=False,f32_tolerance=0,f64_tolerance=0,signed_zero_exact=True,
        full_PyTorch_rewrite_complete=False)

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, 'Python -I -S -B')
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--reference',type=Path,required=True);p.add_argument('--failure',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();ref=a.reference.read_bytes();failed=a.failure.read_bytes()
    need(pin(ref)==dict(bytes=2234928,sha256='afa35abf595e9ad5589265211a93e7f75bfc0891a93f1a2802fc986ebd5923b1'), 'whole original actual reference')
    need(pin(failed)==dict(bytes=253208,sha256='6810c20d5cc26431882c45f24daee91729e5f1d482f2a4e92e83aebca6bce101'), 'whole original actual strict FAIL')
    result=replay(json.loads(ref),json.loads(failed));result['reference']=pin(ref);result['original_failure']=pin(failed)
    need(a.reference.read_bytes()==ref and a.failure.read_bytes()==failed, 'complete immutable input reread')
    data=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with a.output.open('xb') as out:out.write(data)
    a.output.chmod(0o644)
    print(json.dumps(dict(status=result['status'],parameter_updates=480,candidate_differences=0,old_tail_differences=result['old_tail_differences'],first_actual_divergences_joined=len(result['first_actual_divergences_joined']),report=pin(data))),flush=True)
if __name__=='__main__':main()
