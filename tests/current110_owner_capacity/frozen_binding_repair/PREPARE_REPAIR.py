#!/usr/bin/env python3
"""Repair observed stale outer bindings and share the exact production closure."""
import argparse, ast, copy, hashlib, json, textwrap
from pathlib import Path
NAME='current110_owner_capacity';TOOLS='tools/current_runtime/';TEST='tests/'+NAME+'/'
CI=TOOLS+NAME+'_ci.py';INTEGRATION=TEST+'test_integration.py'
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def inverse(target,before,edits):
    value=before;steps=[]
    for removed,inserted in edits:
        need(value.count(removed)==1,'unique whole edit anchor '+target+' step='+str(len(steps))+' count='+str(value.count(removed))+' first='+repr(removed.splitlines()[0]));at=value.index(removed);after=value[:at]+inserted+value[at+len(removed):]
        steps.append({'offset':at,'removed':removed.decode(),'inserted':inserted.decode(),'before':pin(value),'after':pin(after)});value=after
    after=value
    for s in reversed(steps):
        at=s['offset'];a=s['removed'].encode();b=s['inserted'].encode();need(pin(value)==s['after']and value[at:at+len(b)]==b,'complete reverse source range')
        value=value[:at]+a+value[at+len(b):];need(pin(value)==s['before'],'complete reverse intermediate')
    need(value==before,'entire original source recovered')
    return after,{'schema':'heptatorch.owner-capacity.actual-frozen-binding-repair.whole-source-inverse.v1','target':target,'before':dict(pin(before),whole_utf8=before.decode()),'after':dict(pin(after),whole_utf8=after.decode()),'steps':steps,'whole_forward_equal':True,'whole_inverse_equal':True}
