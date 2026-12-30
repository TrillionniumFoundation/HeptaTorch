#!/usr/bin/env python3
"""Complete bounded local payload checks and real create-only Python fixtures.

Only local installer processes execute. Compiler, linker, and H never execute.
"""
import ast
import base64
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import zlib

P = Path('/tmp/heptatorch-page-stack-tool-prepared-v1')


def need(ok, message):
    if not ok: raise AssertionError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()


def git(raw):
    return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()


def package(q, data):
    q = copy.deepcopy(q)
    raw=enc(data); compressed=zlib.compress(raw,9)
    q['package']=dict(compressed=pin(compressed),decoded=pin(raw),data_base64=base64.b64encode(compressed).decode())
    return q


def namespace(raw):
    nodes = ast.parse(raw).body
    selected=[]
    for node in nodes:
        if isinstance(node,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.Assign)):
            if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='qraw' for t in node.targets): break
            selected.append(node)
    scope={'__name__':'_local_complete_installer_payload'}
    exec(compile(ast.Module(body=selected,type_ignores=[]),'<same complete installer functions>','exec'),scope)
    return scope


def payload_file(data, name, raw):
    e=data['files'][name]
    e.update(pin(raw)); e['content']=base64.b64encode(raw).decode() if e['encoding']=='base64' else raw.decode()


