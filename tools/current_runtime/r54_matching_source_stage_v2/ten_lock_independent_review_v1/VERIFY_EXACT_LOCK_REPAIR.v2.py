"""Independent read-only replay of the exact ten-file SOURCE27 installation repair."""
import ast,base64,copy,hashlib,json,os,resource,signal,time,types,zlib
from pathlib import Path
HERE=Path(__file__).parent
ROOT=Path('/dev/shm/heptatorch-d5c0a953b5f8-work/source/source-retry')
OLD=ROOT/'install'
NEW=ROOT/'install-locks-v3'
PREVIOUS=HERE.parent/'source27-review-v1'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(v):return {k:v[k]for k in ('bytes','sha256')}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def mod(name,raw,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),'exec'),m.__dict__);return m
def top(raw):
 lines=raw.splitlines(True)
 return {n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def persist(name,raw):
 p=HERE/name
 with p.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw,'entire independent artifact readback '+name)
 return dict(path=name,**pin(raw),git_blob_sha=gitsha(raw))
def main():
 start=time.monotonic_ns();cpu=time.process_time_ns();resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 publication_raw=(ROOT/'LOCKS_PUBLICATION_LIST.json').read_bytes();publication=json.loads(publication_raw);data={};read_rows=[]
 need(len(publication)==33 and len({x['path']for x in publication})==33,'complete33 frozen repair files')
 for r in publication:
  b=Path(r['local']).read_bytes();need(pin(b)==ident(r),'full frozen repair bytes '+r['path']);data[r['path']]=b;read_rows.append(dict(path=r['path'],**pin(b),git_blob_sha=gitsha(b)))
 code=data['install-locks-v3/MATERIALIZE_SOURCE27_RETRY.v3.py'];oldcode=(OLD/'MATERIALIZE_SOURCE27_RETRY.v2.py').read_bytes()
 need(pin(code)==dict(bytes=63214,sha256='70722416f13eec97d92309959111acd6792eebf2ca9ad26de7b73211dcda3635')and pin(oldcode)==dict(bytes=63214,sha256='ef50fcf1890503a6a86a26679b82b0d9a0991d18b97a95b96252c8d6d84751f2'),'both full executable identities')
 need(top(code)==top(oldcode)and len(top(code))==25,'all25 complete functions and classes byte-identical')
 checkraw=(PREVIOUS/'VERIFY_SOURCE27.v2.py').read_bytes();need(pin(checkraw)==dict(bytes=19812,sha256='1fa86acaec66544ab9357fbfb182eccd849bbb33b63a4370c67ba5c117841e5e'),'exact previously frozen complete inverse verifier')
 R=mod('_exact_inverse_verifier',checkraw,PREVIOUS/'VERIFY_SOURCE27.v2.py');I=mod('_exact_lock_installer',code,NEW/'MATERIALIZE_SOURCE27_RETRY.v3.py')
 direct=json.loads(data['install-locks-v3/SOURCE_INSTALL_WHOLE_SOURCE_INVERSE.json']);cumulative=json.loads(data['install-locks-v3/CUMULATIVE_ORIGINAL_WHOLE_SOURCE_INVERSE.json'])
 inverses=[R.source_inverse(direct,'direct2'),R.source_inverse(cumulative,'cumulative27')]
 need(inverses[0]['full_steps']==2 and inverses[1]['full_steps']==27 and direct['before']['whole_utf8'].encode()==oldcode and direct['after']['whole_utf8'].encode()==cumulative['after']['whole_utf8'].encode()==code,'whole direct and cumulative source inverses')
 edits=direct['edits'];need(all(e['before_utf8'].startswith(('INSTALL_SPEC_PIN=','INSTALL_PACKET_PIN='))and e['after_utf8'].startswith(('INSTALL_SPEC_PIN=','INSTALL_PACKET_PIN='))for e in edits),'exactly two module-level identity literals')
 packet_raw=data['install-locks-v3/SOURCE_INSTALL_PACKET.json'];packet=I.parse(packet_raw);q=packet['request'];oldq=I.parse((OLD/'SOURCE_INSTALL_REQUEST.json').read_bytes());oldpacket=I.parse((OLD/'SOURCE_INSTALL_PACKET.json').read_bytes())
 need(pin(packet_raw)==I.INSTALL_PACKET_PIN and pin(enc(q))==I.INSTALL_SPEC_PIN and enc(q)==data['install-locks-v3/SOURCE_INSTALL_REQUEST.json'],'all complete packet/request identities')
 changed=sorted(k for k in q.keys()|oldq.keys()if q.get(k)!=oldq.get(k));need(changed==['closed_directories','fixed_input_count','fixed_inputs'],'only exact membership and inventory changes')
 need(q['fixed_input_count']==len(q['fixed_inputs'])==362 and oldq['fixed_input_count']==352 and q['fixed_input_bytes']==oldq['fixed_input_bytes']==77278922,'exact new input count with no byte increase')
 oldrows={r['path']:r for r in oldq['fixed_inputs']};newrows={r['path']:r for r in q['fixed_inputs']}
 need(len(oldrows)==352 and len(newrows)==362 and all(newrows[p]==r for p,r in oldrows.items()),'every original352 whole row preserved')
 added=[r for r in q['fixed_inputs']if r['path']not in oldrows];locks=json.loads(data['install-locks-v3/EXACT_TEN_LOCK_ROWS.json']);need(added==locks and len(locks)==10 and all(ident(r)==pin(b'')for r in locks),'only ten fixed empty-file rows added')
 proof0=json.loads(data['install-locks-v3/INVENTORY_REPAIR_PROOF.json']);diag_raw=proof0['actual_diagnostic_original_utf8'].encode();need(pin(diag_raw)==dict(bytes=16575,sha256='122db81b823883dc95004ab1e327b2355eb480fadc45ed6914248b509ed927e7')and gitsha(diag_raw)=='57456ebf1c828f8b72f0270348a64a12fef0ff38','complete actual six-directory diagnostic including integer lexemes')
 need(data['actual-predecessor/ACTUAL_DIRECTORY_DIAGNOSTIC.json']==diag_raw,'exact archived diagnostic bytes')
 diag=json.loads(diag_raw);dirs=diag['directories'];need(len(dirs)==6,'six original closed directories')
 differences=[d for d in dirs if d['extra']or d['missing']];need(len(differences)==1,'one actual differing directory')
 d=differences[0];root=d['root'];need(d['missing']==[]and d['expected_count']==11 and d['actual_count']==21,'exact11-to21 actual closed inventory')
 actual_locks=[dict(path=root+'/'+x['name'],bytes=x['bytes'],sha256=x['sha256'])for x in d['extra']];need(actual_locks==locks,'all ten file identities derived from full actual diagnostic')
 need(q['closed_directories'][root]==d['members']and sorted(q['closed_directories'][root])==sorted(oldq['closed_directories'][root]+[Path(r['path']).name for r in locks]),'exact actual closed membership without wildcard')
 need({k:v for k,v in q['closed_directories'].items()if k!=root}=={k:v for k,v in oldq['closed_directories'].items()if k!=root},'other five directories identical')
 mi=json.loads(data['install-locks-v3/SOURCE_INSTALL_REQUEST_WHOLE_METADATA_INVERSE.json']);need(mi['before']['whole_utf8'].encode()==enc(oldq)and mi['after']['whole_utf8'].encode()==enc(q)and ident(mi['before'])==pin(enc(oldq))and ident(mi['after'])==pin(enc(q))and mi['changed_top_level_fields']==changed,'complete exact request inverse endpoints and three fields')
 request_reverse=copy.deepcopy(q)
 for k in changed:request_reverse[k]=copy.deepcopy(oldq[k])
 need(enc(request_reverse)==enc(oldq),'whole request reverse equality')
 li=I.parse(data['install-locks-v3/SOURCE_INSTALL_LAUNCH_WHOLE_INVERSE.zlib_base64.json']);comp=base64.b64decode(li['data_base64'],validate=True);need(pin(comp)==li['compressed'],'whole launch inverse compressed pin');z=zlib.decompressobj();dec=z.decompress(comp,li['decoded']['bytes']+1);need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(dec)==li['decoded'],'bounded complete launch inverse')
 launch_inverse=I.parse(dec);inverses.append(R.source_inverse(launch_inverse,'launch'));launch=I.parse(data['install-locks-v3/SOURCE_INSTALL_EXECUTION_ARGS.json']);oldlaunch=I.parse((OLD/'SOURCE_INSTALL_EXECUTION_ARGS.json').read_bytes())
 need(launch_inverse['before']['whole_utf8'].encode()==enc(oldlaunch)and launch_inverse['after']['whole_utf8'].encode()==enc(launch),'complete old and new launch')
 need(sorted(k for k in launch.keys()|oldlaunch.keys()if launch.get(k)!=oldlaunch.get(k))==['args','idempotency_key','stdin'],'only full code, packet, and fresh key changed')
 need(launch['args']==['-I','-S','-B','-c',code.decode()]and launch['stdin'].encode()==packet_raw and launch['idempotency_key']=='r54-matching-inspection-source27-retry-v3-exact-ten-locks','exact single launch projection')
 need(q['resource']==dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456)and launch['memory_max_bytes']==268435456 and launch['timeout_seconds']==35 and q['SOURCE_resource']==dict(timeout_seconds=180,memory_max_bytes=2147483648)and q['outer_resource']==dict(timeout_seconds=420,memory_max_bytes=2147483648,nice=19),'all three distinct original resource envelopes')
 need(data['install-locks-v3/SOURCE_EXECUTION_ARGS.json']==(OLD/'SOURCE_EXECUTION_ARGS.json').read_bytes(),'whole SOURCE execution remains byte-identical')
 F=mod('_locks_real_input_fixture',data['SOURCE27_LOCKS_LOCAL_INPUT_FIXTURE.py'],ROOT/'SOURCE27_LOCKS_LOCAL_INPUT_FIXTURE.py');table=F.build(q)
 need(set(table)==set(newrows)and all(pin(b)==ident(newrows[p])for p,b in table.items()),'all362 actual local input bytes pinned')
 gr=Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/ORIGINAL_NO_EFFECTS.py').read_bytes();need(pin(gr)==dict(bytes=2346,sha256='54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9'),'entire original NoEffects');G=mod('_lock_noeffects',gr,'<original NoEffects>');reads=[]
 def read(row):reads.append(dict(row));return table[row['path']]
 with G.NoEffects()as guard:files,proof=I.derive_install(read,packet)
 need(not guard.events and guard.stdout.getvalue()==guard.stderr.getvalue()=='','complete production derivation has no external effects')
 need(reads==q['bundle_parts']+q['fixed_inputs']and len(reads)==370 and sum(r['bytes']for r in reads)==78223686,'all370 actual ordered whole reads')
 need(len(files)==27 and all(b==(ROOT/'stage'/n).read_bytes()for n,b in files.items()),'all27 production payloads unchanged')
 recorded=I.parse(data['install-locks-v3/SOURCE_INSTALL_LOCAL_CHECK.json']);need(recorded['positive']['proof']==pin(enc(proof))and len(proof['whole_inverse_checks'])==21 and len(proof['AST'])==16,'complete deterministic proof byte identity')
 negatives=[]
 for row in locks:
  for mode in ('nonempty','missing'):
   key=row['path'];saved=table[key];need(saved==b'','whole original empty file');reads.clear()
   if mode=='nonempty':table[key]=b'x'
   else:del table[key]
   try:
    with G.NoEffects()as guard:
     try:I.derive_install(read,packet)
     except (ValueError,KeyError)as error:actual=dict(type=type(error).__name__,message=str(error))
     else:raise AssertionError('accepted exact-lock corruption')
    need(not guard.events and guard.stdout.getvalue()==guard.stderr.getvalue()=='','lock rejection has no effects')
    expected='every complete fixed installation input'if mode=='nonempty'else repr(key)
    need(actual['message']==expected,'specific unweakened lock refusal')
    negatives.append(dict(path=key,mode=mode,error=actual,reads=len(reads),effects=0))
   finally:table[key]=saved
 fs=[]
 for name in ('positive','original_closed_failure','unlisted_extra_lock'):
  raw=data['install-locks-v3/FILESYSTEM_'+name+'.json'];v=I.parse(raw);base=Path(v['fixture_root']);actualroot=base/Path(root).relative_to('/');expected=q['closed_directories'][root]if name!='original_closed_failure'else oldq['closed_directories'][root]
  try:I.closed_tree(actualroot,expected)
  except ValueError as e:
   need(name!='positive'and str(e)=='closed entire110 source membership','exact original closed membership refusal');refusal=str(e)
  else:need(name=='positive','unlisted extra rejected');refusal=None
  need(v['actual_install_main_called']and v['all_original_resource_calls_executed']and v['complete_original_inputs_unchanged'],'retained real install_main evidence')
  if name=='positive':
   need(v['runtime_whole_reads']==732 and len(v['publish_calls'])==1,'two complete362 input passes plus8 parts')
   report_raw=Path(v['actual_report']['path']).read_bytes();need(pin(report_raw)==ident(v['actual_report']),'whole recorded positive report');mainreport=I.parse(report_raw);need(all(mainreport[k]==value for k,value in proof.items())and len(mainreport['runtime_input_readback'])==732,'all deterministic proof fields retained in actual main result')
   stage=base/Path(q['stage']).relative_to('/');need({p.relative_to(stage).as_posix()for p in stage.rglob('*')if p.is_file()}==set(files)and all((stage/n).read_bytes()==b for n,b in files.items()),'entire prior local atomic stage27 full readback')
  else:
   need(v['publish_calls']==[]and v['error']==dict(type='ValueError',message='closed entire110 source membership'),'original actual failure reproduced unchanged')
   need(all(not(base/Path(q[k]).relative_to('/')).exists()for k in ('stage','staging','audit','proposal_output','actual_output')),'both local rejection cases preserve all five absent destinations')
  fs.append(dict(scenario=name,recorded=pin(raw),closed_tree_reexecuted=True,actual_rejection=refusal,install_main_reexecuted=False))
 proof_row=persist('COMPLETE_DERIVE_PROOF.json',enc(proof))
 result=dict(schema='r54.source27.exact-ten-lock-independent-review.v1',status='PASS_EXACT_TEN_FILE_REPAIR_AND_COMPLETE_PRODUCTION_DERIVATION',input_files=read_rows,original_review=dict(git_blob_sha='ea725376d3503e6b5bc01c48d3a90127f639f5b3',bytes=8747,sha256='40a77db27367f927437e773d341eb104295b15b5db1559ce0083a84d73c36013'),controller=pin(code),all25_function_class_bodies_identical=True,source_inverses=inverses,request_changes=changed,whole_lock_rows=locks,actual_diagnostic=pin(diag_raw),six_exact_directories=True,all_original352_inputs_preserved=True,inputs362_bytes77278922=True,actual_ordered_read_count=370,actual_runtime_reads_in_retained_main=732,stage27={n:pin(b)for n,b in sorted(files.items())},proof=proof_row,all21_production_inverses_and16AST=True,all20_exact_lock_negatives=negatives,retained49_negative_controls=recorded['negative_controls'],real_filesystem_results_rechecked=fs,resource=q['resource'],SOURCE_resource=q['SOURCE_resource'],outer_resource=q['outer_resource'],H_executed=False,install_main_reexecuted=False,SOURCE_executed=False,model_executed=False,native_executed=False,full_SOURCE_admission=None,elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 report=persist('COMPLETE_LOCK_REPAIR_REVIEW.json',enc(result));signal.alarm(0)
 print(json.dumps(dict(status=result['status'],files=len(read_rows),inputs=362,reads=370,controls=len(negatives),functions_unchanged=25,stage=27,AST=16,report=report,elapsed_ns=result['elapsed_ns'],cpu_ns=result['cpu_ns']),sort_keys=True))
if __name__=='__main__':main()
