#!/usr/bin/env python3
"""Complete artifact/output/resource custody audit for successful native975 CI.

This examines captured bytes. Original physical versions remain observations.
Wheel archives and installed-prefix binaries deliberately omitted by the CI
artifact are distinguished from byte-recovered controls and reconstructed CSVs.
No process, Torch import, network request, historical path, or qualification is
created by this verifier.
"""
import argparse, ast, base64, collections, csv, hashlib, io, json, os, stat, sys, time
from pathlib import Path, PurePosixPath
from REPLAY975 import need, pin, enc, parse, lines
from REPLAY_BINDING import Archive, HEAD, RUN
from REPLAY_REFERENCE import strict_zlib
from READ_ARCHIVES import FIXED


def physical_version(p):
    return [p[k] for k in ('device','inode','mode','links','bytes','mtime_ns','ctime_ns')]


def version_shape(v, size, fields):
    need(type(v) is list and len(v)==fields and all(type(n) is int for n in v),
         'recorded physical version retains all integer fields')
    need(stat.S_ISREG(v[2]) and v[3]==1 and v[4]==size and v[0]>=0 and v[1]>0,
         'recorded ordinary single-link whole-size entity')


def whole(path):
    path=Path(path);s=path.lstat()
    before=(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,'current isolated archive regular file')
    b=path.read_bytes();t=path.lstat()
    need(before==(t.st_dev,t.st_ino,t.st_mode,t.st_nlink,t.st_size,t.st_mtime_ns,t.st_ctime_ns),
         'current archive input stable over complete read')
    return b


def inventories(root):
    result={};inventories={}
    for role in ('native','reference'):
        inventory_raw=whole(root/(role+'-COMPLETE_MEMBERS.jsonl'))
        records=lines(inventory_raw);indexed={r['path']:r for r in records}
        need(len(indexed)==len(records)==FIXED[role]['members'],'exact full original ZIP member population')
        paths={p.relative_to(root/role).as_posix() for p in (root/role).rglob('*') if p.is_file()}
        need(paths==set(indexed),'no added or omitted extracted artifact member')
        total=0
        for name,row in indexed.items():
            raw=whole(root/role/name)
            need(pin(raw)=={k:row[k] for k in ('bytes','sha256')},('all extracted member bytes unchanged',role,name))
            total+=len(raw)
        need(total==FIXED[role]['decoded_bytes'],'entire decoded artifact byte count')
        report=parse(whole(root/(role+'-ARCHIVE_REPORT.json')))
        need(report['fixed']==FIXED[role] and report['status']=='PASS_COMPLETE_ZIP_AND_ALL_MEMBERS'
             and report['inventory']==pin(inventory_raw),'initial whole fixed ZIP/CRC receipt')
        result[role]=dict(files=len(indexed),bytes=total,complete_inventory=pin(inventory_raw),
                          original_zip=FIXED[role],complete_final_member_readback=True)
        inventories[role]=indexed
    n=parse(whole(root/'native/READBACK.json'));f=parse(whole(root/'reference/READBACK.json'))
    names={x[len('native-root/'):] for x in inventories['native'] if x.startswith('native-root/')}
    need(names==set(n['complete_files']) and len(names)==n['complete_file_count']==10612,
         'all native original readback files present exactly once')
    need(n['head']==HEAD and n['run_id']==RUN and n['attempt']=='1' and n['status']=='COMPLETE_CAPTURE',
         'same-job whole native capture')
    need(n['transport_limits']==dict(directories=100000,files=100000,single_file_bytes=209715200,total_bytes=1073741824),
         'unchanged independent native artifact bounds')
    allocated=0
    for name,row in n['complete_files'].items():
        need({k:row[k] for k in ('bytes','sha256')}=={k:inventories['native']['native-root/'+name][k] for k in ('bytes','sha256')}
             and row['complete_copy_readback'] is True,'whole original-to-artifact native pin')
        version_shape(row['original_version'],row['bytes'],9);version_shape(row['artifact_version'],row['bytes'],9)
        need(row['original_allocated_bytes']>=row['bytes'] and row['artifact_allocated_bytes']>=row['bytes'],
             'recorded allocation is no smaller than contents')
        allocated+=row['original_allocated_bytes']
    need(sum(r['bytes'] for r in n['complete_files'].values())==n['complete_bytes']==208994541,
         'complete native original artifact byte sum')
    for name,row in n['actual_report_observations'].items():
        raw=whole(root/'native/native-root'/name);r=parse(raw)
        need(pin(raw)==row['file'] and r['schema']==row['schema']
             and r['status']==row['status']==row['expected_status'],'entire actual stage report observation')
    need(n['missing_reports']==n['invalid_reports']==[],'all required native stage reports captured')
    names=[row['name'] for row in f['complete_files']]
    need(len(names)==len(set(names))==356 and set(names)==set(inventories['reference'])-{'READBACK.json'},
         'all reference capture members accounted without omission')
    for row in f['complete_files']:
        need(row['copied_complete_bytes'] is True and row['file']=={k:inventories['reference'][row['name']][k] for k in ('bytes','sha256')},
             'every complete reference original and copied pin')
        version_shape(row['original_version'],row['file']['bytes'],7)
    need(sum(r['file']['bytes'] for r in f['complete_files'])==f['complete_bytes_copied']==56118039,
         'all copied reference bytes')
    need(f['missing_files']==['environment/FAILURE.json'] and f['missing_reports_are_not_passes'] is True,
         'only the optional successful-run failure report is absent')
    need(f['installed_Python_and_Torch_trees_transferred'] is False and f['original_wheel_archives_transferred'] is False,
         'original artifact explicitly omits installed trees and wheel archives')
    result['native_readback']=dict(files=10612,bytes=n['complete_bytes'],allocated_bytes=allocated,
                                  actual_report_observations=n['actual_report_observations'])
    result['reference_readback']=dict(files=356,bytes=f['complete_bytes_copied'],optional_missing=f['missing_files'],
                                     installed_trees_and_wheels_in_artifact=False)
    return result,n,f


