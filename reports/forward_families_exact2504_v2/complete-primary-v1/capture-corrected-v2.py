#!/usr/bin/env python3
"""Capture and restore complete original records of five exact2504 families."""
import argparse,base64,gzip,hashlib,json,stat,sys,zlib
from pathlib import Path,PurePosixPath
SOURCE='f552260a09c83d650f238cba820913db1219b0fab50f2fb6c847922e9e1d370b'
IMAGE='f89333f1401a157f4fba33255eae9202096dcddce50376d26705be0f108ec386'
BASES={v:'/data/heptatorch-26f138-forward-families-exact2504-'+v for v in ('v1','v2')}
SPATIAL='/data/heptatorch-26f138-spatial-forward-complete-replay-v3'
FAMILIES={
 'forward_nograd':(462,465,'9d373bba4d8118f5f71581769c61c8e07e873398c33c0c6a49be609a79c4b784'),
 'join_forward':(414,416,'40db86bd4e39a17b7b0d1bb5fff203e7de1bc4813d462adac543b276534905bd'),
 'spatial_forward':(344,347,'64be7b4788f8e3c92b6466002df86c0c5ea84ffd002cca5d339ab2f591ae5a3f'),
 'indexed_f32':(331,334,'84967019c0b27b5444a31613875aaf8590f0b9cb0f1280e8d3e4b6a865b04b01'),
 'typed_index_select':(866,869,'a291ae36b8e20566bffa2795a9667211ba5dd5d734a7d402a5c36cae8c4c369e')}
def need(value,message):
    if not value:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def unique(pairs):
    out={}
    for key,value in pairs:need(key not in out,'unique JSON keys');out[key]=value
    return out
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def whole(path):
    path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'unique ordinary complete original')
    raw=path.read_bytes();b=path.lstat();fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(fields(a)==fields(b) and len(raw)==a.st_size,'stable complete original input')
    return raw,stat.S_IMODE(a.st_mode)
def process(raw,prefix,exit_code,expected=None):
    receipt=parse(raw[prefix+'/process.json'])
    need(receipt==parse(raw[prefix+'/runner.json']) and (expected is None or receipt==expected),'entire original process receipt')
    need(receipt['started'] is True and receipt['exit_code']==exit_code and receipt['stdout_EOF'] is True
         and receipt['stderr_EOF'] is True and receipt['forced_cleanup'] is False and not receipt.get('timed_out')
         and not receipt.get('execution_error') and not receipt.get('error') and not receipt['cleanup_errors']
         and not receipt['running_descendants_after_cleanup'] and not receipt['terminated_process_groups'],'clean actual process terminal state')
    for channel in ('stdout','stderr'):
        need(identity(raw[prefix+'/runner.'+channel])==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),'whole actual process stream')
    need(raw[prefix+'/runner.stderr']==b'','whole empty original stderr');return receipt
def reference(raw,prefix,base,family):
    count,_,case_sha=FAMILIES[family];r=parse(raw[prefix+'/native/reference/report.json'])
    need(r['status']=='OBSERVED_'+family.upper() and r['cases']==r['expected_cases']==len(r['rows'])==count
         and r['case_sha256']==case_sha and r['failures']==[] and r['Torch_executed'] is True
         and r['native_executed'] is False and r['compiler_executed'] is False
         and r['inputs_unchanged'] is True and r['rng_unchanged'] is True and r['production_oracle_qualified'] is True,
         'entire independently executed fixed actual reference')
    checks=r['oracle_provenance']['checks'];need(len(checks)==11 and all(x is True for x in checks.values()),'all eleven actual provenance checks')
    p=prefix+'/native/reference-execution';receipt=process(raw,p,0);intent=parse(raw[p+'/reference-intent.json'])
    need(intent['argv']==receipt['argv']==r['actual_process']['argv'] and receipt['pid']==r['actual_process']['pid']
         and intent['python']==r['actual_process']['python'] and intent['cwd']==base+'/repository'
         and intent['timeout_seconds']==receipt['timeout_seconds']==300,'whole actual reference intent/PID/argv binding')
    for filename,field in [('supervisor-python.bin','python'),('supervisor-script.py','script')]:
        need(identity(raw[p+'/'+filename])=={k:intent['supervisor'][field][k] for k in ('bytes','sha256')},'complete actual supervisor entity')
    need(raw[p+'/supervisor-python.bin'][:4]==b'\x7fELF','complete actual supervisor ELF')
    need(raw[prefix+'/native/complete-private-installation-before.json']==raw[prefix+'/native/complete-private-installation-after.json'],'whole private installation unchanged')
    return r
