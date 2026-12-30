"""Complete HIA-body checks with explicit allocator/Owner cuts; no native claim."""
from pathlib import Path
import hashlib,importlib.util,itertools,json,math,random,struct,time
import HIA_VM as H

HERE=Path(__file__).resolve().parent
COMMON='rankn_logical_not_common_tensor';VALUE='rankn_logical_not_value'
FILL='rankn_logical_not_fill';COMMAND='rankn_logical_not_command'
ORIGINAL_CASES=Path('/workspace/scratch/d5c0a953b5f8/r54-smallint-classify-v1/original-repo/tests/rankn_logical_not_v2/cases.py')
WIDTH={0:4,1:1,2:8,4:8,5:2,6:2,9:1,10:1,11:2,12:4}
INTEGER_FORMAT={9:'B',10:'b',11:'h',12:'i'}

def need(x,m):
    if not x:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(name,b):
    p=HERE/'checks'/name;p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists():need(p.read_bytes()==b,'immutable test output differs: '+name)
    else:
        with p.open('xb') as f:f.write(b)
def load_module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def source():
    support=json.loads((HERE/'prepared/SUPPORT_FUNCTIONS.json').read_bytes())
    patch=json.loads((HERE/'prepared/PATCH_WITH_WHOLE_INVERSES.json').read_bytes())
    before={k:v['text'] for k,v in support['functions'].items()};after=before.copy()
    for k,v in patch['functions'].items():
        need(before[k]==v['before_utf8'],'exact original function text');after[k]=v['after_utf8']
    for k in before:
        if k not in (COMMON,VALUE):need(before[k]==after[k],'all support bodies unchanged')
    return before,after,support,patch
def reset(vm):vm.steps=0;vm.calls.clear();vm.loads.clear();vm.stores.clear()
def word(s,at,x):s[at:at+8]=int(x).to_bytes(8,'little')
def get(s,at):return int.from_bytes(s[at:at+8],'little')

def check_vm():
    rows=[]
    for op in ('int.div.checked','int.rem.checked'):
        text=f'fn calc(a:u64,b:u64) -> (u64) effects(trap) entry(start)\nblock start(a:u64,b:u64)\n  r:u64 = {op}(a,b)\n  ret(r)\nend\n'
        f=H.parse(text);H.validate(f,{'calc':f});vm=H.VM({'calc':text})
        for a,b in [(0,1),(1,1),(17,5),(H.MASK,1),(H.MASK,3),(1,H.MASK),(H.MASK,H.MASK)]:
            reset(vm);out=vm.run('calc',[a,b]);q,r=divmod(a,b)
            need(out==(q if op=='int.div.checked' else r),'independent divmod oracle')
            rows.append({'op':op,'a':a,'b':b,'out':out})
        for a in (0,1,H.MASK):
            try:reset(vm);vm.run('calc',[a,0])
            except H.Trap as e:need(str(e)=='division by zero','exact zero-divisor trap')
            else:raise ValueError('division by zero did not trap')
    t='fn calc(a:bool) -> (bool) effects() entry(start)\nblock start(a:bool)\n  r:bool = bool.not(a)\n  ret(r)\nend\n'
    f=H.parse(t);H.validate(f,{'calc':f});vm=H.VM({'calc':t})
    for x in (False,True):need(vm.run('calc',[x]) is (not x),'boolean negation')
    return {'positive_rows':rows,'zero_divisor_traps':6,'boolean_rows':2}

def admission(texts,left,right,sticky=0,action=1):
    state=bytearray(32768);word(state,4096,8192)
    word(state,8192+672+576,left);word(state,8192+1344+576,right);word(state,0,sticky)
    original=bytes(state);errors=[]
    def terror(s,code):
        errors.append(code)
        if not get(s,0):word(s,0,code)
        return 0
    vm=H.VM(texts,{'terror':terror},cuts={(COMMON,'geometry')});reached=False
    try:value=vm.run(COMMON,[state,1,2,action])
    except H.Cut as c:
        need(c.function==COMMON and c.block=='geometry' and c.args_at_cut==[state,1,2,action],'original geometry arguments')
        reached=True;value=None
    need(state[8:]==original[8:],'admission never changes non-error state')
    return {'geometry':reached,'value':value,'error':get(state,0),'terror_calls':errors,
            'dtype_reads':sum(c['function']=='tensor_dtype' for c in vm.calls),
            'byte_loads':len(vm.loads),'byte_stores':len(vm.stores),'steps':vm.steps}