def main():
    started=time.monotonic();cpu=time.process_time()
    original=(P/'INSTALL.py').read_bytes(); qraw=(P/'INSTALL_REQUEST.json').read_bytes();q=json.loads(qraw)
    data=json.loads(zlib.decompress(base64.b64decode(q['package']['data_base64'],validate=True)))
    scope=namespace(original)
    files,syntax,manifest,source_proof=scope['payload'](q)
    need(len(files)==14 and len(syntax)==6 and len(manifest['files'])==11 and len(source_proof['changes'])==2,
         'complete14 control payload and source/bootstrap populations')
    need(all((P/n).read_bytes()==raw for n,raw in files.items()),'every complete payload byte equals frozen local source')
    positives=[dict(name='complete_fixed_payload',files=14,python_AST=len(syntax),bootstrap_members=12,
                    source_functions=44,whole_source_changes=2,builder_edits=14)]
    negatives=[]
    def reject(name, qq, exact=None):
        ns=namespace(original)
        if exact is not None: ns['EXACT_FILES']=exact
        rejection=None
        try: ns['payload'](qq)
        except (ValueError,AssertionError,KeyError,TypeError,UnicodeError,zlib.error) as exc:
            rejection=dict(type=type(exc).__name__,message=str(exc))
        need(rejection is not None,'negative must reject '+name)
        negatives.append(dict(name=name,request=pin(enc(qq)),rejection=rejection,
                              explicitly_rebound_local_expected_files=exact is not None))
    for name,change in (
        ('extra_request_key',lambda x:x.update(extra=True)),
        ('wrong_schema',lambda x:x.update(schema='old')),
        ('wrong_output_root',lambda x:x.update(root=q['root']+'-other')),
        ('larger_CPU',lambda x:x['resources'].update(cpu_seconds=16)),
        ('larger_memory',lambda x:x['resources'].update(memory_max_bytes=512<<20)),
        ('missing_outer_limit',lambda x:x['resources'].pop('outer_seconds')),
        ('additional_compressed_field',lambda x:x['package'].update(extra=0)),
        ('invalid_base64',lambda x:x['package'].update(data_base64=x['package']['data_base64']+'!')),
        ('changed_decoded_SHA',lambda x:x['package']['decoded'].update(sha256='0'*64)),
    ):
        qq=copy.deepcopy(q);change(qq);reject(name,qq)
    compressed=base64.b64decode(q['package']['data_base64'],validate=True)
    for name,extra in (('trailing_compressed_bytes',b'x'),('second_zlib_stream',zlib.compress(b'{}'))):
        qq=copy.deepcopy(q);b=compressed+extra;qq['package'].update(compressed=pin(b),data_base64=base64.b64encode(b).decode());reject(name,qq)
    for name,raw in (('noncanonical_JSON',enc(data)+b'\n'),('invalid_UTF8',b'\xff')):
        qq=copy.deepcopy(q);b=zlib.compress(raw,9);qq['package']=dict(compressed=pin(b),decoded=pin(raw),data_base64=base64.b64encode(b).decode());reject(name,qq)
    for name,mutate in (
        ('missing_source_file',lambda x:x['files'].pop('entropy.hepta')),
        ('extra_path',lambda x:x['files'].update({'../outside':x['files']['entropy.hepta']})),
        ('capsule_wrong_encoding',lambda x:x['files']['bootstrap.tar.xz'].update(encoding='utf-8')),
        ('changed_helper_source',lambda x:x['files']['page_stack_source.py'].update(content=x['files']['page_stack_source.py']['content']+'\n')),
        ('wrong_binary_pin',lambda x:x['files']['bootstrap.tar.xz'].update(sha256='0'*64)),
    ):
        dd=copy.deepcopy(data);mutate(dd);reject(name,package(q,dd))
    # These controls explicitly rebind the local data identity to reach the
    # deeper original predicates. Production identities remain frozen.
    for name,filename,mutate in (
        ('rebound_builder_inverse_offset','BUILD_WHOLE_INVERSE.json',lambda b:enc(dict(json.loads(b),steps=[dict(json.loads(b)['steps'][0],offset=0),*json.loads(b)['steps'][1:]]))),
        ('rebound_source_inverse_missing_edit','PAGE_STACK_WHOLE_INVERSE.json',lambda b:enc(dict(json.loads(b),changes=json.loads(b)['changes'][:1]))),
        ('rebound_parent_source','PARENT_SOURCE.hepta',lambda b:b.replace(b'cpu_generator_entropy_linker',b'wrong_generator_entropy_linker',1)),
        ('rebound_candidate_source','CANDIDATE_SOURCE.hepta',lambda b:b.replace(b'page_stack_guard:u64 = const() {"value":4096}',b'page_stack_guard:u64 = const() {"value":0}',1)),
        ('rebound_capsule_bytes','bootstrap.tar.xz',lambda b:b[:-1]+bytes([b[-1]^1])),
        ('rebound_bad_child_budget','BUILD_PLAN.json',lambda b:enc(dict(json.loads(b),build_resources=dict(json.loads(b)['build_resources'],original_per_tool_seconds=121)))),
        ('rebound_native_launch_extra_arg','BUILD_LAUNCH.ready.json',lambda b:enc(dict(json.loads(b),args=json.loads(b)['args']+['--unknown']))),
        ('rebound_native_launch_quota','BUILD_LAUNCH.ready.json',lambda b:enc(dict(json.loads(b),cpu_quota_percent=100))),
    ):
        dd=copy.deepcopy(data);b=mutate(files[filename]);need(b!=files[filename],'actual deep mutant '+name)
        payload_file(dd,filename,b);ex=copy.deepcopy(scope['EXACT_FILES']);ex[filename]=dict(pin(b),git_blob=git(b))
        reject(name,package(q,dd),ex)
    # Genuine local process: only the output-location data differs. All source,
    # bootstrap, primitive functions and resource statements are unchanged.
    local_root=Path('/tmp/heptatorch-page-stack-control-install-fixture-v1')
    need(not os.path.lexists(local_root),'fresh one-time local installer fixture')
    dd=copy.deepcopy(data);qq=copy.deepcopy(q);qq['root']=str(local_root)
    plan=json.loads(files['BUILD_PLAN.json']);plan['control_root']=str(local_root)
    launch=json.loads(files['BUILD_LAUNCH.ready.json']);launch['args']=[s.replace(q['root'],str(local_root)) for s in launch['args']]
    payload_file(dd,'BUILD_PLAN.json',enc(plan));payload_file(dd,'BUILD_LAUNCH.ready.json',enc(launch));qq=package(qq,dd)
    exact=copy.deepcopy(scope['EXACT_FILES'])
    for n in ('BUILD_PLAN.json','BUILD_LAUNCH.ready.json'):
        b=dd['files'][n]['content'].encode();exact[n]=dict(pin(b),git_blob=git(b))
    fq=enc(qq);fixture=original
    replacements=[('REQUEST_PIN='+repr(pin(qraw)),'REQUEST_PIN='+repr(pin(fq))),
                  ('OUTPUT_ROOT='+repr(q['root']),'OUTPUT_ROOT='+repr(str(local_root))),
                  ('EXACT_FILES=json.loads('+repr(json.dumps(scope['EXACT_FILES'],sort_keys=True,separators=(',',':')))+')',
                   'EXACT_FILES=json.loads('+repr(json.dumps(exact,sort_keys=True,separators=(',',':')))+')')]
    for a,b in replacements:
        need(fixture.count(a.encode())==1,'one local fixture data binding');fixture=fixture.replace(a.encode(),b.encode(),1)
    def invocation(label):
        before=time.monotonic()
        p=subprocess.run([sys.executable,'-I','-S','-B','-c',fixture.decode()],input=fq,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=35)
        (P/(label+'.stdout')).write_bytes(p.stdout);(P/(label+'.stderr')).write_bytes(p.stderr)
        return p,dict(label=label,exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr),
                      elapsed_seconds=time.monotonic()-before,actual_python_only=True,native_tool_executed=False)
    child,positive_process=invocation('LOCAL_INSTALL_CREATE_ONLY')
    need(child.returncode==0 and not child.stderr,'real pure installer subprocess succeeds')
    report=json.loads((local_root/'REPORT.json').read_bytes())
    need(report['status']=='PASS_EXACT_LINKER_SOURCE_AND_BOOTSTRAP_CONTROLS_ONLY'and len(report['files'])==14,
         'complete real local create-only report')
    for n,row in report['files'].items():
        b=(local_root/n).read_bytes();need(pin(b)=={k:row[k]for k in('bytes','sha256')}=={k:exact[n][k]for k in('bytes','sha256')},'actual local whole installed output')
    snapshots={p.name:pin(p.read_bytes())for p in local_root.iterdir()}
    child,existing_process=invocation('LOCAL_INSTALL_REFUSES_EXISTING')
    need(child.returncode!=0 and not child.stdout and 'new exact control directory only' in child.stderr.decode(),
         'real existing output refuses before writes')
    need({p.name:pin(p.read_bytes())for p in local_root.iterdir()}==snapshots,'refused replay leaves every original output unchanged')
    positives.append(dict(name='real_create_only_local_python_installer',files=len(snapshots),source_files_unchanged=12,
                          metadata_paths_explicitly_adapted=2,process=positive_process))
    negatives.append(dict(name='real_existing_output_refusal',process=existing_process,all_original_outputs_unchanged=True))
    final=dict(schema='r54.page-stack.control-local-checks.v1',status='PASS_LOCAL_PAYLOAD_AND_CREATE_ONLY_FIXTURE',
        original_installer=pin(original),original_request=pin(qraw),complete_positives=positives,complete_negatives=negatives,
        actual_local_materialization_report=report,local_fixture_installer=pin(fixture),local_fixture_request=pin(fq),
        explicit_fixture_location_replacements=[dict(before=a,after=b)for a,b in replacements],
        elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,H_process_executed=False,
        compiler_executed=False,linker_executed=False,application_executed=False,native_qualification=None)
    raw=enc(final);(P/'LOCAL_INSTALLER_CHECKS.json').write_bytes(raw)
    print(json.dumps(dict(status=final['status'],positives=len(positives),negatives=len(negatives),report=pin(raw),
        elapsed_seconds=final['elapsed_seconds'],cpu_seconds=final['cpu_seconds']),sort_keys=True))


if __name__=='__main__':main()
