"""Read-only independent verification of the exact frozen SOURCE27 installation interface."""
import ast,base64,hashlib,json,os,resource,signal,time,types,zlib
from pathlib import Path
HERE=Path(__file__).parent
ROOT=Path('/dev/shm/heptatorch-d5c0a953b5f8-work/source/source-retry')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in ('bytes','sha256')}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def mod(name,b,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(b,str(path),'exec'),m.__dict__);return m
def functions(b):
 lines=b.splitlines(True);return {n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def main():
 started=time.monotonic_ns();cpu=time.process_time_ns();resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 raw=(HERE/'FROZEN_INSTALLER_LEDGER.json').read_bytes();need(pin(raw)==dict(bytes=36413,sha256='871a36d1fbf8ccdbb94557b1fffe795e5e3cda378354277d4488f5540f96cfb4'),'whole installer delivery ledger')
 ledger=json.loads(raw);allbytes={};rows=[]
 for row in ledger['files']:
  local=ROOT/row['path']
  if row['path'].startswith('local-filesystem/'):
   group,scenario,filename=row['path'].split('/')
   need(scenario in ('positive','prepublish_failure','postpublish_failure')and filename in ('REPORT.json','HANDOFF.json','FAILURE.json'),'explicit delivery-only filesystem artifact locator')
   expected_packet=json.loads((ROOT/'install/SOURCE_INSTALL_PACKET.json').read_bytes())['request']
   local=ROOT/'install/fs-fixtures'/scenario/Path(expected_packet['audit']).relative_to('/')/filename
  elif row['path'].startswith('local-precheck-v1/'):
   need(row['path']=='local-precheck-v1/MATERIALIZE_SOURCE27_RETRY.v2.py','one preserved first precheck locator');local=ROOT/'install-precheck-v1/MATERIALIZE_SOURCE27_RETRY.v2.py'
  b=local.read_bytes();need(pin(b)==ident(row)and gitsha(b)==row['git_blob_sha'],'whole immutable installer input '+row['path']);allbytes[row['path']]=b;rows.append(dict(path=row['path'],**pin(b),git_blob=row['git_blob_sha']))
 need(len(rows)==34 and sum(r['bytes']for r in rows)==3750342,'all34 complete frozen inputs')
 R=mod('_source27_independent_inverses',(HERE/'VERIFY_SOURCE27.v2.py').read_bytes(),HERE/'VERIFY_SOURCE27.v2.py')
 I=mod('_source27_installer',allbytes['install/MATERIALIZE_SOURCE27_RETRY.v2.py'],ROOT/'install/MATERIALIZE_SOURCE27_RETRY.v2.py')
 direct=json.loads(allbytes['install/SOURCE_INSTALL_WHOLE_SOURCE_INVERSE.json']);cumulative=json.loads(allbytes['install/CUMULATIVE_ORIGINAL_WHOLE_SOURCE_INVERSE.json'])
 inverses=[R.source_inverse(direct,'direct21'),R.source_inverse(cumulative,'cumulative25')]
 need(inverses[0]['full_steps']==21 and inverses[1]['full_steps']==25 and direct['after']['whole_utf8'].encode()==cumulative['after']['whole_utf8'].encode()==allbytes['install/MATERIALIZE_SOURCE27_RETRY.v2.py'],'both full exact controller inverses')
 interface=json.loads(allbytes['install/SOURCE_INSTALL_INTERFACE.json']);original_base=functions(cumulative['before']['whole_utf8'].encode());old=functions(direct['before']['whole_utf8'].encode());current=functions(allbytes['install/MATERIALIZE_SOURCE27_RETRY.v2.py'])
 names=interface['whole_original_helpers_retained'];need(len(names)==16 and all(old[n]==current[n]for n in names),'sixteen complete original I/O and path/publication helpers unchanged')
 need(len(original_base)==19 and all(current.get(n)==v for n,v in original_base.items()),'all19 original39823 complete definitions unchanged')
 packet_raw=allbytes['install/SOURCE_INSTALL_PACKET.json'];packet=I.parse(packet_raw);q=packet['request'];launch=I.parse(allbytes['install/SOURCE_INSTALL_EXECUTION_ARGS.json'])
 need(pin(packet_raw)==I.INSTALL_PACKET_PIN and pin(enc(q))==I.INSTALL_SPEC_PIN and enc(q)==allbytes['install/SOURCE_INSTALL_REQUEST.json'],'exact full packet and inner request')
 need(launch['args'][:4]==['-I','-S','-B','-c']and launch['args'][4].encode()==allbytes['install/MATERIALIZE_SOURCE27_RETRY.v2.py']and launch['stdin'].encode()==packet_raw,'exact inline executable and full stdin')
 need(launch['executable']=='/usr/bin/python3'and launch['memory_max_bytes']==268435456 and launch['timeout_seconds']==35 and launch['nice']==19,'original actual installation launch resource')
 need(q['resource']==dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456) and q['SOURCE_resource']==dict(timeout_seconds=180,memory_max_bytes=2147483648)and q['outer_resource']==dict(timeout_seconds=420,memory_max_bytes=2147483648,nice=19),'three distinct original resources unchanged')
 outer=I.parse(allbytes['install/SOURCE_EXECUTION_ARGS.json']);need(outer==q['outer_args']and pin(enc(outer))==ident(q['outer_launch']),'exact original SOURCE launch after installation')
 metadata=[]
 for name in ['SOURCE_EXECUTION_ARGS_V1_V2_WHOLE_INVERSE.json','SOURCE_EXECUTION_ARGS_WHOLE_INVERSE.json','SOURCE_INSTALL_REQUEST_WHOLE_METADATA_INVERSE.json']:
  v=I.parse(allbytes['install/'+name]);f=R.source_inverse(v,name);a,b=I.parse(v['before']['whole_utf8'].encode()),I.parse(v['after']['whole_utf8'].encode())
  if 'changed_fields'in v:need(sorted(k for k in set(a)|set(b)if a.get(k)!=b.get(k))==sorted(v['changed_fields']),'exact full launch JSON delta')
  metadata.append(f)
 envelope=I.parse(allbytes['install/SOURCE_INSTALL_LAUNCH_WHOLE_INVERSE.json.zlib_base64.json']);packed=base64.b64decode(envelope['data_base64'],validate=True);need(pin(packed)==envelope['compressed'],'complete compressed launch inverse')
 d=zlib.decompressobj();decoded=d.decompress(packed,envelope['decoded']['bytes']+1);need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(decoded)==envelope['decoded'],'bounded whole launch inverse')
 v=I.parse(decoded);metadata.append(R.source_inverse(v,'complete-installation-launch'));a,b=I.parse(v['before']['whole_utf8'].encode()),I.parse(v['after']['whole_utf8'].encode())
 need(b==launch and sorted(k for k in set(a)|set(b)if a.get(k)!=b.get(k))==sorted(v['changed_fields'])==['args','idempotency_key','stdin'],'only exact code, packet and fresh install key change')
 need(all(a[k]==b[k]for k in a if k not in v['changed_fields']),'all original launch resource/environment/cwd fields retained')
 Fixture=mod('_source27_real_input_fixture',allbytes['SOURCE27_LOCAL_INPUT_FIXTURE.py'],ROOT/'SOURCE27_LOCAL_INPUT_FIXTURE.py');table=Fixture.build(q)
 need(len(table)==352 and sum(len(x)for x in table.values())==77278922,'all352 real bound predecessor and payload inputs')
 reads=[]
 def read_row(e):
  need(e['path']in table and pin(table[e['path']])==ident(e),'complete real input authority');reads.append(dict(e));return table[e['path']]
 gr=Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/ORIGINAL_NO_EFFECTS.py').read_bytes();need(pin(gr)==dict(bytes=2346,sha256='54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9'),'whole original NoEffects');G=mod('_source27_install_noeffects',gr,'<original NoEffects>')
 with G.NoEffects()as guard:files,proof=I.derive_install(read_row,packet)
 need(not guard.events and guard.stdout.getvalue()==guard.stderr.getvalue()=='','complete real derive_install has no filesystem or process effects')
 need(len(files)==27 and all(b==(ROOT/'stage'/n).read_bytes()for n,b in files.items()),'all27 produced bytes equal independently verified SOURCE27')
 need(reads==q['bundle_parts']+q['fixed_inputs']and len(reads)==360 and sum(r['bytes']for r in reads)==78223686,'complete actual360 ordered reads including8 predecode roles')
 recorded=json.loads(allbytes['install/SOURCE_INSTALL_LOCAL_CHECK.json'])['positive'];need(pin(enc(proof))==recorded['proof']and len(proof['whole_inverse_checks'])==recorded['whole_inverse_checks']==21 and len(proof['AST'])==recorded['AST_count']==16,'whole deterministic installation proof equals previous actual local result')
 query_report=I.parse(table[q['actual_reports']['query_report']['path']]);need(q['query_written']==query_report['written_files']and len(q['query_written'])==27,'whole actual Query27 output authority')
 qbinding=I.parse(table[q['query_binding']['path']]);need(qbinding==I.parse(files['QUERY_ASSET_UNIT_BINDING.json'])and qbinding['asset_count']==22 and qbinding['complete_decoded_bytes']==592107,'whole actual current Query22 manifest')
 stage_manifest=I.parse(files['CONTROL_MANIFEST.json']);need(len(stage_manifest['files'])==26 and all(pin(files[n])==r for n,r in stage_manifest['files'].items()),'whole final27 stage and manifest')
 fs=[]
 for scenario in ['positive','prepublish_failure','postpublish_failure','existing_target']:
  report=I.parse(allbytes['install/FILESYSTEM_'+scenario+'.json']);base=Path(report['fixture_root']);need(report['actual_install_main_called']is True and report['all_original_resource_calls_executed']is True and report['complete_original_inputs_unchanged']is True,'retained complete prior filesystem test evidence')
  def local(logical):return base/Path(logical).relative_to('/')
  expected_stage='stage'if scenario in ('positive','postpublish_failure')else 'staging'
  if scenario!='existing_target':
   target=local(q[expected_stage]);need({p.relative_to(target).as_posix()for p in target.rglob('*')if p.is_file()}==set(files),'exact actual local filesystem closure')
   need(all((target/n).read_bytes()==b for n,b in files.items()),'full actual local filesystem27 output bytes')
  if scenario=='positive':
   r=I.parse(allbytes['local-filesystem/positive/REPORT.json']);need(all(r[k]==v for k,v in proof.items())and len(r['runtime_input_readback'])==712 and r['stage_atomic_publish_completed']is True,'complete true712-read filesystem result contains exact pure proof')
  elif scenario in ('prepublish_failure','postpublish_failure'):
   r=I.parse(allbytes['local-filesystem/'+scenario+'/FAILURE.json']);need(r['stage_publish_completed']is(scenario=='postpublish_failure')and r['no_overwrite_or_delete']is True,'failure retains exact published or unpublished state')
  fs.append(dict(scenario=scenario,report=pin(allbytes['install/FILESYSTEM_'+scenario+'.json']),published27_full_byte_readback=scenario in ('positive','postpublish_failure'),staging27_full_byte_readback=scenario=='prepublish_failure',prior_file_system_actual_reexecuted=False))
 result=dict(schema='r54.matching-inspection.source27-independent-install-review.v1',status='PASS_EXACT_FROZEN_INSTALLER_AND_GENUINE352_INPUT_DERIVATION_ONLY',frozen_ledger=pin(raw),files=rows,controller=pin(allbytes['install/MATERIALIZE_SOURCE27_RETRY.v2.py']),complete_source_inverses=inverses,metadata_inverses=metadata,all16_original_helpers_byte_equal=True,original_helpers=names,direct_helper_reference=ident(direct['before']),all19_earliest_definitions_byte_equal=True,earliest_definition_reference=ident(cumulative['before']),whole_current_stage={n:pin(b)for n,b in sorted(files.items())},actual_whole_proof=pin(enc(proof)),actual_ordered_reads=reads,real_input_count=352,real_input_bytes=77278922,ordered_read_count=360,expected_installer_runtime_reads=712,AST_files=proof['AST'],actual_predecessor_binding=proof['predecessor_actuals'],original_failure=proof['prior_failure'],existing_filesystem_results_rechecked=fs,resource=q['resource'],SOURCE_resource=q['SOURCE_resource'],outer_resource=q['outer_resource'],publish_semantics='original renameat2 RENAME_NOREPLACE after all inverses, full reads and final input rereads; no deletions or overwrite; failed staging or target retained',H_executed=False,install_main_reexecuted=False,SOURCE_executed=False,model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None,elapsed_ns=time.monotonic_ns()-started,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 b=enc(result);p=HERE/'COMPLETE_INSTALLER_REVIEW.v3.json'
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole independent result readback');signal.alarm(0)
 print(json.dumps(dict(status=result['status'],files=len(rows),inputs=352,reads=360,stage=27,AST=16,report=pin(b),elapsed_ns=result['elapsed_ns'],cpu_ns=result['cpu_ns']),sort_keys=True))
if __name__=='__main__':main()
