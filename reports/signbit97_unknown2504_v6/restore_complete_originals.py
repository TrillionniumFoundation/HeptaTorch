#!/usr/bin/env python3
"""Capture or restore complete signbit97 originals, retaining both protocol outcomes."""
import argparse,base64,gzip,hashlib,json,stat,sys,zlib
from pathlib import Path,PurePosixPath
SOURCE='f552260a09c83d650f238cba820913db1219b0fab50f2fb6c847922e9e1d370b'
IMAGE='f89333f1401a157f4fba33255eae9202096dcddce50376d26705be0f108ec386'
BASE='/data/heptatorch-26f138-signbit97-unknown2504-v6'
VARIANTS=('original-opcodes','u64max-successor')
PINS={
 'original-opcodes':{
  'report.json':(269082,'4dcd28eae1ec58735db62424d37147b3b71d6548d92e395fc9c50f8c71299e3f'),
  'native/report.json':(3922443,'8137ce91a969b41c428b4572222c2c0399087fc3aa24e73766b06ec67945d5f0'),
  'pure/report.json':(4594379,'7c894bb14587d5bca2f463868f530763dd100bd965fc48eb664fa0dbce398409'),
  'native/reference/report.json':(246286,'d980c6dd25976bea4bc1f01d3cd46c8495cd36b2b47d9cd0f0ec93552e6c20f6')},
 'u64max-successor':{
  'report.json':(270333,'0bd92fea4b4cece6d3768355f9dd0d08dd72c214c3456e1b882e688052b5c078'),
  'native/report.json':(3921558,'81d6b8e722025e2d21b9624b683dbb38d31e3417cddbdb0f4f4f294769f7d54c'),
  'pure/report.json':(4597904,'00cd9a72d91318e90c10f22ecc6eb82c7f0326627f36fdaa5019cc817b1bb3d3'),
  'native/reference/report.json':(246286,'e5d43055e7be7a99599585eb885f7b3446c030a3bc28236d63326a98faec2f23')}}
def need(value,reason):
    if not value:raise ValueError(reason)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def unique(pairs):
    result={}
    for key,value in pairs:need(key not in result,'unique JSON keys');result[key]=value
    return result
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def whole(path):
    p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'unique ordinary whole original')
    raw=p.read_bytes();b=p.lstat();fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(fields(a)==fields(b) and len(raw)==a.st_size,'stable full original read');return raw,stat.S_IMODE(a.st_mode)
def process(raw,prefix,expected_exit,expected=None):
    receipt=parse(raw[prefix+'/process.json']);need(receipt==parse(raw[prefix+'/runner.json']),'entire process and runner agreement')
    need(expected is None or receipt==expected,'entire actual suite process binding')
    need(receipt['started'] is True and receipt['exit_code']==expected_exit and receipt['stdout_EOF'] is True
        and receipt['stderr_EOF'] is True and receipt['forced_cleanup'] is False and not receipt.get('timed_out')
        and not receipt.get('execution_error') and not receipt.get('error') and receipt['cleanup_errors']==[]
        and receipt['terminated_process_groups']==[] and receipt['running_descendants_after_cleanup']==[],
        'complete clean actual process terminal state')
    for channel in ('stdout','stderr'):
        need(identity(raw[prefix+'/runner.'+channel])==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),
            'whole process stream bytes and digest')
    need(raw[prefix+'/runner.stderr']==b'','whole empty actual stderr');return receipt