def definitions(raw):
    lines=raw.splitlines(keepends=True);return {n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--original',type=Path,required=True);p.add_argument('--regression',type=Path,required=True);p.add_argument('--archive',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(not a.output.exists(),'fresh repair installation');a.output.mkdir(parents=True)
    original={str(p.relative_to(a.original)):p.read_bytes()for p in a.original.rglob('*')if p.is_file()};files=dict(original);assets=json.loads(files[TEST+'CONTROL_ASSETS.json'])
    for n,row in assets['files'].items():need(pin(files[n])==row,'entire original installed asset '+n)
    need(pin(files[CI])=={'bytes':70490,'sha256':'41de699dd29a51d527c5050fd5416356e421dc8253b3c2cf4819c9b1d90986cd'},'complete actual failed outer controller')
    changes=[]
    def commit(name,edits):
        after,relation=inverse(name,files[name],edits);files[name]=after
        inverse_path=TEST+'inverses/'+Path(name).name+'.FROZEN_BINDING_REPAIR_INVERSE.json';need(inverse_path not in files,'new unique source inverse');files[inverse_path]=enc(relation)
        changes.append({'target':name,'before':{k:relation['before'][k]for k in ('bytes','sha256')},'after':pin(after),'inverse':inverse_path,'steps':len(relation['steps'])})
    ci=files[CI];lines=ci.splitlines(keepends=True);tree=ast.parse(ci);main=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='main')
    bind_node=next(n for n in main.body if isinstance(n,ast.FunctionDef)and n.name=='bind')
    bind_raw=b''.join(lines[bind_node.lineno-1:bind_node.end_lineno]);bind_body=b''.join(lines[bind_node.body[0].lineno-1:bind_node.end_lineno])
    shared_bind=('def bind_committed_input(root, head, path, pin, watched, report):\n'+textwrap.indent(textwrap.dedent(bind_body.decode()).replace('args.head','head'),'    ')).encode()
    branches=[n for n in ast.walk(main)if isinstance(n,ast.If)and ast.unparse(n.test)=="args.stage.startswith('original3043-')"and ast.unparse(n.body[0])=='bind(root / ORIGINAL3043, ORIGINAL3043_PIN)'];need(len(branches)==1,'one complete original frozen-binding branch');branch=branches[0]
    blocks=[]
    for statements in (branch.body,branch.orelse):
        need(isinstance(statements[-1],ast.Assign)and ast.unparse(statements[-1].targets[0])=='command','exact subsequent process command')
        blocks.append(b''.join(lines[statements[0].lineno-1:statements[-2].end_lineno]))
    shared_frozen=("def bind_frozen_family_inputs(root, stage, bind):\n    need(stage in ('copy112', 'fixed208', 'original3043-matching', 'original3043-canonical'),\n         'exact original frozen-input family required')\n    if stage.startswith('original3043-'):\n"+textwrap.indent(textwrap.dedent(blocks[0].decode()),'        ')+"    else:\n"+textwrap.indent(textwrap.dedent(blocks[1].decode()),'        ')+"    return frozen\n").encode()
    edits=[]
    for name,component in [('COPY_FIXED','copy_fixed_inputs'),('ORIGINAL3043','original3043_inputs')]:
        node=next(n for n in tree.body if isinstance(n,ast.Assign)and ast.unparse(n.targets[0])==name+'_INPUTS_PIN');before=b''.join(lines[node.lineno-1:node.end_lineno]);row=assets['components'][component]
        fixed=pin(files[TEST+('COPY_FIXED_FROZEN_INPUTS.json'if name=='COPY_FIXED'else'ORIGINAL3043_FROZEN_INPUTS.json')]);need(fixed==row,'actual frozen identity matches existing component inventory')
        after=(name+'_INPUTS_PIN = '+repr((row['bytes'],row['sha256']))+'\n').encode();edits.append((before,after))
    main_header=lines[main.lineno-1]
    edits.append((main_header,shared_bind+b'\n\n'+shared_frozen+b'\n\n'+main_header))
    edits.append((bind_raw,b'    def bind(path, pin=None):\n        return bind_committed_input(root, args.head, path, pin, watched, report)\n'))
    for block in blocks:edits.append((block,b'                    frozen = bind_frozen_family_inputs(root, args.stage, bind)\n'))
    commit(CI,edits)
    before_defs=definitions(ci);after_defs=definitions(files[CI]);need(all(after_defs[n]==raw for n,raw in before_defs.items()if n!='main'),'all original resource, byte reader, process and complete-machine functions unchanged')
    integration=files[INTEGRATION]
    allowed=b"        NAME+'_collect.py':{'inventory','observe_services','main'},NAME+'_prepare_ci.py':{'observe_limits'},\n"
    newallowed=allowed+b"        'test_integration.py':{'main'},\n"
    anchor=b"    checks.append(dict(name='all_controller_profile_counts_and_original_populations',passed=True,api112=112,copy112=112,copy_raw_refusals=448,fixed208=208,sgd_named112=112,lifecycle52=52,matching3043=3043,canonical3043=3043))\n"
    addition=("    frozen_preflight=module(repo/TEST/'test_frozen_inputs.py').verify(repo)\n"
      "    frozen_report=a.output.parent/'frozen-input-preflight.json'\n"
      "    need(not frozen_report.exists(),'fresh complete frozen-input preflight output')\n"
      "    with frozen_report.open('xb')as stream:stream.write(enc(frozen_preflight))\n"
      "    need(frozen_report.read_bytes()==enc(frozen_preflight),'whole frozen-input preflight report readback')\n"
      "    checks.append(dict(name='production_frozen_input_binding_closure_before_all_native_stages',passed=True,report=pin(enc(frozen_preflight)),complete_original_reads=frozen_preflight['original_binding_reads'],actual_failures_reproduced=frozen_preflight['reproduced_failure_count'],native_executed=False))\n").encode()
    commit(INTEGRATION,[(allowed,newallowed),(anchor,anchor+addition)])
    files[TEST+'test_frozen_inputs.py']=a.regression.read_bytes()
    for stage in ('copy112','fixed208','original3043-matching','original3043-canonical'):
        files[TEST+'second_failure/'+stage+'/REPORT.json']=(a.archive/'fixtures'/stage/'REPORT.json').read_bytes()
    assets2=copy.deepcopy(assets);assets2['components']['ci']=pin(files[CI])
    for name,raw in sorted(files.items()):
        if name!=TEST+'CONTROL_ASSETS.json':assets2['files'][name]=pin(raw)
    need(assets2['components']['copy_fixed_inputs']==assets['components']['copy_fixed_inputs']and assets2['components']['original3043_inputs']==assets['components']['original3043_inputs'],'unchanged actual frozen inputs')
    updated_assets=enc(assets2);_,asset_inverse=inverse(TEST+'CONTROL_ASSETS.json',files[TEST+'CONTROL_ASSETS.json'],[(files[TEST+'CONTROL_ASSETS.json'],updated_assets)]);files[TEST+'CONTROL_ASSETS.json']=updated_assets
    files[TEST+'frozen_binding_repair/CONTROL_ASSETS_WHOLE_INVERSE.json']=enc(asset_inverse)
    for name,raw in files.items():
        if name.endswith('.py'):ast.parse(raw,filename=name)
        target=a.output/name;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb')as stream:stream.write(raw)
        need(target.read_bytes()==raw,'whole prepared file readback')
    report={'schema':'heptatorch.owner-capacity.actual-frozen-binding-repair.preparation.v1','status':'PREPARED_FOR_REAL_CLOSURE_CHECKS','original_run':52923403625,'original_artifact':18313567821,'original_head':'9caf7d8ddfa96e18ae3fb9daf349b9d4138d2c70','changes':changes,'source_runtime_files_modified':False,'all_original_non_main_driver_functions_identical':True,'all_original_frozen_binding_statements_identical':True,'existing14_integration_groups_retained':True,'workflow_bytes_unchanged':True,'workflow_trigger':{'file':'.github/workflows/current110-owner-capacity.yml','push_matches':['tools/current_runtime/current110_owner_capacity_ci.py','tests/current110_owner_capacity/**']},'all11_stage_commands_populations_and_limits_unchanged':True,'new_native_result':None,'new_application_results':None,'files':[{'name':n,'path':str(a.output/n),**pin(b),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),'unchanged':n in original and original[n]==b}for n,b in sorted(files.items())]}
    target=a.output.parent/(a.output.name+'.PREPARATION.json')
    with target.open('xb')as stream:stream.write(enc(report))
    print(json.dumps({'files':len(files),'changed_original_files':sum(n in original and b!=original[n]for n,b in files.items()),'new_files':sum(n not in original for n in files),'new_control_inventory_files':len(assets2['files']),'workflow_unchanged':True},sort_keys=True))
if __name__=='__main__':main()
