"""Whole-function clone projection and unchanged public routing admission."""
import hashlib
import re

OLD='stridedretain60024_'
NEW='stridedretain60025_'
VML='f64ad_precise_tanh_word'
WRAPPERS=('rankn_clone_ad_copy_structure','rankn_clone_ad_backward',
          OLD+'target_valid',OLD+'retain',OLD+'command',OLD+'backward')

def need(value,message):
    if not value:raise ValueError(message)

def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def mapped(name):return name.replace(OLD,NEW)
def migrate(body):return body.replace(OLD.encode(),NEW.encode())

def admit(parent,source,donor_parent,donor,added_names,h,predecessor,prior):
    before=h.functions(parent);after=h.functions(source)
    original=h.functions(donor_parent);clone=h.functions(donor)
    changed=[mapped(n) for n in WRAPPERS]
    additions=[mapped(n) for n in added_names]
    need(len(before)==2618 and len(original)==2611 and len(clone)==2622,
         'complete exact predecessor and clone donor populations')
    need(len(additions)==11 and len(set(additions))==11 and not set(additions)&set(before),
         'all eleven complete new clone functions are disjoint')
    need(set(after)==set(before)|set(additions) and len(after)==len(before)+11,
         'complete final function census')
    need([n for n in before if before[n]!=after[n]]==[n for n in before if n in changed],
         'only the six declared complete inherited functions change')
    edits={}
    for name in WRAPPERS:
        target=mapped(name)
        need(before[target]==migrate(original[name]),'whole original wrapper basis: '+name)
        need(after[target]==migrate(clone[name]),'whole clone implementation and all calls: '+name)
        edits[target]=dict(donor_name=name,before=before[target].decode(),after=after[target].decode(),
                           namespace_before=OLD,namespace_after=NEW,occurrences=1)
    for name in added_names:
        need(after[mapped(name)]==migrate(clone[name]),'whole new helper or original alias: '+name)
    suffix=b''.join(migrate(clone[n]) for n in added_names)
    need(source.endswith(suffix),'all appended helper and alias bytes in original donor order')
    inverse=source[:-len(suffix)]
    for name in reversed(WRAPPERS):
        inverse=predecessor.once(inverse,migrate(clone[name]),before[mapped(name)],'whole clone layer inverse')
    need(inverse==parent,'every exact seventeen-stage parent byte recovered')
    vml=prior['predecessor_reconstruction']
    need(vml['status']=='PASS_COMPLETE_UNIFIED_SHARED_VML_SOURCE_INVERSES'
         and vml['complete_parent_inverse'] and vml['parent']==identity(donor_parent)
         and vml['changed_functions']==[VML] and vml['added_functions']==[]
         and vml['removed_functions']==[], 'complete earlier one-function VML inverse is bound')
    vml_original=vml['original_donor_producer']
    need(vml_original['original_kernel']==identity(original[VML])
         and vml_original['shared_kernel']==identity(before[VML])
         and after[VML]==before[VML], 'shared VML replacement stays exact and unchanged')
    # Recover the old clone image explicitly. Every function comes from the
    # candidate under protocol inversion except the one previously versioned
    # shared kernel, recovered through its complete stage16 inverse.
    recovered=[];cursor=0;mapping={}
    for match in h.FUNCTION.finditer(donor):
        name=match[1].decode();target=predecessor.ALIAS if name=='command' else mapped(name)
        need(target in after,'complete original clone donor function is represented: '+name)
        body=after[target]
        if name=='command':body=predecessor.rename(body,target,'command')
        body=predecessor.migration(name,body,True)
        route='candidate_with_complete_protocol_inverse'
        if name==VML:
            need(body==before[VML] and clone[name]==original[name],
                 'only the complete prior shared kernel inverse is required')
            body=original[name];route='explicit_complete_stage16_shared_kernel_inverse'
        need(body==clone[name],'complete original clone donor body recovered: '+name)
        recovered.extend((donor[cursor:match.start()],body));cursor=match.end()
        mapping[name]=dict(candidate_function=target,projection=route,
                           candidate=identity(after[target]),recovered=identity(body))
    recovered.append(donor[cursor:]);restored=b''.join(recovered)
    need(restored==donor and len(mapping)==2622,'entire original clone donor byte stream reconstructed')
    return dict(complete_parent_inverse=True,whole_parent_inverse=identity(inverse),
                complete_clone_donor_reconstruction=True,clone_donor_inverse=identity(restored),
                complete_clone_function_mapping=mapping,complete_function_edits=edits,
                added_functions=additions,changed_functions=changed,
                unchanged_parent_functions=len(before)-len(changed),
                shared_kernel_inverse_explicit=True)

def routing(before,after,routes):
    old=routes.partition(before);new=routes.partition(after)
    need(old['complete_models']==new['complete_models'],
         'every complete numeric dispatcher and all six argument bindings remain byte-identical')
    need(old['all_numeric_branch_census']==new['all_numeric_branch_census']
         and set(new['exact_routes'])=={str(n) for n in range(60010,60026)},
         'complete final extension allocation and every inherited alias')
    need(new['all_numeric_branch_census']['60024']==['command']
         and new['all_numeric_branch_census']['60025']==['rankn_logical_binary_previous_command'],
         'logical60024 and retained60025 have distinct explicit public selectors')
    for opcode,original in old['exact_routes'].items():
        selected=new['exact_routes'][opcode]
        need({k:v for k,v in original.items() if k!='handler_identity'}==
             {k:v for k,v in selected.items() if k!='handler_identity'},
             'every symbolic u64 branch and exact semantic target is preserved')
        if opcode=='60025':
            need(selected['handler']==NEW+'command','only the retained semantic handler changes')
        else:need(original['handler_identity']==selected['handler_identity'],
                  'all other public semantic handlers remain entire and unchanged')
    need(old['all_other_u64_opcodes']==new['all_other_u64_opcodes'],
         'every remaining u64 opcode reaches identical complete legacy dispatch')
    return dict(status='PASS_COMPLETE_UNCHANGED_PUBLIC_U64_DISPATCH_WITH_EXPLICIT_CLONE_RETENTION',
                predecessor=old,candidate=new,logical_opcode=60024,retained_opcode=60025,
                retained_actions=list(range(1,10)),layout_opcode=60021,clone_opcode=60020,
                every_numeric_router_byte_unchanged=True,no_parameter_guessing=True)
