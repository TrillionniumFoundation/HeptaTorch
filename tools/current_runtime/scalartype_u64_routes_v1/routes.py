"""Exact ScalarType wrapper admission around the complete unchanged u64 checker."""
import hashlib,json,re
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASIS_PIN={'bytes':8062,'sha256':'3f20cad1c9c0f25241ffafeb3920d29443cc2cf13efd9745e9f33be27fcdba12'}
CONTRACT_PIN={'bytes':32322,'sha256':'69e20cc0cc57752f5aee376aae99553de8a56eb67b1c0605cd0103fcf4d376fc'}
PREVIOUS='scalartype3294_previous_command'
HANDLER='scalartype3294_command'
SCALAR=(61100,61101)
CALL=re.compile(rb'"function":"([A-Za-z_][A-Za-z0-9_]*)"')

def need(value,message):
    if not value:raise ValueError(message)

def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def _load():
    original=(HERE/'basis-routes-original.py').read_bytes()
    contract_raw=(HERE/'contract.json').read_bytes()
    need(identity(original)==BASIS_PIN,'complete immutable original 8062-byte route checker')
    need(identity(contract_raw)==CONTRACT_PIN,'complete immutable ScalarType contract')
    scope={'__file__':str(HERE/'basis-routes-original.py'),'__name__':'exact_original_u64_routes'}
    exec(compile(original,scope['__file__'],'exec'),scope)
    contract=json.loads(contract_raw)
    need(contract['original_routes']==BASIS_PIN and contract['selected_opcodes']==list(SCALAR),'original checker and exact opcode contract')
    return scope,contract,original,contract_raw

def _whole(bodies,name,row):
    need(name in bodies and type(bodies[name]) is bytes,'complete actual function '+name)
    expected=row['body'].encode()
    need(identity(expected)=={k:row[k] for k in ('bytes','sha256')},'internally complete fixed function '+name)
    need(bodies[name]==expected,'exact entire ScalarType function '+name)
    need(expected.startswith(('fn '+name+'(').encode()) and expected.endswith(b'end\n'),'complete declaration and end '+name)
    return expected

def _wrapper(body,original):
    m=re.fullmatch(rb'fn command\(([^\n]*)\) -> \(u64\) effects\(read,write,trap\) entry\((\w+)\)\n([\s\S]*)end\n',body)
    need(m is not None,'complete ScalarType public declaration')
    original['fields'](m[1]);parts=re.split(rb'(?=^block )',m[3],flags=re.M)
    need(parts[0]==b'' and len(parts)==4,'exact three whole ScalarType blocks')
    blocks={}
    for part in parts[1:]:
        lines=part.splitlines();head=re.fullmatch(rb'block (\w+)\(([^\n]*)\)',lines[0])
        need(head is not None and head[1] not in blocks,'unique complete ScalarType block')
        blocks[head[1]]=(original['fields'](head[2]),lines[1:])
    need(m[2] in blocks,'defined complete ScalarType entry')
    args,lines=blocks[m[2]];need(len(lines)==7,'exact seven selection instructions')
    read=re.fullmatch(rb'  (\w+):u64 = call\(([^()]*)\) (\{.*\})',lines[0])
    need(read is not None and tuple(read[2].split(b','))==(args[0],args[3]) and json.loads(read[3])=={'function':'getr'},'selector reads only first request word')
    constants=[]
    for line,value in zip(lines[1:3],SCALAR):
        c=re.fullmatch(rb'  (\w+):u64 = const\(\) (\{.*\})',line)
        need(c is not None and json.loads(c[2])=={'value':value},'exact ScalarType literal opcode')
        constants.append(c[1])
    need(len(set([read[1],*constants]))==3,'distinct opcode and constants')
    comparisons=[]
    for line,const in zip(lines[3:5],constants):
        c=re.fullmatch(rb'  (\w+):bool = compare.eq\((\w+),(\w+)\)',line)
        need(c is not None and {c[2],c[3]}=={read[1],const},'only exact first-word opcode equality')
        comparisons.append(c[1])
    merge=re.fullmatch(rb'  (\w+):bool = bool.or\((\w+),(\w+)\)',lines[5])
    need(merge is not None and {merge[2],merge[3]}==set(comparisons) and len(set(comparisons))==2,'only disjunction of both fixed opcode equalities')
    branch=re.fullmatch(rb'  branch (\w+) (\w+)\(([^()]*)\) (\w+)\(([^()]*)\)',lines[6])
    need(branch is not None and branch[1]==merge[1] and tuple(branch[3].split(b','))==args and tuple(branch[5].split(b','))==args,'all six original arguments on both branches')
    need(set(blocks)=={m[2],branch[2],branch[4]} and len({m[2],branch[2],branch[4]})==3,'branches exhaust all ScalarType blocks')
    for label,target in ((branch[2],HANDLER),(branch[4],PREVIOUS)):
        params,tail=blocks[label];need(len(tail)==2,'complete ScalarType handler call and return')
        call=re.fullmatch(rb'  (\w+):u64 = call\(([^()]*)\) (\{.*\})',tail[0])
        need(call is not None and tuple(call[2].split(b','))==params and json.loads(call[3])=={'function':target},'all six handler arguments and exact callee')
        need(tail[1]==b'  ret('+call[1]+b')','unchanged complete handler return')
    return dict(function='command',opcodes=list(SCALAR),selected=HANDLER,previous=PREVIOUS,complete_body=identity(body),all_six_arguments_unchanged=True,only_first_word_selects_opcode=True)