def full_outputs(root,native_readback):
    n=root/'native/native-root/native975';q=parse(whole(n/'COMPLETE_NUMERICAL_OUTPUTS.json'))
    paths={p.relative_to(n/'actual-numerical').as_posix() for p in (n/'actual-numerical').rglob('*') if p.is_file()}
    need(paths==set(q['files']) and len(paths)==10049,'complete original numerical output set')
    total=allocated=0
    for name,row in q['files'].items():
        need(row['path']==q['root']+'/'+name,'complete numerical member locator')
        raw=whole(n/'actual-numerical'/name);need(pin(raw)=={k:row[k] for k in ('bytes','sha256')},'whole numerical original bytes')
        version_shape(row['version'],len(raw),7)
        original=native_readback['complete_files']['native975/actual-numerical/'+name]
        need(row['version']==original['original_version'][:7],'original output identity equals whole artifact readback observation')
        total+=len(raw);allocated+=original['original_allocated_bytes']
    need(total==q['bytes']==21964628 and allocated==q['allocated_bytes']==56549376 and allocated<=200<<20,
         'entire original output filesystem cap and exact original allocation')
    need(native_readback['numerical_output']==dict(allocated_bytes=allocated,bytes=total,exists=True,files=10049,
         original_byte_limit=200<<20,original_file_limit=50000,root='native975/actual-numerical'),
         'independent readback retained numerical artifact boundary')
    return dict(files=len(paths),bytes=total,recorded_allocated_bytes=allocated,
                original_byte_limit=200<<20,all_whole_output_bytes_and_physical_observations_equal=True)