def verify(raw):
    summary={};failures={};aggregate=dict(cases=0,native_sessions=0,frames=0,owner_snapshots=0,assertions=0,
        mapping_snapshots=0,complete_files_read=0,complete_Owner_archives=0,complete_Owner_logical_bytes=0)
    for version,base in BASES.items():
        before=raw[version+'/preflight/complete-build-before.json'];built=parse(before)
        need(built['source_sha256']==SOURCE and built['native_sha256']==IMAGE,'same completely admitted paired2504 image')
        for family,(count,sessions,case_sha) in FAMILIES.items():
            prefix=version+'/preflight/'+family+'/execution-v1';suite=parse(raw[prefix+'/report.json']);native=parse(raw[prefix+'/native/report.json'])
            reference(raw,prefix,base,family)
            need(suite['family']==family and suite['cases']==count and suite['native_sessions']==sessions
                 and suite['original_results_reclassified'] is False and suite['full_pytorch_rewrite_complete'] is False,'fixed suite and original scope')
            need(native['cases']==native['expected_cases']==count and native['case_sha256']==case_sha
                 and suite['source_sha256']==native['source_sha256']==SOURCE and suite['native_sha256']==native['native_sha256']==IMAGE
                 and suite['all_inputs_unchanged'] is True,'complete original identity and unchanged suite inputs')
            stages={s['stage']:s['receipt'] for s in suite['stages']}
            if version=='v1':
                need(suite['status']=='FAIL' and suite['numerical_qualification'] is False
                     and suite['error']['message']=='whole original family executed'
                     and native['status']=='FAIL' and native['error']['type']=='KeyError' and native['error']['message']=="'allow_unverified_local'"
                     and native['native_executed'] is False and native['frames']==0 and native['results']==[] and 'all_inputs_unchanged' not in native
                     and set(stages)=={'native'},'preserve v1 custody failure before all native frames')
                process(raw,prefix+'/processes/native',1,stages['native'])
                failures[family]=dict(status=suite['status'],native_error=native['error'],native_frames=0,
                    actual_reference_cases=count,native_full_input_recheck_recorded=False,actual_reference=identity(raw[prefix+'/native/reference/report.json']))
                continue
            need(set(stages)=={'native','independent-pure'},'complete native and replay stages');process(raw,prefix+'/processes/native',0,stages['native'])
            original_pure=parse(raw[prefix+'/pure/report.json'])
            if family=='spatial_forward':
                need(suite['status']=='FAIL' and suite['numerical_qualification'] is False
                     and suite['error']['message']=='complete original independent physical replay'
                     and original_pure['status']=='FAIL' and original_pure['error']=="KeyError('reference_custody')",'original spatial v2 failures remain failures')
                process(raw,prefix+'/processes/independent-pure',1,stages['independent-pure'])
                pure=parse(raw['spatial-replay-v3/pure/report.json']);process(raw,'spatial-replay-v3/process',0);correction=pure['source_correction']
                need(correction['original_pure_report']==identity(raw[prefix+'/pure/report.json']) and correction['original_suite_report']==identity(raw[prefix+'/report.json'])
                     and correction['complete_original_inverse'] is True and correction['original_failure_reclassified'] is False
                     and correction['actual_reference_parent_changed'] is False,'separate correction bound to complete original failures')
                need(pure['complete_build_after']==built and pure['independently_recomputed_reference_custody']['original_eleven_checks_recomputed_from_raw_inputs'] is True,
                     'whole build-after and independently recomputed reference custody')
            else:
                pure=original_pure
                need(suite['status']=='PASS_COMPLETE_FAMILY_AND_INDEPENDENT_REPLAY' and suite['numerical_qualification'] is True
                     and suite['complete_current_build_unchanged'] is True and suite['native_report']==identity(raw[prefix+'/native/report.json'])
                     and suite['pure_report']==identity(raw[prefix+'/pure/report.json']) and raw[prefix+'/complete-build-after.json']==before,'complete successful suite and build-after')
                process(raw,prefix+'/processes/independent-pure',0,stages['independent-pure'])
            need(native['status']=='PASS' and native['failures']==[] and len(native['results'])==sessions
                 and native['native_executed'] is True and native['Torch_executed'] is True and native['compiler_executed'] is False
                 and native['host_expected_values_computed'] is False and native['original_reference_modified'] is False and native['all_inputs_unchanged'] is True
                 and native['allow_unverified_local'] is False and native['production_oracle_qualified'] is True
                 and native['full_installation_provenance_verified'] is True and native['reference_sha256']==identity(raw[prefix+'/native/reference/report.json'])['sha256'],
                 'entire actual native population and strict actual reference')
            need(pure['status']=='PASS_COMPLETE_FAMILY_AND_PHYSICAL_REPLAY' and pure['numerical_qualification'] is True
                 and pure['native_executed'] is False and pure['Torch_executed'] is False and pure['process_launch_attempts']==[]
                 and pure['original_status']=='PASS' and pure['original_failures']==[] and pure['source_sha256']==SOURCE and pure['native_sha256']==IMAGE
                 and pure['all_inputs_unchanged'] is True and pure['unexecuted_controls_inferred'] is False
                 and pure['original_report']==identity(raw[prefix+'/native/report.json']),'entire successful independent raw replay')
            qualifier=parse(raw[prefix+'/native/physical-qualification.json'])
            need(qualifier==pure['original_qualifier'] and pure['original_qualifier_rejection'] is None and qualifier['cases']==count
                 and qualifier['physical_replay'] is True and qualifier['native_executed_by_qualifier'] is False and qualifier['Torch_executed_by_qualifier'] is False,
                 'entire original mathematical and physical qualifier')
            need(len(pure['complete_outcomes'])==sessions and pure['cases']==count and pure['native_sessions']==sessions,'all numerical/control/resource sessions')
            totals=dict(frames=0,owner_reads=0,checks=0,mapping_reads=0)
            for native_row,replay_row in zip(native['results'],pure['complete_outcomes']):
                need(native_row['status']==replay_row['original_status']=='PASS' and native_row['name']==replay_row['name']
                     and native_row['checks']==replay_row['checks'] and replay_row['reproduced_error'] is None
                     and 'error' not in native_row and 'finish_error' not in native_row,'every original successful session')
                for key in totals:totals[key]+=native_row['checks'] if key=='checks' else native_row['finish'][key]
            need(totals==native['totals'] and all(totals[k]==native[k] for k in totals),'whole native census reconstructed')
            counts={k:pure[k] for k in aggregate}
            need((totals['frames'],totals['owner_reads'],totals['checks'],totals['mapping_reads'])==tuple(counts[k] for k in ('frames','owner_snapshots','assertions','mapping_snapshots')),
                 'whole independent replay census')
            need(len(pure['complete_file_inventory'])==counts['complete_files_read'] and sum(x['bytes'] for x in pure['complete_file_inventory'].values())==pure['complete_file_bytes']
                 and len(pure['complete_Owner_inventory'])==counts['complete_Owner_archives']
                 and sum(x['bytes'] for x in pure['complete_Owner_inventory'])==counts['complete_Owner_logical_bytes'],'entire original recorded raw-file and Owner inventories')
            if family!='spatial_forward':need(counts==suite['counts'],'whole original suite count agreement')
            for key,value in counts.items():aggregate[key]+=value
            summary[family]=dict(status='PASS_ORIGINAL_NATIVE_AND_COMPLETE_INDEPENDENT_REPLAY',counts=counts,original_suite_status=suite['status'],
                pure_report_version='v3' if family=='spatial_forward' else 'v2',original_native_report=identity(raw[prefix+'/native/report.json']),
                actual_reference_report=identity(raw[prefix+'/native/reference/report.json']))
    need(aggregate['cases']==2417 and aggregate['native_sessions']==2431,'whole original five-family population')
    return dict(families=summary,aggregate=aggregate,v1_original_failures=failures,original_spatial_v2_failure_retained=True,
        all_original_failures_reclassified=False,complete_raw_owner_files_embedded=False,full_pytorch_rewrite_complete=False)