def check_admission(before,after,compact=False):
    rows=[];domain=list(range(19))+[255,1<<32,H.MASK]
    for l,r,sticky in itertools.product(domain,domain,(0,3)):
        b=admission(before,l,r,sticky);a=admission(after,l,r,sticky)
        old_allowed={0,1,2,4,5,6};new_allowed=old_allowed|{9,10,11,12}
        wb=l in old_allowed and r in old_allowed;wa=l in new_allowed and r in new_allowed
        need(b['geometry']==wb and a['geometry']==wa,'exact old/current admission domains')
        need(a['error']==(sticky or (0 if wa else 7)),'current strict format/sticky error')
        need(b['error']==(sticky or (0 if wb else 7)),'original strict format/sticky error')
        if l not in {9,10,11,12} and r not in {9,10,11,12}:
            need({k:a[k] for k in ('geometry','value','error','terror_calls')}=={k:b[k] for k in ('geometry','value','error','terror_calls')},'old-domain observable admission unchanged')
        rows.append({'left':l,'right':r,'sticky':sticky,'before':b,'after':a})
    counter=[r for r in rows if r['left']==r['right'] and r['left'] in (9,10,11,12) and r['sticky']==0]
    return {'cases':len(rows),'counterexamples':counter,**({} if compact else {'rows':rows}),
            'scope':'Complete tensor_dtype/dptr/getw and admission HIA; only terror is an explicit sticky-error cut; stops at unchanged geometry.'}

def integer_oracle(dtype,raw):
    w=WIDTH[dtype];value=struct.unpack('<'+INTEGER_FORMAT[dtype],raw.to_bytes(w,'little'))[0]
    return int(not value)
def scalar(vm,dtype,raw,other=0,action=1,reserved=0,index=0):
    reset(vm);return vm.run(VALUE,[raw,other,dtype,action,reserved,index])

def check_values(before,after,full=True):
    old=H.VM(before);new=H.VM(after);dig=hashlib.sha256();counts={};examples=[]
    rng=random.Random(0x60026)
    for dtype in (9,10,11,12):
        bits=WIDTH[dtype]*8
        if full and dtype in (9,10,11):values=range(1<<bits)
        else:values=sorted(x for x in {0,1,2,3,(1<<(bits-1))-1,1<<(bits-1),(1<<bits)-1,0x80,0x8000} if x<(1<<bits))
        if dtype==12 and full:values=sorted(set(values)|{rng.getrandbits(32) for _ in range(4096)}|{(1<<i)+d for i in range(1,32) for d in (-1,0,1)})
        count=0
        for raw in values:
            expected=integer_oracle(dtype,raw);got=scalar(new,dtype,raw,other=raw^0x5a,action=1,reserved=13,index=27)
            need(got==expected and got in (0,1),'whole current integer value / independent signed unpack oracle')
            dig.update(struct.pack('<IQQ',dtype,raw,got));count+=1
        counts[str(dtype)]=count
        for raw in [0,1,1<<(bits-1),(1<<bits)-1]:
            examples.append({'dtype':dtype,'raw':raw,'signed_value':struct.unpack('<'+INTEGER_FORMAT[dtype],raw.to_bytes(WIDTH[dtype],'little'))[0],'old_value_only':scalar(old,dtype,raw),'new_value':scalar(new,dtype,raw),'public_original_admission':'reject_status7'})
    upper=[]
    for dtype,raw in itertools.product((9,10,11,12),(1<<8,1<<16,1<<31,1<<32,1<<63,H.MASK)):
        need(scalar(new,dtype,raw)==0,'full raw u64 zero test, no narrowing')
        upper.append({'dtype':dtype,'raw':raw,'result':0})
    legacy=[];cases=load_module(ORIGINAL_CASES,'logical_not_original_fixed_cases')
    for dtype in (0,1,2,4,5,6):
        for raw in cases.WORDS[dtype]:
            a=scalar(new,dtype,raw);b=scalar(old,dtype,raw)
            need(a==b,'original float/Bool/I64 value exact');need(a in (0,1),'original Bool output')
            legacy.append({'dtype':dtype,'raw':raw,'result':a})
    for dtype,raw in itertools.product((3,7,8,13,18,255,H.MASK),(0,1,0x8000,0x80000000,H.MASK)):
        need(scalar(new,dtype,raw)==scalar(old,dtype,raw),'out-of-admission helper fallback unchanged')
    return {'integer_counts':counts,'integer_digest':dig.hexdigest(),'examples':examples,'upper_bit_cases':upper,
            'legacy_boundary_rows':legacy,'legacy_fallback_cases':35,
            'oracle':'struct.unpack exact signed/unsigned source width followed by Python logical truth; no Torch execution'}