def verify(raw):
    summary={}
    initial=raw['preflight/complete-build-before.json'];build=parse(initial)
    need(build['source_sha256']==SOURCE and build['native_sha256']==IMAGE,'one exact paired2504 image')
    for variant in VARIANTS:
        root='preflight/'+variant;ex=root+'/execution-v1';success=variant=='u64max-successor'
        get=lambda rel:parse(raw[ex+'/'+rel])
        for rel,(size,sha) in PINS[variant].items():need(identity(raw[ex+'/'+rel])==dict(bytes=size,sha256=sha),'fixed entire original report')
        suite,native,pure,reference=map(get,('report.json','native/report.json','pure/report.json','native/reference/report.json'))
        need(suite['variant']==pure['variant']==variant and suite['cases']==native['cases']==native['expected_cases']==pure['cases']==97,
            'separate fixed whole original populations')
        need(suite['numerical_qualification'] is success and pure['numerical_qualification'] is success
            and suite['original_failures_reclassified'] is False and suite['original_failed_staging_reclassified'] is False
            and pure['original_failure_reclassified'] is False and suite['full_pytorch_rewrite_complete'] is False,'no original failure or global scope reclassification')
        need(suite['status']==('PASS_COMPLETE_SIGNBIT97_AND_INDEPENDENT_REPLAY' if success else 'OPEN_WITH_ORIGINAL_FAILURES_AND_COMPLETE_REPLAY')
            and pure['status']==('PASS_COMPLETE_SIGNBIT97_AND_PHYSICAL_REPLAY' if success else 'PASS_COMPLETE_PHYSICAL_REPLAY_WITH_ORIGINAL_FAILURES'),
            'retain both actual terminal outcomes')
        need(suite['native_report']==pure['report_identity']==identity(raw[ex+'/native/report.json'])
            and suite['pure_report']==identity(raw[ex+'/pure/report.json']),'entire original report joins')
        need(all(r['source_sha256']==SOURCE and r['native_sha256']==IMAGE for r in (suite,native,pure)),'same actually executed image')
        need(all(r['all_inputs_unchanged'] is True for r in (suite,native,pure))
            and suite['complete_current_build_unchanged'] is True and initial==raw[ex+'/complete-build-after.json'],'full source/build stability')
        need(raw[ex+'/native/complete-private-installation-before.json']==raw[ex+'/native/complete-private-installation-after.json'],
            'whole actual installation before/after equality')
        need(native['native_executed'] is True and native['Torch_executed'] is True and native['compiler_executed'] is False
            and native['host_expected_values_computed'] is False and native['original_reference_modified'] is False
            and native['local_observed_oracle'] is False and native['full_installation_provenance_verified'] is True,'actual native and strict Torch reference')
        need(pure['native_executed'] is False and pure['Torch_executed'] is False and pure['process_launch_attempts']==[]
            and pure['unexecuted_controls_inferred'] is False,'independent pure replay only')
        failures=[r['name'] for r in native['results'] if r['status']!='PASS']
        need(failures==([] if success else ['packet-controls'])==native['failures']==suite['native_failures']==pure['original_failures'],
            'same exact original failed control preserved')
        need(native['status']==suite['native_status']==pure['original_status']==('PASS' if success else 'FAIL'),'actual native status retained')
        need(len(native['results'])==len(pure['complete_outcomes'])==pure['native_sessions']==106,'all106 actual sessions')
        frames=owners=checks=mappings=0
        for row,outcome in zip(native['results'],pure['complete_outcomes']):
            need(row['name']==outcome['name'] and row['status']==outcome['original_status'] and row['checks']==outcome['checks'],
                'whole original session/outcome alignment')
            need('finish_error' not in row,'each original native child finished')
            if row['status']=='PASS':need(outcome['reproduced_error'] is None and 'error' not in row,'all successful original outcomes')
            else:need(outcome['reproduced_error']=={k:row['error'][k] for k in ('type','message')}
                ==dict(type='ValueError',message='unassigned opcode remains rejected'),'same original predicate failure')
            finish=row['finish'];frames+=finish['frames'];owners+=finish['owner_reads'];checks+=row['checks'];mappings+=finish['mapping_reads']
        counts={key:pure[key] for key in ('cases','native_sessions','frames','owner_snapshots','assertions','mapping_snapshots',
            'complete_files_read','complete_Owner_archives','complete_Owner_logical_bytes')}
        need(counts==suite['counts'] and (frames,owners,checks,mappings)==tuple(native[k] for k in ('frames','owner_reads','checks','mapping_reads'))
            ==tuple(pure[k] for k in ('frames','owner_snapshots','assertions','mapping_snapshots')),'all original counts reconstructed')
        need(len(pure['complete_file_inventory'])==pure['complete_files_read']
            and sum(x['bytes'] for x in pure['complete_file_inventory'].values())==pure['complete_file_bytes']
            and len(pure['complete_Owner_inventory'])==pure['complete_Owner_archives']
            and sum(x['bytes'] for x in pure['complete_Owner_inventory'])==pure['complete_Owner_logical_bytes'],'whole original recorded inventories')
        if success:
            qualifier=get('native/physical-qualification.json')
            need(qualifier==pure['original_qualifier'] and pure['original_qualifier_rejection'] is None
                and qualifier['cases']==97 and qualifier['physical_replay'] is True
                and qualifier['native_executed_by_qualifier'] is False and qualifier['Torch_executed_by_qualifier'] is False,'full original successful qualifier')
        else:need(pure['original_qualifier'] is None and pure['original_qualifier_rejection']==dict(type='ValueError',
            message='complete actual native observation identity and scope'),'unchanged original all-pass reader still rejects old failure')
        need(reference['status']=='OBSERVED_SIGNBIT' and reference['cases']==reference['expected_cases']==len(reference['rows'])==97
            and reference['case_sha256']==native['case_sha256'] and reference['failures']==[]
            and reference['full_installation_provenance_verified'] is True and reference['local_observed_oracle'] is False
            and reference['Torch_executed'] is True and reference['native_executed'] is False
            and identity(raw[ex+'/native/reference/report.json'])['sha256']==native['reference_sha256'],'whole actual97 reference binding')
        checks11=reference['oracle_provenance']['checks'];need(len(checks11)==11 and all(v is True for v in checks11.values()),'original11 reference checks')
        stages={r['stage']:r['receipt'] for r in suite['stages']};need(set(stages)=={'native','independent-pure'},'both actual suite stages')
        for label,exit_code in [('native',0 if success else 1),('independent-pure',0)]:
            prefix=ex+'/processes/'+label;receipt=process(raw,prefix,exit_code,stages[label]);request=parse(raw[prefix+'/request.json'])
            need(request['argv']==receipt['argv'] and request['cwd']==BASE+'/repository'
                and request['timeout_seconds']==receipt['timeout_seconds'],'whole suite process intent')
        prefix=ex+'/native/reference-execution';actual=process(raw,prefix,0);intent=parse(raw[prefix+'/reference-intent.json'])
        need(intent['argv']==actual['argv']==reference['actual_process']['argv'] and actual['pid']==reference['actual_process']['pid']
            and intent['python']==reference['actual_process']['python'] and intent['cwd']==BASE+'/repository'
            and intent['timeout_seconds']==actual['timeout_seconds']==300,'actual reference intent/process/PID joins')
        for name,key in [('supervisor-python.bin','python'),('supervisor-script.py','script')]:
            record=intent['supervisor'][key];need(identity(raw[prefix+'/'+name])=={k:record[k] for k in ('bytes','sha256')},'complete actual supervisor entity')
        need(raw[prefix+'/supervisor-python.bin'][:4]==b'\x7fELF','complete actual supervisor Python ELF')
        summary[variant]=dict(status=suite['status'],native_status=native['status'],failures=failures,counts=counts,
            original_all_pass_qualifier_passed=success,original_reference_sha256=native['reference_sha256'])
    return summary
