#!/usr/bin/env python3
"""Read-only, full-byte custody of completed source/model observations."""
import argparse,base64,gzip,hashlib,io,json,os,resource,signal,stat,time,zipfile
from pathlib import Path,PurePosixPath
def need(x,m):
 if not x:raise AssertionError(m)
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),'regular complete input, no symlinks');return {k:getattr(s,'st_'+k)for k in('dev','ino','size','mtime_ns','ctime_ns')}
def read(p):
 v=physical(p);b=p.read_bytes();need(physical(p)==v,'stable whole input');return b,{'path':str(p),'physical':v,**pin(b)}
def name_ok(n):
 p=PurePosixPath(n);need(n and not p.is_absolute()and '..'not in p.parts and str(p)==n and '\\'not in n,'normalized unique member path')
def inner_zip(b,expected=None):
 rows=[];seen=set()
 with zipfile.ZipFile(io.BytesIO(b))as z:
  for i in z.infolist():
   need(not i.is_dir(),'no implicit directory roles');name_ok(i.filename);need(i.filename not in seen,'unique complete ZIP member');seen.add(i.filename)
   raw=z.read(i);need(len(raw)==i.file_size,'ZIP full declared length and CRC/EOF')
   if expected is not None:
    actual,physical_row=read(expected/i.filename);need(actual==raw,'inner ZIP exact entire physical package member')
   else:physical_row=None
   rows.append({'path':i.filename,'CRC':i.CRC,**pin(raw),'physical_source':physical_row})
 return rows
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in('task','old','parent','original','frozen','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.output.exists(),'new read-only custody identity');a.output.mkdir(parents=True)
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45);os.nice(max(0,19-os.nice(0)))
 t=time.monotonic();c=time.process_time();selected={}
 def add(path,name):
  name_ok(name);need(name not in selected,'unique selected archive role');selected[name]=path
 for path in sorted(a.task.rglob('*')):
  if not path.is_file():continue
  rel=path.relative_to(a.task)
  if '__pycache__'in rel.parts or str(rel).startswith('actual-package-v2/source/package/'):continue
  add(path,'task/'+rel.as_posix())
 for case in (22,23):
  d=a.old/('case-%02d-v1'%case)
  for path in sorted(d.rglob('*')):
   if path.is_file():add(path,'historical-public/case-%02d-v1/'%case+path.relative_to(d).as_posix())
 for n in('ORIGINAL_SOURCE_VM.py','CASES.json'):add(a.frozen/n,'fixed-inputs/'+n)
 for n in('CHECK_PUBLIC_FINAL_AF72.py','RUN_STAGE_TOTAL_CPU.py'):add(a.old.parent/'controls'/n,'historical-controls/'+n)
 add(a.original,'fixed-inputs/original6e6-runtime.hepta')
 add(a.parent/'source82/tools/current_runtime/source/runtime.hepta','fixed-inputs/parentaf72-runtime.hepta')
 add(a.parent/'PROFILE.json','fixed-inputs/parentaf72-PROFILE.json')
 package=a.task/'actual-package-v2/source/package';ip=a.task/'actual-package-v2/source/evidence/complete-package.zip';ib,ir=read(ip);need(pin(ib)=={'bytes':5772115,'sha256':'0c4132fcd9ea89c8b8839a8a2aff72b524d57e22d95dff2105729f091048bc45','git_blob_sha':'297cd3337b4c3bc5e12657b411a59e3b6f9443d9'},'exact successful complete113 ZIP')
 inner=inner_zip(ib,package);need(len(inner)==113,'all113 complete package roles')
 actual_names={x.relative_to(package).as_posix()for x in package.rglob('*')if x.is_file()};need(actual_names=={x['path']for x in inner},'no unrepresented physical package file')
 del ib
 evidence=[]
 for case in(22,23):
  old=json.loads((a.old/('case-%02d-v1'%case)/'result/REPORT.json').read_text());newroot=a.task/'public-two-v1/actual'/('case-%02d-v1'%case);new=json.loads((newroot/'result/REPORT.json').read_text());term=json.loads((newroot/'TERMINAL.json').read_text())
  need(old['status']=='FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND'and new['status']=='PASS_PREDECLARED_FINITE_PUBLIC_SOURCE_COHORT_ONLY'and len(old['observations'])==len(new['observations'])==16,'preserve original failures and full successful original cohorts')
  need(term['exit_code']==0 and term['actual_child_CPU_seconds']<=90 and term['elapsed_seconds']<=150 and term['stdout_eof']and term['stderr_eof']and term['child_reaped']and term['process_group_gone']and term['retry_count']==0 and not term['timed_out'],'original actual terminal admission')
  evidence.append({'case':case,'old_status':old['status'],'new_status':new['status'],'new_actual_terminal':term,'new_report':pin((newroot/'result/REPORT.json').read_bytes())})
 comparison=json.loads((a.task/'independent-public-comparison-v2/REPORT.json').read_text());need(comparison['status']=='PASS_ALL32_PUBLIC_FRAMES_AND_COMPLETE_BUFFER_SNAPSHOTS'and comparison['all_equal_nontrace_files']==272,'independent complete32-frame byte comparison')
 archive=a.output/'complete.zip';rows=[];raw_total=0;gzip_total=0
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True)as z:
  for name,path in sorted(selected.items()):
   b,row=read(path);row={'member':name,**row}
   if name.endswith('.gz'):
    d=gzip.decompress(b);row['decoded_gzip']=pin(d);row['whole_gzip_CRC_and_EOF']=True;gzip_total+=len(d);del d
   z.writestr(name,b);raw_total+=len(b);rows.append(row)
 with zipfile.ZipFile(archive)as z:
  infos=z.infolist();need(len(infos)==len(rows)and{r['member']for r in rows}==set(z.namelist()),'all outer member names exactly equal')
  for row,i in zip(rows,infos):
   need(i.filename==row['member'],'entire outer archive order');b=z.read(i);need(pin(b)=={k:row[k]for k in('bytes','sha256','git_blob_sha')},'whole outer CRC/SHA/Git/EOF');row['archive_CRC']=i.CRC
 for row in rows:
  b,after=read(Path(row['path']));need(after['physical']==row['physical']and pin(b)=={k:row[k]for k in('bytes','sha256','git_blob_sha')},'every source complete final physical and bytes reread')
 for row in inner:
  b,after=read(package/row['path']);need(after==row['physical_source'],'all113 original physical and bytes final recheck')
 b=archive.read_bytes();ap=pin(b);parts=[];partroot=a.output/'parts';partroot.mkdir();step=196608
 for offset in range(0,len(b),step):
  piece=b[offset:offset+step];num=len(parts);body={'schema':'heptatorch.complete-archive-part.v1','archive':ap,'index':num,'offset':offset,'raw':pin(piece),'base64':base64.b64encode(piece).decode()};raw=enc(body);path=partroot/('part-%03d.json'%num);path.write_bytes(raw);need(json.loads(path.read_bytes())==body,'whole stored part readback');parts.append({'path':path.relative_to(a.output).as_posix(),'offset':offset,'raw':pin(piece),'carrier':pin(raw)})
 census={'schema':'heptatorch.metadata-address-cache.complete-custody.v1','status':'PASS_ALL_ORIGINALS_AND_ALL113_PACKAGE_BYTES','archive':ap,'member_count':len(rows),'decoded_archive_bytes':raw_total,'whole_gzip_decoded_bytes':gzip_total,'members':rows,'complete113_inner_package':{'member':'task/actual-package-v2/source/evidence/complete-package.zip','archive':{k:ir[k]for k in('bytes','sha256','git_blob_sha')},'members':inner,'all113_physical_directory_files_omitted_only_as_exact_DUPLICATES_of_inner_ZIP':True},'public_actual_results':evidence,'independent_comparison':pin((a.task/'independent-public-comparison-v2/REPORT.json').read_bytes()),'all_original_budgets_unchanged':True,'new_model_or_native_executed':False,'native_qualification':False,'full_SOURCE_admission':None,'read_only_custody_limits':{'CPU':30,'wall':45,'AS':268435456,'nice':19},'CPU_seconds':time.process_time()-c,'elapsed_seconds':time.monotonic()-t}
 need(census['CPU_seconds']<=30 and census['elapsed_seconds']<=45,'actual complete custody budget');cb=enc(census);(a.output/'CENSUS.json').write_bytes(cb);idx={'schema':'heptatorch.metadata-address-cache.complete-transport.v1','archive':ap,'parts':parts,'part_count':len(parts),'census':pin(cb),'all_parts_raw_bytes':sum(x['raw']['bytes']for x in parts)};need(idx['all_parts_raw_bytes']==ap['bytes'],'entire archive partition');(a.output/'INDEX.json').write_bytes(enc(idx));print(json.dumps({'status':census['status'],'archive':ap,'members':len(rows),'decoded_bytes':raw_total,'gzip_decoded_bytes':gzip_total,'parts':len(parts),'CENSUS':pin(cb),'INDEX':pin(enc(idx)),'CPU_seconds':census['CPU_seconds'],'elapsed_seconds':census['elapsed_seconds']},sort_keys=True),flush=True)
 return 0
if __name__=='__main__':raise SystemExit(main())
