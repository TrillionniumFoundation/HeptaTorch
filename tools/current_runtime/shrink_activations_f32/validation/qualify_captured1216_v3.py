#!/usr/bin/env python3
"""Execute frozen native Shrink operations against complete actual Torch records.

This gate compares public forward and autograd behavior. The separately captured
ATen backward API is not exposed by this gate and receives no qualification credit.
Every actual native frame and physical owner read is captured by the unchanged
existing public transport capture implementation.
"""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import stat
import struct
import sys
import time
import traceback

HERE=Path(__file__).resolve().parent
COMPONENT=HERE.parent
REPOSITORY=COMPONENT.parents[2]
SOURCE='3eaee2fc7653afa2b36b67a8cfd90c1b98d1324074dbadd8b05fc9966f9a4d54'
NATIVE='23257b8d53a6e8d94a282636d859539ab815746ca0e9814c8a3d05adb5a2f5db'
HELPERS='9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7'
COMMON='4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b'
REFERENCE_REPORT='5f27d1481229bb3316c72865b5f0fbc04185bc8568e9e8ab25b0a7e381357711'
REFERENCE_MANIFEST='2bcf7c68f12f56bf65219c7e813699cd62b56b979fdf31da3e8446469135ae1f'
REFERENCE_RESULT='7d0e7d291ae7a3751e4fd1ccef17d8f8412b532800123d5c178d2856b48981af'
REFERENCE_READBACK='8b8087303b6e95d2527a17ee6550d4537d3078d570fce106dd8c22211d23c070'
MATRIX='8d52bc17fe88234d52f76215d9c819767886c9c8e5f704890aa294dd8ca5f312'
BATCH=32

def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
    if not value:raise AssertionError(message)
def read(path,wanted=None):
    path=Path(path);before=path.lstat()
    need(path.is_absolute() and path.resolve(strict=True)==path and not path.is_symlink()
         and stat.S_ISREG(before.st_mode) and before.st_nlink==1,'ordinary canonical single-link input '+str(path))
    raw=path.read_bytes();after=path.stat()
    identity=lambda v:(v.st_dev,v.st_ino,v.st_mode,v.st_size,v.st_mtime_ns,v.st_ctime_ns)
    need(identity(before)==identity(after) and (wanted is None or sha(raw)==wanted),'complete stable input '+str(path))
    return raw
def dump(path,value):
    path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(path,name,wanted=None):
    raw=read(path,wanted);spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__);return module
def forbid_torch(event,args):
    if event=='import' and args and str(args[0]).split('.')[0]=='torch':
        raise RuntimeError('this native gate consumes recorded bytes and never executes Torch')

def helpers():
    q=load(REPOSITORY/'tools/current_runtime/empty_saved_view_lifetime/qualify.py',
           'shrink_frozen_public_capture',HELPERS)
    return q,q.helpers()

