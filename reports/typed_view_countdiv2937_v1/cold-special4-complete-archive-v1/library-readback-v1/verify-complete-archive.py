#!/usr/bin/env python3
"""Read all immutable 2937 ZIP, XZ, tar and original Owner bytes."""
import argparse,gzip,hashlib,io,json,lzma,pathlib,tarfile
import zipfile
P=pathlib.Path
NAME='HeptaTorch_ViewCountDiv2937_ColdAndOriginalSpecial4_CompleteOriginals_v1'
EXPECTED=dict(bytes=8158643,sha256='16738d81770accac8f4835186ecc16a74f695b95ea202fbdcdc1fdb3dcab5337')
PREFIX='special4-originals/actual-native-v1/'
OWNER=PREFIX+'actual/owners/'
WANTED={PREFIX+x for x in ['qualification.json','actual/report.json','actual/owner-snapshots.json','build-binding-before.json','build-binding-after.json']}
WANTED.update('preservation-custody/'+p+'_'+q+'.json'for p in ['cold','native']for q in ['start','terminal','streams'])
def need(v,m):
 if not v:raise AssertionError(m)
def physical(s):return (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def pin(p):
 before=p.stat()
 with p.open('rb')as f:d=hashlib.file_digest(f,'sha256').hexdigest()
 need(physical(before)==physical(p.stat()),'physical file unchanged')
 return dict(bytes=before.st_size,sha256=d)
class Read:
 def __init__(self,f):self.f=f;self.n=0;self.h=hashlib.sha256()
 def read(self,n=-1):
  b=self.f.read(n);self.n+=len(b);self.h.update(b);return b
 def pin(self):return dict(bytes=self.n,sha256=self.h.hexdigest())
def drain(f):
 while f.read(1<<20):pass
def main():
 p=argparse.ArgumentParser();p.add_argument('--archive',required=True,type=P);p.add_argument('--output',required=True,type=P);a=p.parse_args()
 need(a.archive.is_file()and not a.archive.is_symlink()and pin(a.archive)==EXPECTED,'fixed complete archive')
 before=a.archive.stat();a.output.mkdir(parents=True,exist_ok=False);got={};observed={};owners={};parts={}
 with zipfile.ZipFile(a.archive)as z:
  names={NAME+'.tar.xz',NAME+'.tar.gz.manifest.jsonl.gz',NAME+'.tar.gz.verification.json','archive-reencoding.json'}
  need(len(z.infolist())==4 and set(z.namelist())==names,'exact ZIP members')
  for m in z.infolist():
   with z.open(m)as f:d=hashlib.file_digest(f,'sha256').hexdigest()
   parts[m.filename]=dict(bytes=m.file_size,sha256=d)
  conversion=json.loads(z.read('archive-reencoding.json'));v=json.loads(z.read(NAME+'.tar.gz.verification.json'))
  need(conversion['status']=='PASS_COMPLETE_SAME_TAR_BYTES_GZIP_TO_XZ'and conversion['runtime_file_bytes_modes_or_qualifications_changed']is False,'same tar byte stream')
  need(v['status']=='PASS_COMPLETE_EVIDENCE_TAR_READBACK'and v['exclusions']==[]and v['all_original_paths_bytes_modes_and_links_retained']and v['full_gzip_crc_read']and v['original_inputs_unchanged']and v['numerical_qualification_added_by_packaging']is False,'original complete archive record')
  need(conversion['xz']==parts[NAME+'.tar.xz']and conversion['original_gzip']=={k:v['archive'][k]for k in ['bytes','sha256']},'conversion identities')
  need(parts[NAME+'.tar.gz.manifest.jsonl.gz']=={k:v['manifest'][k]for k in ['bytes','sha256']},'complete original manifest')
  expected={}
  with z.open(NAME+'.tar.gz.manifest.jsonl.gz')as f,gzip.GzipFile(fileobj=f)as g:
   for line in g:
    row=json.loads(line);n=row.pop('path');need(n not in expected and not P(n).is_absolute()and '..'not in P(n).parts,'safe unique original name');expected[n]=row
  with z.open(NAME+'.tar.xz')as f,lzma.LZMAFile(f)as g:
   full=Read(g)
   with tarfile.open(fileobj=full,mode='r|')as t:
    for m in t:
     need(m.name in expected and m.name not in observed,'one original member');row=dict(mode=m.mode)
     if m.isfile():
      with t.extractfile(m)as stream:
       h=Read(stream)
       if m.name.startswith(OWNER)and m.name.endswith('.bin.gz'):
        sha=P(m.name).name[:-7];need(len(sha)==64 and sha not in owners,'one original Owner capsule')
        with gzip.GzipFile(fileobj=h)as decoded:
         raw=Read(decoded);drain(raw);oi=raw.pin()
        drain(h);need(oi['sha256']==sha,'complete Owner SHA, gzip CRC and EOF');owners[sha]=oi['bytes']
       elif m.name in WANTED:
        raw=h.read();got[m.name]=raw;d=a.output/'selected-originals'/m.name;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(raw)
       else:drain(h)
       seen=h.pin();need(seen['bytes']==m.size,'complete member length');row.update(type='file',**seen)
     elif m.isdir():row.update(type='directory')
     elif m.issym():row.update(type='symlink',target=m.linkname)
     else:raise AssertionError('unsupported original entry '+m.name)
     need(row==expected[m.name],'complete original bytes/mode/link '+m.name);observed[m.name]=row
   drain(full);need(full.pin()==conversion['tar'],'whole identical PAX tar and XZ EOF')
 need(observed==expected and set(got)==WANTED,'complete original census/reports')
 q=json.loads(got[PREFIX+'qualification.json']);r=json.loads(got[PREFIX+'actual/report.json']);snap=json.loads(got[PREFIX+'actual/owner-snapshots.json']);expectowners={}
 for x in snap:need(expectowners.setdefault(x['sha256'],x['bytes'])==x['bytes'],'consistent Owner length')
 need(owners==expectowners and len(owners)==151 and len(snap)==636,'complete Owner membership')
 need(q['status']=='PASS_ACTUAL2937_GENERAL_RANK_SPECIAL4_COMPLETE_NATIVE_PREDICATES'and q['cases']==4 and q['backward_calls']==12 and q['frames']==168 and q['owner_observations']==636 and q['unique_owner_files']==151,'original numerical scope')
 need(q['owner_logical_bytes']==sum(x['bytes']for x in snap)and q['all_unique_owner_bytes_read']==sum(owners.values()),'all Owner bytes')
 need(r['cases']==r['planned_cases']==4 and r['failures']==[]and r['actual_native_executed']is True,'all four actual cases')
 b0=json.loads(got[PREFIX+'build-binding-before.json']);b1=json.loads(got[PREFIX+'build-binding-after.json'])
 need(b0==b1 and b0['functions']==2937 and b0['objects']==55 and b0['native_sha256']=='6e5fcbef509adc3c19eb368c76d65d87886b4401c5712761fa892d5b995f73ed','same complete build binding')
 for phase,job in [('cold','1a286aa2a70-774e-3beb'),('native','1a286adf11d-774e-3c26')]:
  s,term,streams=[json.loads(got['preservation-custody/'+phase+'_'+n+'.json'])for n in ['start','terminal','streams']]
  need(s['job']['id']==term['job_id']==streams['job_id']==job,'unique actual original job')
  need(term['state']=='succeeded'and term['exit_code']==0 and not term['timed_out']and not term['cancelled']and term['output_complete']and term['output_durable']and term['terminal_publication_confirmed'],'complete authoritative success')
  for channel in ['stdout','stderr']:
   x=streams[channel];raw=bytes.fromhex(x['bytes_hex']);need(x['offset']==0 and len(raw)==x['size']==x['next_offset']and x['eof']and raw.decode()==x['text'],'all original streams and EOF')
   need(term['log_bytes'][channel]['seen']==term['log_bytes'][channel]['stored']==len(raw)and term['log_synced'][channel]and not term['log_truncated'][channel]and term['log_errors'][channel]is None,'complete durable logs')
  need(streams['stderr']['size']==0,'empty original stderr')
 need(observed['cold-originals/cold-v1/aggregate.hepta']['sha256']=='99a4841957f8fed62323e2daf3e00e2a267377488c2b29e44abdefe112f52756'and observed['cold-originals/cold-v1/native/heptatorch']['sha256']==b0['native_sha256'],'full actual source and ELF')
 files=sum(x['type']=='file'for x in observed.values());size=sum(x.get('bytes',0)for x in observed.values())
 need((len(observed),files,size)==(v['entries'],v['files'],v['original_bytes']),'complete original totals')
 need(pin(a.archive)==EXPECTED and physical(a.archive.stat())==physical(before),'whole archive unchanged after complete read')
 report=dict(status='PASS_COMPLETE2937_COLD_SPECIAL4_ZIP_XZ_TAR_OWNER_READBACK',archive=dict(path=str(a.archive),**EXPECTED),parts=parts,tar=conversion['tar'],entries=len(observed),files=files,original_bytes=size,all_member_bytes_modes_links_equal=True,all_ZIP_XZ_GZIP_CRC_EOF_read=True,actual_original_terminals_and_complete_streams=True,original_cases=4,original_backwards=12,original_frames=168,original_owner_observations=636,unique_owner_files=151,unique_owner_bytes=sum(owners.values()),logical_owner_bytes=sum(x['bytes']for x in snap),native_or_Torch_rerun=False,qualification_transferred_from_another_image=False)
 (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()

