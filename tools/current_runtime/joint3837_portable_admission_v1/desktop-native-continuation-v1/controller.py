from pathlib import Path
import hashlib,importlib.util,json,sys,traceback
R=Path('/tmp/HeptaTorch-joint3837-portable-native-continuation-H-v1')
A=Path('/tmp/HeptaTorch-joint3837-public-entry-H-v2/actual')
REPO=Path('/tmp/HeptaTorch-joint3837-public-entry-H-v2/repository')
SOURCE=dict(bytes=12572609,sha256='e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323')
NATIVE=dict(bytes=13361152,sha256='c201ef5f16b96f73cd9859c68520f56d575b5778462df615653c4999598efa25')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(name,x):
 b=x if isinstance(x,bytes)else(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
 p=R/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'whole continuation record')
R.mkdir(exist_ok=False)
try:
 parent=(A/'parent/report.json').read_bytes();need(pin(parent)==dict(bytes=223741,sha256='e935ab44f939e2e6c9ee3c2e40c036092e6ba3995812a3723868d77ebb030b4f'),'entire actual parent build')
 source=(A/'source/source-admission.json').read_bytes();need(pin(source)==dict(bytes=296350,sha256='9f6172a8bf612ca2af44eec4695afbd4c90debea4324fcbd0702982474c7b66e'),'whole source proof')
 preflight_path=A/'projection/actual-preflight/preflight/report.json';preflight=preflight_path.read_bytes();need(pin(preflight)==dict(bytes=44926,sha256='03281f71368416647d480a610f740346acac840d38b520a7d7208b0e27222baa'),'whole original preflight')
 p=json.loads(preflight);need(p['status']=='PASS_ORIGINAL800_PROJECTION_AND_ORIGINAL_CAPACITY_SOURCE_ONLY'and p['source']==SOURCE and len(p['units'])==31 and p['functions']==3633 and p['all_original800_in_actual_partition']and p['partition_capacity']['external_call_sites']==31560,'actual projection population')
 save('predecessor-failure.json',(A/'failure.json').read_bytes());save('source-admission-original.json',source);save('preflight-original.json',preflight)
 supervisor=REPO/'tools/current_runtime/combined_scalar67_ad3836_v1/source-package/basis-process.py';raw=supervisor.read_bytes();need(pin(raw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'unchanged supervisor')
 spec=importlib.util.spec_from_file_location('original_continuation_supervisor',supervisor);M=importlib.util.module_from_spec(spec);sys.modules[spec.name]=M;spec.loader.exec_module(M)
 guard=REPO/'tools/current_runtime/joint3837_portable_admission_v1/native-package-v3/guard.py';need(pin(guard.read_bytes())==dict(bytes=8480,sha256='17452125c608e08d7efc019870699b34fc704e090d0c60478eb461b5832439c5'),'complete original guard')
 parent=A/'parent';native=R/'native';argv=[sys.executable,'-I','-S','-B',str(guard),'--source-root',str(A/'source'),'--source-package',str(A/'prepared-stage/package'),'--base',str(parent/'inputs/build-basis'),'--preflight',str(preflight_path),'--output',str(native),'--compiler',str(parent/'inputs/build-basis/inputs/toolchain/stack-module-compiler'),'--linker',str(parent/'inputs/build-basis/inputs/toolchain/stack-linker-session'),'--projection-package',str(A/'projection/projection-package'),'--canonical-source',str(parent/'canonical800.hepta'),'--source-control',str(A/'source-control'),'--preparer-package',str(REPO/'tools/current_runtime/joint3837_fill_reshape_v1/portable-projection-v1/package'),'--preparer-control',str(A/'projection-control')]
 control=R/'control';control.mkdir();save('control/request-intent.json',dict(argv=argv,cwd=str(R),timeout_seconds=4800,original_supervisor=pin(raw)))
 terminal=M.execute(argv,control,4800,cwd=R,mirror_stderr=False);save('control/terminal.json',terminal)
 need(terminal['started']and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0,'whole guarded native terminal')
 need(not any(terminal.get(k)for k in('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'original cleanup')
 original=(native/'report.json').read_bytes();report=json.loads(original);pair_raw=(native/'build/paired.json').read_bytes();pair=json.loads(pair_raw)
 need(report['status']=='PASS_COMPLETE_PAIRED_NATIVE_BUILD_ONLY'and report['source']==pair['source']==SOURCE and report['native']==pair['native']==NATIVE and report['paired_report']==pin(pair_raw)and report['outer_timeout_seconds']==3600 and report['child_phase_timeout_seconds']==1200,'whole guarded paired result')
 need(pair['products_count']==len(pair['products'])==66 and pair['all_products_whole_bytes_and_modes_identical']and pair['all_inputs_unchanged'],'all original pairs')
 result=dict(status='PASS_NEW3837_GUARDED_NATIVE_CONTINUATION',source=SOURCE,native=NATIVE,native_root=str(native),source_root=str(A/'source'),basis=str(parent/'inputs/build-basis'),source_package=str(A/'prepared-stage/package'),original_guard_report=pin(original),paired_report=pin(pair_raw),products=66,original_guard_unchanged=True,previous_failed_entry_preserved=True,complete_physical_J_pending=True,public_entry_end_to_end_qualified=False,numerical_qualification_granted=False)
 save('report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
except BaseException:
 save('failure.json',dict(status='FAIL_NEW3837_NATIVE_CONTINUATION',error=traceback.format_exc()));raise