def references(directory,readback):
    report=json.loads(read(directory/'report.json',REFERENCE_REPORT))
    manifest_raw=read(directory/'manifest.json',REFERENCE_MANIFEST)
    manifest=json.loads(manifest_raw)
    result=json.loads(read(directory.parent/'result.json',REFERENCE_RESULT))
    physical=json.loads(read(readback,REFERENCE_READBACK))
    need(report['status']==result['status']=='RECORDED_STRICT_TORCH_REFERENCE_ONLY'
         and report['case_count']==1216 and report['control_count']==6
         and report['matrix_sha256']==MATRIX and report['source_domain_prediction_mismatches']==[]
         and report['unexpected_reference_errors']==[] and report['HeptaTorch_native_executed'] is False,
         'complete independent strict actual reference report')
    need(physical['status']=='PASS_COMPLETE_REFERENCE_RECORDS' and physical['all_inputs_unchanged']
         and physical['actual_report_sha256']==REFERENCE_REPORT and physical['actual_manifest_sha256']==REFERENCE_MANIFEST
         and physical['original_eleven_provenance']['original_eleven_checks_recomputed_from_raw_inputs']
         and physical['complete_installed_wheel']['complete_official_wheel_archive_verified']
         and physical['complete_installed_wheel']['all_actual_installed_inputs_unchanged'],
         'actual complete independently re-read reference custody and records')
    need(manifest['report_sha256']==REFERENCE_REPORT and manifest['matrix_sha256']==MATRIX
         and manifest['Torch_executed'] is True and manifest['HeptaTorch_native_executed'] is False,
         'exact complete actual reference manifest')
    files={}
    for row in manifest['files']:
        name=row['path'];path=directory/name
        need(str(Path(name))==name and not Path(name).is_absolute() and '..' not in Path(name).parts
             and name not in files,'unique canonical declared reference role')
        raw=read(path,row['sha256']);need(len(raw)==row['bytes'] and stat.S_IMODE(path.stat().st_mode)==row['mode'],
             'complete declared reference bytes and mode');files[name]=raw
    actual={str(p.relative_to(directory)) for p in directory.rglob('*') if p.is_file()}
    need(actual==set(files)|{'manifest.json'} and len(files)+1==physical['complete_reference_files']==1613
         and sum(map(len,files.values()))+len(manifest_raw)==physical['complete_reference_bytes']==74112834,
         'complete original reference census includes the actual manifest itself')
    cases=[];controls=[]
    for kind,entries,expected in [('case',report['cases'],1216),('control',report['controls'],6)]:
        need(len(entries)==expected,'complete exact actual case/control denominator')
        for index,row in enumerate(entries):
            name='%s-%04d'%(kind,index) if kind=='case' else '%s-%02d'%(kind,index)
            need(row['id']==name and row['path']==kind+'s/'+name+'.json','original ordered reference identity')
            raw=files[row['path']];need(sha(raw)==row['sha256'] and len(raw)==row['bytes'],'actual per-observation identity')
            value=json.loads(raw);need(value['id']==name,'actual observation role')
            if kind=='case':
                spec=value['specification'];need(sha(json.dumps(spec,sort_keys=True,separators=(',',':')).encode())==value['frozen_spec_sha256'],
                    'complete frozen case specification');cases.append(value)
            else:controls.append(value)
    need(sum(row['forward']['succeeded'] for row in cases)==1150
         and sum(not row['forward']['succeeded'] for row in cases)==66
         and all(row['autograd']['succeeded'] for row in cases if row['forward']['succeeded']),
         'all1150 actual public successes and66 actual parameter refusals')
    watched={directory/name:raw for name,raw in files.items()}
    for path in (directory/'manifest.json',directory.parent/'result.json',readback):watched[path]=read(path)
    return cases,controls,report,watched

def blob(directory,record):
    need(set(record)=={'path','bytes','sha256'} and record['path']=='blobs/'+record['sha256']+'.bin',
         'complete immutable actual Tensor byte role')
    raw=read(directory/record['path'],record['sha256']);need(len(raw)==record['bytes'],'complete actual Tensor extent');return raw
def words(values):return struct.pack('<%dI'%len(values),*values)

def output_check(handle,expected,parents,native,ctx,reference):
    wire,prod,Memory=(ctx[k] for k in ('wire','prod','Memory'))
    need(expected['dtype']=='torch.float32' and expected['device']=='cpu','actual F32 CPU output')
    meta=prod.meta(wire,native,handle);physical,node=prod.physical(native,Memory,handle,meta)
    count=expected['numel'];logical=native.run([(98,handle,0,count)])[0]
    need(meta['rank']==len(expected['shape']) and meta['shape'][:meta['rank']]==expected['shape']
         and meta['strides'][:meta['rank']]==expected['strides'] and meta['numel']==count
         and meta['storage_offset']==expected['storage_offset']==0
         and meta['storage_bytes']==expected['storage_bytes']
         and meta['requires_grad']==int(expected['requires_grad']) and meta['version']==expected['version']==0
         and node[72]==0,'complete actual fresh Shrink F32 output metadata')
    need(meta['storage_id'] not in {p['storage_id'] for p in parents}
         and meta['version_id'] not in {p['version_id'] for p in parents},'fresh independent output storage and version')
    need(logical['value']==count and logical['payload']==blob(reference,expected['logical'])
         and physical==blob(reference,expected['physical']),'bit-exact actual Torch output storage and logical words')
    return meta,physical,logical['payload']