def _partition(bodies,original,contract):
    wrapper=_whole(bodies,'command',contract['public_wrapper'])
    alias=_whole(bodies,PREVIOUS,contract['previous_alias'])
    wrapper_model=_wrapper(wrapper,original)
    callsites=[name for name,body in bodies.items() for target in CALL.findall(body) if target.decode()==PREVIOUS]
    need(callsites==['command'],'previous-command alias has only the exact public wrapper caller')
    expected=contract['complete_scalar_closure'];seen=set();active=set()
    def visit(name):
        need(name not in active,'acyclic complete ScalarType handler closure')
        if name in seen:return
        need(name in expected,'every transitive ScalarType callee is explicitly frozen: '+name)
        body=_whole(bodies,name,expected[name]);active.add(name)
        for target in CALL.findall(body):visit(target.decode())
        active.remove(name);seen.add(name)
    visit(HANDLER)
    need(seen==set(expected),'all twenty complete ScalarType dependencies consumed')
    normalized=alias.replace(('fn '+PREVIOUS+'(').encode(),b'fn command(',1)
    need(normalized==contract['normalized_original_command']['body'].encode(),'entire previous alias is declaration-only inverse of original command')
    need(identity(normalized)=={k:contract['normalized_original_command'][k] for k in ('bytes','sha256')},'complete normalized command identity')
    view=dict(bodies);view['command']=normalized;del view[PREVIOUS]
    restored=dict(view);restored['command']=wrapper
    restored[PREVIOUS]=view['command'].replace(b'fn command(',('fn '+PREVIOUS+'(').encode(),1)
    need(restored==bodies,'entire function-map normalization has a complete byte inverse')
    # The original source, parser, models, resolver and every leaf identity run
    # unchanged. Only the independently admitted outer wrapper is normalized.
    old=original['partition'](view)
    slots={int(n) for n in old['exact_routes']}
    need(not slots.intersection(SCALAR) and old['entire_u64_domain_partitioned'],'disjoint complete original and ScalarType opcode domains')
    def name(n):return PREVIOUS if n=='command' else n
    def lift(row):
        result=dict(row)
        result['complete_wrapper_path']=['command']+[name(n) for n in row['complete_wrapper_path']]
        result['complete_decisions']=[dict(function='command',compared_opcodes=list(SCALAR),selected=False)]+[{**d,'function':name(d['function'])} for d in row['complete_decisions']]
        return result
    models={name(n):{**v,'function':name(n),'complete_body':identity(alias) if n=='command' else v['complete_body']} for n,v in old['complete_models'].items()}
    models['command']=wrapper_model
    routes={k:lift(v) for k,v in old['exact_routes'].items()}
    for opcode in SCALAR:
        routes[str(opcode)]=dict(handler=HANDLER,handler_identity=identity(bodies[HANDLER]),complete_decisions=[dict(function='command',compared_opcodes=list(SCALAR),selected=True)],complete_wrapper_path=['command'],all_six_arguments_unchanged=True)
    other=lift(old['all_other_u64_opcodes'])
    census={k:sorted(name(n) for n in names) for k,names in old['all_numeric_branch_census'].items()}
    census.update({str(v):['command'] for v in SCALAR})
    visited={n for row in [*routes.values(),other] for n in row['complete_wrapper_path']}
    need(visited==set(models),'all actual numeric aliases and the outer wrapper have checked routes')
    count=(1<<64)-len(routes)
    need(count>=0 and count+len(routes)==1<<64,'all disjoint u64 opcode classes counted exactly')
    return dict(complete_models=models,all_numeric_branch_census=census,exact_routes=routes,
        all_other_u64_opcodes=other,other_opcode_count=count,entire_u64_domain_partitioned=True,
        opcode_selection_does_not_read_other_parameters=True,
        complete_original_600xx_partition=old,
        complete_scalar_handler_closure={n:identity(bodies[n]) for n in sorted(seen)},
        original_checker=BASIS_PIN,scalar_contract=CONTRACT_PIN,
        whole_wrapper_alias_inverse=dict(public=identity(wrapper),alias=identity(alias),normalized=identity(normalized),all_other_functions_byte_identical=True,exact_only_alias_caller='command',full_inverse=True))

