"""Bind SOURCE v5 to actual Query/preload and retain every earlier actual boundary."""
import ast,base64,copy,hashlib,importlib.util,json,pathlib,zlib
W=pathlib.Path(__file__).absolute().parent
P=W/'source';Q=W/'query/prepared';E=W/'evidence'
OLD=pathlib.Path('/tmp/heptatorch-d5c0a953b5f8-source-v4-installer/prepared')
OLD_STAGE_FILES=pathlib.Path('/workspace/scratch/d5c0a953b5f8/source-v4-preparation/source/stage')
s=importlib.util.spec_from_file_location('source_stage_v5',P/'PREPARE_SOURCE_STAGE_V5.py');M=importlib.util.module_from_spec(s);s.loader.exec_module(M)
need,pin,enc,ident=M.need,M.pin,M.enc,M.ident
PRELOAD=M.H+'/r54-matching-inspection-source-retry-inputs-v5'
AUDIT=M.H+'/r54-matching-inspection-source-materialization-v5'
RAW_GIT={'START.raw.json':'c7128bd8c0c1e7ae66cd7ef692026c1d63d60bf7','STATUS.raw.json':'bfb20ddeee313119aca653453ea41b0acabb64f1','STREAMS.raw.json':'eefee102f81745d038bcdba55db190670c2bae94'}

def save(n,b):
 p=W/'installer-v2'/n;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'immutable installer artifact '+n)
 else:
  with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'whole installer readback');return dict(path=str(p),**pin(b))
def envelope(n,v):
 b=enc(v);z=zlib.compress(b,9);need(zlib.decompress(z)==b,'whole inverse compression roundtrip')
 return save(n,enc(dict(encoding='zlib+base64',decoded=pin(b),compressed=pin(z),base64=base64.b64encode(z).decode())))
def old_authorities():
 source=(OLD/'MATERIALIZE_SOURCE27.v4.py').read_bytes();need(pin(source)==dict(bytes=88541,sha256='16df61d388ed830f598f1eeefd02d13d4a67660d1a2418e864ad6d0f34faa99c'),'whole executed v4 installer')
 raw=(OLD/'SOURCE_INSTALL_REQUEST.json').read_bytes();need(pin(raw)==dict(bytes=357505,sha256='ae6fc407b27159ae0a3fd4c0403430161111d76c522d0c947928666df59f23fc'),'whole executed v4 request')
 q=json.loads(raw);files={n:(OLD_STAGE_FILES/n).read_bytes()for n in q['output_pins']};need(len(files)==27 and all(pin(b)==q['output_pins'][n]for n,b in files.items()),'every executed v4 stage byte')
 launchraw=(OLD/'SOURCE_INSTALL_EXECUTION_ARGS.json').read_bytes();launch=json.loads(launchraw)
 need(launch['args'][-1].encode()==source and launch['stdin'].encode()==enc(dict(request=q)),'entire executed v4 controller and packet')
 return source,raw,q,files,launchraw

def revision_attempt(oldq,oldfiles):
 values={}
 def add(path,b):
  need(path not in values or values[path]==b,'one complete predecessor input');values[path]=b;return dict(path=path,**pin(b))
 controls={n:add(oldq['stage']+'/'+n,b)for n,b in oldfiles.items()}
 proposal=oldq['proposal_output'];actual=oldq['actual_output'];receipt_root=actual+'/receipts/'+oldq['stage_name']
 mapping={'report':(E/'proposal_REPORT.json',proposal+'/REPORT.json'),'handoff':(E/'proposal_HANDOFF.json',proposal+'/HANDOFF.json'),'outer_report':(E/'root/FINAL_REPORT.json',actual+'/FINAL_REPORT.json'),'outer_handoff':(E/'root/HANDOFF.json',actual+'/HANDOFF.json'),'receipt':(E/'root/RECEIPT.json',receipt_root+'/RECEIPT.json'),'stdout':(E/'root/stdout.log',receipt_root+'/stdout.log')}
 files={role:add(path,local.read_bytes())for role,(local,path)in mapping.items()};files['stderr']=add(receipt_root+'/stderr.log',b'')
 raw={}
 for role,name in [('start_raw','START.raw.json'),('status_raw','STATUS.raw.json'),('streams_raw','STREAMS.raw.json')]:
  b=(E/'root'/name).read_bytes();g=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();need(g==RAW_GIT[name],'whole original v4 process raw Git identity');raw[role]=dict(pin(b),git_blob_sha1=g,whole_utf8=b.decode())
 missing=(E/'MISSING_CORE_CHILD.raw.txt').read_bytes();need(pin(missing)==dict(bytes=132,sha256='d08869ef385dceb275f5b74d673ce828f54b3e97e66607aab23ec6b81191e0df'),'whole real missing child response')
 probe=dict(path=proposal+'/core-group-child/ACTUAL.json',**pin(missing),git_blob_sha1='1b920df247da82b91af031bed8ff719ab4e43951',whole_utf8=missing.decode())
 packet=enc(dict(request=oldq));install_packet=add(oldq['audit']+'/REQUEST.original.json',packet)
 report=(E/'root/INSTALL_V4_REPORT.json').read_bytes();need(pin(report)==dict(bytes=1080163,sha256='555ae234ba6c6075bb87f6b97a00a006ec06a710b1b42c33787f1947eaddffd2'),'whole actual v4 installation report');install_report=add(oldq['audit']+'/REPORT.json',report)
 attempt=dict(job_id='1a2c700b087-49c7-22571',stage=oldq['stage'],stage_name=oldq['stage_name'],unit=oldq['unit'],proposal_output=proposal,actual_output=actual,outer_args=oldq['outer_args'],controls=controls,files=files,raw_MCP=raw,raw_MCP_copies_are_verbatim=True,core_child_probe_raw=probe,install_packet=install_packet,install_report=install_report)
 return attempt,values

