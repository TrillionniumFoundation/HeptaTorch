def payload(q):
 need(set(q)=={'schema','root','package','resources'},'closed linker installation request')
 need(q['schema']=='r54.page-stack.linker-create-only-installation.v1'and q['root']==OUTPUT_ROOT,'fixed create-only linker root')
 need(q['resources']==dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,memory_max_bytes=256<<20,nice=19),'original pure installation resources')
 envelope=q['package'];need(set(envelope)=={'compressed','decoded','data_base64'},'closed compressed input')
 compressed=base64.b64decode(envelope['data_base64'],validate=True)
 need(base64.b64encode(compressed).decode()==envelope['data_base64']and pin(compressed)==envelope['compressed']and len(compressed)<=1048576,'whole bounded canonical compressed payload')
 z=zlib.decompressobj();raw=z.decompress(compressed,16<<20)
 need(not z.unconsumed_tail,'decoded payload within original16MiB');raw+=z.flush()
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==envelope['decoded'],'one complete zlib stream, no trailing bytes')
 need(raw.decode('utf-8').encode('utf-8')==raw,'complete UTF8 payload')
 data=json.loads(raw);need(enc(data)==raw,'canonical complete JSON without duplicate keys or trailing text')
 need(set(data)=={'schema','files'}and data['schema']=='r54.page-stack.linker-control-payload.v1','closed exact control payload')
 need(set(data['files'])==set(EXACT_FILES)and len(data['files'])==14,'all14 fixed file identities')
 files={}
 for name,entry in data['files'].items():
  need(name==pathlib.PurePosixPath(name).name and name not in('','.','..')and '/'not in name and '\\'not in name,'fixed flat filename')
  need(set(entry)=={'bytes','sha256','encoding','content'},'whole declared content record')
  if name=='bootstrap.tar.xz':
   need(entry['encoding']=='base64','only exact capsule is binary')
   b=base64.b64decode(entry['content'],validate=True);need(base64.b64encode(b).decode()==entry['content'],'canonical full capsule base64')
  else:
   need(entry['encoding']=='utf-8','all other whole files are UTF8');b=entry['content'].encode()
  need(pin(b)=={k:entry[k]for k in('bytes','sha256')}=={k:EXACT_FILES[name][k]for k in('bytes','sha256')},'complete fixed file '+name)
  need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==EXACT_FILES[name]['git_blob'],'full Git blob identity '+name)
  files[name]=b
 before,after=inverse_whole(json.loads(files['BUILD_WHOLE_INVERSE.json']))
 need(before==files['ORIGINAL_BUILD.py']and after==files['BUILD.py'],'whole14-step builder forward/reverse binds installed source')
 inv=json.loads(files['BUILD_WHOLE_INVERSE.json']);need(len(inv['steps'])==14,'all14 exact builder edits')
 block=inv['entire_original_four_process_block'];b=block['whole_utf8'].encode()
 need(pin(b)=={k:block[k]for k in('bytes','sha256')}and before.count(b)==after.count(b)==1,'whole original4-process build block unchanged')
 def module(name,b):
  scope={'__name__':'_exact_'+name,'__file__':OUTPUT_ROOT+'/'+name+'.py'}
  exec(compile(b,scope['__file__'],'exec',dont_inherit=True,optimize=0),scope);return scope
 bs=module('bootstrap',files['bootstrap.py'])
 bootstrap_files,bootstrap_manifest=bs['admit'](files['bootstrap.tar.xz'])
 need(len(bootstrap_files)==12 and bootstrap_manifest['compiler_rebuilt']is False and bootstrap_manifest['bridge_rebuilt']is False,'all12 original retained bootstrap files')
 image=module('image16_source',files['image16_source.py'])
 parent,parent_proof=image['transform'](files['entropy.hepta'])
 need(parent==files['PARENT_SOURCE.hepta'],'entire original Image16 source rederived')
 page=module('page_stack_source',files['page_stack_source.py'])
 candidate,proof=page['derive'](parent)
 need(candidate==files['CANDIDATE_SOURCE.hepta']and enc(proof)==files['PAGE_STACK_WHOLE_INVERSE.json'],'complete current source and all2 source inverses')
 need(proof['unchanged_complete_functions']==42 and len(proof['functions'])==44,'all44 definitions and42 whole unchanged bodies')
 need(proof['maximum_stack_bytes']==8388608 and proof['maximum_path_bytes']==8384512 and proof['reserve_bytes']==proof['guard_bytes_each']==4096,'original stack upper bound and exact guards')
 syntax={}
 for name,b in files.items():
  if name.endswith('.py'):ast.parse(b,filename=name);compile(b,name,'exec');syntax[name]=pin(b)
 launch=json.loads(files['BUILD_LAUNCH.ready.json']);plan=json.loads(files['BUILD_PLAN.json'])
 need(plan['control_root']==OUTPUT_ROOT and plan['build_resources']==dict(outer_seconds=600,memory_max_bytes=4<<30,nice=19,new_explicit_outer_envelope=True,original_per_tool_seconds=120,native_children=4),'explicit new4-tool envelope and original child120')
 need(launch['args']==['-I','-S','-B',OUTPUT_ROOT+'/BUILD.py','--repo',OUTPUT_ROOT,'--bootstrap-capsule',OUTPUT_ROOT+'/bootstrap.tar.xz','--output',plan['actual_root']],'exact four-process build invocation')
 need(launch['host']=='ai395'and launch['executable']=='/usr/bin/python3'and launch['stdin']==''and launch['env']=={}and launch['timeout_seconds']==600 and launch['memory_max_bytes']==4<<30 and launch['nice']==19,'exact tool envelope')
 need('cpu_quota_percent'not in launch and 'cpu_quota'not in launch,'no quota added')
 need(plan['phases'][2]['ready']is False and plan['phases'][3]['ready']is False and plan['numerical_qualification']is None and plan['SOURCE_qualification']is None,'application/native acceptance remain unbound')
 return files,syntax,bootstrap_manifest,proof

