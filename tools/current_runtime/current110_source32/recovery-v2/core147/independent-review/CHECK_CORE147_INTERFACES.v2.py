"""Exact AST/schema and complete Getter model source checks; no model executes."""
import ast, hashlib, json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
P=ROOT/'inputs'/'prepared'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
    if not v:raise AssertionError(m)
checks=[]
def check(n,v,detail=None):
    need(v,n);r=dict(name=n,status='PASS')
    if detail is not None:r['detail']=detail
    checks.append(r)
def func(tree,n):return next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name==n)
def assignment(tree,n):return next(x.value for x in ast.walk(tree)if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id==n for t in x.targets))
def call_keys(node):
    need(isinstance(node,ast.Call)and isinstance(node.func,ast.Name)and node.func.id=='dict'and not node.args,'exact named dict fields')
    need(all(x.arg is not None for x in node.keywords),'no unbounded keyword expansion')
    return [x.arg for x in node.keywords]
def lit(node):return ast.literal_eval(node)
core_raw=(P/'FULL_SEMANTIC_CORE_CURRENT.py').read_bytes();task_raw=(P/'CORE_GROUP_TASK_CURRENT.py').read_bytes();manifest=json.loads((P/'CURRENT_ASSETS.json').read_bytes())
C=ast.parse(core_raw);T=ast.parse(task_raw);bind=func(C,'bind_current');whole=func(C,'_verify');groups=func(C,'three_original_groups')
getter=lit(assignment(C,'CURRENT_GETTER_CONTRACT_TEXT')).encode();G=ast.parse(getter)
owner_raw=(ROOT/'support'/'OWNER147_CHAIN_RELATION.py').read_bytes();O=ast.parse(owner_raw)
adjoint_raw=(ROOT/'support'/'ADJOINT_CURRENT147_RELATION.py').read_bytes();A=ast.parse(adjoint_raw)
def ident(v):return {k:v[k]for k in('bytes','sha256')}
check('entire Owner147 and Adjoint147 external modules match manifest',pin(owner_raw)==ident(manifest['owner']['current147_layer']['relation'])and pin(adjoint_raw)==ident(manifest['adjoint']['relation']))
required=lit(assignment([n for n in O.body if isinstance(n,ast.FunctionDef)and n.name=='verify'][-1],'required'))
actual=set(call_keys(assignment(bind,'owner_bridge')))
check('Core exact nine Owner147 bridge parameters match actual relation',actual==required and len(actual)==9,sorted(actual))
prior_func=func(O,'verify_owner134_source_bridge')
prior_set=next(lit(x)for x in ast.walk(prior_func)if isinstance(x,ast.Set)and len(x.elts)==9)
prior_actual=set(call_keys(assignment(bind,'prior134_bridge')))
check('all original nine Owner134 bridge fields match retained actual relation',prior_actual==prior_set,sorted(prior_actual))
getter_func=func(G,'derive_binding_current147')
getter_set=next(lit(x)for x in ast.walk(getter_func)if isinstance(x,ast.Set)and len(x.elts)==5)
check('Core exact five Getter147 bridge inputs match actual embedded module',set(call_keys(assignment(bind,'getter_bridge')))==getter_set,sorted(getter_set))
derive_calls=[x for x in ast.walk(bind)if isinstance(x,ast.Call)and isinstance(x.func,ast.Attribute)and x.func.attr=='derive_binding_current147']
check('Getter147 invocation has exactly original eight arguments and no keyword override',len(derive_calls)==1 and len(derive_calls[0].args)==len(getter_func.args.args)==8 and not derive_calls[0].keywords)
owner_final=[n for n in O.body if isinstance(n,ast.FunctionDef)and n.name=='verify'][-1]
owner_calls=[x for f in (bind,whole)for x in ast.walk(f)if isinstance(x,ast.Call)and isinstance(x.func,ast.Attribute)and x.func.attr=='verify'and ((isinstance(x.func.value,ast.Name)and x.func.value.id=='OwnerCurrentRelation')or isinstance(x.func.value,ast.Subscript)and isinstance(x.func.value.slice,ast.Constant)and x.func.value.slice.value=='OwnerCurrentRelation')]
check('both static and fresh Owner147 relation calls retain all nine positional arguments',len(owner_calls)==2 and all(len(x.args)==len(owner_final.args.args)==9 and not x.keywords for x in owner_calls))
keys=eval(compile(ast.Expression(assignment(T,'RESULT_KEYS')),'<fixed tuple>','eval'),{'tuple':tuple})
produced=call_keys(assignment(whole,'final'))
check('all40 top-level Core result fields exactly equal both Task consumption schemas',len(keys)==len(produced)==40 and set(keys)==set(produced),produced)
integer_getter=next(k.value for k in assignment(whole,'final').keywords if k.arg=='integer_getter')
getter_fields=set(call_keys(integer_getter))
consumed=set()
for n in ast.walk(T):
    if isinstance(n,ast.Subscript)and isinstance(n.value,ast.Subscript)and isinstance(n.value.value,ast.Name)and n.value.value.id=='core'and isinstance(n.value.slice,ast.Constant)and n.value.slice.value=='integer_getter'and isinstance(n.slice,ast.Constant):consumed.add(n.slice.value)
