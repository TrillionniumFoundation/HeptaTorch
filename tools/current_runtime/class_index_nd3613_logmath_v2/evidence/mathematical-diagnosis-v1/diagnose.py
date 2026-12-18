"""Diagnostic replay of complete pure HIA arithmetic, not a qualification oracle."""
import functools,hashlib,json,math,pathlib,re,struct,time
HERE=pathlib.Path(__file__).resolve().parent
SOURCE=pathlib.Path('/tmp/heptatorch-class-index-nd3613-recovery-v1/actual-complete-source-v2/source/aggregate.hepta')
raw=SOURCE.read_bytes()
assert len(raw)==11667462 and hashlib.sha256(raw).hexdigest()=='1a4f15c7c51bbdafbb85e34513c2f68e99bf1b2f2cc927543079d4ec36f6f682'
bodies={m.group(1):m.group(0) for m in re.finditer(r'^fn ([A-Za-z0-9_]+)\(.*?(?=^fn |\Z)',raw.decode(),re.M|re.S)}
roots=['native_softmax_exact_exp','native_logsoftmax_log_positive','native_softmax_exact_add','native_softmax_exact_sub','native_softmax_exact_mul','classnll3410_log_fnma','classnll3410_log_exp_payload','logf','expf','fmaf','divf','mulf','subf','addf','ltf','fromu','classweight3471_exact_add','classweight3471_exact_mul']
roots += ['classnll3410_batch_mask','native_softmax_exact_div']
roots=[n for n in roots if n in bodies]
selected={};queue=list(roots)
while queue:
    n=queue.pop()
    if n in selected:continue
    selected[n]=bodies[n];queue.extend(re.findall(r'"function":"([A-Za-z0-9_]+)"',bodies[n]))
def args(s):return [] if not s else s.split(',')
def variables(s):return [x.split(':')[0] for x in args(s)]
def checked_div(a,b):
    if b==0:raise ArithmeticError('HIA division by zero')
    return a//b
def checked_rem(a,b):
    if b==0:raise ArithmeticError('HIA remainder by zero')
    return a%b
def checked_shl(a,b):
    if b>=64:raise ArithmeticError('HIA shift count')
    return (a<<b)&((1<<64)-1)
def checked_shr(a,b):
    if b>=64:raise ArithmeticError('HIA shift count')
    return a>>b
generated=['from functools import lru_cache']
for name,body in selected.items():
    decl=body.splitlines()[0];head=re.fullmatch(r'fn (\w+)\((.*?)\) -> \(u64\) effects\(.*?\) entry\((\w+)\)',decl);assert head,decl
    blocks={m.group(1):(variables(m.group(2)),m.group(3).splitlines()) for m in re.finditer(r'^block (\w+)\((.*?)\)\n(.*?)(?=^block |^end\n)',body,re.M|re.S)}
    params=variables(head.group(2));assert all(':u64' in x for x in args(head.group(2)))
    lines=['@lru_cache(maxsize=None)','def '+name+'('+','.join(params)+'):','    pc='+repr(head.group(3)),'    while True:']
    def jump(label,values,indent):
        names=blocks[label][0];values=args(values);assert len(names)==len(values),(name,label,names,values)
        z=[]
        if names:z.append(indent+','.join(names)+(',' if len(names)==1 else '')+' = '+','.join(values)+(',' if len(names)==1 else ''))
        z.extend([indent+'pc='+repr(label),indent+'continue'])
        return z
    for label,(bp,ins) in blocks.items():
        lines.append('        if pc=='+repr(label)+':')
        for line in ins:
            t=line.strip()
            if not t:continue
            m=re.fullmatch(r'(\w+):(u64|bool) = ([\w.]+)\((.*?)\)(?: (\{.*\}))?',t)
            if m:
                var,typ,op,arg,attr=m.groups();a=args(arg);at=json.loads(attr) if attr else {}
                if op=='const':v=repr(at['value'])
                elif op=='call':v=at['function']+'('+','.join(a)+')'
                elif op=='select':v='('+a[1]+' if '+a[0]+' else '+a[2]+')'
                elif op.startswith('compare.'):
                    operator={'eq':'==','ne':'!=','lt':'<','le':'<=','gt':'>','ge':'>='}[op.split('.')[1]];v='('+a[0]+operator+a[1]+')'
                elif op in ('bool.and','bool.or'):v='('+a[0]+(' and ' if op.endswith('and') else ' or ')+a[1]+')'
                elif op.startswith('bit.'):v='('+a[0]+{'and':'&','or':'|','xor':'^'}[op.split('.')[1]]+a[1]+')'
                elif op.endswith('.wrap'):v='(('+a[0]+{'add':'+','sub':'-','mul':'*'}[op.split('.')[1]]+a[1]+')&MASK)'
                elif op.endswith('.checked'):v='checked_'+op.split('.')[1]+'('+','.join(a)+')'
                else:raise AssertionError((name,t))
                lines.append('            '+var+' = '+v);continue
            m=re.fullmatch(r'jump (\w+)\((.*?)\)',t)
            if m:lines.extend(jump(m.group(1),m.group(2),'            '));continue
            m=re.fullmatch(r'branch (\w+) (\w+)\((.*?)\) (\w+)\((.*?)\)',t)
            if m:
                cond,yes,ya,no,na=m.groups();lines.append('            if '+cond+':');lines.extend(jump(yes,ya,'                '));lines.append('            else:');lines.extend(jump(no,na,'                '));continue
            m=re.fullmatch(r'ret\((\w+)\)',t)
            if m:lines.append('            return '+m.group(1));continue
            raise AssertionError((name,t))
    lines.append('        raise AssertionError(pc)')
    generated.extend(lines)
