#!/usr/bin/env python3
"""Recover the exact frozen 8be candidate, retaining original prepared provenance."""
import hashlib,json,os,resource,signal,stat,struct,time,traceback,types,zipfile,zlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=Path('/workspace/library-files/heptatorch-execution-cp175/root-240d-recovery-v3/installed/package')
PARENT_ENTRY=Path('/workspace/library-files/heptatorch-execution-cp175/root-240d-recovery-v3/release-carrier/ENTRY.py')
OUT=HERE.parent/'source-restored-v3'
RUNTIME='source82/tools/current_runtime/source/runtime.hepta'
MANIFEST='source82/tools/current_runtime/source/manifest.json'
ADDED=['polynomiallr_exponent_class_v1','polynomiallr_power_v1','polynomiallr_ratio_v1','polynomiallr_factor_v1','polynomiallr_value_v1']
CHANGED=['linearlr_command_v1','linearlr_header_valid_v1','linearlr_value_v1','linearlr_values_v1']
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),'ordinary fixed file')
 return {k:str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')}
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole exclusive output')
 need(p.read_bytes()==b,'whole saved output')
def module(raw,path,name):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),'exec'),m.__dict__);return m
def whole_replace(raw,before,after):
 need(raw.count(before)==1,'unique whole original body');new=raw.replace(before,after)
 need(new.count(after)==1 and new.replace(after,before)==raw,'exact whole body inverse');return new