check('every Task Getter field is produced without missing schema aliases',consumed<=getter_fields,dict(produced=sorted(getter_fields),consumed=sorted(consumed)))
checks_expected={'current_copy54_bounded_states':2640,'current_copy54_guard_rejections':15,'current_checked_intrinsic_rejections':5,'whole_getter_readonly_claimed':False,'current_states':4640,'current_mutations':3}
actual_constants={k.arg:lit(k.value)for k in integer_getter.keywords if isinstance(k.value,ast.Constant)}
check('Core terminal emits exact bounded copy54 population and denies whole-getter read-only',all(actual_constants[k]==v for k,v in checks_expected.items()),checks_expected)
input_fields={x.slice.value for x in ast.walk(func(A,'prepare'))if isinstance(x,ast.Subscript)and isinstance(x.value,ast.Name)and x.value.id=='request'and isinstance(x.slice,ast.Constant)and type(x.slice.value)is str}
check('all eight actual Adjoint.prepare inputs present with exact names',set(manifest['adjoint']['inputs'])==input_fields and len(input_fields)==8,sorted(input_fields))
original=(ROOT/'support'/'GETTER_SEMANTICS.original.py').read_bytes();pins=lit(assignment(G,'PINS'))
need(pin(original)==pins['model'],'fixed complete original Getter model')
edits=[(b'"scanad3845_chain":int(m==1)',b'"gradient_query_state_r53_v1":int(m==1)'),(b'10360:b,0:e};saved=dict(mem)',b'10360:b,10040:0,0:e};saved=dict(mem)')]
x=original;steps=[]
for before,after in edits:
    need(x.count(before)==1,'unique original model edit');y=x.replace(before,after,1);steps.append(dict(before=dict(pin(x),whole_utf8=x.decode()),after=dict(pin(y),whole_utf8=y.decode()),edit=dict(before_utf8=before.decode(),after_utf8=after.decode())));x=y
current=x
for before,after in reversed(edits):need(x.count(after)==1,'unique current model inverse');x=x.replace(after,before,1)
check('complete3200 to3211 to3219 Getter model derivation and full inverse',x==original and pin(current)==dict(bytes=3219,sha256='7041e448e70922055981fc4507dc8845319bf95730435c890ab26571cd662cf1'))
# These exact source edits are extracted from their production call sites too.
old_model_calls=[x for x in ast.walk(func(G,'derive_binding'))if isinstance(x,ast.Call)and isinstance(x.func,ast.Name)and x.func.id=='once'and len(x.args)==3 and isinstance(x.args[0],ast.Name)and x.args[0].id=='model_raw']
current_model_calls=[x for x in ast.walk(getter_func)if isinstance(x,ast.Call)and isinstance(x.func,ast.Name)and x.func.id=='ci_whole_step'and len(x.args)==4 and isinstance(x.args[0],ast.Subscript)]
check('both independently replayed model edits equal exact production arguments',len(old_model_calls)==len(current_model_calls)==1 and tuple(lit(a)for a in old_model_calls[0].args[1:])==edits[0]and tuple(lit(a)for a in current_model_calls[0].args[1:3])==edits[1])
task_model_pins=[lit(n.comparators[0])for n in ast.walk(T)if isinstance(n,ast.Compare)and len(n.comparators)==1 and isinstance(n.left,ast.Subscript)and isinstance(n.left.slice,ast.Constant)and n.left.slice.value=='current_derived_verifier']
check('Task accepts exactly the full actual newly derived3219 model bytes',task_model_pins==[pin(current)])
# Compare all original functions after reversing precisely those two full-source edits.
check('original complete Getter matrix is unchanged outside named callee and explicit kind-zero cell',x==original and pin(original)==pins['model'],dict(original=pin(original),prior=ident(steps[0]['after']),current=pin(current),no_model_executed=True))
guards={}
for n in ast.walk(T):
    if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=='need'and len(n.args)==2 and isinstance(n.args[1],ast.Constant):guards[n.args[1].value]=n.args[0]
check('both original populations and every asset final read remain explicit',all(k in guards for k in('all original complete populations','complete original client population','every complete current input checked inside the actual model child','every original35 input and original77 result/control role retained')))
report=dict(schema='heptatorch.core147.independent-interfaces-and-getter-source.v1',status='PASS_COMPLETE_STATIC_INTERFACES_AND_EXACT_GETTER_SOURCE_DERIVATION',core=pin(core_raw),task=pin(task_raw),embedded_getter=pin(getter),owner_relation=pin(owner_raw),adjoint_relation=pin(adjoint_raw),checks=checks,check_count=len(checks),entire_model_source_forward_inverse=steps,Core_bind_current_executed=False,original_model_executed=False,SOURCE_executed=False,native_executed=False,full_SOURCE_admission=None)
output=ROOT/'actual'/'INTERFACE_REPORT.json'
with output.open('xb')as f:f.write(enc(report))
print(json.dumps(dict(status=report['status'],check_count=len(checks),report=pin(enc(report))),sort_keys=True))