def build():
 source,oldraw,oldq,oldfiles,oldlaunchraw=old_authorities();q=copy.deepcopy(oldq)
 bundle_raw=(P/'COMPLETE_SOURCE27_BUNDLE.json').read_bytes();bundle=json.loads(bundle_raw);files={n:t.encode()for n,t in bundle['stage'].items()};contract=json.loads(bundle['query_contract'])
 pre_raw=(P/'preload/REQUEST.json').read_bytes();pre=json.loads(pre_raw);q['bundle_parts']=pre['bundle']['parts']
 for k in('base64','compressed','decoded'):q['bundle_'+k]=pre['bundle'][k]
 need(pin(bundle_raw)==q['bundle_decoded'],'same whole staged and preloaded bundle')
 q.update(stage=M.STAGE,staging=M.STAGE+'.staging',audit=AUDIT,stage_name=M.NAME,unit=M.UNIT,actual_output=M.ACTUAL,proposal_output=M.PROPOSAL,query_root=M.QUERY,output_pins={n:pin(b)for n,b in files.items()},proof_pins={n:pin(t.encode())for n,t in bundle['proofs'].items()},query_contract=pin(bundle['query_contract'].encode()))
 query_raw=(E/'root/Query_REPORT.json').read_bytes();need(pin(query_raw)==dict(bytes=42719,sha256='cbabb649ff8f0fb228c9a63130035f63b10b44eb91cb7d5c9ecd28768c58ab84'),'whole actual Query v5 report');qr=json.loads(query_raw)
 q['query_written']=qr['written_files'];q['query_binding']=qr['asset_binding'];q['actual_reports']['query_report']=dict(path=M.QUERY+'/MATERIALIZATION_REPORT.json',**pin(query_raw))
 need((E/'root/Query_BINDING.json').read_bytes()==(Q/'QUERY_ASSET_UNIT_BINDING.json').read_bytes()and ident(q['query_binding'])==pin((Q/'QUERY_ASSET_UNIT_BINDING.json').read_bytes()),'complete actual Query binding equals frozen prepared bytes')
 q['outer_args']=copy.deepcopy(oldq['outer_args']);q['outer_args']['args']=[x.replace(M.OLD_STAGE,M.STAGE)for x in q['outer_args']['args']];q['outer_args']['cwd']=M.STAGE;q['outer_args']['idempotency_key']=q['outer_args']['idempotency_key'].replace(M.OLD_NAME,M.NAME)
 q['outer_launch']=dict(path=AUDIT+'/SOURCE_EXECUTION_ARGS.json',**pin(enc(q['outer_args'])))
 attempt,values=revision_attempt(oldq,oldfiles);q['revision_attempt']=attempt;q['previous_v4_install_packet']=attempt['install_packet']
 values[q['actual_reports']['query_report']['path']]=query_raw
 for row in list(q['query_written'].values())+[q['query_binding']]+contract['all26_control_rows']:
  name=str(pathlib.PurePosixPath(row['path']).relative_to(M.QUERY));b=(Q/name).read_bytes();need(pin(b)==ident(row),'whole actual Query v5 output '+name);values[row['path']]=b
 for item in pre['files']:values[item['row']['path']]=item['utf8'].encode()
 authority=json.loads((W/'ACTUAL_PRELOAD_AUTHORITY.json').read_bytes());report=(W/'ACTUAL_PRELOAD_REPORT.json').read_bytes();need(pin(report)==ident(authority)and hashlib.sha1(b'blob '+str(len(report)).encode()+b'\0'+report).hexdigest()==authority['git_sha'],'whole actual v5 preload authority from root')
 q['actual_preload']=dict(directory=PRELOAD,files={v['name']:v['row']for v in pre['files']},request=dict(path=PRELOAD+'-materialization/REQUEST.original.json',**pin(pre_raw)),report=dict(path=PRELOAD+'-materialization/REPORT.json',**pin(report)))
 values[q['actual_preload']['request']['path']]=pre_raw;values[q['actual_preload']['report']['path']]=report
 by_path={r['path']:copy.deepcopy(r)for r in oldq['fixed_inputs']};keep=set(oldq['cache_paths'])
 for path,b in values.items():
  row=dict(path=path,**pin(b));need(path not in by_path or by_path[path]==row,'one exact full fixed input identity');by_path[path]=row;keep.add(path)
 oldio=json.loads(oldfiles['IO_BINDINGS.json']);io=json.loads(files['IO_BINDINGS.json']);oldrows={r['path']:r for r in oldio['current_inputs']};changed=[r for r in io['current_inputs']if oldrows.get(r['path'])!=r]
 need(len(changed)==28 and sum(oldrows.get(r['path'])==r for r in io['current_inputs'])==319,'all319 unchanged current declarations and28 exact new Query rows')
 need(io['current_input_count']==347 and io['current_input_bytes']==157860302 and len(io['current_inputs'])==347,'all347 current SOURCE input rows')
 for row in changed:need(row['path']in values and row==by_path[row['path']],'all new current declarations are fixed complete actual inputs')
 q['fixed_inputs']=sorted(by_path.values(),key=lambda r:r['path']);q['fixed_input_count']=len(q['fixed_inputs']);q['fixed_input_bytes']=sum(r['bytes']for r in q['fixed_inputs']);q['cache_paths']=sorted(keep)
 q['closed_directories'][M.QUERY]=copy.deepcopy(oldq['closed_directories'][oldq['query_root']]);q['closed_directories'][PRELOAD]=pre['closed_names'];q['closed_directories'][PRELOAD+'-materialization']=['REPORT.json','REQUEST.original.json'];q['closed_directories'][M.OLD_STAGE]=sorted(oldfiles)
 need(all(r in q['fixed_inputs']for r in oldq['fixed_inputs'])and all(q['closed_directories'][p]==v for p,v in oldq['closed_directories'].items()),'all524 previous whole inputs and14 closed directories retained unchanged')
 q['ready']=True
 return source,oldraw,oldq,q,oldfiles,files,bundle,values,oldlaunchraw

