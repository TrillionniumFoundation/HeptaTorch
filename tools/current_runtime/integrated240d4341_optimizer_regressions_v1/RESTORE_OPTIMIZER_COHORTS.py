#!/usr/bin/env python3
"""Restore all five fixed complete optimizer archives without executing their contents."""
import argparse,base64,hashlib,io,json,os,stat,zipfile
from pathlib import Path,PurePosixPath
COHORTS=('layout12','lowp12','rmsprop20','adagrad20','sgd20')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),'regular file');return [str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')]
def read(p,wanted=None):
 ph=physical(p);b=p.read_bytes();need(physical(p)==ph,'unchanged whole input')
 if wanted:need(pin(b)==wanted,'complete fixed input '+str(p))
 return b,dict(path=str(p),content=pin(b),physical_decimal_strings=ph)
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole create-only restore')
 need(p.read_bytes()==b,'whole restored output')
 return dict(path=str(p),content=pin(b),new_physical_decimal_strings=physical(p))
def name_ok(name):
 p=PurePosixPath(name);return type(name)is str and name and not p.is_absolute()and '..'not in p.parts and '\\'not in name and p.as_posix()==name
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--capsules',type=Path,required=True);ap.add_argument('--expected',type=Path,required=True);ap.add_argument('--expected-sha256',required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--report',type=Path,required=True);a=ap.parse_args()
 er,expected_row=read(a.expected);need(pin(er)['sha256']==a.expected_sha256,'fixed expected-index manifest');expected=json.loads(er);need(set(expected)==set(COHORTS),'exact five cohorts');a.output.mkdir(parents=True,exist_ok=False)
 input_rows=[expected_row];result=[]
 for key in COHORTS:
  root=a.capsules/key;ir,irrow=read(root/'INDEX.json',expected[key]);input_rows.append(irrow);index=json.loads(ir)
  need(index['schema']=='heptatorch.D7.optimizer.one-cohort.complete-custody-index.v1'and index['cohort']==key and index['all_originals_CRC_byte_exact']is True and index['all_carriers_reconstructed_equal']is True,'fixed complete custody contract')
  need(0<index['zip']['bytes']<=16777216 and index['original_bytes']<=134217728 and index['original_count']<4096 and 0<len(index['parts'])<=128,'original complete transport caps')
  zraw=bytearray()
  for i,row in enumerate(index['parts']):
   need(row['path']=='parts/part-%04d.json'%i and row['offset']==len(zraw),'strict full ordered carriers')
   br,brow=read(root/row['path'],{k:row[k]for k in('bytes','sha256','git_blob_sha')});input_rows.append(brow);part=json.loads(br)
   need(part['schema']=='heptatorch.complete-originals.lossless-transport.v1'and type(part['offset'])is int and part['offset']==len(zraw),'complete exact carrier offset')
   raw=base64.b64decode(part['base64'],validate=True);need(0<len(raw)<=131072 and pin(raw)=={k:part[k]for k in('bytes','sha256','git_blob_sha')}and len(raw)==row['decoded_bytes']and pin(raw)['sha256']==row['decoded_sha256'],'exact decoded carrier')
   zraw.extend(raw);need(len(zraw)<=16777216,'whole bounded compressed input')
  need(pin(zraw)==index['zip'],'exact full original ZIP');mr,mrow=read(root/'MEMBERS.json',index['members']);input_rows.append(mrow);members=json.loads(mr)
  need(members['cohort']==key and len(members['rows'])==index['original_count']==members['original_count']and sum(r['bytes']for r in members['rows'])==index['original_bytes']==members['original_bytes'],'exact complete member census')
  rows=members['rows'];names=[r['member']for r in rows];need(len(set(names))==len(names)and all(name_ok(n)for n in names),'unique safe original paths')
  outputs=[]
  with zipfile.ZipFile(io.BytesIO(zraw))as z:
   need(len(z.infolist())==index['ZIP_members']==len(rows)+1 and set(z.namelist())==set(names)|{'MEMBERS.json'}and len(z.namelist())==len(set(z.namelist())),'whole exact ZIP population')
   need(z.testzip()is None and z.read('MEMBERS.json')==mr,'whole original ZIP CRC and census')
   for r in rows:
    info=z.getinfo(r['member']);need(not info.is_dir()and info.file_size==r['bytes']and info.file_size<=134217728,'whole bounded original member')
    raw=z.read(r['member']);need(pin(raw)=={k:r[k]for k in('bytes','sha256','git_blob_sha')},'complete original member identity');o=put(a.output/key/'originals'/r['member'],raw);o['member']=r['member'];outputs.append(o)
   put(a.output/key/'originals/MEMBERS.json',mr)
  result.append(dict(cohort=key,index=expected[key],archive=index['zip'],original_count=len(rows),original_bytes=sum(r['bytes']for r in rows),ZIP_members=index['ZIP_members'],carrier_count=len(index['parts']),all_members_CRC_and_bytes_equal=True,outputs=outputs,original_physical_identity_inherited=False))
 for r in input_rows:need(read(Path(r['path']))[1]==r,'all complete source carriers unchanged')
 for cohort in result:
  for r in cohort['outputs']:need(pin(Path(r['path']).read_bytes())==r['content']and physical(Path(r['path']))==r['new_physical_decimal_strings'],'all complete restored entities unchanged')
 report=dict(schema='heptatorch.D7.optimizer.five-cohort.complete-restore.v1',status='PASS_ALL_FIVE_COMPLETE_ORIGINALS_AND_CARRIER_INVERSES',cohorts=result,whole_inputs=input_rows,originals=sum(x['original_count']for x in result),original_bytes=sum(x['original_bytes']for x in result),ZIP_members=sum(x['ZIP_members']for x in result),carrier_count=sum(x['carrier_count']for x in result),no_native_Torch_VM_compiler_execution=True,original_physical_identity_inherited=False);put(a.report,enc(report));print(json.dumps({k:report[k]for k in('status','originals','original_bytes','ZIP_members','carrier_count')}),flush=True)
if __name__=='__main__':main()
