"""Exercise the complete preserved preload transaction on isolated local files."""
import ast,copy,hashlib,importlib.util,json,pathlib,subprocess,sys,tempfile
P=pathlib.Path(__file__).absolute().parent
s=importlib.util.spec_from_file_location('stage_v4_check',P/'PREPARE_SOURCE_STAGE_V4.py');M=importlib.util.module_from_spec(s);s.loader.exec_module(M)
need,pin,enc=M.need,M.pin,M.enc
def main():
 src=(P/'preload/PRELOAD_V4.py').read_bytes();raw=(P/'preload/REQUEST.json').read_bytes();q=json.loads(raw)
 fixture=pathlib.Path(tempfile.mkdtemp(prefix='heptatorch-source-v4-preload-',dir='/tmp'));root=fixture/'inputs'
 fq=json.loads(raw.decode().replace(q['directory'],str(root)));fq['parent']=str(fixture);fraw=enc(fq)
 patched=M.Patch('LOCAL_PRELOAD.py',src);patched.assign('PRELOAD_PACKET_PIN',pin(fraw));patched.assign('PRELOAD_ROOT',str(root));patched.assign('PRELOAD_PARENT',str(fixture));proof=patched.proof()
 need(M.defs(src)==M.defs(patched.body),'all production transaction functions unchanged in real local filesystem fixture')
 script=fixture/'CONTROL.py';script.write_bytes(patched.body)
 result=subprocess.run([sys.executable,'-I','-S','-B',str(script)],input=fraw,capture_output=True,timeout=35)
 out=P/'preload/filesystem-check';out.mkdir(exist_ok=True)
 (out/'FIRST.stdout.log').write_bytes(result.stdout);(out/'FIRST.stderr.log').write_bytes(result.stderr)
 need(result.returncode==0,'actual complete local atomic transaction exit0')
 report_raw=(pathlib.Path(str(root)+'-materialization')/'REPORT.json').read_bytes();report=json.loads(report_raw)
 need(report['status']=='PASS_FOURTEEN_EXACT_PRELOAD_INPUTS_ONLY'and report['file_count']==14 and report['atomic_directory_publish']is True,'actual original atomic-publish transaction')
 need(all((root/e['name']).read_bytes()==e['utf8'].encode()for e in fq['files']),'every actual complete published input')
 before={p.relative_to(fixture).as_posix():pin(p.read_bytes())for p in fixture.rglob('*')if p.is_file()};again=subprocess.run([sys.executable,'-I','-S','-B',str(script)],input=fraw,capture_output=True,timeout=35)
 after={p.relative_to(fixture).as_posix():pin(p.read_bytes())for p in fixture.rglob('*')if p.is_file()}
 need(again.returncode!=0 and b'fresh create-only input/staging/audit paths'in again.stderr and before==after,'actual repeat refuses and all existing complete bytes stay unchanged')
 (out/'REPEAT.stdout.log').write_bytes(again.stdout);(out/'REPEAT.stderr.log').write_bytes(again.stderr)
 ns={'__name__':'preload_validation_only'};exec(compile(src,'unchanged production preload','exec'),ns);refusals=[]
 def refuse(name,mutation):
  x=copy.deepcopy(fq);newroot=fixture/('bad-'+name);x=json.loads(enc(x).decode().replace(str(root),str(newroot)));mutation(x)
  try:ns['validate_preload'](x)
  except (ValueError,KeyError,TypeError)as error:
   need(not newroot.exists()and not pathlib.Path(str(newroot)+'.staging').exists()and not pathlib.Path(str(newroot)+'-materialization').exists(),'negative rejected before any output creation');refusals.append(dict(name=name,error_type=type(error).__name__,message=str(error),no_output_created=True))
  else:raise AssertionError('refusal accepted '+name)
 refuse('one-whole-byte-corruption',lambda x:x['files'][0].update(utf8=x['files'][0]['utf8']+'x'))
 refuse('one-missing-original-receipt',lambda x:x['files'].pop())
 refuse('overwrite-contract',lambda x:x.update(expected_version='present'))
 refuse('reordered-bundle',lambda x:x['bundle']['parts'].reverse())
 (out/'ACTUAL_REPORT.json').write_bytes(report_raw);(out/'FIXTURE_SOURCE_WHOLE_INVERSE.json').write_bytes(enc(proof))
 final=dict(schema='r54.matching.source-v4.actual-local-preload-check.v1',status='PASS_COMPLETE_PRODUCTION_LOCAL_FILESYSTEM_TRANSACTION_AND_REFUSALS',production_controller=pin(src),production_request=pin(raw),production_functions_unchanged=True,actual_local_exit_code=result.returncode,actual_local_report=pin(report_raw),complete_files=14,complete_bytes=report['complete_bytes'],original_materialization_resource=report['materialization_resource'],repeat_exit_code=again.returncode,repeat_all_existing_bytes_unchanged=True,negative_cases=refusals,local_fixture=str(fixture),H_executed=False,full_SOURCE_admission=None)
 (out/'CHECK.json').write_bytes(enc(final));print(json.dumps(dict(path=str(out/'CHECK.json'),**pin(enc(final))),sort_keys=True))
if __name__=='__main__':main()