def process_and_resources(root):
    n=root/'native/native-root/native975';outer=parse(whole(n/'REPORT.json'))
    child=parse(whole(n/'CHILD.json'));limit=parse(whole(n/'OBSERVED_LIMITS.json'));execution=parse(whole(n/'EXECUTION_ARGS.json'))
    launch=parse(whole(root/'native/native-root/native975-launch/REPORT.json'))
    need(child==outer['process'] and limit==outer['limits'] and execution==outer['execution'],
         'whole actual process/limits/execution equal complete outer report')
    need(outer['run_id']==launch['run_id']==RUN and outer['head']==launch['head']==HEAD
         and outer['attempt']==launch['attempt']=='1','same run/head/attempt at both native stages')
    need(child['argv']==[execution['command']]+execution['args'] and child['cwd']==execution['cwd'],
         'actual native comparison exact executable/arguments/cwd')
    need(child['exit_code']==0 and child['child_reaped'] and child['stdout_EOF'] and child['stderr_EOF']
         and child['all_child_processes_terminated'] and child['child_cgroups']==[], 'actual terminal and entire child group exhausted')
    need(child['cgroup_members_after_child_exit']==limit['properties']['ExecMainPID']+'\n',
         'only recorded parent remains when EOF claimed')
    need(child['environment']==dict(LC_ALL='C',PATH='/usr/bin:/bin',PYTHONDONTWRITEBYTECODE='1'),
         'original closed child environment')
    for name in ('stdin','stdout','stderr'):
        r=child[name];raw=whole(n/('EMPTY_STDIN' if name=='stdin' else 'child.'+name))
        need(pin(raw)=={k:r[k] for k in ('bytes','sha256')},'entire actual child stream')
        version_shape(r['version'],len(raw),7)
    need(child['stdin']==child['stdin_after'] and child['stdin_complete_bytes_unchanged']
         and child['stdin_consumed_complete'] and child['stdin']['bytes']==child['stderr']['bytes']==0,
         'complete stdin unchanged and clean stderr')
    need(execution['original_aggregate_runtime_seconds']==limit['runtime_max_seconds']==1200
         and execution['original_aggregate_memory_bytes']==limit['aggregate_memory_max_bytes']==4<<30
         and execution['original_per_frame_seconds']==120 and execution['original_allocation_test_bytes']==24<<20
         and execution['nice']==limit['nice']==19 and execution['CPUQuota'] is limit['service_CPU_quota'] is None,
         'unaltered original aggregate/frame/allocation resources')
    props=limit['properties']
    need(props['MemoryMax']==str(4<<30) and props['RuntimeMaxUSec']=='20min' and props['Nice']=='19'
         and props['KillMode']=='control-group' and props['User']=='runner' and props['CPUQuotaPerSecUSec']=='infinity',
         'actual original systemd resource properties')
    need(all(r['cpu_max']=='max 100000' and r['quota']=='max' and r['period']==100000 for r in limit['ancestor_CPU_limits'])
         and len(limit['ancestor_CPU_limits'])==2,'complete recorded service and ancestor CPU limits')
    need(dict(line.split('=',1) for line in limit['systemctl_stdout'].splitlines())==props
         and limit['systemctl_stderr']=='','whole original systemctl observation')
    need(child['elapsed_seconds']<=outer['elapsed_seconds']<=launch['elapsed_seconds']<1200,'actual elapsed execution inside original limit')
    stdout=lines(whole(n/'child.stdout'))
    need(stdout[-1]==dict(cases=975,calls=975,status='PASS_ORIGINAL731_AND_ADDITIONAL244_LOGICAL_NOT_NATIVE_ACTUAL_TORCH'),
         'whole actual numeric terminal')
    old=[r for r in stdout[:-1] if r.get('stage')=='native-logical-not']
    new=[r for r in stdout[:-1] if r.get('stage')=='smallint-native']
    legacy_terminal=dict(status='PASS_NATIVE_ACTUAL_TORCH_LOGICAL_NOT',cases=731,calls=731,
                         success_calls=731,error_calls=0,frames=5091,allocation_refusals=7)
    need(stdout==old+[legacy_terminal]+new+[stdout[-1]]
         and [r['completed'] for r in old]==list(range(16,731,16))
         and [r['cases'] for r in new]==list(range(16,244,16)),'complete ordered original progress and both terminal populations')
    path=root/'reference/references/reference-binding/reference-inputs/repository/tests/rankn_logical_not_v2/run.py'
    source=whole(path).decode();tree=ast.parse(source)
    fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='resource_snapshot')
    predicate=next(x.test for x in fn.body if isinstance(x,ast.If))
    exact=ast.get_source_segment(source,predicate);compiled=compile(ast.Expression(predicate),str(path),'eval')
    snapshots=[dict(initial=False,source='stdout',observed=r['resources']) for r in old+new]
    for role in ('original731','additional244'):
        report=parse(whole(n/'actual-numerical'/role/'report.json'))
        first=parse(whole(n/'actual-numerical/original731/inputs.json'))['initial_resources'] if role=='original731' else report['initial_resources']
        snapshots.extend([dict(initial=True,source=role+'/initial',observed=first),
                          dict(initial=False,source=role+'/final',observed=report['final_resources'])])
    for r in snapshots:
        q=r['observed'];need(set(q)=={'output_free_bytes','tmp_free_bytes','mem_available_bytes','output_allocated_bytes'}
             and all(type(v)is int and v>=0 for v in q.values()),'complete exact resource observation')
        reject=eval(compiled,{'min':min},{'observed':q,'initial':r['initial'],
                    'available':q['mem_available_bytes'],'allocated':q['output_allocated_bytes']})
        need(reject is False,'original unchanged complete resource predicate accepts every actual observation')
    return dict(actual_process=child,observed_limits=limit,execution=execution,
                original_resource_predicate_utf8=exact,original_resource_predicate=pin(exact.encode()),
                resource_observations=snapshots,recorded_only_not_live_processes=True,
                native_stage_elapsed=outer['elapsed_seconds'],pipeline_elapsed=launch['elapsed_seconds'])