class MemoryFixture:
    """Concrete storage; cuts only allocator, storage lookup and Owner publication."""
    def __init__(self,recipe,fail=None):
        self.s=bytearray(2*1024*1024);self.next=32768;self.events=[];self.fail=fail
        self.private={};self.storage={};self.output=None;word(self.s,4096,8192)
        raw=bytes.fromhex(recipe['physical_hex']);self.input_storage=(262144,raw)
        self.s[262144:262144+len(raw)]=raw
        self.define(1,recipe['dtype'],recipe['shape'],recipe['strides'],262144,recipe['offset'],len(raw))
        self.input_before=bytes(self.s[8192+672:8192+1344]),bytes(raw)
    def area(self,n):
        p=self.next;self.next=(p+n+7)&~7;need(self.next<200000,'bounded fixture metadata allocator');return p
    def define(self,node,dtype,shape,strides,base,offset,length):
        p=8192+node*672;rank=len(shape);count=math.prod(shape);width=WIDTH[dtype]
        for at,x in [(0,rank),(8,count),(16,base+offset*width),(216,node),(232,offset*width),(576,dtype)]:word(self.s,p+at,x)
        if rank<=4:shape_at=p+96;stride_at=p+128
        else:
            h=self.area(64+rank*16);self.private[node+1000]=h
            word(self.s,p+104,node+1000);word(self.s,p+112,777)
            shape_at=h+64;stride_at=shape_at+rank*8
        for i,x in enumerate(shape):word(self.s,shape_at+i*8,x)
        for i,x in enumerate(strides):word(self.s,stride_at+i*8,x)
        row=200000+node*64;word(self.s,139264+row+24,length);self.storage[node]=row
        return p
    def alloc(self,s,size):
        self.events.append(['alloc',size])
        if self.fail=='alloc':word(s,0,3);return 0
        p=self.area(size);word(s,80,p);return p
    def hold(self,s,handle,epoch):
        need(epoch==777 and handle in self.private,'whole high-rank exact private hold');return self.private[handle]
    def release(self,s,handle):self.events.append(['hold_release',handle]);return 1
    def live(self,s,handle):
        self.events.append(['so_storage_live',handle]);return self.storage.get(handle,0)
    def terror(self,s,code):
        self.events.append(['terror',code])
        if not get(s,0):word(s,0,code)
        return 0
    def descriptor(self,s,dtype,rank,count,nbytes,requires,geo,hold,reserved):
        self.events.append(['rankn_make_descriptor',dtype,rank,count,nbytes,requires,geo,hold,reserved])
        need(dtype==1 and nbytes==count and requires==reserved==0,'original detached independent Bool descriptor')
        if self.fail=='descriptor':word(s,0,3);return 0
        shape=[get(s,geo+64+8*i) for i in range(rank)]
        strides=[get(s,geo+64+8*(rank+i)) for i in range(rank)]
        need(count==math.prod(shape),'complete descriptor shape/count')
        size=max(1,count);base=1048576;s[base:base+size]=b'\xa5'*size
        self.define(2,1,shape,strides,base,0,size)
        self.output={'base':base,'count':count,'shape':shape,'strides':strides,'dtype':dtype,'requires_grad':requires}
        return 2
    def validate(self,s,node):
        self.events.append(['rankn_descriptor_valid',node])
        need(node==2 and self.output is not None,'whole common publishes only newly created node')
        return 0 if self.fail=='validate' else 1
    def externals(self):return {'alloc':self.alloc,'private_hold':self.hold,'hold_release':self.release,'so_storage_live':self.live,'terror':self.terror,'rankn_make_descriptor':self.descriptor,'rankn_descriptor_valid':self.validate}