def leaf_check(handle,expected,native,ctx,reference):
    wire,prod,Memory=(ctx[k] for k in ('wire','prod','Memory'))
    meta=prod.meta(wire,native,handle);physical,node=prod.physical(native,Memory,handle,meta)
    need(meta['rank']==len(expected['shape']) and meta['shape'][:meta['rank']]==expected['shape']
         and meta['strides'][:meta['rank']]==expected['strides']
         and meta['numel']==expected['numel'] and meta['requires_grad']==int(expected['requires_grad'])
         and meta['version']==expected['version'] and meta['storage_offset']==4*expected['storage_offset']
         and meta['storage_bytes']==expected['storage_bytes'] and node[72]==0
         and physical==blob(reference,expected['physical']),'complete source bytes, geometry and version retained')
    return meta

def gradient_check(handle,expected,native,ctx,reference):
    need(expected is not None,'actual reference leaf gradient exists')
    got=native.run([(11,handle)])[0]
    need(got['value']==expected['numel'] and got['payload']==blob(reference,expected['physical'])
         and got['payload']==blob(reference,expected['logical']),'bit-exact complete leaf gradient including every storage hole')
    return got['payload']

def run_case(row,native,ctx,reference,output):
    wire,prod,life,Memory,old=(ctx[k] for k in ('wire','prod','life','Memory','old'))
    spec=row['specification'];active=dict(id=row['id'],family=spec['family'],native={});dump(output/'current-case.json',active)
    baseline=life.counts(native.owner(),Memory)
    shape=tuple(spec['shape']);raw=words(spec['storage_words'])
    leaf_shape=(len(spec['storage_words']),) if spec['input_is_view'] else shape
    leaf=prod.create(wire,native,0,leaf_shape,raw,1);leaf_meta=leaf_check(leaf,row['leaf_before'],native,ctx,reference)
    value=native.run([old.view_packet(wire,leaf,shape,tuple(spec['strides']),spec['storage_offset'])])[0]['value'] if spec['input_is_view'] else leaf
    value_meta=leaf_check(value,row['input'],native,ctx,reference);before=native.owner()
    status,records=wire.parse(native.exchange(wire.packet([(3,65546+spec['kind'],value,spec['lambda_binary64_word'])])))
    active['native']['forward_status']=status;counts=dict(forwards=0,backwards=0,parameter_refusals=0,version_refusals=0)
    if not row['forward']['succeeded']:
        need(status==1 and records==[] and native.owner()==before,'actual rejected lambda has complete physical rollback')
        counts['parameter_refusals']=1;gradient=None;out_meta=None;physical=logical=None
    else:
        need(status==0 and len(records)==1 and records[0]['opcode']==3,'actual public Shrink forward success')
        y=records[0]['value'];out_meta,physical,logical=output_check(y,row['forward']['output'],[leaf_meta,value_meta],native,ctx,reference)
        counts['forwards']=1
        seed_raw=words(spec['seed_storage_words']);seed_root=prod.create(wire,native,0,(len(spec['seed_storage_words']),),seed_raw,0)
        seed=native.run([old.view_packet(wire,seed_root,tuple(spec['seed_shape']),tuple(spec['seed_strides']),spec['seed_storage_offset'])])[0]['value']
        leaf_check(seed,row['seed'],native,ctx,reference)
        need(native.run([(29,y,seed)])[0]['value']==1,'actual native first-order backward')
        gradient=gradient_check(leaf,row['observed_leaf_gradient'],native,ctx,reference);counts['backwards']=1
        releases=native.run([(41,h) for h in (seed,seed_root,y)])
        need(all(r['value']==1 for r in releases),'all output and seed handles released')
    need(leaf_check(leaf,row['leaf_after'],native,ctx,reference)==leaf_meta,'same leaf identity after forward and backward')
    handles=[value,leaf] if spec['input_is_view'] else [leaf]
    need(all(r['value']==1 for r in native.run([(41,h) for h in handles])),'all input and view releases succeed')
    terminal=life.counts(native.owner(),Memory);life.assert_results(baseline,terminal,0)
    active['native'].update(output_meta=out_meta,output_physical_sha256=None if physical is None else sha(physical),
        output_logical_sha256=None if logical is None else sha(logical),leaf_gradient_sha256=None if gradient is None else sha(gradient),cleanup=terminal)
    dump(output/'current-case.json',active)
    return active,counts

