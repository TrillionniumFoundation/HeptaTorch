"""Freeze every original ZIP byte into resumable exact Git-friendly transport parts."""
from pathlib import Path
import argparse,base64,hashlib,json,os,resource,signal,stat,time
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(s):return{k:getattr(s,'st_'+k)for k in('dev','ino','mode','nlink','uid','gid','size','mtime_ns','ctime_ns')}
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'whole newly written transport file')
def alarm(a,b):raise TimeoutError('complete original ZIP capture120second wall bound')
def main():
 a=argparse.ArgumentParser();a.add_argument('--zip',type=Path,required=True);a.add_argument('--bytes',type=int,required=True);a.add_argument('--sha256',required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--run',type=int,required=True);a.add_argument('--artifact',type=int,required=True);args=a.parse_args()
 need(not args.out.exists()and not args.zip.is_symlink(),'fresh transport output and ordinary original input');args.out.mkdir(parents=True)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.signal(signal.SIGALRM,alarm);signal.alarm(120);started=time.monotonic()
 expected={'bytes':args.bytes,'sha256':args.sha256};rows=[];h=hashlib.sha256();offset=0
 with args.zip.open('rb')as f:
  before=version(os.fstat(f.fileno()));need(stat.S_ISREG(before['mode'])and before['size']==args.bytes,'whole original ordinary ZIP extent')
  while True:
   block=f.read(480000)
   if not block:break
   index=len(rows);n='parts/part-'+format(index,'04d')+'.json'
   row={'schema':'heptatorch.complete-original-artifact-ZIP-part.v1','index':index,'offset':offset,'raw':pin(block),'data_base64':base64.b64encode(block).decode()};raw=enc(row);put(args.out/n,raw);rows.append({'name':n,**pin(raw),'git_blob_sha':gitsha(raw),'zip_offset':offset,'raw':pin(block)})
   h.update(block);offset+=len(block)
  need(version(os.fstat(f.fileno()))==before,'all9 original physical fields stable through complete initial read')
 need({'bytes':offset,'sha256':h.hexdigest()}==expected,'all exact original ZIP bytes')
 aggregate=hashlib.sha256();count=0
 with args.zip.open('rb')as original:
  for i,row in enumerate(rows):
   raw=(args.out/row['name']).read_bytes();need(pin(raw)=={k:row[k]for k in('bytes','sha256')}and gitsha(raw)==row['git_blob_sha'],'whole complete transport row')
   value=json.loads(raw);block=base64.b64decode(value['data_base64'],validate=True)
   need(value['index']==i and value['offset']==row['zip_offset']==count and pin(block)==value['raw']==row['raw'],'all contiguous exact decoded ZIP pieces')
   need(original.read(len(block))==block,'every complete original byte equals transport inverse')
   aggregate.update(block);count+=len(block)
  need(not original.read(1)and version(os.fstat(original.fileno()))==before,'whole original ZIP second EOF and all9 physical fields')
 need({'bytes':count,'sha256':aggregate.hexdigest()}==expected,'entire inverse ZIP SHA256')
 manifest={'schema':'heptatorch.complete-original-artifact-ZIP-transport.v1','run_id':args.run,'artifact_id':args.artifact,'original_archive':expected,'all_original_bytes_included':True,'parts_count':len(rows),'parts':rows,'original_member_filtering':False,'original_archive_recompressed':False}
 put(args.out/'MANIFEST.json',enc(manifest))
 report={'schema':'heptatorch.complete-original-artifact-ZIP-capture-observation.v1','status':'PASS_EVERY_ORIGINAL_ZIP_BYTE_AND_ALL_PART_INVERSES_EXACT','run_id':args.run,'artifact_id':args.artifact,'original_archive':expected,'manifest':pin(enc(manifest)),'parts':len(rows),'original_path':str(args.zip),'original_all9_physical_fields_before':before,'original_all9_physical_fields_after':before,'native_or_CI_reexecution':False,'original_member_filtering':False,'original_archive_recompressed':False,'limits':{'CPU_seconds':90,'wall_seconds':120,'address_space_bytes':1<<30},'elapsed_seconds':time.monotonic()-started}
 signal.alarm(0);put(args.out/'CAPTURE_REPORT.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