def coordinates(shape):return itertools.product(*(range(n) for n in shape))
def oracle_words(recipe):
    raw=bytes.fromhex(recipe['physical_hex']);w=recipe['width'];values=[]
    for c in coordinates(recipe['shape']):
        i=recipe['offset']+sum(a*b for a,b in zip(c,recipe['strides']));v=int.from_bytes(raw[i*w:(i+1)*w],'little');values.append(v)
    return values
def make_small(dtype,shape,strides,offset=0,words=None):
    width=WIDTH[dtype];bits=8*width
    values=words if words is not None else [0,1,(1<<(bits-1)),(1<<bits)-1,0,2,(1<<(bits-1))-1]
    length=max(1,offset+1+sum((n-1)*s for n,s in zip(shape,strides))) if math.prod(shape) else max(1,offset)
    raw=bytearray(b''.join(int(values[i%len(values)]).to_bytes(width,'little') for i in range(length)))
    if math.prod(shape):
        for i,c in enumerate(coordinates(shape)):
            at=width*(offset+sum(x*s for x,s in zip(c,strides)));raw[at:at+width]=values[i%len(values)].to_bytes(width,'little')
    return {'dtype':dtype,'width':width,'shape':list(shape),'strides':list(strides),'offset':offset,'storage_elements':length,'physical_hex':raw.hex(),'layout':'smallint-fixed-unary'}

def check_memory_case(texts,recipe,name,oracle_vm=None):
    f=MemoryFixture(recipe);vm=H.VM(texts,f.externals(),maximum_steps=12000000)
    value=vm.run(COMMON,[f.s,1,1,1]);need(value==2 and get(f.s,0)==0,'whole common/fill successful byte execution')
    out=f.output;need(out['shape']==recipe['shape'] and out['dtype']==1 and out['requires_grad']==0,'Bool dtype, shape and detached allocation')
    words=oracle_words(recipe)
    expected=[integer_oracle(recipe['dtype'],x) for x in words] if recipe['dtype'] in INTEGER_FORMAT else [scalar(oracle_vm,recipe['dtype'],x) for x in words]
    actual=[]
    for c in coordinates(out['shape']):
        at=out['base']+sum(x*s for x,s in zip(c,out['strides']));actual.append(f.s[at])
    need(actual==expected,'complete HIA geometry/offset/typed load/Bool store versus independent coordinates and truth')
    need(bytes(f.s[8192+672:8192+1344])==f.input_before[0],'source descriptor and ownership fields unchanged')
    base,raw=f.input_storage;need(bytes(f.s[base:base+len(raw)])==raw,'source storage unchanged')
    need(all(x in (0,1) for x in actual),'every physical result Bool')
    if not words:need(not any(c['function']==FILL for c in vm.calls),'empty case skips fill and scalar reads')
    return {'name':name,'dtype':recipe['dtype'],'shape':recipe['shape'],'input_strides':recipe['strides'],'offset':recipe['offset'],
            'output_strides':out['strides'],'count':len(actual),'result_bytes':pin(bytes(actual)),'steps':vm.steps,
            'calls':len(vm.calls),'byte_loads':len(vm.loads),'byte_stores':len(vm.stores),'source_unchanged':True,
            'allocation_events':[x for x in f.events if x[0] not in ('so_storage_live',)],
            'external_cut_names':sorted(f.externals())}