def _controls(bodies,original,contract,baseline):
    results=[]
    def reject(label,name,before,after):
        bad=dict(bodies);need(before!=after and before in bad[name],label+' changes real whole input')
        bad[name]=bad[name].replace(before,after,1)
        try:_partition(bad,original,contract)
        except ValueError as error:results.append(dict(case=label,rejected=True,error=str(error)));return
        raise ValueError('real corrupted source accepted: '+label)
    reject('opcode_61100_changed','command',b'"value":61100',b'"value":61102')
    reject('second_opcode_removed','command',b'bool.or(is_cast,is_promote)',b'bool.or(is_cast,is_cast)')
    reject('selector_reads_nonopcode_argument','command',b'call(r,rec)',b'call(r,at)')
    reject('selected_branch_argument_order','command',b'scalar(r,o,s,rec,at,floor)',b'scalar(r,o,s,rec,floor,at)')
    reject('selected_handler_changed','command',b'"function":"scalartype3294_command"',b'"function":"scalartype3294_emit"')
    reject('fallback_handler_changed','command',b'"function":"scalartype3294_previous_command"',b'"function":"rankn_inplace_not_previous_command"')
    reject('fallback_alias_opcode_changed',PREVIOUS,b'"value":60028',b'"value":60029')
    reject('selected_handler_version_changed',HANDLER,b'"value":1',b'"value":2')
    reject('transitive_helper_changed','scalartype3294_emit',b'"value":32',b'"value":40')
    # These two controls reach the original parser/whole-model census, rather
    # than being rejected by the new fixed outer wrapper or scalar closure.
    nested=sorted(n for n in baseline['complete_original_600xx_partition']['complete_models'] if n!='command')[0]
    m=re.search(rb'call\((\w+),(\w+)\)',bodies[nested]);need(m is not None,'real original nested opcode read')
    reject('original_nested_router_arguments',nested,m[0],b'call('+m[2]+b','+m[1]+b')')
    bad=dict(bodies);duplicate='scalartype_unreachable_command'
    need(duplicate not in bad,'fresh corruption-only alias')
    bad[duplicate]=bodies[PREVIOUS].replace(('fn '+PREVIOUS+'(').encode(),('fn '+duplicate+'(').encode(),1)
    try:_partition(bad,original,contract)
    except ValueError as error:results.append(dict(case='original_unreachable_numeric_alias',rejected=True,error=str(error)))
    else:raise ValueError('original complete model census accepted unreachable alias')
    leaf=baseline['complete_original_600xx_partition']['exact_routes']['60028']['handler']
    bad=dict(bodies);m=re.search(rb'"value":([0-9]+)',bad[leaf]);need(m is not None and leaf not in contract['complete_scalar_closure'],'real original semantic leaf literal')
    old_literal=m[0];new_literal=b'"value":'+str(int(m[1])+1).encode();bad[leaf]=bad[leaf].replace(old_literal,new_literal,1)
    changed=_partition(bad,original,contract)
    need(changed!=baseline and changed['exact_routes']['60028']['handler_identity']!=baseline['exact_routes']['60028']['handler_identity'],'complete original semantic leaf drift remains visible to original parent/candidate equality')
    results.append(dict(case='original_semantic_leaf_identity_change',rejected=True,error='complete original parent/candidate route equality rejects changed handler identity'))
    need(len(results)==12,'all twelve actual corruptions consumed')
    return results

def partition(bodies):
    original,contract,original_raw,contract_raw=_load()
    result=_partition(bodies,original,contract)
    result['real_corruption_controls']=_controls(bodies,original,contract,result)
    need((HERE/'basis-routes-original.py').read_bytes()==original_raw and (HERE/'contract.json').read_bytes()==contract_raw,'whole original checker and contract remain unchanged')
    return result
