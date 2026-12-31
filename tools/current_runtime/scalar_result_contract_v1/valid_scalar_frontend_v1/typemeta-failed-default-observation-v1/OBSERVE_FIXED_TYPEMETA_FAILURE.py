#!/usr/bin/env python3
"""Observe only the new failed-TypeMeta population with exact fixed inputs."""
import ast,base64,csv,hashlib,importlib.util,io,json,os,platform,re,signal,stat,sys,time,traceback,zipfile
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
OUT=HERE/'result'
WHEELROOT=HERE/'wheel-input'
START=time.monotonic()
DEADLINE=START+1500
MAX_WRITTEN=2147483648
MAX_PREFIX=1610612736
RESERVE=268435456
written=0
WATCH={}
O=None
cpp_started=False
SPEC_PIN={"bytes":8589,"sha256":"e73aa3d19cb8f3e40976b921a3c30a342bc4ce97ac47efbd668a0957fad38348"}
READER_PIN={"bytes":8420,"sha256":"d249e7136a0877f44bddf19a2a51f6ba61137468e39a2863e9693873262d928a"}
def need(v,m):
 if not v:raise AssertionError(m)
def deadline():need(time.monotonic()<DEADLINE,'original child1500 wall deadline')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def identity(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def small_read(path,wanted=None,limit=33554432):
 path=Path(path).absolute();need(not path.is_symlink(),'regular direct input '+str(path))
 with path.open('rb')as stream:
  a=os.fstat(stream.fileno());need(stat.S_ISREG(a.st_mode)and a.st_size<=limit,'bounded ordinary input')
  raw=stream.read(limit+1);b=os.fstat(stream.fileno())
 need(identity(a)==identity(b)==identity(path.stat())and len(raw)==a.st_size,'entire unchanged input and EOF')
 if wanted:need(pin(raw)=={k:wanted[k]for k in ('bytes','sha256')},'entire fixed input '+str(path))
 row=dict(path=str(path),entity=identity(a),**pin(raw))
 if str(path)in WATCH:need(WATCH[str(path)]==row,'same current physical input')
 WATCH[str(path)]=row
 return raw
def stream_pin(path,wanted=None,observe=True):
 deadline();p=Path(path).absolute();need(not p.is_symlink(),'regular direct stream input')
 h=hashlib.sha256();count=0
 with p.open('rb')as stream:
  a=os.fstat(stream.fileno());need(stat.S_ISREG(a.st_mode),'ordinary stream input')
  while raw:=stream.read(1048576):deadline();h.update(raw);count+=len(raw)
  b=os.fstat(stream.fileno())
 need(identity(a)==identity(b)==identity(p.stat())and count==a.st_size,'full stream EOF and identity')
 row=dict(path=str(p),entity=identity(a),bytes=count,sha256=h.hexdigest())
 if wanted:need({k:row[k]for k in ('bytes','sha256')}=={k:wanted[k]for k in ('bytes','sha256')},'whole fixed stream '+str(p))
 if observe:
  if str(p)in WATCH:need(WATCH[str(p)]==row,'same current complete stream')
  WATCH[str(p)]=row
 return row
def charge(size):
 global written
 deadline();need(size>=0 and written+size+(O.written if O else 0)<=MAX_WRITTEN,'original2GiB total write budget')
 fs=os.statvfs(HERE);need(fs.f_bavail*fs.f_frsize>=size+RESERVE,'original256MiB disk reserve');written+=size
def fresh(path,raw):
 charge(len(raw));path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:need(f.write(raw)==len(raw),'entire create-only write')
 need(path.read_bytes()==raw,'entire new output readback');return dict(path=str(path),**pin(raw))
def emit(path,value):return fresh(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
def module(path,wanted,name):
 raw=small_read(path,wanted);m=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,path))
 exec(compile(raw,str(path),'exec'),m.__dict__);return m
def same_inputs():
 for row in list(WATCH.values()):stream_pin(Path(row['path']),row)