def run_control(row,native,ctx,reference,output):
    wire,prod,life,Memory=(ctx[k] for k in ('wire','prod','life','Memory'))
    spec=row['specification'];active=dict(id=row['id'],role=spec['role'],native={});dump(output/'current-case.json',active)
    baseline=life.counts(native.owner(),Memory);n=len(spec['storage_words'])
    leaf=prod.create(wire,native,0,(n,),words(spec['storage_words']),1)
    leaf_meta=leaf_check(leaf,row['leaf_initial'],native,ctx,reference)
    seed=prod.create(wire,native,0,(n,),words(spec['seed_words']),0)
    y=native.run([(3,65546+spec['kind'],leaf,spec['lambda_words'][0])])[0]['value']
    y_meta,_,_=output_check(y,row['forward'][0]['output'],[leaf_meta],native,ctx,reference)
    counts=dict(forwards=1,backwards=0,parameter_refusals=0,version_refusals=0);handles=[seed,y];gradients=[]
    if spec['role']=='saved-version-refusal':
        need(native.run([(95,leaf,0x3f800000)])[0]['opcode']==95,'actual successful saved leaf mutation command')
        leaf_check(leaf,row['leaf_after_actual_add_one'],native,ctx,reference)
        before=native.owner();status,records=wire.parse(native.exchange(wire.packet([(29,y,seed)])))
        need(status==6 and records==[] and native.owner()==before,'saved-version error preserves complete physical owner')
        need(row['backward'][0]['succeeded'] is False and row['observed_leaf_gradient'] is None,'same real Torch saved-version refusal')
        counts['version_refusals']=1
    elif spec['role']=='retained-graph-twice':
        need(len(row['backward'])==2 and row['backward'][0]['retain_graph'] is True,'original two retained backward calls')
        for call in row['backward']:
            need(call['succeeded'] is True and native.run([(29,y,seed)])[0]['value']==1,'actual retained backward succeeds')
            gradients.append(sha(gradient_check(leaf,call['leaf_gradient_after'],native,ctx,reference)));counts['backwards']+=1
    else:
        need(spec['role']=='branches-with-different-lambda','fixed third AD control')
        second=native.run([(3,65546+spec['kind'],leaf,spec['lambda_words'][1])])[0]['value']
        second_meta,_,_=output_check(second,row['forward'][1]['output'],[leaf_meta,y_meta],native,ctx,reference)
        joined=native.run([(2,1,y,second)])[0]['value']
        output_check(joined,row['actual_torch_add_result'],[leaf_meta,y_meta,second_meta],native,ctx,reference)
        need(native.run([(29,joined,seed)])[0]['value']==1,'independent lambda branches backward succeeds')
        gradients.append(sha(gradient_check(leaf,row['observed_leaf_gradient'],native,ctx,reference)))
        handles=[joined,second,*handles];counts['forwards']+=1;counts['backwards']+=1
    leaf_check(leaf,row['leaf_final'],native,ctx,reference)
    need(all(r['value']==1 for r in native.run([(41,h) for h in [*handles,leaf]])),'all AD control handles released')
    terminal=life.counts(native.owner(),Memory);life.assert_results(baseline,terminal,0)
    active['native']=dict(gradient_sha256=gradients,cleanup=terminal,version_refusal=counts['version_refusals']==1)
    dump(output/'current-case.json',active);return active,counts

