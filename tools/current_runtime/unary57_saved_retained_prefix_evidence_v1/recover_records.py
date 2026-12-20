"""Restore both saved verification records, including complete outputs and controls."""
import argparse,base64,gzip,hashlib,io,json,os,stat,sys,tarfile
from pathlib import Path,PurePosixPath
if sys.flags.optimize:raise SystemExit('Assertions must remain enabled; do not use -O.')
ROOT=Path(__file__).resolve().parent
EXPECTED={
 'H':[3267,'2ddffdc58955ab23aca0cca2ce6488dd24734bd6b2c9b1575f8b682ad68d6dc9',448632,'a744107ce5cacf329382fc6b1ebe18ed872c69949d256da2166cac868ca75a78',24045,'659c2799d263ccd9200487593c341fc9e2b08e79f4aadccf4e2dc16948ca814e',3594240,'330a928b99d31cc0a39bb6a3d786852568c0ff427d8971e2e7a22cfbeecfa7de',64,3520300],
 'Primary':[14663,'485fa330003bbb28e01359cd257aa22dab56301bde1323663fa85f1c3991231d',2417805,'7e1d8b0ff6ed74a04db193c63b4d83136ee9e5296576fd2f778e3977c2e0c428',31054,'b85c8f6c489febade3c000a15a149665cc35c4891d9b664197131784e0eb5abb',5642240,'e685abf09e3424a421ba693a1a1482fe4d5757edb84a9182504479061c3deb89',62,5555160]}
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def safe(name):
 p=PurePosixPath(name);assert not p.is_absolute()and str(p)==name and name and all(x not in('','..','.')for x in p.parts);return p.parts
def physical(s):return[str(x)for x in(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)]
def restore(label,output):
 e=EXPECTED[label];P=ROOT/'records'/label;b=(P/'transport-manifest.json').read_bytes();assert(len(b),sha(b))==tuple(e[:2]);index=json.loads(b);parts=[]
 for row in index['parts']:
  text=P.joinpath(*safe(row['path'])).read_bytes();assert(len(text),sha(text))==(row['text_bytes'],row['text_sha256']);data=base64.b64decode(text.strip(),validate=True)
  assert base64.b64encode(data)+b'\n'==text and(len(data),sha(data))==(row['bytes'],row['sha256']);parts.append(data)
 archive=b''.join(parts);assert(len(archive),sha(archive))==tuple(e[2:4]);raw=gzip.decompress(archive);assert(len(raw),sha(raw))==tuple(e[6:8]);output.mkdir()
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as tar:
  members=tar.getmembers();assert members and members[0].name=='manifest.json'and all(x.isfile()for x in members)
  b=tar.extractfile(members[0]).read();assert(len(b),sha(b))==tuple(e[4:6]);(output/'manifest.json').write_bytes(b);rows=json.loads(b)['files']
  assert len(rows)==e[8]and sum(r['bytes']for r in rows)==e[9]and[m.name for m in members[1:]]==[r['path']for r in rows]and len({r['path']for r in rows})==len(rows);identities=[]
  for member,row in zip(members[1:],rows,strict=True):
   assert member.mode==row['mode']and 0<=row['mode']<=0o777 and member.size==row['bytes'];data=tar.extractfile(member).read();assert(len(data),sha(data))==(row['bytes'],row['sha256'])
   dest=(output/'originals').joinpath(*safe(row['path']));dest.parent.mkdir(parents=True,exist_ok=True)
   with dest.open('xb')as f:f.write(data)
   os.chmod(dest,row['mode']);s=dest.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row['mode']and dest.read_bytes()==data
   identities.append(dict(path=row['path'],bytes=row['bytes'],sha256=row['sha256'],mode=row['mode'],physical=physical(s)))
  assert{str(p.relative_to(output/'originals'))for p in(output/'originals').rglob('*')if p.is_file()}=={r['path']for r in rows}
 (output/'restored-identities.json').write_bytes(enc(identities))
 return dict(label=label,files=e[8],bytes=e[9],archive_sha256=e[3],all_bytes_and_modes_verified=True,gzip_crc_and_eof_verified=True,physical_qualification_transferred=False)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();O=a.output.resolve();O.mkdir(parents=True,exist_ok=False);rows=[restore(label,O/label)for label in EXPECTED]
 paths=[('H','complete-reader-v2/actual-v1/report.json','complete-reader-v2/control-v1/terminal.json','independent-restoration-v1/restore-report.json'),('Primary','primary-restoration-v2/verified/report.json','primary-full-entry-control-v1/terminal.json','primary-restoration-v2/restore-report.json')]
 for label,rp,tp,sp in paths:
  B=O/label/'originals';r=json.loads((B/rp).read_bytes());t=json.loads((B/tp).read_bytes());s=json.loads((B/sp).read_bytes());assert r['status']=='PASS_COMPLETE_OFFLINE_EVIDENCE_VERIFICATION'and r['all_restored_physical_inputs_unchanged']
  for key,want in{'original_files':7038,'original_bytes':344895164,'source_units':31,'source_inputs':70,'original_limits':14,'production_tool_processes':32,'diagnostic_tool_processes':8,'captured_sessions':793,'captured_frames':24259,'normalized_error_frames':499,'boundary_observer_cases':288,'boundary_observer_frames':10960,'boundary_observer_checks':2384,'owner_capture_replays':456,'ieee8_cases':8,'ieee8_frames':608,'ieee8_comparisons':1403,'original142_cases':60,'original142_calls':160,'original142_frames_per_image':1375,'complete_controller_records':142}.items():assert r[key]==want
  for key in('native_executed','compiler_executed','torch_executed','real_allocator_exhaustion_claimed','source33_qualified','original35_qualified','global_owner_qualified','default_promoted'):assert r[key]is False
  assert t['exit_code']==0 and t['stdout_eof']and t['stderr_eof']and t['stderr_bytes']==0
  assert s['status']=='PASS_COMPLETE_7038_ORIGINAL_RESTORATION'and s['files']==7038 and s['bytes']==344895164 and s['restored_physical_qualification_transferred']is False
 c=json.loads((O/'Primary/originals/assertion-mode-controls-v1/report.json').read_bytes());assert c['status']=='PASS_ASSERTION_DISABLING_REJECTED'and len(c['cases'])==4
 for r in c['cases']:assert r['exit_code']!=0 and r['stdout_bytes']==0 and r['stderr_bytes']==47 and r['inputs_opened']is False and r['native_executed']is False
 z=(O/'Primary/originals/supplement-controllers.json.gz').read_bytes();assert(len(z),sha(z))==(1929137,'0442d97847fe43010b2ee5786aee378b55c2447f315bb71693f0b80a45aa1d8e');b=gzip.decompress(z);assert(len(b),sha(b))==(2694698,'c1495b6a6d955b1b751170f5ef9da8603841a3ae31df38a2061ddf496e2215a7');assert len(json.loads(b)['records'])==87
 result=dict(status='PASS_COMPLETE_SAVED_VERIFICATION_RECORDS',groups=rows,files=126,bytes=9075460,saved_full_checks=2,post_production_controller_values=87,assertion_disabling_controls=4,native_executed=False,compiler_executed=False,torch_executed=False,physical_qualification_transferred=False)
 (O/'report.json').write_bytes(enc(result));print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