def check_layouts(before,after,quick=False):
    c=load_module(ORIGINAL_CASES,'logical_not_original_layout_cases');rows=[];old=H.VM(before)
    shapes=[('scalar',[],[],0)]+list(c.GEOMETRIES)
    shapes += [('vector%d-step%d'%(n,s),[n],[s],2) for n in (1,17,33,257) for s in (1,2)]
    if quick:shapes=[shapes[0],shapes[1],shapes[-1]]
    for dtype in (9,10,11,12):
        for name,shape,strides,offset in shapes:
            rows.append(check_memory_case(after,make_small(dtype,shape,strides,offset),name))
    for dtype in (0,1,2,4,5,6):
        for name,shape,strides,offset in ([shapes[0]] if quick else [shapes[0],c.GEOMETRIES[0],c.GEOMETRIES[6],c.GEOMETRIES[9]]):
            recipe=c.make(dtype,shape,strides,offset)
            a=check_memory_case(after,recipe,'legacy-'+name,old)
            b=check_memory_case(before,recipe,'legacy-'+name,old)
            for k in ('output_strides','count','result_bytes','source_unchanged','allocation_events'):
                need(a[k]==b[k],'complete legacy memory result/layout/allocation equality')
            rows.append(a)
    return {'cases':len(rows),'rows':rows,'scope':'Entire common/fill/layout/checked offsets/dtype_width/typed byte load/store HIA executes; allocator/Owner and private/storage lookup are named cuts. Not native or full Owner verification.'}

def check_common_failures(before,after):
    rows=[]
    for dtype,phase in itertools.product((2,9,10,11,12),('alloc','descriptor','validate')):
        recipe=make_small(dtype,[3],[1],2) if dtype>=9 else load_module(ORIGINAL_CASES,'logical_not_failure_cases').make(2,[3],[1],2)
        f=MemoryFixture(recipe,phase);vm=H.VM(after,f.externals());value=vm.run(COMMON,[f.s,1,1,1])
        expected=3 if phase in ('alloc','descriptor') else 9
        need(value==0 and get(f.s,0)==expected,'complete caller allocation/descriptor/validation refusal')
        base,raw=f.input_storage;need(bytes(f.s[base:base+len(raw)])==raw,'failure source storage unchanged')
        rows.append({'dtype':dtype,'failure_at':phase,'value':value,'error':get(f.s,0),'events':[x for x in f.events if x[0]!='so_storage_live']})
    for dtype in (9,10,11,12):
        f=MemoryFixture(make_small(dtype,[3],[1],2));word(f.s,139264+200000+64+24,1)
        vm=H.VM(after,f.externals());value=vm.run(COMMON,[f.s,1,1,1])
        need(value==0 and get(f.s,0)==9,'original available/offset storage refusal')
        need(not any(c['function']=='typed_store' for c in vm.calls),'bad storage refuses before output store')
        rows.append({'dtype':dtype,'failure_at':'storage_length_before_offset','value':value,'error':9})
    return {'cases':len(rows),'rows':rows}

def check_command(texts):
    original=H.parse(texts[COMMAND]);rows=[]
    need([t for _,t in original['params']]==['readbuf','mutbuf','mutbuf','u64','u64','u64'],'original command ABI')
    for version,action,reserved_slot,lookup,common_result in itertools.product((0,1,2),(0,1,2),(None,32,40,48,56),(0,1),(0,2)):
        state=bytearray(32768);wire=bytearray(64);word(state,8,5)
        word(wire,0,60026);word(wire,8,version);word(wire,16,action);word(wire,24,77)
        if reserved_slot is not None:word(wire,reserved_slot,1)
        calls=[]
        def terror(s,code):calls.append(['terror',code]);word(s,0,code);return 0
        def find(s,handle):calls.append(['lookup',handle]);return lookup
        def common(s,left,right,which):calls.append(['common',left,right,which]);return common_result
        def publish(s,node,floor):calls.append(['publish',node,floor]);return 99 if node else 0
        def emit(*args):calls.append(['emit']+[H.VM.show(x) for x in args]);return 64
        ex={'terror':terror,'rankn_lookup':find,COMMON:common,'rankn_created_result':publish,'rankn_logical_not_emit_response':emit}
        vm=H.VM(texts,ex);value=vm.run(COMMAND,[bytes(wire),bytearray(64),state,0,0,5])
        accepted=version==1 and action==1 and reserved_slot is None
        need(any(x[0]=='lookup' for x in calls)==accepted,'whole version/action/reserved rejection')
        if accepted and lookup:
            need(['common',lookup,lookup,1] in calls,'same unary input forwarded twice')
            need(['publish',common_result,5] in calls,'original result publication and node floor')
        else:need(not any(x[0]=='common' for x in calls),'no computation before full protocol/lookup admission')
        if not accepted:need(get(state,0)==7,'original exact protocol format error')
        rows.append({'version':version,'action':action,'reserved_slot':reserved_slot,'lookup':lookup,'common':common_result,'return':value,'error':get(state,0),'calls':calls})
    return {'cases':len(rows),'rows':rows,'scope':'Original complete public command body; lookup, arithmetic result and publication are explicit cuts.'}