def capture(output):
    root=Path(BASE);paths={'preflight/complete-build-before.json'}
    for variant in VARIANTS:
        p='preflight/'+variant;ex=p+'/execution-v1'
        paths.update(p+'/'+name for name in ('source-preflight.json','admission-config.json'))
        paths.update(ex+'/'+name for name in ('report.json','native/report.json','pure/report.json','native/reference/report.json',
            'complete-build-after.json','native/complete-private-installation-before.json','native/complete-private-installation-after.json'))
        if variant=='u64max-successor':paths.add(ex+'/native/physical-qualification.json')
        cfg=parse((root/p/'admission-config.json').read_bytes())
        for pin in cfg['executed_derivations'].values():paths.add(Path(pin['path']).relative_to(root).as_posix())
        for label in ('native','independent-pure'):
            paths.update(ex+'/processes/'+label+'/'+name for name in ('request.json','process.json','runner.json','runner.stdout','runner.stderr'))
        paths.update(ex+'/native/reference-execution/'+name for name in ('reference-intent.json','process.json','runner.json',
            'runner.stdout','runner.stderr','supervisor-python.bin','supervisor-script.py'))
    originals={};metadata={};objects={}
    for rel in sorted(paths):
        raw,mode=whole(root/rel);pin=identity(raw);originals[rel]=raw;metadata[rel]=dict(**pin,mode=mode)
        if pin['sha256'] not in objects:
            try:payload=raw.decode('utf-8');encoding='utf8'
            except UnicodeDecodeError:payload=base64.b64encode(raw).decode('ascii');encoding='base64'
            objects[pin['sha256']]=dict(**pin,encoding=encoding,payload=payload)
    summary=verify(originals)
    need(all(whole(root/rel)==(raw,metadata[rel]['mode']) for rel,raw in originals.items()),'every complete original unchanged after capture')
    decoded=encoded(dict(schema='heptatorch.signbit97.complete-primary-originals.v1',root=BASE,files=metadata,objects=objects))
    compressed=gzip.compress(decoded,compresslevel=9,mtime=0);transport=base64.b64encode(compressed)+b'\n'
    need(gzip.decompress(base64.b64decode(transport[:-1],validate=True))==decoded,'whole lossless archive roundtrip')
    index=dict(schema='heptatorch.signbit97.complete-primary-index.v1',status='PASS_BOTH_ACTUAL_PROTOCOL_OUTCOMES_AND_COMPLETE_ORIGINAL_REPORT_JOINS',
        source_sha256=SOURCE,native_sha256=IMAGE,variants=summary,original_files=len(metadata),
        original_bytes=sum(p['bytes'] for p in metadata.values()),unique_objects=len(objects),unique_bytes=sum(p['bytes'] for p in objects.values()),
        files=metadata,transport=identity(transport),compressed=identity(compressed),decoded=identity(decoded),
        original_failures_reclassified=False,full_pytorch_rewrite_complete=False,
        scope='All listed primary original reports, complete process streams and supervisor entities are included. Per-case raw Owner/request/response blocks and actual installed wheel members remain at their bound paths; this archive does not claim those raw bytes are embedded.')
    output.mkdir(parents=True,exist_ok=False);(output/'complete-originals.json.gz.base64').write_bytes(transport)
    (output/'qualification-index.json').write_bytes(encoded(index));return index