def verify_build(common,directory):
    built,_=common.admit_build(REPOSITORY,directory)
    source=read(directory/'runtime.hepta',SOURCE);image=read(directory/'heptatorch',NATIVE)
    need(built['status']=='PASS_NATIVE_BUILD_ONLY' and built['functions']==978 and built['units_planned']==21
         and built['source_sha256']==SOURCE and built['native_sha256']==NATIVE and not built['objects_reused'],
         'complete original Shrink978 native cold build')
    for unit in built['units']:
        read(directory/(unit['name']+'.hepta'),unit['source_sha256'])
        need(len(read(directory/(unit['name']+'.o'),unit['object_sha256']))==unit['object_bytes'],'complete actual object')
    return built,source,image

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('build-first','build-second','parent-source','reference','reference-readback','output'):
        parser.add_argument('--'+name,type=lambda x:Path(x).absolute(),required=True)
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=False)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated unoptimized stdlib native observer')
    sys.addaudithook(forbid_torch)
    q,ctx=helpers();common=load(REPOSITORY/'tools/current_runtime/unified_cpu/qualify.py','shrink_complete_build_admission',COMMON)
    project=load(COMPONENT/'project.py','shrink_complete_source_projection','36d38c101eac8598ac2573849a77dd5248c3e0721d02c04d0478df2566ee28c6')
    b1,source,image=verify_build(common,args.build_first);b2,source2,image2=verify_build(common,args.build_second)
    need(args.build_first!=args.build_second and source==source2 and image==image2 and b1['units']==b2['units'],
         'two distinct actual cold builds and all complete source/object/image bytes')
    proof=project.verify(read(args.parent_source,project.PREDECESSOR),source)
    need(proof['whole_source_inverse_verified'] and proof['unchanged_predecessor_functions']==967,'complete978-to972 source inverse')
    dump(args.output/'source-admission.json',proof)
    cases,controls,reference_report,reference_inputs=references(args.reference,args.reference_readback)
    watched=project.verify_inputs(REPOSITORY);watched.update(reference_inputs)
    for module in (q,common,*ctx['modules']):watched[Path(module.__file__).resolve()]=read(Path(module.__file__).resolve())
    watched[Path(__file__).resolve()]=read(Path(__file__).resolve())
    snapshot=args.output/'source-inputs';snapshot.mkdir();source_manifest=[]
    for path,raw in sorted(watched.items(),key=lambda x:str(x[0])):
        dest=snapshot/(sha(raw)+'.bin')
        if dest.exists():need(dest.read_bytes()==raw,'source digest collision')
        else:dest.write_bytes(raw)
        source_manifest.append(dict(path=str(path),bytes=len(raw),sha256=sha(raw),snapshot=str(dest.relative_to(args.output))))
    dump(args.output/'source-input-manifest.json',source_manifest)
    owners=q.Owners(args.output);Capture=q.capture_session_class(ctx['wire'])
    completed=[];control_results=[];processes=[];totals=dict(forwards=0,backwards=0,parameter_refusals=0,version_refusals=0)
    start=time.monotonic();native=None
    try:
        batches=[('matrix',first,min(first+BATCH,1216)) for first in range(0,1216,BATCH)]+[('controls',0,6)]
        for group,(role,first,last) in enumerate(batches):
            directory=args.output/('native-%03d'%group);native=Capture(args.build_first/'heptatorch',directory,owners)
            ctx['count'].initialize(ctx['prod'],ctx['wire'],native,ctx['Memory'],ctx['life'])
            rows=cases if role=='matrix' else controls
            for index in range(first,last):
                row=rows[index];native.phase=row['id']
                result,counts=(run_case if role=='matrix' else run_control)(row,native,ctx,args.reference,args.output)
                (completed if role=='matrix' else control_results).append(result)
                for key in totals:totals[key]+=counts[key]
            native.phase='terminal-public-audit';need(native.run([(53,)])[0]['value']==1,'actual final public owner audit')
            native.finish();need(native.exit_code==0 and native.input is native.output is native.stderr is None,
                'actual native successful terminal and complete streams')
            process=dict(path=directory.name,pid=native.pid,frames=native.frames,role=role,first=first,count=last-first,
                native_sha256=NATIVE,source_sha256=SOURCE)
            for name,key in [('requests.frames.bin','requests'),('responses.frames.bin','responses'),('owner-events.jsonl','owner_events'),('transport.json','transport'),('native-terminal.json','terminal')]:
                raw=read(directory/name);process[key+'_sha256']=sha(raw);process[key+'_bytes']=len(raw)
            processes.append(process);native=None
            dump(args.output/'native-processes.json',processes);dump(args.output/'partial-cases.json',completed);dump(args.output/'partial-controls.json',control_results)
            dump(args.output/'progress.json',dict(completed=len(completed),controls=len(control_results),declared=1216,seconds=time.monotonic()-start))
            print(json.dumps(dict(completed=len(completed),controls=len(control_results),native_processes=len(processes))),flush=True)
        need(len(completed)==1216 and len(control_results)==6 and len(processes)==39
             and len({p['pid'] for p in processes})==39,'entire1216+6 actual native matrix and39 distinct children')
        need(totals==dict(forwards=1158,backwards=1156,parameter_refusals=66,version_refusals=2),
             'exact actual public activation/autograd/control denominators')
        need(all(read(path)==raw for path,raw in watched.items()),'all bound source and complete reference entities unchanged')
        need(not any(k=='torch' or k.startswith('torch.') for k in sys.modules),'Torch was not imported by native gate')
        dump(args.output/'cases.json',completed);dump(args.output/'controls.json',control_results)
        manifest=dict(schema='heptatorch.physical-owner-captures.v1',files=owners.records,count=len(owners.records),
            raw_bytes=sum(x['bytes'] for x in owners.records.values()),compressed_bytes=sum(x['compressed_bytes'] for x in owners.records.values()))
        dump(args.output/'owner-manifest.json',manifest)
        report=dict(schema='heptatorch.shrink-captured1216-native-physical.v1',status='PASS1216_AND6_NATIVE_PUBLIC_FORWARD_AUTOGRAD_WITH_COMPLETE_CAPTURES',
            cases=1216,controls=6,**totals,functions=978,objects=21,source_sha256=SOURCE,native_sha256=NATIVE,
            actual_cold_builds=2,build_first_sha256=sha(read(args.build_first/'build.json')),build_second_sha256=sha(read(args.build_second/'build.json')),
            all21_objects_read_and_equal=True,native_frames=sum(p['frames'] for p in processes),native_processes=39,
            all_native_exit_zero_and_both_EOF=True,owner_files=manifest['count'],owner_raw_bytes=manifest['raw_bytes'],
            owner_compressed_bytes=manifest['compressed_bytes'],source_inputs=len(source_manifest),
            source_input_manifest_sha256=sha(read(args.output/'source-input-manifest.json')),
            native_processes_sha256=sha(read(args.output/'native-processes.json')),owner_manifest_sha256=sha(read(args.output/'owner-manifest.json')),
            cases_sha256=sha(read(args.output/'cases.json')),controls_sha256=sha(read(args.output/'controls.json')),
            reference_report_sha256=REFERENCE_REPORT,reference_manifest_sha256=REFERENCE_MANIFEST,reference_physical_readback_sha256=REFERENCE_READBACK,
            native_executed=True,Torch_executed_by_this_gate=False,physical_owner_snapshots_saved=True,
            independent_physical_replay_completed=False,separate_direct_ATen_backward_API_qualified=False,
            original_Hard67_assertions_or38_controls_claimed=False,wider_Shrink_geometry_dtype_or_resource_scope_claimed=False,
            full_pytorch_rewrite_complete=False,seconds=time.monotonic()-start)
        dump(args.output/'report.json',report);print(json.dumps(report,sort_keys=True),flush=True)
    except BaseException:
        dump(args.output/'partial-cases.json',completed);dump(args.output/'partial-controls.json',control_results)
        dump(args.output/'failure.json',dict(status='FAIL',cases=len(completed),controls=len(control_results),traceback=traceback.format_exc(),
            numerical_scope_not_falsely_qualified=True));raise
    finally:
        if native is not None and native.poll() is None:native.finish()

if __name__=='__main__':main()