def capture(output):
    paths={}
    for version,base in BASES.items():
        root=Path(base)
        def add(rel):paths[version+'/'+rel]=root/rel
        add('preflight/complete-build-before.json')
        for family in FAMILIES:
            prefix='preflight/'+family;ex=prefix+'/execution-v1'
            for name in ('source-preflight.json','admission-config.json'):add(prefix+'/'+name)
            for name in ('report.json','native/report.json','native/reference/report.json','native/complete-private-installation-before.json','native/complete-private-installation-after.json'):add(ex+'/'+name)
            config=parse((root/prefix/'admission-config.json').read_bytes())
            for pin in config['executed_derivations'].values():add(Path(pin['path']).relative_to(root).as_posix())
            labels=['native']
            if version=='v2':
                labels.append('independent-pure')
                for name in ('pure/report.json','native/physical-qualification.json'):add(ex+'/'+name)
                if family!='spatial_forward':add(ex+'/complete-build-after.json')
            for label in labels:
                for name in ('request.json','process.json','runner.json','runner.stdout','runner.stderr'):add(ex+'/processes/'+label+'/'+name)
            for name in ('reference-intent.json','process.json','runner.json','runner.stdout','runner.stderr','supervisor-python.bin','supervisor-script.py'):add(ex+'/native/reference-execution/'+name)
    for name in ('pure/report.json','process/request.json','process/process.json','process/runner.json','process/runner.stdout','process/runner.stderr',
                 'source/read.py','source/basis-read.py','source/source-inverse.json','source/README.md'):paths['spatial-replay-v3/'+name]=Path(SPATIAL)/name
    originals={};files={};objects={}
    for rel,path in sorted(paths.items()):
        raw,mode=whole(path);pin=identity(raw);originals[rel]=raw;files[rel]=dict(**pin,mode=mode,original_path=str(path))
        if pin['sha256'] not in objects:
            try:payload=raw.decode('utf-8');encoding='utf8'
            except UnicodeDecodeError:payload=base64.b64encode(raw).decode();encoding='base64'
            objects[pin['sha256']]=dict(**pin,encoding=encoding,payload=payload)
    qualification=verify(originals)
    need(all(whole(paths[rel])==(raw,files[rel]['mode']) for rel,raw in originals.items()),'all whole originals unchanged after capture')
    decoded=encoded(dict(schema='heptatorch.forward-families2504.complete-primary-originals.v1',files=files,objects=objects))
    compressed=gzip.compress(decoded,compresslevel=9,mtime=0);transport=base64.b64encode(compressed)+b'\n'
    need(gzip.decompress(base64.b64decode(transport[:-1],validate=True))==decoded,'complete lossless primary-original transport')
    index=dict(schema='heptatorch.forward-families2504.complete-primary-index.v1',status='PASS_COMPLETE_FIVE_FAMILY_ORIGINAL_RECORD_JOINS',
        source_sha256=SOURCE,native_sha256=IMAGE,qualification=qualification,files=files,
        original_files=len(files),original_bytes=sum(v['bytes'] for v in files.values()),unique_objects=len(objects),
        unique_bytes=sum(v['bytes'] for v in objects.values()),transport=identity(transport),compressed=identity(compressed),decoded=identity(decoded),
        scope='Complete listed primary original reports, inputs/proofs, receipts and streams are embedded. The per-case raw packet/Owner files and actual installed wheel members remain at their original bound paths and are not embedded.')
    output.mkdir(parents=True,exist_ok=False)
    (output/'complete-originals.json.gz.base64').write_bytes(transport);(output/'qualification-index.json').write_bytes(encoded(index))
    return index