def function_source(raw,name):
 node=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name==name)
 return ast.get_source_segment(raw.decode(),node).encode()+b'\n'

def revision_failure_validator(source):
 before=function_source(source,'install_validate_core_failure');prefix=before[:before.index(b" child=prior['core_child'];")]
 prefix=prefix.replace(b'def install_validate_core_failure(',b'def install_validate_revision_failure(').replace(b"q['core_attempt']",b"q['revision_attempt']")
 prefix=prefix.replace(b'v4',b'__FRESH_VERSION__').replace(b'v3',b'v4').replace(b'__FRESH_VERSION__',b'v5')
 prefix=prefix.replace(b"r['phase']=='all five complete original semantic populations'",b"r['phase']=='both complete110 composition orders'")
 prefix=prefix.replace(b"r['error']['message']=='complete authorized original Core exit0'",b"r['error']['message']=='whole frozen matching revision contract'")
 prefix=prefix.replace(b"r['HIA_interpreter_executed']is True and r['model_replayed']is True",b"r['HIA_interpreter_executed']is False and r['model_replayed']is False")
 prefix=prefix.replace(b'actual v4 passed through physical and Query execution without inherited qualification',b'actual v4 stopped before HIA and model execution with no inherited qualification')
 prefix=prefix.replace(b'2354546965958315143',b'18269621972674958815')
 line=next(x for x in prefix.splitlines(keepends=True)if x.startswith(b' phases=['))
 phases=['all220_and28component_and163query_inputs_complete','all110_original_FP8_query_and_current_root_orders_and_inverses']
 prefix=prefix.replace(line,(' phases='+repr(phases)+'\n').encode())
 prefix=prefix.replace(b'all real v4 phases including completed Query preserved',b'all two real v4 phases preserved before the failing revision guard')
 prefix=prefix.replace(b'genuine original Core collection failure',b'genuine frozen matching revision failure').replace(b'exact v4 Core parent error',b'exact v4 frozen revision error')
 suffix=(W/'REVISION_FAILURE_SUFFIX.exact_raw.py.txt').read_bytes();result=prefix+suffix;ast.parse(result)
 save('REVISION_FAILURE_VALIDATOR.py.txt',result)
 save('REVISION_FAILURE_VALIDATOR_COMPLETE_DERIVATION.json',enc(dict(schema='r54.matching.actual-revision-failure-validator.complete-derivation.v1',before=dict(pin(before),whole_utf8=before.decode()),after=dict(pin(result),whole_utf8=result.decode()),whole_original_core_validator_retained_in_production=True,original_parent_terminal_and_raw_custody_checks_retained=True,known_new_failure_has_no_child=True)))
 return result