code='\n'.join(generated)+'\n';(HERE/'generated-complete-HIA-math.py').write_text(code)
M=dict(MASK=(1<<64)-1,checked_div=checked_div,checked_rem=checked_rem,checked_shl=checked_shl,checked_shr=checked_shr)
exec(compile(code,str(HERE/'generated-complete-HIA-math.py'),'exec'),M)
def words(h):return list(struct.unpack('<'+'I'*(len(h)//8),bytes.fromhex(h)))
def hx(a):return struct.pack('<'+'I'*len(a),*a).hex()
def f32word(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def value(w):return struct.unpack('<f',struct.pack('<I',w))[0]
# These validate the evaluator's operations, not the tensor comparison policy.
for a,b in [(0x3f800000,0x40000000),(0xbf800000,0x3f000000),(0x3eaaaaab,0x3f4ccccd),(0x80000000,0x80000000)]:
    assert M['mulf'](a,b)==f32word(value(a)*value(b))
    assert M['addf'](a,b)==f32word(value(a)+value(b))
native=json.loads((HERE/'complete-native.json').read_text())
comparison=json.loads((HERE/'complete-public-comparison.json').read_text())
rows={r['name']:r for r in native['rows']}
deltas={d['path']:d for d in comparison['differences']}
records=[]
plan=json.loads((HERE.parent/'reference-package-v1/cases.json').read_text())
for row in native['rows']:
    if row['spec']['kernel']!='ce':continue
    name=row['name'];shape=row['forward']['input']['shape'];N,C=shape[:2];S=math.prod(shape[2:]);x=words(row['forward']['input']['logical_hex'])
    nll=rows['nll'+name[2:]];incoming=words(nll['cycles'][0]['gradients']['input']['snapshot']['logical_hex'])
    actual=words(row['cycles'][0]['gradients']['input']['snapshot']['logical_hex'])
    key=name+'/cycle/0/gradients/input/snapshot/logical_hex'
    reference=words(deltas[key]['reference']) if key in deltas else actual
    outputs={mode:[0]*len(x) for mode in ['old','new']}
    for n in range(N):
      for s in range(S):
        ids=[(n*C+c)*S+s for c in range(C)]
        oldmax=x[ids[0]]
        for j in ids[1:]:
            if M['ltf'](oldmax,x[j]):oldmax=x[j]
        # Fixed normal C++ path initializes -inf and ignores unordered max inputs.
        newmax=0xff800000
        for j in ids:
            if M['ltf'](newmax,x[j]):newmax=x[j]
        oldsum=0;newsum=0;lane=int(s<(S-S%8))
        for j in ids:
            oldsum=M['addf'](oldsum,M['expf'](M['subf'](x[j],oldmax)))
            newsum=M['native_softmax_exact_add'](newsum,M['native_softmax_exact_exp'](M['native_softmax_exact_sub'](x[j],newmax),lane))
        oldlog=M['logf'](oldsum)
        # vec::map log uses the vector logarithm even for its tail.
        newlog=M['native_logsoftmax_log_positive'](newsum)
        for j in ids:
            outputs['old'][j]=M['subf'](M['subf'](x[j],oldmax),oldlog)
            outputs['new'][j]=M['native_softmax_exact_sub'](M['native_softmax_exact_sub'](x[j],newmax),newlog)
    target=list(struct.unpack('<'+'q'*row['forward']['target']['numel'],bytes.fromhex(row['forward']['target']['logical_hex'])))
    weight=words(row['forward']['weight']['logical_hex']) if row['spec']['weighted'] else None
    ignore=plan['fixtures'][row['spec']['fixture']]['ignore_index']
    forward_models={}
    for outmode in ['old','new']:
      out=outputs[outmode];reduction=row['spec']['reduction'];values=[];partials=[0]*8;total_partials=[0]*8;active=0
      for i,t in enumerate(target):
        if t==ignore:
            if reduction==0:values.append(0)
            continue
        active+=1;word=out[(i//S*C+t)*S+i%S];w=weight[t] if weight is not None else 0x3f800000
        if reduction==0:values.append(M['native_softmax_exact_mul'](word^0x80000000,w));continue
        term=M['native_softmax_exact_mul'](word,w) if weight is not None else word
        partials[0]=M['native_softmax_exact_sub'](partials[0],term)
        if weight is not None:total_partials[0]=M['native_softmax_exact_add'](total_partials[0],w)
        for level in range(7):
            if i&M['classnll3410_batch_mask'](len(target),level):break
            partials[level+1]=M['native_softmax_exact_add'](partials[level+1],partials[level]);partials[level]=0
            if weight is not None:
                total_partials[level+1]=M['native_softmax_exact_add'](total_partials[level+1],total_partials[level]);total_partials[level]=0
      if reduction:
        loss=0;total=0
        for v in partials:loss=M['native_softmax_exact_add'](loss,v)
        if weight is not None:
            for v in total_partials:total=M['native_softmax_exact_add'](total,v)
        else:total=M['fromu'](active)
        if not target:loss=0x7fc00000 if reduction==1 else 0
        elif reduction==1:loss=M['native_softmax_exact_div'](loss,total)
        values=[loss]
      actual_forward=words(row['forward']['output']['logical_hex']);fkey=name+'/forward/output/logical_hex'
      reference_forward=words(deltas[fkey]['reference']) if fkey in deltas else actual_forward
      forward_models[outmode]={'native_differences':sum(a!=b for a,b in zip(values,actual_forward)),'reference_differences':sum(a!=b for a,b in zip(values,reference_forward)),'first_differences':[{'index':i,'predicted':hex(a),'native':hex(b),'reference':hex(c)} for i,(a,b,c) in enumerate(zip(values,actual_forward,reference_forward)) if a!=c][:8]}
    models={}
    for outmode in ['old','new']:
      for expmode in ['old','lane']:
       for arith in ['separate','fused']:
        pred=[0]*len(x)
        for n in range(N):
         for s in range(S):
          ids=[(n*C+c)*S+s for c in range(C)];total=0
          for j in ids:total=M['native_softmax_exact_add'](total,incoming[j])
          for j in ids:
           e=M['classnll3410_log_exp_payload'](outputs[outmode][j]) if expmode=='old' else M['native_softmax_exact_exp'](outputs[outmode][j],int(s<S-S%8))
           if arith=='separate':g=M['native_softmax_exact_sub'](incoming[j],M['native_softmax_exact_mul'](e,total))
           else:g=M['classnll3410_log_fnma'](e,total,incoming[j])
           if row['spec']['grad_mode']=='prezero':g=M['addf'](0,g)
           pred[j]=g
        models[outmode+'/'+expmode+'/'+arith]={'native_differences':sum(a!=b for a,b in zip(pred,actual)),'reference_differences':sum(a!=b for a,b in zip(pred,reference)),'first_differences':[{'index':i,'predicted':hex(a),'native':hex(b),'reference':hex(c)} for i,(a,b,c) in enumerate(zip(pred,actual,reference)) if a!=c][:8]}
    records.append({'name':name,'shape':shape,'elements':len(x),'models':models,'forward_models':forward_models})
totals={k:{'native_differences':sum(r['models'][k]['native_differences'] for r in records),'reference_differences':sum(r['models'][k]['reference_differences'] for r in records)} for k in records[0]['models']}
ftotals={k:{'native_differences':sum(r['forward_models'][k]['native_differences'] for r in records),'reference_differences':sum(r['forward_models'][k]['reference_differences'] for r in records)} for k in ['old','new']}
report={'schema':'heptatorch.nd192-source-math-diagnosis.v1','source':{'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()},'pure_HIA_functions':len(selected),'cases':len(records),'models':totals,'forward_models':ftotals,'records':records,'qualification_granted':False,'Torch_executed':False,'native_executed':False,'reference_or_comparison_modified':False}
(HERE/'diagnostic-report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({'cases':len(records),'models':totals,'forward_models':ftotals},sort_keys=True))