def restore(archive,index_path,output):
    index=parse(index_path.read_bytes());transport=archive.read_bytes()
    need(identity(transport)==index['transport'] and transport.endswith(b'\n') and transport.count(b'\n')==1,'whole canonical transport')
    compressed=base64.b64decode(transport[:-1],validate=True);need(identity(compressed)==index['compressed'],'whole compressed identity')
    decoder=zlib.decompressobj(31);decoded=decoder.decompress(compressed,index['decoded']['bytes']+1)
    need(identity(decoded)==index['decoded'] and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and decoder.flush()==b'',
         'whole gzip CRC/EOF and exact decoded identity')
    value=parse(decoded);need(value['schema']=='heptatorch.forward-families2504.complete-primary-originals.v1' and value['files']==index['files'],'complete original-file metadata')
    objects={}
    for sha,row in value['objects'].items():
        need(row['encoding'] in ('utf8','base64'),'explicit original encoding')
        raw=row['payload'].encode() if row['encoding']=='utf8' else base64.b64decode(row['payload'],validate=True)
        need(identity(raw)==dict(bytes=row['bytes'],sha256=sha)=={k:row[k] for k in ('bytes','sha256')},'whole original object');objects[sha]=raw
    originals={}
    for rel,pin in value['files'].items():
        p=PurePosixPath(rel);need(not p.is_absolute() and p.as_posix()==rel and all(x not in ('','.','..') for x in p.parts),'bounded original restore path')
        raw=objects[pin['sha256']];need(identity(raw)=={k:pin[k] for k in ('bytes','sha256')},'whole original extent/hash');originals[rel]=raw
    need(set(objects)=={v['sha256'] for v in value['files'].values()},'all and only referenced original objects')
    qualification=verify(originals);need(qualification==index['qualification'],'complete original joins independently reconstructed')
    output.mkdir(parents=True,exist_ok=False)
    for rel,raw in originals.items():
        p=output/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);p.chmod(value['files'][rel]['mode'])
    need(all(whole(output/rel)==(raw,value['files'][rel]['mode']) for rel,raw in originals.items()),'all restored bytes and modes reread')
    result=dict(status='PASS_COMPLETE_FIVE_FAMILY_PRIMARY_ORIGINAL_RESTORATION',original_files=len(originals),original_bytes=sum(len(v) for v in originals.values()),
        qualification=qualification,native_executed=False,Torch_executed=False,raw_owner_replay_executed=False,transport=index['transport'],decoded=index['decoded'])
    (output/'restore-verification.json').write_bytes(encoded(result));return result
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);p.add_argument('--capture',action='store_true')
    p.add_argument('--archive',type=Path);p.add_argument('--index',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated whole original reader')
    if a.capture:need(a.archive is None and a.index is None,'one explicit capture mode');result=capture(a.output)
    else:need(a.archive is not None and a.index is not None,'whole explicit restore inputs');result=restore(a.archive,a.index,a.output)
    print(json.dumps(dict(status=result['status'],original_files=result['original_files'],original_bytes=result['original_bytes'],aggregate=result['qualification']['aggregate'])),flush=True)
if __name__=='__main__':main()