def input_coverage(root,supplement):
    a=Archive(root,supplement);n=root/'native/native-root/native975'
    report=parse(whole(n/'REPORT.json'));sourcebank=parse(whole(root/'reference/source-bank/REPORT.json'))
    envreport=parse(whole(root/'reference/environment/REPORT.json'))
    packed=whole(root/'reference/environment/COMPLETE_ENVIRONMENT_PROOF.json.zlib')
    need(pin(packed)=={k:envreport['complete_proof'][k] for k in ('bytes','sha256')},'exact full same-job environment proof')
    raw=strict_zlib(packed,80<<20);need(pin(raw)==envreport['complete_proof']['decoded'],'exact entire decoded environment proof')
    env=parse(raw);virtual={};metadata={}
    def add(path,b,proof,kind):
        need(pin(b)==proof['content'],'entire reconstructed original installation bytes')
        virtual[path]=dict(raw=b,physical=proof['physical'],method=kind)
    for dist,r in env['complete_installed_RECORDs'].items():
        rows=[]
        for entry in r['entries']:
            rows.append([entry['relative'],'',''] if entry['actual_path']==r['record']['path'] else
                [entry['relative'],'sha256='+base64.urlsafe_b64encode(bytes.fromhex(entry['content']['sha256'])).rstrip(b'=').decode(),str(entry['content']['bytes'])])
        text=io.StringIO(newline='');csv.writer(text).writerows(rows)
        add(r['record']['path'],text.getvalue().encode(),r['record'],'complete_original_RECORD_CSV_reconstructed')
        add(str(Path(r['record']['path']).parent/'INSTALLER'),b'pip\n',r['installer'],'complete_pip_INSTALLER_reconstructed')
        add(r['direct_url']['path'],json.dumps(r['direct_url_value'],sort_keys=True).encode(),r['direct_url'],'complete_original_direct_url_bytes_reconstructed')
    for r in env['downloads']:
        metadata[r['archive']['path']]=dict(content={k:r['archive'][k] for k in ('bytes','sha256')},
                    physical=r['actual_stable_file']['physical'],method='recorded_complete_original_wheel_download_and_member_census_only')
    for key in ('source_before','complete_prefix_before'):
        census=env[key]
        for name,row in census['files'].items():
            if name=='bin/python3.12' or name=='lib/python3.12/site-packages/pip-25.0.1.dist-info/METADATA':
                need(row['kind']=='regular','recorded actual interpreter and bootstrap metadata')
                metadata[str(Path(census['root'])/name)]=dict(content=row['content'],physical=row['physical'],
                    method='recorded_complete_prefix_census_only_no_raw_binary_in_artifact')
    checked=[];virtual_checked=[];metadata_only=[];seen=set()
    for row in report['input_files']:
        need(row['path'] not in seen,'all complete original inputs have unique paths');seen.add(row['path'])
        wanted={k:row[k] for k in ('path','bytes','sha256')};version_shape(row['version'],row['bytes'],7)
        if row['path'] in virtual:
            v=virtual[row['path']];need(pin(v['raw'])=={k:row[k]for k in ('bytes','sha256')}
                 and physical_version(v['physical'])==row['version'],'whole reconstructed bytes and original physical observation')
            virtual_checked.append(dict(**row,method=v['method']));continue
        try:
            a.take(wanted);checked.append(wanted)
        except FileNotFoundError:
            need(row['path'] in metadata,('no unexplained missing actual input',row['path']))
            r=metadata[row['path']]
            need(r['content']=={k:row[k] for k in ('bytes','sha256')}
                 and physical_version(r['physical'])==row['version'],'all uncopied original bytes have exact complete recorded custody')
            metadata_only.append(dict(**row,method=r['method'],raw_bytes_independently_reread=False))
    need(len(checked)==10975 and len(virtual_checked)==33 and len(metadata_only)==14
         and len(report['input_files'])==11022,'exact full raw/reconstructed/recorded-only coverage partition')
    need(sum(r['path'].endswith('.whl') for r in metadata_only)==11
         and sum(r['path'].endswith('/bin/python3.12')for r in metadata_only)==2
         and sum(r['path'].endswith('/pip-25.0.1.dist-info/METADATA')for r in metadata_only)==1,
         'only intentionally excluded wheel archives and standalone-prefix entities remain metadata-only')
    bank=[]
    for name,row in sourcebank['files'].items():
        b=a.take({k:row[k]for k in ('path','bytes','sha256')})
        need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_sha1'],
             'complete original source bank Git identity')
        bank.append(dict(name=name,**row))
    need(len(bank)==123,'all123 original source-bank files completely available')
    for r in list(a.inputs.values()):a.take(r['recorded'])
    return dict(original_inputs=11022,complete_raw_inputs=10975,exact_reconstructed_metadata_inputs=33,
                excluded_raw_inputs_with_full_recorded_proofs=14,
                complete_raw_input_set_digest=pin(enc(sorted(checked,key=lambda x:x['path']))),
                exact_reconstructed_records=virtual_checked,recorded_only_entities=metadata_only,
                complete123_source_bank=bank,all_resolved_inputs_rechecked=True,
                original_physical_observations_preserved=True,complete_environment_proof=envreport['complete_proof'],
                live_installed_tree_or_wheels_reverified=False)