def population():
    c=load_module(ORIGINAL_CASES,'logical_not_original_population');original=c.cases()
    need(len(original)==731 and sum(len(x['actions']) for x in original)==731,'complete original population')
    additional=[]
    for dtype in (9,10,11,12):
        for length,stride in itertools.product(c.LENGTHS,(1,2)):
            additional.append({'id':f'smallint-d{dtype}-length{length}-stride{stride}','recipe':make_small(dtype,[length],[stride],2),'actions':[1]})
        for name,shape,strides,offset in c.GEOMETRIES:
            additional.append({'id':f'smallint-d{dtype}-{name}','recipe':make_small(dtype,shape,strides,offset),'actions':[1]})
        bits=WIDTH[dtype]*8
        for raw in (0,1,2,(1<<(bits-1))-1,1<<(bits-1),(1<<bits)-1):
            additional.append({'id':f'smallint-d{dtype}-scalar-{raw}','recipe':make_small(dtype,[],[],words=[raw]),'actions':[1]})
    need(len(additional)==244 and len({x['id'] for x in additional})==244,'separate complete new integer population')
    put('ORIGINAL731_CASES.json',enc(original));put('ADDITIONAL244_CASES.json',enc(additional))
    return {'original':pin(enc(original)),'original_cases':731,'original_calls':731,'additional':pin(enc(additional)),
            'additional_cases':244,'additional_calls':244,'original_cases_source':pin(ORIGINAL_CASES.read_bytes()),
            'Torch_reference_executed':False,'native_population_executed':False}