def restore(archive,index_path,output):
    index=parse(index_path.read_bytes());transport=archive.read_bytes();need(identity(transport)==index['transport'],'entire transport identity')
    need(transport.endswith(b'\n') and transport.count(b'\n')==1,'canonical base64 transport')
    compressed=base64.b64decode(transport[:-1],validate=True);need(identity(compressed)==index['compressed'],'entire compressed identity')
    decoder=zlib.decompressobj(31);decoded=decoder.decompress(compressed,index['decoded']['bytes']+1)
    need(identity(decoded)==index['decoded'] and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
        and decoder.flush()==b'','one complete gzip member with CRC and EOF')
    value=parse(decoded);need(value['schema']=='heptatorch.signbit97.complete-primary-originals.v1' and value['root']==BASE
        and value['files']==index['files'],'complete exact original metadata')
    objects={}
    for sha,row in value['objects'].items():
        need(row['encoding'] in ('utf8','base64'),'explicit lossless object encoding')
        raw=row['payload'].encode('utf-8') if row['encoding']=='utf8' else base64.b64decode(row['payload'],validate=True)
        need(identity(raw)==dict(bytes=row['bytes'],sha256=sha)=={k:row[k] for k in ('bytes','sha256')},'complete original object bytes')
        objects[sha]=raw
    originals={}
    for rel,pin in value['files'].items():
        path=PurePosixPath(rel);need(not path.is_absolute() and path.as_posix()==rel and all(p not in ('','.','..') for p in path.parts),'bounded relative original path')
        raw=objects[pin['sha256']];need(identity(raw)=={k:pin[k] for k in ('bytes','sha256')},'every original identity')
        originals[rel]=raw
    need(set(objects)=={p['sha256'] for p in value['files'].values()},'all and only referenced complete objects')
    summary=verify(originals);need(summary==index['variants'],'entire original report joins independently rebuilt')
    output.mkdir(parents=True,exist_ok=False)
    for rel,raw in originals.items():
        p=output/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);p.chmod(value['files'][rel]['mode'])
    need(all(whole(output/rel)==(raw,value['files'][rel]['mode']) for rel,raw in originals.items()),'all restored complete bytes and modes reread')
    report=dict(status='PASS_BOTH_SIGNBIT_PROTOCOL_ORIGINALS_AND_COMPLETE_REPORT_RESTORATION',variants=summary,
        original_files=len(originals),original_bytes=sum(len(v) for v in originals.values()),original_failures_reclassified=False,
        native_executed=False,Torch_executed=False,raw_Owner_replay_executed=False,full_pytorch_rewrite_complete=False,
        transport=index['transport'],decoded=index['decoded'])
    (output/'restore-verification.json').write_bytes(encoded(report));return report
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);p.add_argument('--capture',action='store_true')
    p.add_argument('--archive',type=Path);p.add_argument('--index',type=Path);p.add_argument('--output',type=Path,required=True)
    args=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated unoptimized full reader')
    if args.capture:need(args.archive is None and args.index is None,'one explicit mode');result=capture(args.output)
    else:need(args.archive is not None and args.index is not None,'complete explicit restore inputs');result=restore(args.archive,args.index,args.output)
    print(json.dumps({k:result[k] for k in ('status','original_files','original_bytes','variants')}),flush=True)
if __name__=='__main__':main()