def audit(root,supplement):
    root=Path(root);inv,n,f=inventories(root)
    outputs=full_outputs(root,n);process=process_and_resources(root);coverage=input_coverage(root,supplement)
    dependencies={}
    expected={'COMPLETE_REPLAY.json':'PASS_COMPLETE975_ORIGINAL_NUMERICAL_GRAPH_PROTOCOL_RESOURCE_AND_OWNER_REPLAY',
      'COMPLETE_BINDING_REPLAY.json':'PASS_COMPLETE_UNCHANGED_CURRENT110_65_64_STACK_LINK_IMAGE_AND_CLIENT_ARCHIVE_REPLAY',
      'COMPLETE_REFERENCE_REPLAY.json':'PASS_SAME_JOB975_ORIGINAL_REFERENCE_READERS_AND170396_VALUES',
      'BOUNDARY_TEST_REPORT.json':'PASS_ARCHIVE_REPLAY_BOUNDARY_NEGATIVES'}
    for name,status in expected.items():
        raw=whole(root/name);q=parse(raw)
        need(q['status']==status and q['forbidden_effect_attempts']==[],'actual independent pure verification result')
        dependencies[name]=dict(**pin(raw),status=status)
    return dict(schema='heptatorch.native975.final-complete-independent-audit.v1',
         status='PASS_COMPLETE_SAME_JOB975_NUMERICAL_REFERENCE_WIRE_OWNER_SOURCE_AND_RESOURCE_ARCHIVE_AUDIT',
         head=HEAD,run_id=RUN,attempt='1',artifacts=inv,numerical_outputs=outputs,
         process_and_resources=process,complete_input_coverage=coverage,actual_replay_reports=dependencies,
         cases=975,calls=975,compared_values=170396,sessions=69,frame_pairs=6776,owner_observations=10267,
         independent_negative_controls=18,new_native_execution=False,Torch_executed=False,
         full_SOURCE_admission=None,full3043_admission=None,all17_contracts_qualified=False)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',required=True);ap.add_argument('--supplement',required=True);ap.add_argument('--output',required=True)
    args=ap.parse_args();sys.dont_write_bytecode=True;active=[True];blocked=[];start=time.monotonic()
    def guard(event,a):
        if not active[0]:return
        bad=event in ('subprocess.Popen','os.fork','os.system','os.posix_spawn','os.posix_spawnp') or event.startswith('os.exec') or event.startswith('socket.connect')
        if event=='open':
            p,m,f=a;bad|=isinstance(f,int) and bool(f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND));bad|=isinstance(m,str) and any(c in m for c in 'wax+')
            bad|=isinstance(p,(str,bytes)) and os.fsdecode(p).startswith('/proc/')
        bad|=event=='import' and (a[0]=='torch' or str(a[0]).startswith('torch.'))
        bad|=event in ('os.remove','os.mkdir','os.rmdir','os.rename','os.link','os.symlink','os.chmod','os.utime')
        if bad:blocked.append(event);raise PermissionError(('archive forbidden effect',event))
    sys.addaudithook(guard)
    try:r=audit(args.root,args.supplement)
    finally:active[0]=False
    need(not blocked,'zero forbidden effects');r.update(elapsed_seconds=time.monotonic()-start,forbidden_effect_attempts=blocked)
    Path(args.output).write_bytes(enc(r));print(json.dumps({k:r[k]for k in ('status','cases','calls','frame_pairs','owner_observations','elapsed_seconds')}))
if __name__=='__main__':main()
