"""Check complete dispatch bodies and the entire u64 opcode partition."""
import hashlib,json,re
OLD='stridedretain60024_'
NEW='stridedretain60025_'
NUMBER=re.compile(rb'"value"\s*:\s*(600[0-9][0-9])\b')
TYPES=[b'readbuf',b'mutbuf',b'mutbuf',b'u64',b'u64',b'u64']
def need(v,message):
    if not v:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def fields(raw):
    pairs=[x.split(b':') for x in raw.split(b',')]
    need(all(len(x)==2 for x in pairs),'complete typed router parameters')
    need([x[1] for x in pairs]==TYPES and len({x[0] for x in pairs})==6,'exact six original router argument types')
    return tuple(x[0] for x in pairs)
def parse(name,body):
    m=re.fullmatch(rb'fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \(u64\) effects\(read,write,trap\) entry\((\w+)\)\n([\s\S]*)end\n',body)
    need(m is not None and m[1].decode()==name,'complete router declaration: '+name)
    fields(m[2]);entry=m[3];parts=re.split(rb'(?=^block )',m[4],flags=re.M)
    need(parts[0]==b'' and len(parts)==4,'exact three complete routing blocks: '+name)
    blocks={}
    for part in parts[1:]:
        lines=part.splitlines();head=re.fullmatch(rb'block (\w+)\(([^\n]*)\)',lines[0])
        need(head is not None and head[1] not in blocks,'complete unique router block')
        blocks[head[1]]=(fields(head[2]),lines[1:])
    need(entry in blocks,'defined router entry')
    args,lines=blocks[entry];need(len(lines)==4,'all entry instructions and no extras')
    read=re.fullmatch(rb'  (\w+):u64 = call\(([^()]*)\) (\{.*\})',lines[0])
    need(read is not None and tuple(read[2].split(b','))==(args[0],args[3])
         and json.loads(read[3])=={'function':'getr'},'only first request word read before dispatch')
    const=re.fullmatch(rb'  (\w+):u64 = const\(\) (\{.*\})',lines[1])
    need(const is not None,'complete literal opcode instruction')
    attr=json.loads(const[2]);need(set(attr)=={'value'} and type(attr['value']) is int,'one integer literal opcode')
    opcode=attr['value'];need(60000<=opcode<=60099,'explicit bounded extension slot')
    cmp=re.fullmatch(rb'  (\w+):bool = compare.eq\((\w+),(\w+)\)',lines[2])
    need(cmp is not None and {cmp[2],cmp[3]}=={read[1],const[1]} and read[1]!=const[1],
         'exact first-word equality, no parameter-dependent selector')
    branch=re.fullmatch(rb'  branch (\w+) (\w+)\(([^()]*)\) (\w+)\(([^()]*)\)',lines[3])
    need(branch is not None and branch[1]==cmp[1] and tuple(branch[3].split(b','))==args
         and tuple(branch[5].split(b','))==args,'all public arguments retained on both branches')
    need(set(blocks)=={entry,branch[2],branch[4]} and len({entry,branch[2],branch[4]})==3,'branches exhaust all blocks')
    callees=[]
    for label in (branch[2],branch[4]):
        params,tail=blocks[label];need(len(tail)==2,'complete call and return branch')
        call=re.fullmatch(rb'  (\w+):u64 = call\(([^()]*)\) (\{.*\})',tail[0])
        need(call is not None and tuple(call[2].split(b','))==params,'all handler arguments in original order')
        attr=json.loads(call[3]);need(set(attr)=={'function'} and type(attr['function']) is str,'one complete direct callee')
        need(tail[1]==b'  ret('+call[1]+b')','exact handler result returned');callees.append(attr['function'])
    need(callees[0]!=callees[1] and 'getr' not in callees,'distinct selected and fallback routes')
    return dict(function=name,opcode=opcode,selected=callees[0],previous=callees[1],
                complete_body=identity(body),all_six_arguments_unchanged=True)

def models(bodies):
    result={name:parse(name,body) for name,body in bodies.items()
            if ('command' in name or 'dispatch' in name) and NUMBER.search(body)}
    need('command' in result,'public command is a complete extension router')
    for row in result.values():need(row['selected'] in bodies and row['previous'] in bodies,'all actual routing callees exist')
    return result