def mapped(raw):
 rows=[]
 for line in raw.decode().splitlines():
  parts=line.split(None,5)
  if len(parts)==6 and parts[5].startswith('/'):
   need(not parts[5].endswith(' (deleted)'),'no deleted mapped image');path=Path(parts[5]).resolve(strict=True)
   if str(path)not in {x['path']for x in rows}:rows.append(stream_pin(path))
 return rows
def original_python_inputs(manifest):
 prefix=Path(sys.base_prefix).resolve(strict=True);rows={r['path']:r for r in manifest['rows']}
 need(len(rows)==len(manifest['rows']),'whole original prefix inventory uniqueness')
 observed=[]
 for name,m in sorted(sys.modules.items()):
  if m is None:continue
  for role,value in [('file',getattr(m,'__file__',None)),('cache',getattr(m,'__cached__',None))]:
   if not value or value.startswith('<'):continue
   p=Path(value)
   if role=='cache'and not p.exists():continue
   p=p.resolve(strict=True)
   if p.is_relative_to(HERE):continue
   need(p.is_relative_to(prefix),'orchestration imports only exact original fixed Python prefix')
   relative=p.relative_to(prefix).as_posix();need(relative in rows and rows[relative]['kind']=='regular','imported Python input belongs to original complete manifest')
   actual=stream_pin(p,rows[relative]);observed.append(dict(module=name,role=role,relative=relative,actual=actual))
 return dict(source_manifest=SPEC['original_prefix_manifest'],actual_base_prefix=str(prefix),observed=observed,whole20611_prefix_readback_claimed=False,Torch_imported=False)
def extract_whole_wheel():
 archive=Path(SPEC['wheel']['path']);archive_before=stream_pin(archive,SPEC['wheel']);WHEELROOT.mkdir()
 rows=[];total=0
 with zipfile.ZipFile(archive)as z:
  infos=z.infolist();need(len(infos)<=30000 and len({i.filename for i in infos})==len(infos),'all unique wheel members')
  need(sum(i.file_size for i in infos)<=MAX_PREFIX,'original1536MiB prefix cap')
  records=[i for i in infos if i.filename.endswith('.dist-info/RECORD')and len(PurePosixPath(i.filename).parts)==2]
  need(len(records)==1 and records[0].file_size<=8388608,'one whole outer RECORD')
  record=records[0].filename;record_raw=z.read(record);declared={}
  for fields in csv.reader(io.StringIO(record_raw.decode())):
   need(len(fields)==3 and fields[0]not in declared,'unique complete RECORD row');declared[fields[0]]=fields[1:]
  for info in infos:
   deadline();name=info.filename.rstrip('/')if info.is_dir()else info.filename;p=PurePosixPath(name)
   need(name and not p.is_absolute()and '..'not in p.parts and '\\'not in name and str(p)==name,'normalized fixed wheel member')
   target=WHEELROOT.joinpath(*p.parts)
   if info.is_dir():target.mkdir(parents=True,exist_ok=True);continue
   need(stat.S_IFMT(info.external_attr>>16)in(0,stat.S_IFREG)and info.filename in declared,'regular declared wheel member')
   target.parent.mkdir(parents=True,exist_ok=True);charge(info.file_size);h=hashlib.sha256();count=0
   with z.open(info)as src,target.open('xb')as dst:
    while raw:=src.read(1048576):
     deadline();count+=len(raw);need(count<=info.file_size,'bounded complete wheel member');h.update(raw);need(dst.write(raw)==len(raw),'complete wheel write')
   need(count==info.file_size,'full wheel member CRC and EOF')
   digest,size=declared[info.filename]
   if info.filename==record:need(digest==size=='','RECORD self entry')
   else:
    need(digest.startswith('sha256=')and size==str(count),'whole RECORD digest and size')
    token=digest[7:];wanted=base64.urlsafe_b64decode(token+'='*((-len(token))%4));need(len(wanted)==32 and wanted.hex()==h.hexdigest(),'complete RECORD SHA256')
   os.chmod(target,(info.external_attr>>16)&0o777 or 0o644)
   actual=stream_pin(target,dict(bytes=count,sha256=h.hexdigest()));rows.append(dict(member=info.filename,CRC32='%08x'%info.CRC,compressed_bytes=info.compress_size,**actual));total+=count
  need({r['member']for r in rows}==set(declared),'all wheel regular members equal outer RECORD')
 need(total<=MAX_PREFIX and stream_pin(archive,SPEC['wheel'])==archive_before,'complete original archive unchanged')
 actual_files={p.relative_to(WHEELROOT).as_posix()for p in WHEELROOT.rglob('*')if p.is_file()}
 need(actual_files==set(declared),'complete new wheel input directory')
 return dict(schema='heptatorch.typemeta-new-observation.complete-wheel-input.v1',archive=archive_before,regular_members=len(rows),regular_bytes=total,all_member_CRC_and_RECORD_and_new_file_SHA_checked=True,old_physical_identity_inherited=False,rows=rows)
