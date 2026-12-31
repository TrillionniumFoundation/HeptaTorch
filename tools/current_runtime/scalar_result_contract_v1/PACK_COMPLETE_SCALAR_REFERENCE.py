#!/usr/bin/env python3
"""Freeze every original file from all three real scalar-reference attempts."""
import hashlib,json,os,stat,sys,time,zipfile
from pathlib import Path
ROOT=Path('/home/qq/HeptaTorch-work/scalar-result-contract-v1')
OUT=ROOT/'scalar-reference-complete-evidence-v1'
ROOTS=[ROOT/('scalar-reference-observation-v%d'%i) for i in (1,2,3)]
MAX_DECODED=128*1024**2
MAX_ARCHIVE=32*1024**2
DEADLINE=time.monotonic()+1500
def need(c,m):
 if not c:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def version(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated packer')
raw=(ROOTS[2]/'REPORT.json').read_bytes();need(pin(raw)=={'bytes':23353,'sha256':'fe0f2b745b632c7d98f96d1930762d41375a70a12ec78da07f3f4f0e6b19b0b3'},'actual whole successful reference report');report=json.loads(raw)
need(report['status']=='PASS_COMPLETE_FIXED_REFERENCE_OBSERVATION_ONLY' and report['actual_cpp_rows']==7398 and report['actual_cpp_errors']==1770 and report['type_class_rows']==3888 and report['payload_boundary_rows']==3510 and report['symbolic_value_evaluations']==0,'all original observed populations')
need(report['prefix_before']['all_SHA256_and_physical_versions_equal'] is True and report['prefix_after']['all_SHA256_and_physical_versions_equal'] is True and report['runtime_qualified'] is False,'complete environment identity and honest qualification')
need(not OUT.exists(),'fresh full evidence output');v=os.statvfs(ROOT);need(v.f_bavail*v.f_frsize>=MAX_DECODED+MAX_ARCHIVE+256*1024**2,'bounded archive reserve');OUT.mkdir();archive=OUT/'COMPLETE.zip';members=[];total=0
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for index,root in enumerate(ROOTS,1):
  for directory,dirs,names in os.walk(root,followlinks=False):
   dirs.sort();names.sort()
   for d in dirs:need(stat.S_ISDIR((Path(directory)/d).lstat().st_mode),'no directory symlink')
   for name in names:
    need(time.monotonic()<DEADLINE,'original1500 inner deadline');path=Path(directory)/name;s=path.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,'ordinary single-link complete source');total+=s.st_size;need(total<=MAX_DECODED,'full bounded decoded bytes')
    raw=path.read_bytes();need(len(raw)==s.st_size and version(s)==version(path.lstat()),'whole unchanged source member');relative=path.relative_to(root).as_posix();member='attempt-v%d/'%index+relative
    info=zipfile.ZipInfo(member,date_time=(1980,1,1,0,0,0));info.external_attr=(s.st_mode&0o777|stat.S_IFREG)<<16;info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,raw,compresslevel=6)
    members.append({'path':member,'source_path':str(path),'physical_source_version':version(s),**pin(raw)});need(archive.stat().st_size<=MAX_ARCHIVE,'full bounded compressed bytes')
with zipfile.ZipFile(archive) as z:
 infos=z.infolist();need(len(infos)==len(members) and len({x.filename for x in infos})==len(infos),'all unique complete archive members')
 for row in members:
  need(pin(z.read(row['path']))=={k:row[k] for k in ('bytes','sha256')},'every actual archived CRC and SHA256');need(version(Path(row['source_path']).lstat())==row['physical_source_version'],'all original source versions unchanged')
census={'schema':'heptatorch.scalar-result.complete-actual-reference-evidence.v1','archive':pin(archive.read_bytes()),'members':members,'member_count':len(members),'decoded_bytes':total,'all_member_CRC_SHA256_readback_equal':True,'all_three_attempts_retained':True,'reference_Torch_executed':True,'packer_Torch_executed':False,'runtime_qualified':False}
(OUT/'CENSUS.json').write_text(json.dumps(census,indent=2,sort_keys=True)+'\n');print(json.dumps({'output':str(archive),'archive':census['archive'],'members':len(members),'decoded_bytes':total,'census':pin((OUT/'CENSUS.json').read_bytes())}),flush=True)