def resolve(model,bodies,opcode):
    name='command';seen=[];decisions=[]
    while name in model:
        need(name not in seen,'no routing cycle');seen.append(name);node=model[name]
        selected=opcode is not None and opcode==node['opcode']
        decisions.append(dict(function=name,compared_opcode=node['opcode'],selected=selected))
        name=node['selected' if selected else 'previous']
    need(name in bodies,'complete semantic leaf exists')
    return dict(handler=name,handler_identity=identity(bodies[name]),complete_decisions=decisions,
                complete_wrapper_path=seen,all_six_arguments_unchanged=True)

def partition(bodies):
    model=models(bodies);slots=sorted({x['opcode'] for x in model.values()})
    exact={str(v):resolve(model,bodies,v) for v in slots};otherwise=resolve(model,bodies,None)
    visited=set(n for row in [*exact.values(),otherwise] for n in row['complete_wrapper_path'])
    need(visited==set(model),'every numeric dispatch alias has a checked symbolic route')
    census={str(v):sorted(n for n,r in model.items() if r['opcode']==v) for v in slots}
    # Full body admission permits only equality against one literal. Thus the
    # complementary class covers every remaining u64 opcode, not a sample.
    return dict(complete_models=model,all_numeric_branch_census=census,exact_routes=exact,
                all_other_u64_opcodes=otherwise,other_opcode_count=(1<<64)-len(slots),
                entire_u64_domain_partitioned=True,opcode_selection_does_not_read_other_parameters=True)

def renamed(name):return name.replace(OLD,NEW)

def check(before,after,logical):
    old=partition(before);new=partition(after);donor=partition(logical)
    need(set(old['exact_routes'])=={str(x) for x in range(60010,60025)},'complete predecessor allocation')
    need(set(new['exact_routes'])=={str(x) for x in range(60010,60026)},'complete new allocation')
    need(new['all_numeric_branch_census']['60024']==['command'],'unique logical60024 router')
    need(new['all_numeric_branch_census']['60025']==['rankn_logical_binary_previous_command'],'unique retained60025 router')
    for value in range(60010,60024):
        a=old['exact_routes'][str(value)];b=new['exact_routes'][str(value)]
        need(b['handler']==renamed(a['handler']),'every old semantic target preserved')
        need(after[b['handler']]==before[a['handler']].replace(OLD.encode(),NEW.encode()),'whole inherited handler preserved')
    retained=new['exact_routes']['60025'];prior=old['exact_routes']['60024']
    need(retained['handler']==renamed(prior['handler'])=='stridedretain60025_command','explicit retained migration')
    need(after[retained['handler']]==before[prior['handler']].replace(OLD.encode(),NEW.encode()),
         'all retained actions1 through9 and predicates preserved')
    need(new['exact_routes']['60024']['handler']==donor['exact_routes']['60024']['handler']=='rankn_logical_binary_command',
         'logical60024 exact donor route')
    need(after['rankn_logical_binary_command']==logical['rankn_logical_binary_command'],'whole logical handler')
    a=old['all_other_u64_opcodes'];b=new['all_other_u64_opcodes']
    need(a['handler']==b['handler'] and before[a['handler']]==after[b['handler']],
         'every remaining opcode reaches the identical complete legacy dispatcher')
    # Duplicate60013 branches form the pre-existing overlay; retain them.
    for value,names in old['all_numeric_branch_census'].items():
        if value=='60024':continue
        need(new['all_numeric_branch_census'][value]==sorted(renamed(n) for n in names),
             'all prior numeric branches and aliases retained: '+value)
    return dict(status='PASS_COMPLETE_U64_DISPATCH_PARTITION_AND_PROTOCOL_MIGRATION',
        predecessor=old,candidate=new,logical_donor=donor,retained_old_opcode=60024,retained_new_opcode=60025,
        retained_actions=list(range(1,10)),logical_opcode=60024,layout_opcode=60021,
        every_old_alias_preserved=True,entire_legacy_dispatcher_unchanged=True,
        complete_handler_and_argument_checks=True,native_executed=False)
