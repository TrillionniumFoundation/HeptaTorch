#!/usr/bin/env python3
"""Reproduce the complete fixed-main route census without executing product code."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

MAIN = 'fa111912acc9165225b956e16284feefad056a53'
INPUT = {'bytes':6079351,'sha256':'20567e7815b8ef6215ea6950fdb4bb7a6a36d54eec19f13c92af355de71f72fc','git_blob_sha1':'560118ac471459b025ed1269bbe39ebf14b0a194'}
CENSUS = {'bytes':2749800,'sha256':'39b4b7d4908020d4df889784c0328efffd673fee4a7421c69981fab737d55984','git_blob_sha1':'eea0e166b0d2c807d10c4b230131fb80cbb7a61e'}
OLD_INPUT = {'bytes':1818800,'sha256':'80397c63a17fed560655ae07ca30bfbb479c578bff2f3b149bb7e45fe6b62489','git_blob_sha1':'0e6c4cd7143e8fe4fea3ec0f295aafd17a49dcab'}
OLD_CENSUS = {'bytes':1797232,'sha256':'65b615db55d61167aa72c2c98f1c5277e8b8231284a8b00665718d6af7e5f979','git_blob_sha1':'cb4bf5b7411f852f7c804c3aff5e7bceaf011c0a'}
CANDIDATE = {'bytes':6749142,'sha256':'7cbe60a7d6accecfd80b0fdd49b6c1ed0b73078a7403cf518cb3cc061f50fb25','git_blob_sha1':'db859d68c290705431888422c8eaa18e17787748'}
PACKAGES = sorted(['layout_actual_corrections_v1','rankn_roll_actual_v1','rankn_rot90_v1',
    'typed_backward_chain_v1','typed_empty_backward_v1','typed_sgd_ieee_v1',
    'typed_training_v1','typed_view_readonly_v1','unified_autograd_v1'])
FUNCTION = re.compile(r'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',re.M)
PREFIX = 'tools/current_runtime/'

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def pin(value):
    raw=value.encode('utf-8') if isinstance(value,str) else value
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def read(path, expected=None):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),'ordinary single-link input')
    raw=path.read_bytes();after=path.lstat()
    fields=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')
    need(all(getattr(before,k)==getattr(after,k) for k in fields) and len(raw)==before.st_size,'unchanged complete input')
    if expected is not None:need(pin(raw)==expected,('complete input identity',str(path)))
    return raw

def bodies(text):
    found=list(FUNCTION.finditer(text));result={m[1]:m[0] for m in found}
    need(len(result)==len(found),'unique complete function declarations')
    return result

def once(text,before,after):
    need(before!=after and text.count(before)==1,'one exact complete replacement')
    result=text.replace(before,after,1)
    need(result.count(after)==1 and result.replace(after,before,1)==text,'whole literal inverse')
    return result

def rename(text,before,after):
    return once(text,'fn '+before+'(','fn '+after+'(')

def verify(inputs_raw,census_raw):
    need(pin(inputs_raw)==INPUT and pin(census_raw)==CENSUS,'two complete frozen census documents')
    data=json.loads(inputs_raw);expected=json.loads(census_raw)
    need(data['schema']=='heptatorch.saved-adleaf60001.current-main-census-inputs.v2' and data['main']==MAIN,'fixed main input')
    need(pin(data['previous_census_text'])==OLD_CENSUS and pin(data['previous_routing_inputs_text'])==OLD_INPUT,'complete previous fixed main')
    old=json.loads(data['previous_census_text']);old_inputs=json.loads(data['previous_routing_inputs_text'])
    need(old['main']==old_inputs['main']=='0fbcdd8246794b6fac5c4ac77bce7baaa0b5e64d','previous main identity')
    current=data['current_inputs']
    need(len(old_inputs['current_inputs'])==54 and len(current)==80,'complete source population')
    need(all(current[n]==t for n,t in old_inputs['current_inputs'].items()),'all54 previous inputs unchanged')
    previous={r['name']:r for r in data['previous_directory_entries']}
    present={r['name']:r for r in data['current_directory_entries']}
    need(len(present)==len(data['current_directory_entries'])==588 and set(previous)<=set(present),'complete package census')
    changed=sorted(n for n in present if n not in previous or present[n]['sha']!=previous[n]['sha'])
    need(changed==PACKAGES==sorted(data['changed_trees']),'all nine changed or new package trees')
    selected=[]
    for name in changed:
        tree=data['changed_trees'][name]
        need(tree['sha']==present[name]['sha'] and tree['truncated'] is False,'whole current Git subtree')
        for row in tree['tree']:
            if row['type']!='blob' or re.match(r'^(upstream|reports|evidence)/',row['path']) or not re.search(r'\.(py|js|hepta)$',row['path']):
                continue
            path=PREFIX+name+'/'+row['path'];raw=current[path];ident=pin(raw)
            need(ident['git_blob_sha1']==row['sha'] and ident['bytes']==row['size'],('whole current source',path))
            selected.append(path)
    need(len(selected)==len(set(selected))==32,'all changed-package authored sources')
    need(set(old_inputs['current_inputs'])|set(selected)==set(current),'exact80 input set')
    registry_raw=current['tools/protocol_extensions_v1/registry.json'];registry=json.loads(registry_raw)
    need(pin(registry_raw)['git_blob_sha1']=='10cd5cd50596f41f318f5b8ce51bff6a70a68555','unchanged entire original main registry')
    need(registry['scope']==[225,226,227,228,229] and registry['unlisted_opcodes_allocated'] is False,'main allocation scope')
    need(next(r for r in registry['extensions'] if r['opcode']==228)['handler']=='rankn_roll228_command'
         and next(r for r in registry['extensions'] if r['opcode']==229)['handler']=='tsgd229_command','existing registered owners retained')
    routes={}
    for name,row in old['all_route_entries'].items():
        need(pin(row['text'])=={k:row[k] for k in ('bytes','sha256','git_blob_sha1')},'complete old route')
        routes['prior/'+name]=row['text']
    base={n[len('unified2191/'):]:r['text'] for n,r in old['all_route_entries'].items() if n.startswith('unified2191/')}
    sgd={n[len('typed_sgd229/'):]:r['text'] for n,r in old['all_route_entries'].items() if n.startswith('typed_sgd229/')}
    need(len(base)==217 and len(sgd)==219,'complete inherited command populations')
    target='u1542_rankn_adview_command';command=sgd[target]
    need(pin(command)['bytes']==6990 and pin(command)['sha256']=='34089ec29b5eec5d6cf35a25af570b461bdd03bf513ffa7a2851807c7b171478','inherited211 full body')
    before='  lnode:u64 = call(ls,lhandle) {"function":"u1542_rankn_adview_lookup"}'
    after='  lnode:u64 = call(ls,lhandle,laction) {"function":"view_ro211_lookup"}'
    readonly=current[PREFIX+'typed_view_readonly_v1/compose.py']
    need("old=b'"+before+"'" in readonly and "new=b'"+after+"'" in readonly
         and 'changed==[target]' in readonly and 'complete byte-for-byte parent inverse' in readonly,'complete readonly derivation')
    training=dict(sgd);training[target]=once(command,before,after)
    training['view_ro211_previous_command']=rename(command,target,'view_ro211_previous_command')
    need(len(training)==220,'complete current command population')
    for name,text in training.items():routes['typed-training2203-and-empty2210/'+name]=text
    old_router=bodies(current[PREFIX+'rankn_roll_v1/command.hepta'])['command']
    new_router=bodies(current[PREFIX+'rankn_roll_actual_v1/command.hepta'])['command']
    need(once(once(old_router,'{"function":"rankn_roll228_command"}','{"function":"rankn_roll_actual228_command"}'),
        '{"function":"rankn_roll228_previous_command"}','{"function":"rankn_roll_actual228_previous_command"}')==new_router,'actual roll whole router')
    routes['roll-actual2130/command']=new_router
    routes['roll-actual2130/rankn_roll_actual228_previous_command']=rename(old_router,'command','rankn_roll_actual228_previous_command')
    old_handler=bodies(current[PREFIX+'rankn_roll_v1/rankn_roll228_command.hepta'])['rankn_roll228_command']
    new_handler=bodies(current[PREFIX+'rankn_roll_actual_v1/rankn_roll_actual228_command.hepta'])['rankn_roll_actual228_command']
    need(once(rename(old_handler,'rankn_roll228_command','rankn_roll_actual228_command'),
        '{"function":"rankn_roll228_tensor"}','{"function":"rankn_roll_actual228_tensor"}')==new_handler,'actual roll whole handler')
    routes['roll-actual2130/rankn_roll_actual228_command']=new_handler
    changes=bodies(current[PREFIX+'typed_empty_backward_v1/changes.hepta']);extras=bodies(current[PREFIX+'typed_empty_backward_v1/kernels.hepta'])
    need(list(changes)==['tb220_grad_valid','tb221_contiguous','tb220_backward','tb221_vjp_tensor','tb221_vjp_admit','tsgd229_step'],'all six empty changes')
    need(len(extras)==7 and not any(re.search('command|family',n) for n in list(changes)+list(extras)),'empty successor changes no dispatcher')
    need('new_opcodes=[]' in current[PREFIX+'typed_empty_backward_v1/compose.py'],'empty successor no new opcode declaration')
    ieee=current[PREFIX+'typed_sgd_ieee_v1/compose.py']
    need('changed==["tsgd229_value","tsgd229_finite"]' in ieee and 'wire_router_and_response=True' in ieee,'IEEE numeric-only bodies')
    for path,text in current.items():
        if path.endswith('.hepta'):
            for name,whole in bodies(text).items():
                if re.search('command|emit',name):routes['current-authored/'+path+'::'+name]=whole
        need(not re.search(r'\{"value"\s*:\s*60001\}',text),'wire60001 absent from current original source')
        need(not re.search(r'saved_adleaf60001_|HTAD6001|0x3130303644415448|3544385916372079688',text),'new namespace and Hold magic absent')
    need(not any(re.search(r'\{"value"\s*:\s*60001\}',t) for t in routes.values()),'wire60001 absent from every complete route')
    need(data['original_registry_sdk_content']==registry_raw,'fresh original registry full body')
    actual_routes={n:dict(**pin(t),text=t) for n,t in routes.items()}
    need(actual_routes==expected['all_route_entries'] and len(routes)==698,'all698 complete route bodies and identities')
    identities={n:pin(t) for n,t in current.items()}
    need(identities==expected['all_current_source_identities'],'all80 complete source identities')
    expected_metadata=dict(schema='heptatorch.saved-adleaf60001.current-main-command-census.v2',status='PASS_FIXED_MAIN_COMPLETE_ROUTE_SOURCE_CENSUS',
        main=MAIN,previous_main=old['main'],original_registry=pin(registry_raw),prior_sources_unchanged=54,
        current_complete_sources=80,changed_packages=changed,changed_package_source_members=32,
        inherited_unified_commands=217,inherited_sgd_commands=219,current_typed_training_commands=220,
        original_roll228_retained=True,actual_roll228_three_complete_derivations=True,
        empty_changes_without_new_routes=list(changes),selected_wire=60001,selected_namespace='saved_adleaf60001_',
        selected_hold_magic='3544385916372079688',all_route_entries=actual_routes,all_current_source_identities=identities,
        complete_directory_roots=dict(previous_entries=len(data['previous_directory_entries']),current_entries=588),
        partial_compare_API_not_used_to_claim_complete_tree=True,current_main_numerical_kernels_not_compiled_or_executed=True,
        current_main_image16_not_inherited=True,registered_source=CANDIDATE,actual_saved_candidate_image_limit_bytes=8388608,
        scope='Full previously constructed command populations, complete current authored routers and complete read-only/roll command derivations at the fixed main, with whole source/tree identities. Allocation does not merge the Saved candidate with current main or claim current-main numeric qualification.',
        future_main_requires_new_check=True)
    need(expected_metadata==expected,'entire original V8 result object including all scope boundaries')
    return dict(status='PASS_PYTHON_COMPLETE_FIXED_MAIN_CENSUS',main=MAIN,inputs=INPUT,census=CENSUS,
        source_files=80,whole_route_entries=698,changed_packages=9,registry_unchanged=True,
        selected_wire=60001,current_main_numerical_qualification=False,product_executed=False)

def main():
    p=argparse.ArgumentParser();p.add_argument('--inputs',type=Path,required=True);p.add_argument('--census',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    inputs=read(a.inputs,INPUT);census=read(a.census,CENSUS);report=verify(inputs,census)
    need(read(a.inputs,INPUT)==inputs and read(a.census,CENSUS)==census,'whole unchanged inputs at completion')
    a.output.parent.resolve(strict=True)
    with a.output.open('x') as f:json.dump(report,f,sort_keys=True,indent=2);f.write('\n')
    print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