def main():
 source,oldraw,oldq,q,oldfiles,files,bundle,values,oldlaunchraw=build()
 qraw=enc(q);packet=enc(dict(request=q));need(len(packet)<1048576,'entire packet stays below original one MiB')
 p=M.Patch('MATERIALIZE_SOURCE27.v5.py',source)
 oldpre=function_source(source,'install_validate_current_preload');currentpre=oldpre.replace(b'def install_validate_current_preload(',b'def install_validate_v5_preload(').replace(b'963107',str(sum(r['bytes']for r in q['actual_preload']['files'].values())).encode()).replace(b'complete-preload.v4',b'complete-preload.v5')
 need(oldpre.count(b'963107')==3 and oldpre.count(b'complete-preload.v4')==1,'all original v4 preload literal sites')
 failure=revision_failure_validator(source);binding=(W/'EXACT_REVISION_BINDING_VALIDATOR.py.txt').read_bytes();ast.parse(binding)
 p.edit(b'def derive_install(read_row,packet):\n',failure+b'\n\n'+binding+b'\n\n'+currentpre+b'\n\ndef derive_install(read_row,packet):\n','add exact v4 failure, current revision-consumer, and v5 preload validators')
 oldcall="previous_preload=install_validate_actual_preload(previous_q,cached);actual_preload=install_validate_current_preload(q,cached);core_failure=install_validate_core_failure(q,cached)"
 newcall="previous_preload=install_validate_actual_preload(previous_q,cached);previous_v4_q=parse(cached[q['previous_v4_install_packet']['path']])['request'];previous_v4_preload=install_validate_current_preload(previous_v4_q,cached);actual_preload=install_validate_v5_preload(q,cached);core_failure=install_validate_core_failure(q,cached);revision_failure=install_validate_revision_failure(q,cached);revision_binding=install_validate_exact_revision_bindings(q,files,cached)"
 p.edit(oldcall,newcall,'retain all earlier actual failure/preload gates and add the actual v4 revision failure plus exact current guards')
 p.edit('157859213','157860302','all347 complete current-input bytes after new Query inverse propagation',2)
 p.edit('core_failure=core_failure,whole_input_rows=reads','core_failure=core_failure,previous_v4_preload=previous_v4_preload,revision_failure=revision_failure,revision_binding=revision_binding,whole_input_rows=reads','retain every previous proof and add current exact binding evidence')
 p.assign('INSTALL_SPEC_PIN',pin(qraw));p.assign('INSTALL_PACKET_PIN',pin(packet));proof=p.proof()
 a,b=M.defs(source),M.defs(p.body);need([n for n in a if a[n]!=b[n]]==['derive_install']and set(b)-set(a)=={'install_validate_revision_failure','install_validate_exact_revision_bindings','install_validate_v5_preload'},'all original reader, transaction, closure, resource, and failure functions unchanged except explicit derive wiring')
 cumulative=json.loads((OLD/'CUMULATIVE_ORIGINAL_WHOLE_SOURCE_INVERSE.json').read_bytes());need(cumulative['after']['whole_utf8'].encode()==source,'whole previous41-edit installer authority');base=len(cumulative['edits'])
 for i,e in enumerate(proof['edits'],1):e=copy.deepcopy(e);e['ordinal']=base+i;cumulative['edits'].append(e)
 cumulative['after']=dict(pin(p.body),whole_utf8=p.body.decode());M.verify_inverse(cumulative)
 oldlaunch=json.loads(oldlaunchraw);launch=copy.deepcopy(oldlaunch);launch['args'][-1]=p.body.decode();launch['stdin']=packet.decode();launch['idempotency_key']='r54-matching-inspection-source-complete-install-v5'
 need({k:v for k,v in launch.items()if k not in('args','stdin','idempotency_key')}=={k:v for k,v in oldlaunch.items()if k not in('args','stdin','idempotency_key')},'all original35s/256MiB tool fields and environment unchanged')
 outputs={n:save(n,v)for n,v in{'MATERIALIZE_SOURCE27.v5.py':p.body,'SOURCE_INSTALL_REQUEST.json':qraw,'SOURCE_INSTALL_PACKET.json':packet,'SOURCE_INSTALL_EXECUTION_ARGS.json':enc(launch),'SOURCE_EXECUTION_ARGS.json':enc(q['outer_args']),'SOURCE_INSTALL_WHOLE_SOURCE_INVERSE.json':enc(proof),'CUMULATIVE_ORIGINAL_WHOLE_SOURCE_INVERSE.json':enc(cumulative),'CURRENT_V5_PRELOAD_VALIDATOR.py.txt':currentpre}.items()}
 outputs['request_inverse']=envelope('SOURCE_INSTALL_REQUEST_WHOLE_INVERSE.zlib_base64.json',dict(schema='r54.matching.source-v4-v5.complete-install-request-inverse.v1',before=dict(pin(oldraw),whole_utf8=oldraw.decode()),after=dict(pin(qraw),whole_utf8=qraw.decode()),changed_top_level_fields=sorted(k for k in set(oldq)|set(q)if oldq.get(k)!=q.get(k)),all_original524_fixed_inputs_retained=True,all_original14_closed_directories_retained=True))
 outputs['launch_inverse']=envelope('SOURCE_INSTALL_LAUNCH_WHOLE_INVERSE.zlib_base64.json',dict(schema='r54.matching.source-v4-v5.complete-install-launch-inverse.v1',before=dict(pin(oldlaunchraw),whole_utf8=oldlaunchraw.decode()),after=dict(pin(enc(launch)),whole_utf8=enc(launch).decode()),changed_top_level_fields=['args','idempotency_key','stdin'],all_original_resources_unchanged=True))
 save('SOURCE_OUTER_WHOLE_INVERSE.json',enc(dict(schema='r54.matching.source-v4-v5.complete-outer-inverse.v1',before=dict(pin(enc(oldq['outer_args'])),whole_utf8=enc(oldq['outer_args']).decode()),after=dict(pin(enc(q['outer_args'])),whole_utf8=enc(q['outer_args']).decode()),changed_top_level_fields=['args','cwd','idempotency_key'],original_resources_unchanged=True)))
 summary=dict(schema='r54.matching.source-v5.installer-preparation.v1',status='READY_FOR_ROOT_REVIEW_NOT_EXECUTED',fixed_input_count=q['fixed_input_count'],fixed_input_bytes=q['fixed_input_bytes'],pure_read_count=q['fixed_input_count']+8,expected_actual_read_count=q['fixed_input_count']*2+8,closed_directories=q['closed_directories'],complete_outputs=27,complete_inverses=21,AST=16,unchanged_complete_functions=sorted(n for n in a if a[n]==b[n]),new_functions=sorted(set(b)-set(a)),direct_inverse_steps=len(proof['edits']),cumulative_original_inverse_steps=len(cumulative['edits']),actual_Query_report=q['actual_reports']['query_report'],actual_preload=q['actual_preload'],actual_v4_installation=q['revision_attempt']['install_report'],actual_v4_failure=q['revision_attempt']['files']['report'],resource=q['resource'],SOURCE_resource=q['SOURCE_resource'],outer_resource=q['outer_resource'],outputs=outputs,local_full_fixed_input_derive_executed=False,H_executed=False,SOURCE_executed=False,full_SOURCE_admission=None)
 print(json.dumps(save('HANDOFF.prepared.json',enc(summary)),sort_keys=True))

if __name__=='__main__':main()
