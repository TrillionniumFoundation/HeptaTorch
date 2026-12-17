#!/usr/bin/env python3
"""Exact normal192 low-rank Half matmul comparison with actual fixed Torch and complete Owners."""
import argparse
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
FIELDS=('dtype','element_size','shape','strides','numel','storage_bytes','storage_offset','version','requires_grad','is_leaf','is_view','retains_grad','logical_hex','storage_hex')
def need(v,m):
    if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(name):
    spec=importlib.util.spec_from_file_location('half192_native_'+name,HERE/(name+'.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
common=load('common')

def reference(root):
    admitted=json.loads(common.read(HERE/'reference-pins.json'))
    outer_raw=common.read(root/'outcome.json',admitted['outer'])
    outer=json.loads(outer_raw)
    need(outer['status']=='PASS_NEW_FIXED_HALF_MATMUL192_AND_INDEPENDENT_PURE','whole completed original actual192 and independent reader')
    actual_raw=common.read(root/'actual192/report.json',admitted['actual_supervisor']);actual=json.loads(actual_raw)
    pure_raw=common.read(root/'pure192/report.json',admitted['pure']);pure=json.loads(pure_raw)
    reference_raw=common.read(root/'actual192/reference/matmul192-report.json',admitted['reference']);result=json.loads(reference_raw)
    original_raw=common.read(root/'actual192/reference/report.json',admitted['original11']);original=json.loads(original_raw)
    need(actual['status']=='PASS_COMPLETE_FIXED_HALF_MATMUL192_BEFORE_ACTUAL_AFTER'
         and pure['status']=='PASS_COMPLETE_FIXED_HALF_MATMUL192_INDEPENDENT_PURE'
         and pure['cases']==192 and pure['tensor_snapshots']==9414
         and pure['audit']==dict(process_attempts=0,Torch_import_attempts=0)
         and pure['children_started']==0 and pure['Torch_executed'] is False
         and pure['actual_supervisor']==pin(actual_raw) and pure['actual_reference']==pin(reference_raw)
         and pure['original_eleven']==pin(original_raw),'same whole actual and complete independent original192 qualification')
    need(result['status']=='PASS_ACTUAL_FIXED_TORCH_HALF_MATMUL192' and result['errors']==[]
         and original['status']=='PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES'
         and len(original['oracle_provenance']['checks'])==11 and all(original['oracle_provenance']['checks'].values()),
         'all original same-process provenance and new192 normal numerical outcomes')
    receipt=actual['processes']['actual']
    need(common.complete_receipt(receipt,result['actual_argv']) and receipt['pid']==result['actual_pid']==original['actual_process']['pid']
         and original['actual_process']['argv']==result['actual_argv']
         and result['actual_flags']==dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0),'same genuine fixed Torch child and flags')
    for label in ('actual192','pure192'):
        need(common.complete_receipt(outer['processes'][label],outer['processes'][label]['argv']),'complete original supervising and pure child')
    for label in ('before','after'):
        need(common.simple(common.identity(root/('actual192/custody-'+label+'.json')))==admitted['custody'],
             'whole original17467/12567 custody file')
    with (root/'actual192/custody-before.json').open('rb') as x,(root/'actual192/custody-after.json').open('rb') as y:
        while True:
            a,b=x.read(common.CHUNK),y.read(common.CHUNK);need(a==b,'complete original before-after custody bytes')
            if not a:break
    plan=json.loads(common.read(HERE/'cases.json'))['cases']
    need(len(plan)==len(result['rows'])==192,'whole normal192 population')
    originals={}
    for index,(binding,recipe) in enumerate(zip(result['rows'],plan)):
        need(binding['index']==index and binding['name']==recipe['name'],'ordered literal population')
        p=Path(binding['path']).resolve(strict=True)
        need(p==root/'actual192/reference/matmul192'/('%03d-%s.json.gz'%(index,recipe['name'])),'complete original physical reference case path')
        raw=common.read(p,binding['compressed']);decoded=gzip.decompress(raw)
        need(pin(decoded)==binding['decoded'],'whole reference gzip bytes and EOF')
        row=json.loads(decoded)
        need(row['recipe']==recipe and row['status']=='PASS_NORMAL_ACTUAL_TORCH_HALF_MATMUL','exact same inputs and actual success')
        originals[index]=row
    return plan,originals

def one_case(image,directory,recipe,expected,probe,wire,memory,life):
    ob=probe.Observer(image,directory,wire,memory,life)
    row=dict(spec=recipe,status='RUNNING',error=None,differences=[],forward=[],rounds=[],after_clear=[],final={})
    handles=[];released=set();tensor_to_native={};native_to_tensor={};storage_to_native={};native_to_storage={}
    def own(h):
        if h and h not in handles:handles.append(h)
        return h
    def compare(value,wanted,handle,label):
        if wanted is None:
            need(value is None,'expected absent actual reference Tensor');return
        for name in FIELDS:
            if value[name]!=wanted[name]:row['differences'].append(dict(label=label,field=name,expected=wanted[name],observed=value[name]))
        sid=int(value['node_words'][27],16)
        for key,native,forward,reverse,kind in ((wanted['tensor_impl'],handle,tensor_to_native,native_to_tensor,'TensorImpl'),(wanted['storage_impl'],sid,storage_to_native,native_to_storage,'Storage')):
            if key in forward and forward[key]!=native:row['differences'].append(dict(label=label,field=kind+' alias',expected=forward[key],observed=native))
            if native in reverse and reverse[native]!=key:row['differences'].append(dict(label=label,field=kind+' distinctness',expected=reverse[native],observed=key))
            forward[key]=native;reverse[native]=key
    def observe(token,wanted,label):
        value=ob.tensor(token);compare(value,wanted,token,label);return value
    def held(entries,label):
        values=[]
        for i,item in enumerate(entries):
            need(item['identity'] in tensor_to_native,'every held actual Torch gradient was returned by a real corresponding getter')
            h=tensor_to_native[item['identity']]
            values.append(dict(handle=h,tensor=observe(h,item['tensor'],label+'/'+str(i))))
        return values
    try:
        left,created=ob.create(dict(dtype=recipe['dtype'],**recipe['a']))
        for h in created:own(h)
        if recipe['shared']:
            right=left
        else:
            right,created=ob.create(dict(dtype=recipe['dtype'],**recipe['b']))
            for h in created:own(h)
        row['inputs']=[observe(left,expected['inputs'][0],'input/a'),observe(right,expected['inputs'][1],'input/b')]
        before=life.capture(memory,ob.after['bytes'])
        value=own(ob.one((32,left,right))['value'])
        need(value!=0,'real ordinary public low-rank typed matmul returns its own Tensor')
        if recipe['retain']:need(ob.one((93,value))['value']==1,'original normal retain_grad public call')
        chain=[left,value] if recipe['shared'] else [left,right,value]
        roles=['shared','output'] if recipe['shared'] else ['a','b','output']
        need(expected['roles']==roles and len(expected['forward'])==len(chain),'complete exact actual operand/result population')
        row['roles']=roles
        for index,(token,wanted) in enumerate(zip(chain,expected['forward'])):
            row['forward'].append(observe(token,wanted,'forward/'+str(index)))
        native=memory.Memory(ob.after['bytes']);result=row['forward'][-1]
        need(int(result['node_words'][5],16)==25
             and int(result['node_words'][6],16)==native.row(1,left)[6]
             and int(result['node_words'][7],16)==native.row(1,right)[6]
             and int(result['node_words'][9],16)==recipe['a']['requires']
             and int(result['node_words'][10],16)==recipe['b']['requires'],
             'whole real matmul graph has both exact input descriptors and both original derivative flags')
        seeds=[];row['seeds']=[]
        for index,words in enumerate(recipe['seeds']):
            seed,created=ob.create(dict(dtype=recipe['dtype'],shape=recipe['output_shape'],requires=0,values=words))
            for h in created:own(h)
            seeds.append(seed);row['seeds'].append(observe(seed,expected['seeds'][index],'seed/'+str(index)))
        need(len(seeds)==len(expected['seeds'])==3,'all three distinct exact actual backward seeds')
        selected=([0] if recipe['shared'] else [i for i,key in enumerate(('a','b')) if recipe[key]['requires']])+([len(chain)-1] if recipe['retain'] else [])
        for index in range(3):
            step=expected['rounds'][index];retain=index<2;seed=seeds[index]
            need(step['index']==index and step['retain_graph']==retain,'exact actual backward flags')
            need(ob.one((57,chain[-1],seed,int(retain)))['value']==1,'real normal repeated Half/BFloat16 matmul backward')
            gradients=[]
            need([g['position'] for g in step['gradients']]==selected,'entire selected actual gradient population')
            for item in step['gradients']:
                h=own(ob.one((91,chain[item['position']]))['value']);need(h!=0,'actual selected gradient binding exists')
                gradients.append(dict(position=item['position'],handle=h,tensor=observe(h,item['tensor'],'round%d/grad%d'%(index,item['position']))))
            snapshots=held(step['held'],'round%d/held'%index)
            nodes=[observe(h,w,'round%d/node%d'%(index,j)) for j,(h,w) in enumerate(zip(chain,step['nodes']))]
            need(ob.one((53,))['value']==1,'whole native audit after each normal backward/observation')
            row['rounds'].append(dict(index=index,retain_graph=retain,gradients=gradients,held=snapshots,nodes=nodes,
                whole_lifetime=life.capture(memory,ob.after['bytes'])))
            if index==1:
                clear=expected['after_clear'][0]
                need(clear['after_round']==1 and [g['position'] for g in clear['gradients']]==selected
                     and all(g['tensor'] is None for g in clear['gradients']),'same normal actual clear recipe')
                for position in selected:
                    need(ob.one((92,chain[position],0))['value']==1 and ob.one((91,chain[position]))['value']==0,'normal clear fully removes each leaf/retained binding')
                row['after_clear'].append(dict(after_round=1,held=held(clear['held'],'after-clear/held')))
                need(ob.one((53,))['value']==1,'whole native audit after clear with all old gradient handles held')
        for position in selected:need(ob.one((92,chain[position],0))['value']==1,'final normal clear')
        row['final']['held_before_public_release']=held(expected['final']['held_before_public_release'],'final/held')
        order=list(range(len(chain))) if recipe['dtype']==5 else list(reversed(range(len(chain))))
        need(expected['final']['release_order']==order,'same actual explicit public release order')
        releases=[]
        for position,event in zip(order,expected['final']['public_releases']):
            need(event['position']==position,'same next public wrapper release')
            ob.one((41,chain[position]));released.add(chain[position])
            need(ob.one((53,))['value']==1,'full native audit after every public graph release')
            releases.append(dict(position=position,held=held(event['held'],'release%d/held'%position)))
        row['final']['public_releases']=releases
        for h in handles:
            if h not in released:ob.one((41,h));released.add(h)
        need(ob.one((53,))['value']==1,'whole final native Owner audit')
        row['final']['whole_owner']=life.finish(memory,ob.after['bytes'],before)
        row['status']='PASS_NORMAL192_CASE_ALL14_FIELDS_AND_OWNER' if not row['differences'] else 'FAIL_NORMAL192_CASE_STRICT_REFERENCE_FIELDS'
    except BaseException as e:
        row.update(status='FAIL_NORMAL192_CASE_NATIVE_OR_OWNER',error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
    finally:
        for h in reversed(handles):
            if h not in released:
                try:ob.one((41,h));released.add(h)
                except BaseException:row.setdefault('cleanup_errors',[]).append(traceback.format_exc());break
        try:ob.finish()
        except BaseException:row['finish_error']=traceback.format_exc();row['status']='FAIL_NORMAL192_CASE_NATIVE_OR_OWNER'
        row.update(frames=len(ob.frames),owners=2*len(ob.frames),pid=ob.s.pid,exit_code=ob.s.exit_code)
        save(directory/'report.json',row)
    return row

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual native observer flags')
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--build',type=Path,required=True)
    p.add_argument('--source',required=True);p.add_argument('--native',required=True);p.add_argument('--functions',type=int,required=True)
    p.add_argument('--reference',type=Path,required=True);p.add_argument('--source-manifest-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    sources=common.source_manifest(HERE,a.source_manifest_sha256)
    reference_root=a.reference.resolve(strict=True)
    reference_inputs={str(path):common.identity(path) for path in common.physical_files(reference_root).values()}
    recipes,expected=reference(reference_root)
    image=a.build/'heptatorch';source=a.build/'runtime.hepta';build_path=a.build/'build.json'
    build=json.loads(common.read(build_path))
    image_pin=common.simple(common.identity(image));source_pin=common.simple(common.identity(source));build_pin=common.simple(common.identity(build_path))
    need(image_pin['sha256']==a.native and source_pin['sha256']==a.source and build['source_sha256']==a.source
         and build['native_sha256']==a.native and build['functions']==a.functions and build['status']=='PASS_NATIVE_BUILD_ONLY','whole exact cold image/source/build')
    probe=load('probe');wire=load('protocol');memory=load('memory');life=load('lifetime')
    rows=[];fields={};failed=[]
    for index,recipe in enumerate(recipes):
        directory=out/('%03d-%s'%(index,recipe['name']));row=one_case(image,directory,recipe,expected[index],probe,wire,memory,life)
        if row['status']!='PASS_NORMAL192_CASE_ALL14_FIELDS_AND_OWNER':failed.append(index)
        for item in row['differences']:fields[item['field']]=fields.get(item['field'],0)+1
        rows.append(dict(index=index,spec=recipe,status=row['status'],frames=row['frames'],owners=row['owners'],pid=row['pid'],
            exit_code=row['exit_code'],differences=len(row['differences']),path=str(directory/'report.json'),report=common.simple(common.identity(directory/'report.json'))))
        print(json.dumps({k:rows[-1][k] for k in ('index','status','frames','differences')}),flush=True)
        del row
    common.unchanged(reference_inputs);common.unchanged(sources)
    need(common.simple(common.identity(image))==image_pin and common.simple(common.identity(source))==source_pin
         and common.simple(common.identity(build_path))==build_pin,'all exact native inputs unchanged')
    result=dict(schema='heptatorch.halfmatmul192.actual-native-strict-fixed-reference.v1',
        status='PASS_ALL_HALFMATMUL192_NATIVE_STRICT14_AND_FULL_OWNER' if not failed else 'FAIL_HALFMATMUL192_NATIVE_STRICT14_OR_OWNER',
        cases=192,failed=failed,differences_by_field=fields,rows=rows,frames=sum(r['frames'] for r in rows),
        owners=sum(r['owners'] for r in rows),source=source_pin,native=image_pin,build=build_pin,
        source_inputs=sources,complete_reference_inputs=reference_inputs,all_inputs_unchanged=True,
        actual_Torch_in_this_process=False,actual_native_children=192,all14_metadata_and_signed_raw_bytes_compared=True,
        TensorImpl_and_Storage_alias_relations_compared=True,Python_wrapper_weakrefs_not_claimed_as_native_heap_identity=True)
    save(out/'report.json',result);print(json.dumps({k:result[k] for k in ('status','cases','failed','differences_by_field','frames','owners')}),flush=True)
    return int(bool(failed))
if __name__=='__main__':raise SystemExit(main())