def headers_and_primary_sources(source_raw):
 sources=json.loads(source_raw);rows=[];include=WHEELROOT/'torch/include'
 wrapper='#if !defined(TORCH_STABLE_ONLY) && !defined(TORCH_TARGET_VERSION)\n'
 suffix='\n#else\n#error "This file should not be included when either TORCH_STABLE_ONLY or TORCH_TARGET_VERSION is defined."\n#endif  // !defined(TORCH_STABLE_ONLY) && !defined(TORCH_TARGET_VERSION)\n'
 for name,meta in SPEC['source_definitions'].items():
  body=sources[name].encode();need(pin(body)=={k:meta[k]for k in ('bytes','sha256')},'whole primary definition')
  row=dict(name=name,source_commit=SPEC['source_commit'],wheel_source_commit=SPEC['wheel_source_commit'],source=pin(body),whole_source_utf8=sources[name])
  if name.endswith('.h'):
   path=include/meta['upstream_or_installed_header_path'];raw=small_read(path)
   expected=body if meta['upstream_or_installed_header_path'].startswith('torch/headeronly/')else wrapper.encode()+body+suffix.encode()
   need(raw==expected,'entire primary header and exact wheel wrapper');row.update(wheel_header=pin(raw),entire_wrapper_inverse=True)
  else:row.update(compiled_library_reproduction_claim=False,role='bound upstream source context, not recompiled wheel library')
  rows.append(row)
 for name,binding in O.HEADER_BINDINGS.items():
  raw=small_read(include/name,binding['wheel']);prefix=binding['prefix'].encode();suf=binding['suffix'].encode()
  need(raw.startswith(prefix)and raw.endswith(suf),'original complete stable ABI wrapper')
  body=raw[len(prefix):len(raw)-len(suf)if suf else len(raw)]
  need(pin(body)==binding['upstream']and prefix+body+suf==raw,'original eight complete header bindings')
 return rows
def dependency_names(raw):
 text=raw.decode();need('\0'not in text and '$'not in text,'simple complete compiler dependency grammar')
 text=text.replace('\\\n','');need(': 'in text,'complete compiler dependency target')
 _,rest=text.split(': ',1);tokens=[];current='';escape=False
 for char in rest:
  if escape:current+=char;escape=False
  elif char=='\\':escape=True
  elif char.isspace():
   if current:tokens.append(current);current=''
  else:current+=char
 need(not escape,'complete dependency escape')
 if current:tokens.append(current)
 result=[str((Path(t)if Path(t).is_absolute()else OUT/t).resolve(strict=True))for t in tokens]
 need(result and len(result)<=20000,'bounded whole actual header dependency list')
 return sorted(set(result))