need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'original isolated assertion-enabled installation')
qraw=sys.stdin.buffer.read(1048577);need(pin(qraw)==REQUEST_PIN,'entire frozen linker installation request')
q=json.loads(qraw);need(enc(q)==qraw,'whole canonical request')
out=Path(OUTPUT_ROOT);phase='prepare';sys.addaudithook(audit)
need(out.is_absolute()and out.parent.is_dir()and out.parent.resolve(strict=True)==out.parent and not os.path.lexists(out),'new exact control directory only')
files,syntax,bootstrap_manifest,source_proof=payload(q)
phase='publish';out.mkdir(mode=0o700)
written={n:put(out/n,b)for n,b in sorted(files.items())}
for n,row in written.items():need(read(row['path'],row)==files[n],'complete installed file readback')
tree(out,{n:pin(b)for n,b in files.items()});finish_watch()
argv=Path('/proc/self/cmdline').read_bytes().split(b'\0');need(argv[-1]==b''and len(argv)==7 and argv[1:5]==[b'-I',b'-S',b'-B',b'-c'],'actual frozen Python installation invocation')
put(out/'INSTALLER.py',argv[5]);put(out/'INSTALL_REQUEST.json',qraw)
report=dict(schema='r54.page-stack.linker-control-installation.actual.v1',status='PASS_EXACT_LINKER_SOURCE_AND_BOOTSTRAP_CONTROLS_ONLY',files=written,
 python_AST_and_compile=syntax,builder_inverse_steps=14,source_inverse_steps=2,unchanged_complete_functions=42,total_linker_functions=44,
 all12_bootstrap_members=bootstrap_manifest,all_original_helper_bodies_unchanged=True,complete_inputs=watch,
 native_executed=False,compiler_executed=False,linker_executed=False,application_executed=False,
 resources=q['resources'],new_tool_identity=None,new_application_identity=None,numerical_qualification=None,SOURCE_qualification=None)
rp=put(out/'REPORT.json',enc(report));hp=put(out/'HANDOFF.json',enc(dict(status=report['status'],report=rp,
 ready_build_launch=written['BUILD_LAUNCH.ready.json'],application65_ready=False,numerical_qualification=None,SOURCE_qualification=None)))
need({p.name for p in out.iterdir()}==set(files)|{'INSTALLER.py','INSTALL_REQUEST.json','REPORT.json','HANDOFF.json'},'closed18 physical output files')
finish_watch()
for p in (out,out.parent):
 fd=os.open(str(p),os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
signal.alarm(0)
print(json.dumps(dict(status=report['status'],report=rp,handoff=hp,files=len(written),python_AST=len(syntax)),sort_keys=True),flush=True)