def main():
 need(__debug__ and __import__('sys').flags.isolated and __import__('sys').flags.no_site,'isolated original source gate')
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 started=time.monotonic();cpu=time.process_time();need(not OUT.exists(),'one new restoration identity');OUT.mkdir()
 report=dict(schema='heptatorch.polynomiallr.exact-frozen-source-restoration.v3',status='FAIL',original_48601_and_12740_not_reexecuted=True,original_prepared_provenance_bytes_preserved=True,new_source_algorithm_derived=False,native_Torch_VM_executed=False,hard_cgroup_qualification=False,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19))
 try:
  proof_path=HERE/'COMPLETE_SOURCE_RELATION.json';pr=proof_path.read_bytes()
  need(pin(pr)==dict(bytes=2138770,sha256='75a425aaa365ca76f59c982b033bc53db804a8faa1564ca5d076121e38ca88ab',git_blob_sha='4056b5e209ddfa597d1eb96f074434e440b24de6'),'whole original frozen relation')
  j=json.loads(pr);need(j['schema']=='heptatorch.polynomiallr.complete-source-and-profile-inverses.v1','fixed complete proof schema')
  p=j['complete_patch'];old_entry=PARENT_ENTRY.read_bytes();need(old_entry==j['entry_before'].encode(),'whole original parent ENTRY')
  E=module(old_entry,PARENT_ENTRY,'_polynomial_frozen_parent_entry');c=E.load(PARENT)
  need(len(c['data'])==113 and c['data']['PROFILE.json']==j['profile_before'].encode()and c['data'][MANIFEST]==j['manifest_before'].encode(),'all113 exact parent profile and manifest')
  raw=c['data'][RUNTIME];need({k:pin(raw)[k]for k in('bytes','sha256')}==j['runtime_before'],'whole parent aggregate source')
  candidate=raw
  for name in CHANGED:
   q=p['changed'][name];candidate=whole_replace(candidate,q['before'].encode(),q['after'].encode())
  tail=b''.join(p['additions'][n].encode()for n in ADDED);candidate+=tail
  need({k:pin(candidate)[k]for k in('bytes','sha256')}==j['runtime_after'] and pin(candidate)['sha256']=='8be9928bd1fa5383a7f48183b65a0690e018ce3474e2f2c2006ec6fe679de2a6','exact entire frozen candidate runtime')
  inverse=candidate[:-len(tail)]
  for name in reversed(CHANGED):
   q=p['changed'][name];inverse=whole_replace(inverse,q['after'].encode(),q['before'].encode())
  need(inverse==raw,'complete aggregate source inverse');del inverse
  changes={RUNTIME:candidate,MANIFEST:j['manifest_after'].encode(),'PROFILE.json':j['profile_after'].encode()}
  for name,q in p['complete_units'].items():
   need(c['data'][name]==q['before'].encode(),'whole parent unit');changes[name]=q['after'].encode()
  need(len(changes)==5 and sorted(set(c['data'])-set(changes))==j['unchanged_complete_members'],'exact five changes and108 untouched members')
  for name,b in sorted(c['data'].items()):put(OUT/'package'/name,changes.get(name,b))
  entry=j['entry_after'].encode();put(OUT/'ENTRY.py',entry)
  N=module(entry,OUT/'ENTRY.py','_polynomial_frozen_candidate_entry');nc=N.load(OUT/'package');check=N.check(nc)
  need(len(nc['data'])==113 and all(nc['data'][n]==changes.get(n,b)for n,b in c['data'].items()),'complete113 fixed bytes independently reloaded')
  profile=nc['profile'];need(profile['source_counts']==dict(functions=4676,blocks=45398,instructions=215552,units_planned=64),'exact frozen full population')
  need(pin(nc['data']['PROFILE.json'])==dict(bytes=90867,sha256='cedeeb54a84d328d38ce5a779ab6fdffa6302f37d78aefdd0845c0be39b86bbb',git_blob_sha='709926a298daf184c68c218af953925d1c4b7aaa'),'exact original prepared PROFILE')
  source_check_cpu=time.process_time()-cpu;source_check_wall=time.monotonic()-started
  # Persist a complete byte carrier before returning from this source stage.
  members={**{'package/'+n:b for n,b in nc['data'].items()},'ENTRY.py':entry};rows=[]
  archive=OUT/'COMPLETE_PREPARED_SOURCE.zip'
  with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False)as z:
   for name,b in sorted(members.items()):
    pth=OUT/name;before=physical(pth);need(pth.read_bytes()==b,'complete original before archive')
    zi=zipfile.ZipInfo(name,(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=int(before['st_mode'])<<16;z.writestr(zi,b,compresslevel=6)
    rows.append(dict(path=name,content=pin(b),physical_decimal_strings=before))
  zb=archive.read_bytes()
  with zipfile.ZipFile(archive)as z:
   need(len(z.infolist())==len(rows)==114,'all114 source and entry members')
   for i,row in zip(z.infolist(),rows):
    need(i.filename==row['path'],'complete member order');off=i.header_offset;need(zb[off:off+4]==b'PK\x03\x04','whole local header');n,e=struct.unpack_from('<HH',zb,off+26);at=off+30+n+e
    d=zlib.decompressobj(-15);b=d.decompress(zb[at:at+i.compress_size]);b+=d.flush()
    need(d.eof and not d.unused_data and not d.unconsumed_tail and len(b)==i.file_size and zlib.crc32(b)&0xffffffff==i.CRC,'whole exact deflate EOF and CRC')
    need(b==members[row['path']] and z.read(i)==b and pin(b)==row['content'],'whole independent archive member bytes')
    need(physical(OUT/row['path'])==row['physical_decimal_strings'],'all source entities stable')
  E.recheck(c);N.recheck(nc);need(PARENT_ENTRY.read_bytes()==old_entry and proof_path.read_bytes()==pr and (OUT/'ENTRY.py').read_bytes()==entry,'all fixed control final readback')
  used=time.process_time()-cpu;wall=time.monotonic()-started;need(used<=10 and wall<=15,'same original source budget including complete carrier')
  report.update(status='PASS_EXACT113_RECOVERY_ORIGINAL64_AND_COMPLETE_SOURCE_CUSTODY',runtime=pin(candidate),PROFILE=pin(nc['data']['PROFILE.json']),ENTRY=pin(entry),source_counts=profile['source_counts'],source_check=check,original14_limits=profile['original14_limits'],whole_source_proof=pin(pr),untouched_original_members=108,all113_frozen_bytes_equal=True,all114_archive_members_equal=True,archive=pin(zb),members=rows,decoded_bytes=sum(x['content']['bytes']for x in rows),source_check_CPU_seconds=source_check_cpu,source_check_wall_seconds=source_check_wall,CPU_seconds=used,wall_seconds=wall)
  signal.alarm(0)
 except BaseException as e:
  report.update(error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started)
 finally:
  out=enc(report);put(OUT/'REPORT.json',out);print(json.dumps(dict(status=report['status'],report=pin(out),archive=report.get('archive'),CPU_seconds=report['CPU_seconds'],wall_seconds=report['wall_seconds'],error=report.get('error'))),flush=True)
 if report['status']!='PASS_EXACT113_RECOVERY_ORIGINAL64_AND_COMPLETE_SOURCE_CUSTODY':raise SystemExit(1)
if __name__=='__main__':main()
