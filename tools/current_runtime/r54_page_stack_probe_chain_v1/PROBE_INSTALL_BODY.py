def inverse_whole(inv):
 before=inv['before']['whole_utf8'].encode();after=inv['after']['whole_utf8'].encode()
 need(pin(before)=={k:inv['before'][k]for k in('bytes','sha256')}and pin(after)=={k:inv['after'][k]for k in('bytes','sha256')},'whole inverse endpoints')
 value=before
 for e in inv['steps']:
  at,old,new=e['offset'],e['removed'].encode(),e['inserted'].encode()
  need(pin(value)==e['before']and value[at:at+len(old)]==old,'exact original inverse before and range')
  value=value[:at]+new+value[at+len(old):];need(pin(value)==e['after'],'complete inverse intermediate')
 need(value==after,'complete forward result')
 for e in reversed(inv['steps']):
  at,old,new=e['offset'],e['removed'].encode(),e['inserted'].encode()
  need(value[at:at+len(new)]==new,'complete reverse replacement range');value=value[:at]+old+value[at+len(new):]
 need(value==before,'whole original source restored')
 return before,after

def payload(q):
 need(set(q)=={'schema','root','package','external','controller_resources'},'closed installation request')
 need(q['schema']=='r54.copy-phase64.probe-installation.v1'and q['root']==OUTPUT_ROOT,'fixed create-only probe root')
 need(q['controller_resources']==dict(cpu_seconds=15,alarm_seconds=30,memory_bytes=256<<20,outer_seconds=35,nice=19),'original pure materialization limits')
 envelope=q['package'];need(set(envelope)=={'compressed','decoded','data_base64'},'closed compressed input')
 compressed=base64.b64decode(envelope['data_base64'],validate=True)
 need(pin(compressed)==envelope['compressed']and len(compressed)<=1048576,'complete bounded compressed payload')
 z=zlib.decompressobj();raw=z.decompress(compressed,16<<20)
 need(not z.unconsumed_tail,'decoded payload within fixed16MiB');raw+=z.flush()
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==envelope['decoded'],'complete single stream, no trailing bytes')
 need(raw.decode('utf-8').encode('utf-8')==raw,'whole UTF8 payload')
 data=json.loads(raw)
 need(enc(data)==raw,'canonical whole JSON has no duplicate keys or trailing text')
 need(set(data)=={'schema','files','manifest','runner_inverse','readme'}and data['schema']=='r54.copy-phase64.complete-probe-install-payload.v1','closed complete payload')
 files={}
 for name,entry in data['files'].items():
  p=pathlib.PurePosixPath(name)
  need(not p.is_absolute()and '..'not in p.parts and p.as_posix()==name and all(part not in('','.','..')for part in name.split('/')),'ordinary exact relative file')
  need(name not in files and name not in('REPORT.json','HANDOFF.json','INSTALLER.py','INSTALL_REQUEST.json'),'one declared input file')
  need(set(entry)=={'bytes','sha256','whole_utf8'},'closed whole UTF8 file record')
  value=entry['whole_utf8'].encode();need(pin(value)=={k:entry[k]for k in('bytes','sha256')},'complete file pin: '+name);files[name]=value
 manifest=data['manifest'];need(files['CONTROLS.json']==enc(manifest),'entire manifest exact canonical byte form')
 expected={name.removeprefix('payload/'):pin(b)for name,b in files.items()if name.startswith('payload/')}
 need(manifest['files']==expected and manifest['root']==OUTPUT_ROOT+'/payload'and manifest['families']=={'copy112':112,'fixed208':208},'all payload files exactly represented')
 before,after=inverse_whole(data['runner_inverse']);need(after==files['payload/RUN_PROBE.py'],'runner whole inverse binds actual staged file')
 def functions(raw):
  lines=raw.decode().splitlines(keepends=True)
  return{n.name:''.join(lines[n.lineno-1:n.end_lineno]).encode()for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
 old,new=functions(before),functions(after)
 need(all(old[n]==new[n]for n in('pin','enc','read','put','tree','finish_watch')),'all six original physical helpers byte-identical')
 inverse_count=1
 for name,b in files.items():
  if name.endswith('WHOLE_INVERSE.json'):
   inverse_whole(json.loads(b));inverse_count+=1
 plan=json.loads(files['payload/FIXED208_PLAN.json'])
 inv=json.loads(files['payload/FIXED208_PLAN_WHOLE_INVERSE.json']);original=json.loads(inv['before']['whole_utf8'])
 need(pin(inv['before']['whole_utf8'].encode())==manifest['original_fixed208_plan'],'original full208 plan pinned')
 original['owner_path']=OUTPUT_ROOT+'/payload/helpers/owner_observer.py';need(plan==original and len(plan['cases'])==208,'all original208 fields retained')
 copyplan=json.loads(files['payload/COPY112_PLAN.json']);need(len(copyplan['cases'])==copyplan['count']==112 and len({c['id']for c in copyplan['cases']})==112,'full new112 plan')
 syntax={}
 for name,b in files.items():
  if name.endswith('.py'):ast.parse(b,filename=name);compile(b,name,'exec');syntax[name]=pin(b)
 roles=('copy112-torch','copy112-legacy','copy112-current','fixed208-torch','fixed208-legacy','fixed208-current','copy112-matching')
 for role in roles:
  qn='requests/'+role+('.ready.json'if role.endswith('-torch')else'.unbound.json')
  ln='launches/'+role+('.ready.json'if role.endswith('-torch')else'.unbound.json')
  rq=json.loads(files[qn]);launch=json.loads(files[ln])
  need(rq['role']==role and rq['ready']is role.endswith('-torch')and rq['reference']is None,'native unbound until new actual reference')
  need(rq['controls']==dict(path=OUTPUT_ROOT+'/CONTROLS.json',**pin(files['CONTROLS.json'])),'request exactly binds entire control manifest')
  need(launch['stdin']==files[qn].decode()and launch['args']==['-I','-S','-B',OUTPUT_ROOT+'/payload/RUN_PROBE.py'],'complete new child request/entry')
  need(launch['timeout_seconds']==420 and launch['memory_max_bytes']==4<<30 and launch['nice']==19 and launch['env']=={},'explicit new outer420/4GiB/Nice19 wrapper')
  need('cpu_quota_percent'not in launch and 'cpu_quota'not in launch,'no CPU quota added')
 return files,manifest,syntax,inverse_count

qraw=sys.stdin.buffer.read();need(pin(qraw)==REQUEST_PIN,'entire frozen probe installation request')
q=json.loads(qraw);out=Path(OUTPUT_ROOT);phase='prepare';sys.addaudithook(audit)
need(out.is_absolute()and out.parent.is_dir()and out.parent.resolve(strict=True)==out.parent and not out.exists(),'new exact control directory only')
files,manifest,syntax,inverse_count=payload(q)
S=json.loads(read(q['external']['source_index']['path'],q['external']['source_index']))
CR=json.loads(read(q['external']['cold_report']['path'],q['external']['cold_report']))
M=json.loads(read(q['external']['machine_report']['path'],q['external']['machine_report']))
need(len(S['source82'])==82 and len(S['client14'])==len(S['canonical_client14'])==14 and len(S['limits'])==14,'complete current110 source metadata')
need(CR['status']=='PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD'and CR['source_index']==q['external']['source_index']
 and CR['all65_children_completed']is True and len(CR['children'])==65,'actual complete original65')
need(M['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and M['units_decoded']==64
 and M['source_index']==q['external']['source_index']and M['native']==CR['native']and M['original65']==CR['build'],'exact current machine source/native/build relationship')
need(CR['native']['bytes']<=S['limits']['image_bytes']==16777216,'unchanged original16MiB image cap')
finish_watch();phase='publish';out.mkdir(mode=0o700)
written={n:put(out/n,b)for n,b in sorted(files.items())}
for n,row in written.items():need(read(row['path'],row)==files[n],'complete installed file readback')
tree(out/'payload',manifest['files']);finish_watch()
argv=Path('/proc/self/cmdline').read_bytes().split(b'\0');need(argv[-1]==b''and len(argv)==7 and argv[1:5]==[b'-I',b'-S',b'-B',b'-c'],'actual frozen Python installation invocation')
put(out/'INSTALLER.py',argv[5]);put(out/'INSTALL_REQUEST.json',qraw)
report=dict(schema='r54.copy-phase64.probe-installation.actual.v1',status='PASS_COMPLETE_PROBE_CONTROLS_ONLY',files=written,
 python_AST_and_compile=syntax,complete_whole_inverses=inverse_count,original_fixed208=208,new_copy112=112,
 existing_source=q['external'],complete_inputs=watch,reference_executed=False,native_executed=False,
 all_five_native_requests_unbound=True,resources=q['controller_resources'],qualification=None)
rp=put(out/'REPORT.json',enc(report));hp=put(out/'HANDOFF.json',enc(dict(status=report['status'],report=rp,
 ready_reference_launches=[written['launches/'+n+'.ready.json']for n in('copy112-torch','fixed208-torch')],
 five_native_requests_unbound=True,qualification=None)))
print(json.dumps(dict(status=report['status'],report=rp,handoff=hp,files=len(written),python_AST=len(syntax)),sort_keys=True),flush=True)
