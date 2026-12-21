"""Restore and reproduce this bounded copy/loader packet without native execution.

Default execution restores every original, regenerates both complete source
candidates, reinspects both recorded cold builds, and replays every complete
native conversation through its frozen encoder, parser, and observer.
"""
import argparse
import base64
import copy
import gzip
import hashlib
import json
import os
import stat
import subprocess
import sys
import tarfile
import time
from pathlib import Path

FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(path):
    value=path.lstat();assert stat.S_ISREG(value.st_mode)
    return {key:getattr(value,key)for key in FIELDS}
def safe(base,name):
    rel=Path(name);assert name and not rel.is_absolute()and '..'not in rel.parts
    return base/rel
def write(path,raw,mode=0o644):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:assert out.write(raw)==len(raw);out.flush();os.fsync(out.fileno())
    path.chmod(mode);assert path.read_bytes()==raw

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--output',required=True,type=Path)
    p.add_argument('--restore-only',action='store_true')
    a=p.parse_args();assert __debug__
    package=Path(__file__).resolve().parent;out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    start=time.monotonic();public_inputs={};restored=[];steps=[]
    def read_public(name):
        path=safe(package,name);before=physical(path);raw=path.read_bytes();assert physical(path)==before
        row={**pin(raw),'mode':stat.S_IMODE(before['st_mode']),'physical':before}
        assert name not in public_inputs or public_inputs[name]==row;public_inputs[name]=row
        return raw
    inventory=json.loads(read_public('files.json'))
    assert inventory['schema']=='heptatorch.loadstate.public-files.v1'
    listed=inventory['files'];assert len({r['path']for r in listed})==len(listed)
    actual={x.relative_to(package).as_posix()for x in package.rglob('*')if x.is_file()}
    assert actual=={x['path']for x in listed}|{'files.json'}
    for row in listed:
        raw=read_public(row['path']);assert pin(raw)=={k:row[k]for k in ('bytes','sha256')}
        assert public_inputs[row['path']]['mode']==int(row['mode'],8)&0o777
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_oid']
    archive_info=json.loads(read_public('archive.json'))
    index_raw=read_public(archive_info['index']['path'])
    assert pin(index_raw)=={k:archive_info['index'][k]for k in ('bytes','sha256')}
    assert archive_info['index']['encoding']=='base64'
    index_raw=base64.b64decode(index_raw[:-1],validate=True)
    assert pin(index_raw)==archive_info['index']['decoded']
    index=json.loads(gzip.decompress(index_raw));rows=index['files']
    assert len(rows)==index['file_count']==archive_info['file_count']
    assert len({r['path']for r in rows})==len(rows)
    archive_path=out/'complete-originals.tar.xz';hasher=hashlib.sha256();size=0
    with archive_path.open('xb')as stream:
        for part in archive_info['parts']:
            raw=read_public(part['path']);assert pin(raw)=={k:part[k]for k in ('bytes','sha256')}
            assert raw.endswith(b'\n') and b'\n'not in raw[:-1]
            decoded=base64.b64decode(raw[:-1],validate=True)
            assert pin(decoded)=={'bytes':part['decoded_bytes'],'sha256':part['decoded_sha256']}
            assert stream.write(decoded)==len(decoded);hasher.update(decoded);size+=len(decoded)
        stream.flush();os.fsync(stream.fileno())
    assert {'bytes':size,'sha256':hasher.hexdigest()}==archive_info['archive']
    cas=out/'objects';cas.mkdir();originals=out/'originals';originals.mkdir()
    unique={r['sha256']:r['bytes']for r in rows};assert len(unique)==archive_info['unique_objects']
    with tarfile.open(archive_path,'r:xz')as archive:
        members=archive.getmembers();assert [m.name for m in members]==['objects/'+sha for sha in sorted(unique)]
        for member in members:
            digest=member.name.split('/')[1]
            assert member.isfile()and member.mode==0o444 and member.size==unique[digest]
            raw=archive.extractfile(member).read();assert pin(raw)=={'bytes':unique[digest],'sha256':digest}
            write(cas/digest,raw,0o444)
    for row in rows:
        raw=(cas/row['sha256']).read_bytes();assert pin(raw)=={k:row[k]for k in ('bytes','sha256')}
        path=safe(originals,row['path']);write(path,raw,row['mode']);fresh=physical(path)
        restored.append({'path':row['path'],'restored_path':str(path),'bytes':row['bytes'],'sha256':row['sha256'],
                         'mode':row['mode'],'historical_source':row['source'],'historical_physical':row['physical'],
                         'new_physical':fresh})
    write(out/'restoration.json.gz',gzip.compress(enc(restored),mtime=0))
    if not a.restore_only:
        task=originals/'task';source=task/'source';old=originals/'v1_sourcecold'
        work=out/'replay';work.mkdir()
        def run(name,script,*argv,expected=0,timeout=180):
            control=out/'processes'/name;control.mkdir(parents=True,exist_ok=False)
            args=[sys.executable,'-I','-S','-B',str(script),*map(str,argv)]
            request={'argv':args,'cwd':str(out),'timeout_seconds':timeout,'expected_exit_code':expected,
                     'compiler_native_Torch_execution':False}
            write(control/'request.json',enc(request));began=time.monotonic()
            child=subprocess.Popen(args,cwd=out,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            write(control/'started.json',enc({'pid':child.pid,'started_ns':time.time_ns()}));timed_out=False
            try:stdout,stderr=child.communicate(timeout=timeout)
            except subprocess.TimeoutExpired:timed_out=True;child.kill();stdout,stderr=child.communicate()
            write(control/'stdout.bin',stdout);write(control/'stderr.bin',stderr)
            terminal={'exit_code':child.returncode,'timed_out':timed_out,'stdout_eof':True,'stderr_eof':True,
                      'stdout':pin(stdout),'stderr':pin(stderr),'elapsed_seconds':time.monotonic()-began}
            write(control/'terminal.json',enc(terminal));steps.append({'name':name,**terminal})
            assert not timed_out and child.returncode==expected and not stderr,(name,terminal,stderr.decode(errors='replace'))
        # The two old materializers and both generation scripts are executed
        # unchanged. They run only the fixed source checker, never native tools.
        run('capacity22-inverse',source/'recover_basis.py','--source-cold',old,'--output',work/'basis')
        basis=work/'basis/candidate'
        for version,gen,mat,expected in [
            ('v1',old/'source/generate_hia.py',old/'source/materialize.py',old/'materialized'),
            ('v2',task/'source-v2/generate_hia.py',task/'source-v2/materialize.py',originals/'v2_source')]:
            generated=work/('generated-'+version);materialized=work/('materialized-'+version)
            run('generate-'+version,gen,'--basis',basis,'--output',generated)
            assert (generated/'request.json').read_bytes()==(expected/'request.json').read_bytes()
            run('materialize-'+version,mat,'--basis',basis,'--request',generated/'request.json','--output',materialized)
            report=json.loads((materialized/'report.json').read_bytes());assert report['status']=='PASS_SOURCE_ONLY'
            assert report['full_runtime_inverse']and report['full_31_unit_inverse']and report['full_manifest_inverse']
            want=expected/'candidate/tools/current_runtime/source';got=materialized/'candidate/tools/current_runtime/source'
            manifest=json.loads((want/'manifest.json').read_bytes())
            for name in ['manifest.json','runtime.hepta']+[x['path']for x in manifest['units']]:
                assert (want/name).read_bytes()==(got/name).read_bytes(),(version,name)
        # Reproduce the complete two-file Python delta and all 12 modules.
        old_client=originals/'v1_native74/old-client'
        run('client-inverse',source/'materialize_client.py','--basis',old_client,'--source',source,'--output',work/'client')
        for path in (task/'client-v1/heptatorch').glob('*.py'):
            assert path.read_bytes()==(work/'client/heptatorch'/path.name).read_bytes()
        run('cold-v1',package/'verify_cold_records.py','--candidate',old/'materialized/candidate',
            '--cold',old/'cold/native','--control',task/'cold-v1-control','--output',work/'cold-v1')
        run('cold-v2',package/'verify_cold_records.py','--candidate',originals/'v2_source/candidate',
            '--cold',originals/'v2_cold/native','--control',task/'recovery-v2/cold-boundary-v2-control','--output',work/'cold-v2')
        reference=task/'reference-v1/restored-originals/actual-v1'
        rr=json.loads((reference/'report.json').read_bytes())
        assert rr['status']=='CAPTURED_FIXED_ORDINARY_LOADSTATE74'and rr['cases']==74
        assert rr['all_input_bytes_and_physical_unchanged']and not rr['body_failure_cases']
        assert rr['operation_returned']==60 and rr['operation_raised']==14
        assert (reference/'inputs-before.json').read_bytes()==(reference/'inputs-after.json').read_bytes()
        reference_rows=json.loads((reference/'case-results.json').read_bytes())
        for row in reference_rows:assert json.loads((reference/'cases'/row['case_id']/'observation.json').read_bytes())==row
        profile_changes=[]
        def profile(name,path,binding,products):
            raw=path.read_bytes();before=json.loads(raw);after=copy.deepcopy(before)
            assert {p.name for p in binding.glob('*.py')}==set(before['modules'])
            for file,want in before['modules'].items():assert pin((binding/file).read_bytes())==want
            after['bindings']=str(binding)
            assert set(products)==set(before['products'])
            for key,file in products.items():
                assert pin(file.read_bytes())=={k:before['products'][key][k]for k in ('bytes','sha256')}
                after['products'][key]['path']=str(file)
            inverse=copy.deepcopy(after);inverse['bindings']=before['bindings']
            for key in inverse['products']:inverse['products'][key]['path']=before['products'][key]['path']
            assert inverse==before
            location=work/'profiles'/name;write(location,enc(after))
            profile_changes.append({'name':name,'before_utf8':raw.decode(),'after_utf8':enc(after).decode(),
                                    'only_bindings_and_product_paths_changed':True,'full_inverse':True})
            return location
        def product_paths(root):return {'image':root/'heptatorch','build':root/'build.json','runtime':root/'runtime.hepta','manifest':root/'manifest.json'}
        old_products=product_paths(old/'cold/native');new_products=product_paths(originals/'v2_cold/native')
        baseline_products=product_paths(originals/'external_baseline_products')
        old_binding_root=work/'old-binding/heptatorch';old_binding_root.mkdir(parents=True)
        for file in old_client.glob('*.py'):write(old_binding_root/file.name,file.read_bytes(),stat.S_IMODE(file.stat().st_mode))
        new_binding=task/'client-v1/heptatorch'
        populations=[
            ('baseline74',task/'profiles/baseline-v1.json',old_binding_root,baseline_products,originals/'v1_native74/baseline74',74,10539,0),
            ('candidate74-v1',task/'profiles/candidate-v1.json',new_binding,old_products,originals/'v1_native74/candidate74',74,11071,74),
            ('boundary18-baseline',task/'profiles/controls-recovered-basis-v2.json',new_binding,old_products,originals/'v2_boundary_baseline',18,733,15),
            ('candidate74-v2',task/'profiles/candidate-v2.json',new_binding,new_products,originals/'v2_native74',74,11071,74),
            ('boundary18-v2',task/'profiles/controls-v3.json',new_binding,new_products,originals/'v2_native18',18,766,18)]
        population_results=[]
        for name,original_profile,binding,products,record,count,frames,passed in populations:
            adapted=profile(name+'.json',original_profile,binding,products)
            plan=task/'frozen-v1'/('plan.json'if count==74 else 'native-controls.json')
            observer=source/('observer.py'if count==74 else 'controls_observer_v2.py')
            runner=source/('run.py'if count==74 else 'run_controls.py')
            replay=work/(name+'-wire')
            run(name+'-wire',runner,'--profile',adapted,'--plan',plan,'--observer',observer,'--replay',record,'--output',replay)
            capture=json.loads((record/'report.json').read_bytes());replayed=json.loads((replay/'report.json').read_bytes())
            assert capture['cases']==capture['sessions']==replayed['cases']==replayed['sessions']==count
            assert capture['frames']==replayed['frames']==frames and replayed['native_executed']is False
            assert (replay/'case-results.json').read_bytes()==(record/'case-results.json').read_bytes()
            comparison=work/(name+'-comparison')
            if count==74:
                run(name+'-compare',source/'compare.py','--reference',reference,'--native',replay,'--plan',plan,'--output',comparison,expected=0 if passed==74 else 1)
            else:
                run(name+'-compare',source/'verify_controls.py','--root',replay,'--plan',plan,'--output',comparison,expected=0 if passed==18 else 1)
            result=json.loads((comparison/'report.json').read_bytes());assert result['cases']==count and result['passed']==passed
            population_results.append({'name':name,'cases':count,'sessions':count,'frames':frames,'passed':passed,
                                       'historical_failures_preserved':passed<count,'complete_wire_replayed':True})
        addon_profile=profile('cross-session.json',task/'profiles/session-boundary-v1.json',new_binding,new_products)
        addon=json.loads(addon_profile.read_bytes())
        assert pin((source/'session_boundary.py').read_bytes())==addon['worker']
        assert pin((source/'run.py').read_bytes())==addon['replay_worker']
        run('cross-session-wire',source/'session_boundary.py','--profile',addon_profile,
            '--plan',task/'frozen-v1/session-boundary-v1.json','--replay-worker',source/'run.py',
            '--replay',originals/'session_boundary','--output',work/'cross-session-wire')
        session_report=json.loads((work/'cross-session-wire/report.json').read_bytes())
        assert session_report['cases']==1 and session_report['sessions']==2 and session_report['frames']==39
        assert session_report['no_copy_command_sent']and session_report['native_executed']is False
        write(work/'complete-profile-inverses.json',enc(profile_changes))
        gap=json.loads((task/'recovery-v2/reset-gap.json').read_bytes())
        assert gap['control18']['full_raw_trace_custody']=='MISSING_AFTER_RESET'
        assert gap['control18']['not_claimed_replayed_or_recovered']is True
        native_sessions=sum(x['sessions']for x in population_results)+2
        frames=sum(x['frames']for x in population_results)+39
        assert native_sessions==260 and frames==34219
        evidence={'complete_record_populations':population_results,'cross_session':session_report,
                  'complete_native_sessions':native_sessions,'complete_frames':frames,
                  'current_cases':93,'current_sessions':94,'current_frames':11876,
                  'historical_unavailable_trace':gap['control18'],
                  'unique_Torch74_reference_reused':True,'old_trace_gap_not_substituted':True,
                  'regenerated_complete_source_candidates':2,'source_products_per_candidate':33,
                  'inspected_cold_builds':2,'cold_products_per_build':66,'recorded_tools_per_build':32}
    else:evidence={'restore_only':True}
    for row in restored:
        path=Path(row['restored_path']);assert physical(path)==row['new_physical']
        assert pin(path.read_bytes())=={k:row[k]for k in ('bytes','sha256')}
        assert physical(path)==row['new_physical']
    for name,row in list(public_inputs.items()):
        assert physical(package/name)==row['physical']and pin((package/name).read_bytes())=={k:row[k]for k in ('bytes','sha256')}
        assert physical(package/name)==row['physical']
    report={'status':'PASS_COMPLETE_LOADSTATE_PACKET_RESTORE'if a.restore_only else 'PASS_COMPLETE_LOADSTATE_PACKET_REPLAY',
            'original_files':len(restored),'original_bytes':sum(r['bytes']for r in restored),
            'public_files':len(public_inputs),'public_inputs_unchanged':True,'restored_inputs_unchanged':True,
            'historical_physical_identity_not_transferred':True,'compiler_executed':False,'linker_executed':False,
            'native_executed':False,'Torch_executed':False,'default_changed':False,
            'source33_qualified':False,'original35_qualified':False,'full_AD_copy_qualified':False,
            'evidence':evidence,'elapsed_seconds':time.monotonic()-start}
    write(out/'public-inputs.json',enc(public_inputs));write(out/'process-summary.json',enc(steps));write(out/'report.json',enc(report))
    print(json.dumps(report,sort_keys=True))

if __name__=='__main__':main()
