#!/usr/bin/env python3
"""Whole2044-to2090 source ancestry for the original owned-SGD workload.

This reads complete HIA bodies. It neither compiles nor executes a candidate and
does not infer runtime qualification from body equality.
"""
import hashlib
import json
import re

PARENT = 'tools/current_runtime/transpose_copy168_bool2044_v1/aggregate.hepta'
PARENT_PIN = dict(bytes=6413558, sha256='7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a', git_blob_sha1='932e2c1da47df1707e1fc9b56612204fa9a395a7')
CANDIDATE = 'tools/current_runtime/typed_saved219_v1/aggregate.hepta'
CANDIDATE_PIN = dict(bytes=6586178, sha256='aa030e1fb2bdc341884dc773b2fa417aa162390ad5729e0607bf8244da5f81df', git_blob_sha1='f2cd1aca73386a500e13656e6d0cb3c2eb06046a')
CHANGED = ('command', 'tensor_row_release', 'so_audit_records',
           'u1542_rankn_adview_descriptor_valid', 'u1542_rankn_adview_public_state_valid')

def need(ok, rule):
    if not ok:
        raise AssertionError(rule)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def split(raw):
    matches=list(re.finditer(rb'^fn ([A-Za-z0-9_]+)\([^\n]*\n[\s\S]*?^end\n',raw,re.M))
    need(matches and len({m.group(1) for m in matches})==len(matches), 'whole unique HIA function population')
    prefix=raw[:matches[0].start()]
    rows={}; order=[]; separators=[]
    previous=matches[0].start()
    for match in matches:
        gap=raw[previous:match.start()]
        need(not gap.strip(), 'only explicit whitespace between entire HIA bodies')
        separators.append(gap)
        name=match.group(1).decode('ascii')
        order.append(name); rows[name]=match.group(0); previous=match.end()
    tail=raw[previous:]
    need(not tail.strip(), 'only explicit trailing whitespace after complete HIA')
    return prefix,order,rows,separators,tail

def assemble(prefix, order, bodies, separators, tail):
    need(len(order)==len(separators), 'every whole-body separator retained')
    return prefix+b''.join(gap+bodies[name] for gap,name in zip(separators,order))+tail

def closure(bodies, root):
    pending=[root]; seen=set(); external=set()
    while pending:
        name=pending.pop()
        if name in seen:
            continue
        if name not in bodies:
            external.add(name); continue
        seen.add(name)
        pending.extend(x.decode('ascii') for x in re.findall(rb'"function"\s*:\s*"([A-Za-z0-9_]+)"',bodies[name]))
    return dict(functions=sorted(seen), external=sorted(external))

def abi(body):
    header=body.split(b'\n',1)[0].decode('ascii')
    match=re.fullmatch(r'fn ([A-Za-z0-9_]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\([A-Za-z0-9_]+\)',header)
    need(match is not None,'entire fixed HIA function declaration')
    name,parameters,returns,effects=match.groups()
    parameter_types=[]
    for parameter in parameters.split(',') if parameters else []:
        parts=parameter.split(':')
        need(len(parts)==2 and all(re.fullmatch(r'[A-Za-z0-9_]+',x)for x in parts),
             'entire declared parameter name and type')
        parameter_types.append(parts[1])
    return dict(name=name,parameter_types=parameter_types,returns=returns,effects=effects)

def verify(parent, candidate, policy):
    need(pin(parent)==PARENT_PIN and pin(candidate)==CANDIDATE_PIN,
         'complete exact successful2044 origin and independent2090 candidate')
    a,ao,ab,ag,az=split(parent); b,bo,bb,bg,bz=split(candidate)
    need(len(ao)==2044 and len(bo)==2090 and set(ab)<=set(bb), 'all old function names retained')
    changed=[name for name in ao if ab[name]!=bb[name]]
    added=[name for name in bo if name not in ab]
    need(changed==list(CHANGED) and len(added)==46, 'exact five changed and46 added HIA bodies')
    need(policy['schema']=='heptatorch.owned-sgd2044-to2090-source-policy.v1'
         and policy['parent']==PARENT_PIN and policy['candidate']==CANDIDATE_PIN
         and policy['parent_order']==ao and policy['candidate_order']==bo
         and list(policy['changed_order'])==changed and policy['added_order']==added,
         'independently frozen full source orders and change population')
    need(set(policy['changed_bodies'])==set(changed) and set(policy['added_bodies'])==set(added),
         'complete unique changed/new body endpoints')
    restored=dict(bb)
    for name in changed:
        endpoint=policy['changed_bodies'][name]
        before=endpoint['before']['text'].encode(); after=endpoint['after']['text'].encode()
        need(before==ab[name] and after==bb[name]
             and pin(before)=={k:endpoint['before'][k] for k in ('bytes','sha256','git_blob_sha1')}
             and pin(after)=={k:endpoint['after'][k] for k in ('bytes','sha256','git_blob_sha1')},
             'entire original and current body '+name)
        need(abi(before)==abi(after), 'original complete parameter types/results/effects ABI '+name)
        restored[name]=before
    for name in added:
        endpoint=policy['added_bodies'][name]; raw=endpoint['text'].encode()
        need(raw==bb[name] and pin(raw)=={k:endpoint[k] for k in ('bytes','sha256','git_blob_sha1')},
             'entire added dependency '+name)
    need(assemble(a,ao,restored,ag,az)==parent, 'complete original2044 source byte inverse')
    forward=dict(ab)
    forward.update({name:policy['changed_bodies'][name]['after']['text'].encode() for name in changed})
    forward.update({name:policy['added_bodies'][name]['text'].encode() for name in added})
    need(assemble(b,bo,forward,bg,bz)==candidate, 'complete2090 source byte forward construction')
    old=closure(ab,'owned_sgd_command'); new=closure(bb,'owned_sgd_command')
    need(old==policy['old_owned_sgd_closure'] and new==policy['new_owned_sgd_closure']
         and len(old['functions'])==210 and len(new['functions'])==221
         and old['external']==new['external']==[], 'complete optimizer dependency graph and no external gaps')
    differing=[name for name in old['functions'] if ab[name]!=bb[name]]
    need(differing==['tensor_row_release','u1542_rankn_adview_descriptor_valid'],
         'only explicitly admitted release/descriptor dependencies changed')
    optimizer=[name for name in ao if name.startswith('optimizer_') or name=='owned_sgd_command']
    need(all(ab[name]==bb[name] for name in optimizer), 'all owned71/72/77 and optimizer body bytes unchanged')
    return dict(schema='heptatorch.owned-sgd2090-complete-source-bridge.v1',
        parent=PARENT_PIN,candidate=CANDIDATE_PIN,parent_functions=2044,candidate_functions=2090,
        unchanged_old_functions=2039,changed_functions=changed,added_functions=added,
        original_whole_source_inverse=True,candidate_whole_source_forward=True,
        changed_declarations={name:dict(before=ab[name].split(b'\n',1)[0].decode(),
            after=bb[name].split(b'\n',1)[0].decode(),ABI=abi(bb[name]))for name in changed},
        optimizer_functions=optimizer,all_optimizer_bodies_unchanged=True,
        original_owned_sgd_closure=old,current_owned_sgd_closure=new,
        changed_owned_dependencies=differing,actual_native16=None,actual_long5=None,
        numerical_qualification_transferred=False,original_public_state283='OPEN_UNCHANGED'),bb
