"""Build and locally check the exact retry using immutable original installation evidence."""
import ast,base64,copy,hashlib,json,time,zlib
from pathlib import Path

D=Path('/dev/shm/heptatorch-unified-source-retry-v2')
OLD=Path('/tmp/heptatorch-unified-source-retry-v2')
ACTUAL=Path('/tmp/heptatorch-unified-source27-install-actual-v1')
ORIGINAL_PACKET=Path('/tmp/heptatorch-unified-alias-recovery-actual-v1/inputs/original_request.json')
FACTORY=Path('/workspace/scratch/d5c0a953b5f8/sgd-alias-recovery-v1/BUILD_SOURCE_RETRY_V2.py')

def digest(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def out(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,('existing exact derived output',str(p))
 else:
  with p.open('xb')as f:f.write(b)
def source_definition(raw,name,last=False):
 tree=ast.parse(raw);nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name]
 assert nodes
 return ast.get_source_segment(raw.decode(),nodes[-1 if last else 0]).encode()

def main():
 started=time.monotonic();cpu=time.process_time()
 original=(D/'ORIGINAL_MATERIALIZE_UNIFIED_SOURCE27.py').read_bytes()
 assert digest(original)==dict(bytes=141465,sha256='2c68eb5e8cfd872b38853b1f874991c64d4f910b9eaedb23cb71dfc3b67bfef6')
 ns={'__name__':'_frozen_original_source27_installer'}
 exec(compile(original,'/immutable/ORIGINAL_MATERIALIZE_UNIFIED_SOURCE27.py','exec'),ns)
 enc=ns['encoded'];pin=ns['pin'];parse=ns['parse']
 original_packet=ORIGINAL_PACKET.read_bytes();prior=parse(original_packet);old=prior['request']
 assert pin(original_packet)==dict(bytes=864916,sha256='4b69618c14b1109eeda63e9e012d8f7b01916f53662c1af4d8454cf92f317425')
 old_files={n:s.encode()for n,s in parse((OLD/'ORIGINAL_COMPLETE_BUNDLE.json').read_bytes())['stage'].items()}
 new_files={p.name:p.read_bytes()for p in(D/'stage').iterdir()}
 component=(OLD/'ORIGINAL_COMPONENT_CONTRACT.json').read_bytes()
 derivation_raw=(D/'STAGE_DERIVATION.json').read_bytes();derivation=parse(derivation_raw)
 outer_raw=(D/'SOURCE_EXECUTION_ARGS.json').read_bytes();outer=parse(outer_raw)
 actual_paths={
  'prior_install_report':ACTUAL/'REPORT.json',
  'prior_install_handoff':ACTUAL/'HANDOFF.json',
  'prior_source_launch':ACTUAL/'SOURCE_EXECUTION_ARGS.json',
  'source_failure_report':OLD/'SOURCE_FAILURE_FINAL_REPORT.json',
  'source_failure_handoff':OLD/'SOURCE_FAILURE_HANDOFF.json'}
 actual_h={
  'prior_install_report':old['audit']+'/REPORT.json',
  'prior_install_handoff':old['audit']+'/HANDOFF.json',
  'prior_source_launch':old['audit']+'/SOURCE_EXECUTION_ARGS.json',
  'source_failure_report':old['actual_output']+'/FINAL_REPORT.json',
  'source_failure_handoff':old['actual_output']+'/HANDOFF.json'}
 additional={k:p.read_bytes()for k,p in actual_paths.items()}
 actual_rows={k:dict(path=actual_h[k],**pin(b))for k,b in additional.items()}
 packed=zlib.compress(original_packet,9)
 closed=copy.deepcopy(old['closed_directories']);assert old['stage']not in closed;closed[old['stage']]=sorted(old_files)
 extra=sorted([dict(path=old['stage']+'/'+n,**pin(b))for n,b in old_files.items()]+list(actual_rows.values()),key=lambda r:r['path'])
 q=dict(schema='r54.unified.source27.exact-one-row-retry-request.v2',ready=True,
  original_packet_zlib_base64=base64.b64encode(packed).decode(),original_packet_compressed=pin(packed),
  parent=old['parent'],stage=derivation['stage'],staging=derivation['stage']+'.staging',audit=derivation['audit'],
  actual_output=derivation['actual_output'],proposal_output=derivation['proposal_output'],
  resource=old['resource'],SOURCE_resource=old['SOURCE_resource'],outer_resource=old['outer_resource'],
  current_endpoint=old['current_endpoint'],stage_name=old['stage_name'],unit=old['unit'],outer_args=outer,
  outer_launch=dict(path=derivation['audit']+'/SOURCE_EXECUTION_ARGS.json',**pin(outer_raw)),
  closed_directories=closed,additional_inputs=extra,actual_evidence=actual_rows,
  fixed_input_count=1865,fixed_input_bytes=old['fixed_input_bytes']+sum(r['bytes']for r in extra),
  output_pins={n:pin(b)for n,b in sorted(new_files.items())},
  whole_inverse_pins=derivation['whole_inverses'],expected_derivation=pin(derivation_raw),
  expected_proof=None,full_SOURCE_admission=None,cold_qualification=None,original32_qualification=None,full3043_qualification=None)
 packet={'request':q}
 validator=source_definition(original,'unified_validate_stage')
 start=validator.index(b' ci=parse(files["CURRENT_INPUTS.json"])')
 end=validator.index(b' return dict(direct=checks')
 suffix=validator[start:end]
 complete_consumer=b'def retry_validate_after(q,files,bundle,cached):\n manifest=parse(files["CONTROL_MANIFEST.json"])\n'+suffix+b' return dict(all_original_consumer_predicates_reexecuted=True,whole_original_predicate_block='+repr(pin(suffix)).encode()+b',all27_roles=True,Query22_26_469=True,Core46_131_Owner134=True,original180_420_resources=True)\n'
 out(D/'COMPLETE_ORIGINAL_CONSUMER_CHECKS.py',complete_consumer)
 assert suffix in validator and complete_consumer.count(suffix)==1
 factory=FACTORY.read_bytes();fn={'__name__':'_complete_exact_reader_closure_factory'}
 exec(compile(factory,'/immutable/BUILD_SOURCE_RETRY_V2.py','exec'),fn)
 ns['_retry_factory']=fn;ns['_retry_original_derive']=ns['derive_install']
 exec(compile(complete_consumer,'/immutable/COMPLETE_ORIGINAL_CONSUMER_CHECKS.py','exec'),ns)
 augment=(D/'RETRY_SOURCE27_AUGMENT.v2.py').read_bytes();exec(compile(augment,'/immutable/RETRY_SOURCE27_AUGMENT.py','exec'),ns)
 prior_report=parse(additional['prior_install_report'])
 report_extras={'runtime_input_readback','all_outputs_whole_readback','all_inverse_checks_before_creation','output_rows','stage_atomic_publish_completed','audit_output'}
 old_proof={k:v for k,v in prior_report.items()if k not in report_extras}
 assert pin(enc(old_proof))==dict(bytes=1759542,sha256='12fb3219dc068bc0b8c74fcfa7b42f08f9f46f02521b22cae95f9cebd1f6db32')
 original_records=prior_report['runtime_input_readback'][:1838]
 cached={old['stage']+'/'+n:b for n,b in old_files.items()}
 for r in old['bundle_parts']:cached[r['path']]=(OLD/'original-parts'/Path(r['path']).name).read_bytes()
 ci=parse(old_files['CURRENT_INPUTS.json'])
 for key,name in [('query','PAGE_CURSOR_QUERY_INTEGRATION.py'),('query_task','PAGE_CURSOR_QUERY_GROUP_TASK.py')]:cached[ci['modules'][key]['path']]=old_files[name]
 cached[ci['query_inputs']['path']]=old_files['PAGE_CURSOR_QUERY_INPUTS.json']
 cached[ci['query_asset_manifest']['path']]=old_files['QUERY_ASSET_UNIT_BINDING.json']
 generated,proof,inverses,component_after=ns['retry_after_original'](packet,old_files,old_proof,original_records,cached,additional)
 assert generated==new_files
 assert pin(enc(proof['reader_closure_derivation']))==pin(derivation_raw)
 assert proof['current_SOURCE_input_count']==1192 and proof['current_SOURCE_input_bytes']==365524717
 assert len(proof['whole_input_rows'])==1865 and len(proof['ordered_whole_input_reads'])==1870
 proof_raw=enc(proof);q['expected_proof']=pin(proof_raw);packet_raw=enc(packet)
 assert len(packet_raw)<1048576
 out(D/'EXPECTED_RETRY_PROOF.json',proof_raw)
 out(D/'COMPONENT_CONTRACT.ready.json',component_after)
 out(D/'COMPONENT_CONTRACT_WHOLE_INVERSE.json',enc(proof['complete_component_contract_inverse']))
 out(D/'REQUEST.ready.json',packet_raw)
 out(D/'REQUEST_WHOLE_METADATA_INVERSE.json',enc(ns['metadata_inverse'](original_packet,packet_raw)))
 out(D/'SOURCE_EXECUTION_ARGS_WHOLE_METADATA_INVERSE.json',enc(ns['metadata_inverse'](enc(old['outer_args']),outer_raw)))
 tail=b'if __name__=="__main__":install_main()\n'
 assert original.endswith(tail)and original.count(tail)==1
 addition=(b'_retry_original_derive=derive_install\n_retry_factory={"__name__":"_complete_exact_reader_closure_factory"}\n'+
  b'exec(compile('+repr(factory).encode()+b',"/immutable/BUILD_SOURCE_RETRY_V2.py","exec"),_retry_factory)\n'+
  complete_consumer+b'\n'+augment+b'\nINSTALL_PACKET_PIN='+repr(pin(packet_raw)).encode()+b'\n'+tail)
 controller=original[:-len(tail)]+addition
 ast.parse(controller);compile(controller,'MATERIALIZE_SOURCE27_RETRY.v2.py','exec')
 out(D/'MATERIALIZE_SOURCE27_RETRY.v2.py',controller)
 whole_inverse=dict(schema='r54.unified.source27.retry-controller.complete-source-inverse.v2',
  before=dict(**pin(original),whole_utf8=original.decode()),after=dict(**pin(controller),whole_utf8=controller.decode()),
  edits=[dict(before=tail.decode(),after=addition.decode(),offset=len(original)-len(tail),whole_before=pin(original),whole_after=pin(controller))])
 assert ns['inverse'](whole_inverse,controller)['before']==pin(original)
 out(D/'CONTROLLER_WHOLE_INVERSE.json',enc(whole_inverse))
 helpers=['need','pin','unique','parse','ordinary','fsync_dir','ident','encoded','row','relative','write','publish','Reader','closed_tree','install_main']
 preserved=[]
 for name in helpers:
  a=source_definition(original,name);b=source_definition(controller,name)
  assert a==b;preserved.append(dict(name=name,identity=pin(a),whole_bytes_unchanged=True))
 original_defs={n.name:ast.get_source_segment(original.decode(),n).encode()for n in ast.parse(original).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 for name,b in original_defs.items():
  assert b in controller,('whole original definition retained',name)
 transport=zlib.compress(controller,9);b64=base64.b64encode(transport).decode()
 bootstrap=("import base64,hashlib,zlib\np=base64.b64decode("+repr(b64)+",validate=True)\n"
  "assert len(p)=="+str(len(transport))+" and hashlib.sha256(p).hexdigest()=="+repr(pin(transport)['sha256'])+"\n"
  "d=zlib.decompressobj();b=d.decompress(p,"+str(len(controller)+1)+")\n"
  "assert d.eof and not d.unused_data and not d.unconsumed_tail and len(b)=="+str(len(controller))+" and hashlib.sha256(b).hexdigest()=="+repr(pin(controller)['sha256'])+"\n"
  "exec(compile(b,'/immutable/MATERIALIZE_SOURCE27_RETRY.v2.py','exec'))\n")
 assert len(bootstrap.encode())<100000
 launch=dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B','-c',bootstrap],stdin=packet_raw.decode(),
  cwd=old['parent'],timeout_seconds=35,memory_max_bytes=268435456,nice=19,
  idempotency_key='r54-unified-source27-install-v2-exact1192-query-packet-preserve1833-original26')
 launch_raw=enc(launch);out(D/'LAUNCH.json',launch_raw)
 out(D/'CONTROLLER_TRANSPORT.json',enc(dict(controller=pin(controller),compressed=pin(transport),base64=pin(b64.encode()),bootstrap=pin(bootstrap.encode()),single_argv_below_100000=True,complete_single_stream_decode_equal=True,request=pin(packet_raw),resource=old['resource'],runtime_logic_changed_by_transport=False)))
 direct=dict(launch,args=['-I','-S','-B','-c',controller.decode()])
 out(D/'LAUNCH_TRANSPORT_WHOLE_METADATA_INVERSE.json',enc(ns['metadata_inverse'](enc(direct),launch_raw)))
 # Local complete augmentation is real; original 1833 filesystem reads are kept for H execution.
 refusals=[]
 def reject(name,mutator):
  pq=copy.deepcopy(packet);aa=dict(additional);cc=dict(cached);oo=copy.deepcopy(original_records)
  mutator(pq,aa,cc,oo);error=None
  try:ns['retry_after_original'](pq,old_files,old_proof,oo,cc,aa)
  except (AssertionError,ValueError,KeyError)as e:error=dict(type=type(e).__name__,message=str(e))
  assert error is not None,name
  refusals.append(dict(name=name,rejected=True,error=error))
 reject('resource-cpu-increase',lambda p,a,c,o:p['request']['resource'].update(cpu_seconds=16))
 reject('original-SOURCE-timeout-increase',lambda p,a,c,o:p['request']['SOURCE_resource'].update(timeout_seconds=181))
 reject('original-outer-memory-increase',lambda p,a,c,o:p['request']['outer_resource'].update(memory_max_bytes=2147483649))
 reject('other-endpoint',lambda p,a,c,o:p['request']['current_endpoint']['source_index'].update(sha256='0'*64))
 reject('old-output-root-reuse',lambda p,a,c,o:p['request'].update(stage=old['stage']))
 reject('changed-current-output',lambda p,a,c,o:p['request']['output_pins']['AI_SOURCE_IO.py'].update(sha256='0'*64))
 reject('removed-original-closed-directory',lambda p,a,c,o:p['request']['closed_directories'].pop(next(iter(old['closed_directories']))))
 reject('extra-original-directory-acceptance',lambda p,a,c,o:p['request']['closed_directories'][next(iter(old['closed_directories']))].append('unbound-extra'))
 reject('missing-actual-source-input',lambda p,a,c,o:p['request']['additional_inputs'].pop())
 reject('reduced-fixed-population',lambda p,a,c,o:p['request'].update(fixed_input_count=1864))
 reject('changed-original-installed-source',lambda p,a,c,o:c.update({old['stage']+'/AI_SOURCE_IO.py':b'wrong'}))
 reject('changed-real-failure-record',lambda p,a,c,o:a.update(source_failure_report=b'{}'))
 reject('changed-real-prior-report',lambda p,a,c,o:a.update(prior_install_report=b'{}'))
 reject('rounded-or-changed-original-version',lambda p,a,c,o:o[0]['version'].update(st_mtime_ns=o[0]['version']['st_mtime_ns']+1))
 reject('missing-original-read',lambda p,a,c,o:o.pop())
 reject('changed-original-version-type',lambda p,a,c,o:o[0]['version'].update(st_mtime_ns=float(o[0]['version']['st_mtime_ns'])))
 reject('changed-actual-query-packet',lambda p,a,c,o:c.update({ci['query_inputs']['path']:b'wrong'}))
 reject('wrong-frozen-inverse',lambda p,a,c,o:p['request']['whole_inverse_pins']['IO_BINDINGS.json'].update(sha256='0'*64))
 outcome=dict(schema='r54.unified.source27.retry-complete-local-check.v2',status='PASS_COMPLETE_AUGMENTATION_CONSUMER_CHECKS_INVERSES_AND_REFUSALS_ONLY',
  controller=pin(controller),request=pin(packet_raw),expected_proof=pin(proof_raw),SOURCE_launch=pin(outer_raw),
  exact_original_consumer_check_block=pin(suffix),all_original_consumer_predicates_executed=True,
  original_installer_full_source=pin(original),all_original_definition_count=len(original_defs),all_original_definitions_retained=True,original_filesystem_main_and_14_helpers=preserved,
  original_input_population=1833,linked_input_population=1865,before_read_count=1870,expected_total_runtime_reads=3735,
  original_closed_directories=26,old_stage_additional_closed_directory=1,current_stage_files=27,current_AliasIO_inputs=1192,
  original1833_filesystem_loop_executed_locally=False,old_proof_source='immutable complete actual original installation report, whole byte checked; original loop will reexecute in the frozen H launch',
  full_after_consumer_checks=proof['all_current_consumer_checks'],component_contract_metadata_edits=4,component_contract_locator_fields=7,full_stage_file_inverses=7,
  actual_AliasIO_local_regression=pin((D/'ALIAS_IO_REGRESSION.json').read_bytes()),
  refusal_count=len(refusals),refusals=refusals,CPU_seconds=time.process_time()-cpu,elapsed_seconds=time.monotonic()-started,
  H_executed=False,SOURCE_executed=False,full_SOURCE_admission=None)
 out(D/'LOCAL_COMPLETE_CHECK.json',enc(outcome))
 print(json.dumps(dict(status=outcome['status'],controller=pin(controller),packet=pin(packet_raw),launch=pin(launch_raw),expected_proof=pin(proof_raw),refusals=len(refusals),bootstrap_bytes=len(bootstrap.encode()),fixed_input_bytes=q['fixed_input_bytes'],CPU=outcome['CPU_seconds'])))
if __name__=='__main__':main()