def archive_selected_inputs(path,paths,maximum=268435456):
 """Retain every selected complete dependency with its actual bytes."""
 count=0;rows=[];path=Path(path);need(not path.exists(),'fresh dependency archive')
 with zipfile.ZipFile(path,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for i,p in enumerate(sorted(set(str(Path(x).resolve(strict=True))for x in paths))):
   row=stream_pin(Path(p));count+=row['bytes'];need(count<=maximum,'complete bounded dependency population')
   member='%05d.bin'%i
   with Path(p).open('rb')as src,z.open(member,'w')as dst:
    h=hashlib.sha256();n=0
    while raw:=src.read(1048576):deadline();h.update(raw);n+=len(raw);dst.write(raw)
   need(n==row['bytes']and h.hexdigest()==row['sha256']and stream_pin(Path(p))==row,'complete dependency bytes unchanged')
   rows.append(dict(member=member,**row))
 charge(path.stat().st_size);census=[]
 with zipfile.ZipFile(path)as z:
  need(len(z.infolist())==len(rows),'entire selected dependency archive')
  for row in rows:
   h=hashlib.sha256();n=0
   with z.open(row['member'])as f:
    while raw:=f.read(1048576):deadline();h.update(raw);n+=len(raw)
   need(n==row['bytes']and h.hexdigest()==row['sha256'],'full dependency CRC SHA EOF')
   census.append(dict(member=row['member'],bytes=n,sha256=h.hexdigest()))
 return dict(archive=stream_pin(path,observe=False),raw_bytes=count,rows=rows,whole_member_readback=census)
def main():
 global O,SPEC,cpp_started
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated Python flags')
 need(platform.machine()=='x86_64'and sys.byteorder=='little','actual fixed 64-bit little-endian target')
 spec_raw=small_read(HERE/'FIXED_INPUTS.json',SPEC_PIN);SPEC=json.loads(spec_raw)
 need(str(HERE)==SPEC['observation_root']and not OUT.exists()and not WHEELROOT.exists(),'one fresh isolated observation root')
 need(SPEC['limits']==dict(child_seconds=1500,outer_seconds=1800,MemoryMax=4294967296,nice=19,total_written_bytes=2147483648,prefix_bytes=1610612736,archive_bytes=536870912,reserve_bytes=268435456),'all original stage and restoration limits')
 stream_pin(Path(sys.executable).resolve(strict=True),SPEC['python']);need(str(Path(sys.executable).resolve())==SPEC['python']['path'],'original fixed controller interpreter')
 inputs={n:small_read(HERE/n,w)for n,w in SPEC['files'].items()}
 O=module(HERE/'ORIGINAL_REFERENCE_CONTROLLER.py',SPEC['files']['ORIGINAL_REFERENCE_CONTROLLER.py'],'complete_original_observer_support')
 need(O.INNER_SECONDS==1500 and O.OUTER_SECONDS==1800 and O.MEMORY_MAX==4294967296 and O.MAX_WRITTEN==134217728,'original full process supervisor limits')
 O.OUT=OUT;O.START=START;O.DEADLINE=DEADLINE;O.written=0;O.process_rows=[]
 R=module(HERE/'READ_COMPLETE_OBSERVATIONS.py',READER_PIN,'independent_actual_typemeta_reader')
 R.definitions(spec_raw,inputs['SOURCE_INPUTS.json'])
 OUT.mkdir();(OUT/'tmp').mkdir()
 limits=O.resources();need(limits['nice']==19 and limits['memory.max']=='4294967296','actual aggregate4GiB nice19')
 emit(OUT/'RESOURCE_BEGIN.json',limits)
 manifest=json.loads(small_read(Path(SPEC['original_prefix_manifest']['path']),SPEC['original_prefix_manifest']))
 need(manifest['complete_readback_equal']is True,'original fixed manifest, not historical current-prefix admission')
 py_before=original_python_inputs(manifest);emit(OUT/'PYTHON_ORCHESTRATOR_INPUTS_BEFORE.json',py_before)
 controller_maps=Path('/proc/self/maps').read_bytes();fresh(OUT/'CONTROLLER_MAPS_BEFORE.txt',controller_maps);emit(OUT/'CONTROLLER_MAPPED_INPUTS_BEFORE.json',mapped(controller_maps))
 wheel=extract_whole_wheel();wheel_manifest=emit(OUT/'COMPLETE_WHEEL_INPUT.json',wheel)
 primary=emit(OUT/'COMPLETE_PRIMARY_SOURCE_HEADER_RELATIONS.json',headers_and_primary_sources(inputs['SOURCE_INPUTS.json']))
 old_report=json.loads(inputs['ORIGINAL_REFERENCE_REPORT.json']);old_import=old_report['actual_import']
 need(old_report['status']=='PASS_COMPLETE_FIXED_REFERENCE_OBSERVATION_ONLY'and old_import['CXX11_ABI']is True and old_import['torch_version']=='2.15.0+cpu'and old_import['torch_git']==SPEC['wheel_source_commit']and old_import['inventory_source_commit']==SPEC['source_commit'],'separate exact old reference version and ABI facts')
 version_text=small_read(WHEELROOT/'torch/version.py').decode()
 version_tree=ast.parse(version_text);version_values={}
 for statement in version_tree.body:
  if isinstance(statement,ast.Assign) and isinstance(statement.value,ast.Constant):
   for target in statement.targets:
    if isinstance(target,ast.Name):version_values[target.id]=statement.value.value
 need(version_values.get('__version__')=='2.15.0+cpu'and version_values.get('git_version')==SPEC['wheel_source_commit'],'entire fixed wheel version literals without import')
 compiler=Path(SPEC['compiler']['path']);driver=stream_pin(compiler,SPEC['compiler'])
 old_tools=json.loads(inputs['ORIGINAL_COMPILER_INPUTS.json']);old_tool_rows={r['name']:r for r in old_tools['discovered']}
 old_mapped=json.loads(inputs['ORIGINAL_CPP_MAPPED_IMAGES.json'])
 old_site='/home/qq/HeptaTorch-work/scalar-result-contract-v1/oracle-restored-r46-v2/prefix/lib/python3.12/site-packages/'
 old_observer='/home/qq/HeptaTorch-work/scalar-result-contract-v1/scalar-reference-observation-v3/scalar-class-oracle'
 prior_maps={}
 for row in old_mapped:
  if row['path']==old_observer:continue
  path=WHEELROOT/row['path'][len(old_site):]if row['path'].startswith(old_site)else Path(row['path'])
  actual=stream_pin(path.resolve(strict=True),row);prior_maps[str(path.resolve())]=actual
 emit(OUT/'ORIGINAL_RUNTIME_LIBRARY_BINDINGS.json',dict(old_rows=old_mapped,new_rows=list(prior_maps.values()),byte_identity_reproduced=True,old_physical_identity_inherited=False))
 original_trace=inputs['ORIGINAL_COMPILE_STDOUT.txt'].decode().splitlines();prior_link_paths=set();old_temporary=[]
 for line in original_trace:
  need(line.startswith('/'),'whole original linker trace path')
  if line.startswith('/home/qq/HeptaTorch-work/scalar-result-contract-v1/scalar-reference-observation-v3/tmp/'):
   need(line.endswith('.o'),'original generated object role');old_temporary.append(line);continue
  path=WHEELROOT/line[len(old_site):]if line.startswith(old_site)else Path(line)
  path=path.resolve(strict=True);stream_pin(path);prior_link_paths.add(str(path))
 need(len(old_temporary)==1,'exact original temporary generated-object trace')
 env=dict(PATH='/usr/bin:/bin',LC_ALL='C',TMPDIR=str(OUT/'tmp'),ATEN_CPU_CAPABILITY='avx2',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1')
 flags=[('version','-dumpfullversion'),('cc1plus','-print-prog-name=cc1plus'),('collect2','-print-prog-name=collect2'),('assembler','-print-prog-name=as'),('linker','-print-prog-name=ld'),('libstdcxx','-print-file-name=libstdc++.so'),('libgcc','-print-file-name=libgcc.a'),('libgcc_s','-print-file-name=libgcc_s.so.1'),('crtbegin','-print-file-name=crtbeginS.o'),('crtend','-print-file-name=crtendS.o')]
 discovered=[];tool_paths={str(compiler)}
 for name,flag in flags:
  stdout,stderr=O.process('compiler-discover-'+name,[str(compiler),flag],env,seconds=30)
  need(not stderr and stdout.decode().strip()==old_tool_rows[name]['reported'],'original exact compiler discovery '+name)
  row=dict(name=name,reported=stdout.decode().strip())
  if name!='version':
   value=row['reported'];path=(Path(value)if '/'in value else Path('/usr/bin')/value).resolve(strict=True)
   row.update(stream_pin(path,old_tool_rows[name]));tool_paths.add(str(path))
  discovered.append(row)
 emit(OUT/'COMPILER_INPUTS.json',dict(original_complete_inputs=json.loads(inputs['ORIGINAL_COMPILER_INPUTS.json']),driver=driver,current_discovered=discovered))
 source=OUT/'TYPEMETA_FAILED_DEFAULT_ORACLE.cpp';fresh(source,inputs['TYPEMETA_FAILED_DEFAULT_ORACLE.cpp'])
 include=WHEELROOT/'torch/include';lib=WHEELROOT/'torch/lib';binary=OUT/'typemeta-failed-default-oracle'
 common=[str(compiler),'-std=c++20','-O0','-g0','-pipe','-D_GLIBCXX_USE_CXX11_ABI=1','-I'+str(include),'-I'+str(include/'torch/csrc/api/include'),str(source)]
 O.process('compiler-dependency-scan',common+['-M','-MT','typemeta-observer','-MF',str(OUT/'CPP_PREPROCESS.d')],env,seconds=300)
 deps_before=dependency_names(small_read(OUT/'CPP_PREPROCESS.d'));need(str(source)in deps_before,'actual source in entire compiler dependency set')
 for p in deps_before:stream_pin(Path(p))
 inputs_to_archive=set(deps_before)|tool_paths|{p for p in prior_link_paths|set(prior_maps)if not Path(p).is_relative_to(WHEELROOT)}
 dependency_archive=archive_selected_inputs(OUT/'COMPLETE_CPP_AND_TOOL_INPUTS.zip',inputs_to_archive)
 emit(OUT/'COMPLETE_CPP_AND_TOOL_INPUTS.json',dependency_archive)
 command=common+['-MD','-MF',str(OUT/'CPP_COMPILED.d'),'-L'+str(lib),'-Wl,-rpath,'+str(lib),'-Wl,--trace','-ltorch_cpu','-lc10','-o',str(binary)]
 link_stdout,link_stderr=O.process('compile-new-observer',command,env,seconds=300)
 deps_after=dependency_names(small_read(OUT/'CPP_COMPILED.d'));need(deps_after==deps_before,'entire actual compiled transitive header set equals pre-observed complete set')
 actual_link_paths=set();actual_temporary=[]
 for line in link_stdout.decode().splitlines():
  need(line.startswith('/'),'actual complete linker trace')
  path=Path(line)
  if path.is_relative_to(OUT/'tmp'):
   need(path.suffix=='.o','only generated internal object is transient');actual_temporary.append(line);continue
  path=path.resolve(strict=True);need(str(path)in prior_link_paths,'no unknown external link input');stream_pin(path);actual_link_paths.add(str(path))
 need(actual_link_paths==prior_link_paths and len(actual_temporary)==1,'same complete external link roles plus one generated object')
 binary_pin=stream_pin(binary);need(binary_pin['bytes']<=16777216,'original observer image bound')
 emit(OUT/'ACTUAL_COMPILE_BINDING.json',dict(dependencies_before=deps_before,dependencies_after=deps_after,external_link_paths=sorted(actual_link_paths),generated_internal_object_paths=actual_temporary,generated_object_archived=False,final_observer=binary_pin,compiler_stderr=pin(link_stderr),all_external_inputs_preobserved=True,old_tool_byte_identities_retained=True))
 for path in deps_before:stream_pin(Path(path))
 cpp_started=True
 stdout,stderr=O.process('observe-new-failed-defaults',[str(binary),str(OUT/'CPP_MAPS.txt')],env,seconds=600)
 observations=R.parse_complete(stdout,stderr,spec_raw,inputs['SOURCE_INPUTS.json'])
 obs_pin=emit(OUT/'COMPLETE_NEW_OBSERVATIONS.json',observations)
 negatives=emit(OUT/'COMPLETE_ACTUAL_READER_REFUSALS.json',R.actual_mutation_controls(stdout,stderr,spec_raw,inputs['SOURCE_INPUTS.json']))
 cpp_maps=small_read(OUT/'CPP_MAPS.txt',limit=1048576);actual_maps=mapped(cpp_maps)
 expected_map_paths=set(prior_maps)|{str(binary)}
 need({r['path']for r in actual_maps}==expected_map_paths,'exact original runtime library set plus new observer ELF')
 for row in actual_maps:
  want=binary_pin if row['path']==str(binary)else prior_maps[row['path']]
  need(row==want,'same new physical runtime image before and after actual observation')
 emit(OUT/'CPP_MAPPED_IMAGES.json',actual_maps)
 py_after=original_python_inputs(manifest);emit(OUT/'PYTHON_ORCHESTRATOR_INPUTS_AFTER.json',py_after)
 same_inputs()
 actual_files={p.relative_to(WHEELROOT).as_posix()for p in WHEELROOT.rglob('*')if p.is_file()}
 need(actual_files=={r['member']for r in wheel['rows']},'whole new wheel closed set unchanged')
 final=O.resources();need(final['nice']==19 and final['memory.max']=='4294967296'and final['proc_cgroup']==limits['proc_cgroup'],'same actual aggregate4GiB cgroup')
 def events(r):return dict((p[0],int(p[1]))for p in (x.split()for x in r['memory.events'].splitlines()))
 need(all(events(final).get(k,0)==events(limits).get(k,0)for k in ('oom','oom_kill','oom_group_kill')),'no new original cgroup OOM event')
 need(time.monotonic()-START<1500,'all new restore compile observe and reader work within original1500')
 report=dict(schema='heptatorch.typemeta-failed-default.actual-fixed-cpp-observation.v1',status='PASS_NEW_REGISTERED_TYPEMETA_FAILURE_STATE_OBSERVATION_ONLY',
  elapsed_seconds=time.monotonic()-START,limits=SPEC['limits'],resource_start=limits,resource_end=final,complete_wheel_input=wheel_manifest,primary_source_relations=primary,
  complete_current_cpp_and_tool_inputs=dependency_archive['archive'],new_observations=obs_pin,actual_refusals=negatives,new_failed_setters=48,new_post_failure_pairs=3888,
  actual_successes=observations['successes'],actual_errors=observations['errors'],symbolic_value_evaluations=0,processes=O.process_rows,
  exact_old_compiler_driver_and_all9_tool_input_bytes_retained=True,prior_link_trace_used_as_locator_not_historical_byte_identity=True,
  all_current_external_compile_inputs_preobserved_and_unchanged=True,all_current_runtime_libraries_equal_old_complete_bytes=True,
  original_controller_process_function_unchanged=True,original_controller_main_executed=False,controller_configuration_overrides=['OUT','START','DEADLINE','written','process_rows'],
  old_physical_reference_environment_inherited=False,whole20611_historical_prefix_readback_claimed=False,complete_new_fixed_Torch_wheel_readback=True,
  new_Cpp_Torch_library_executed=True,Python_Torch_imported=False,old7398_reference_reexecuted=False,
  native_HIA_executed=False,production_registry_changed=False,whole_Cpp_frontend_qualified=False,arbitrary_registered_types_exhausted=False,arbitrary_payload_values_exhausted=False,runtime_qualified=False)
 emit(OUT/'COMPLETE_CURRENT_INPUT_OBSERVATIONS.json',dict(rows=list(WATCH.values()),all_nine_field_endpoints_equal=True))
 emit(OUT/'REPORT.json',report);print(json.dumps({'phase':'complete_new_observation','status':report['status'],'setters':48,'pairs':3888,'runtime_qualified':False}),flush=True)
 return report
def archive_outputs():
 """Preserve every new control and observation; fixed wheel is bound separately."""
 path=HERE/'complete-observation.zip';need(not path.exists(),'new complete observation artifact')
 files=[]
 for p in HERE.rglob('*'):
  if p.is_relative_to(WHEELROOT)or p==path:continue
  need(not p.is_symlink(),'no archived output symlink')
  if p.is_file():files.append(p)
 need(len(files)<30000,'bounded complete output archive')
 total=sum(p.stat().st_size for p in files);need(total<=268435456,'all new control and observation bytes fit complete artifact')
 rows=[]
 with zipfile.ZipFile(path,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for p in sorted(files):
   deadline();before=stream_pin(p,observe=False);name=p.relative_to(HERE).as_posix()
   with p.open('rb')as src,z.open(name,'w')as dst:
    h=hashlib.sha256();n=0
    while b:=src.read(1048576):deadline();h.update(b);n+=len(b);dst.write(b)
   need(before==stream_pin(p,observe=False)and n==before['bytes']and h.hexdigest()==before['sha256'],'every complete new member unchanged')
   rows.append(dict(member=name,**before))
 need(path.stat().st_size<=134217728,'complete artifact128MiB bound');charge(path.stat().st_size)
 with zipfile.ZipFile(path)as z:
  need(len(z.infolist())==len(rows)and len(set(z.namelist()))==len(rows),'whole unique outer artifact')
  for row in rows:
   h=hashlib.sha256();n=0
   with z.open(row['member'])as stream:
    while b:=stream.read(1048576):deadline();n+=len(b);h.update(b)
   need(n==row['bytes']and h.hexdigest()==row['sha256'],'complete artifact CRC SHA and EOF')
 result=dict(schema='heptatorch.typemeta-failed-default.complete-new-artifact.v1',archive=stream_pin(path,observe=False),members=len(rows),decoded_bytes=total,rows=rows,
  entire_fixed_wheel_rearchived=False,fixed_wheel_input=SPEC['wheel']if 'SPEC'in globals()else None,whole_fixed_wheel_census_role='result/COMPLETE_WHEEL_INPUT.json',
  all_new_failed_and_successful_outputs_retained=True)
 emit(HERE/'COMPLETE_ARTIFACT.json',result);print(json.dumps({'phase':'complete_artifact','archive':result['archive'],'members':len(rows),'decoded_bytes':total}),flush=True)
if __name__=='__main__':
 failed=False
 try:main()
 except BaseException as error:
  failed=True;failure=dict(schema='heptatorch.typemeta-failed-default.actual-failure.v1',error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),
   elapsed_seconds=time.monotonic()-START,new_Cpp_Torch_library_started=cpp_started,complete_processes=O.process_rows if O else [],native_HIA_executed=False,runtime_qualified=False)
  try:
   OUT.mkdir(exist_ok=True);raw=(json.dumps(failure,sort_keys=True,indent=2)+'\n').encode();need(len(raw)<=1048576,'bounded failure receipt')
   with (OUT/'FAILURE.json').open('xb')as f:f.write(raw)
  except BaseException as capture_error:failure['failure_file_error']=str(capture_error)
  print(json.dumps(failure),file=sys.stderr,flush=True)
 try:archive_outputs()
 except BaseException as error:
  failed=True;print(json.dumps(dict(archive_error_type=type(error).__name__,archive_error=str(error),traceback=traceback.format_exc(),runtime_qualified=False)),file=sys.stderr,flush=True)
 raise SystemExit(1 if failed else 0)