def mutants(before,after):
    changes=[
        ('left_lower8',COMMON,'ln_first:u64 = const() {"value":9}','ln_first:u64 = const() {"value":8}','admission'),
        ('left_upper13',COMMON,'ln_last:u64 = const() {"value":12}','ln_last:u64 = const() {"value":13}','admission'),
        ('left_or',COMMON,'bool.and(ln_lower,ln_upper)','bool.or(ln_lower,ln_upper)','admission'),
        ('right_lower8',COMMON,'lr_first:u64 = const() {"value":9}','lr_first:u64 = const() {"value":8}','admission'),
        ('right_upper13',COMMON,'lr_last:u64 = const() {"value":12}','lr_last:u64 = const() {"value":13}','admission'),
        ('right_or',COMMON,'bool.and(lr_lower,lr_upper)','bool.or(lr_lower,lr_upper)','admission'),
        ('right_bypass',COMMON,'legacy_admit_right(lr_s,lr_left,lr_right,lr_action)','geometry(lr_s,lr_left,lr_right,lr_action)','admission'),
        ('value_lower8',VALUE,'lv_first:u64 = const() {"value":9}','lv_first:u64 = const() {"value":8}','value'),
        ('value_upper13',VALUE,'lv_last:u64 = const() {"value":12}','lv_last:u64 = const() {"value":13}','value'),
        ('value_exclude9',VALUE,'compare.ge(lv_dtype,lv_first)','compare.gt(lv_dtype,lv_first)','value'),
        ('value_exclude12',VALUE,'compare.le(lv_dtype,lv_last)','compare.lt(lv_dtype,lv_last)','value'),
        ('value_or',VALUE,'bool.and(lv_lower,lv_upper)','bool.or(lv_lower,lv_upper)','value'),
        ('wrong_operand',VALUE,'integer_zero(lv_raw)','integer_zero(lv_other)','value'),
        ('zero_to_one',VALUE,'lz_zero:u64 = const() {"value":0}','lz_zero:u64 = const() {"value":1}','value'),
        ('wrong_comparison',VALUE,'compare.eq(lz_raw,lz_zero)','compare.ne(lz_raw,lz_zero)','value'),
        ('non_bool_result',VALUE,'lz_one:u64 = const() {"value":1}','lz_one:u64 = const() {"value":2}','value'),
        ('reversed_select',VALUE,'select(lz_equal,lz_one,lz_zero)','select(lz_equal,lz_zero,lz_one)','value'),
        ('integer_falls_float',VALUE,'branch lv_small integer_zero(lv_raw) start(lv_raw,lv_other,lv_dtype,lv_action,lv_reserved,lv_index)','branch lv_small start(lv_raw,lv_other,lv_dtype,lv_action,lv_reserved,lv_index) start(lv_raw,lv_other,lv_dtype,lv_action,lv_reserved,lv_index)','value'),
        ('output_wrong_dtype',COMMON,'dtype:u64 = const() {"value":1}','dtype:u64 = const() {"value":2}','memory'),
    ]
    rows=[];sigs={n:H.signature(t) for n,t in after.items()}
    for name,fn,a,b,check in changes:
        need(after[fn].count(a)==1,'unique complete mutant site');m=after.copy();m[fn]=m[fn].replace(a,b)
        H.validate(H.parse(m[fn]),sigs)
        try:
            if check=='admission':check_admission(before,m,True)
            elif check=='value':check_values(before,m,False)
            else:check_memory_case(m,make_small(11,[3],[1],2),'negative-output-dtype')
        except ValueError as e:reason=str(e)
        else:raise ValueError('semantic mutant survived: '+name)
        rows.append({'name':name,'function':fn,'before_span':a,'after_span':b,'complete_mutant_utf8':m[fn],'complete_mutant':pin(m[fn].encode()),'rejection':reason})
    return rows

def main():
    t=time.perf_counter();before,after,support,patch=source();sigs={n:H.signature(x) for n,x in after.items()}
    typed={n:H.validate(H.parse(after[n]),sigs) for n in support['interpreted']}
    vm=check_vm();admit=check_admission(before,after);values=check_values(before,after)
    layouts=check_layouts(before,after);failures=check_common_failures(before,after);command=check_command(after)
    pop=population();negative=mutants(before,after)
    report={'schema':'r54.logical-not.complete-local-source-checks.v1','status':'PASS_FULL_HIA_SOURCE_CUT_CHECKS_ONLY',
            'baseline_runtime':support['runtime'],'patched_functions':{k:{x:v[x] for x in ('before','after')} for k,v in patch['functions'].items()},
            'interpreted_functions':support['interpreted'],'external_boundaries':support['external_boundaries'],'typed_cfg':typed,
            'vm_extension_checks':vm,'admission':admit,'values':values,'complete_layout_and_fill':layouts,'common_failures':failures,
            'public_command':command,'population':pop,'mutants':negative,'elapsed_seconds':time.perf_counter()-t,
            'qualification':{'Torch_reference':False,'native':False,'full_SOURCE':False,'full_Owner':False},
            'explicit_limits':'Concrete local HIA semantics with original bodies and declared allocator/Owner cuts; no compiler or native image run.'}
    put('COMPLETE_RESULT.json',enc(report));print(json.dumps({'status':report['status'],'interpreted':len(typed),'admission':admit['cases'],'integer_values':sum(values['integer_counts'].values()),'layout_fill':layouts['cases'],'failure_cases':failures['cases'],'protocol_cases':command['cases'],'semantic_mutants':len(negative),'original_population':731,'new_integer_population':244,'elapsed':report['elapsed_seconds']},sort_keys=True))

if __name__=='__main__':main()
