import base64,gzip,hashlib,json,os,stat,sys,zlib
from pathlib import Path
SOURCE=Path('/var/tmp/HeptaTorch-current35-complete-oracle-execution-H-v2/actual-v1')
OUT=Path('/var/tmp/HeptaTorch-current35-complete-seven-math-records-v1')
SPECS={"coordinator/report.json":{"path":"report.json","bytes":438912,"sha256":"56ed7bcb64ef01b2963c7bacd52471f5999c698e9140cb41387796331a0eb245"},"native/report.json":{"path":"native/report.json","bytes":54746,"sha256":"ef8c5bdbc6e944012a731a010e663215ea9bc2f0a9cc7d9eac7f824d3eb0b721"},"native/original-report.json":{"path":"native/original-report.json","bytes":3055454,"sha256":"5d70f85410c1440dc37c84ca565ea7df68542947da2249a34835e70c96ed02b9"},"native/observer-report.json":{"path":"native/observer-report.json","bytes":944324,"sha256":"3fc05f7556c459a3a4524e4134c85debc72a6f0c57dc506a977ba8ddc93dea64"},"native/controls.json":{"path":"native/copied-controls/report.json","bytes":26841,"sha256":"9d986799ab37765f4ad912181466f1dbcd5e775d2debec0e19c0a0cac4042a48"},"native/strict.json":{"path":"native/strict_report-execution/runner.stdout","bytes":380,"sha256":"7a27c93c4d7c4ece59be56eb0c1e7bf683b78df5b0405fdb3fb9a41269aaec23"},"loader/audit.json":{"path":"loader-only/pure-loader-audit.json","bytes":406,"sha256":"252c5511c91e6857dde8ff4184fad468b01d34fd6b8ac78740825a7db8825f57"}}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(v):return(json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
audit=dict(process_attempts=0,Torch_import_attempts=0)
def hook(event,args):
 if event in('subprocess.Popen','os.system','os.posix_spawn','os.exec','os.spawn'):
  audit['process_attempts']+=1;raise ValueError('pure complete math preservation')
 if event=='import'and str(args[0]).split('.')[0]=='torch':
  audit['Torch_import_attempts']+=1;raise ValueError('no new oracle')
sys.addaudithook(hook);os.umask(0o022);OUT.mkdir(parents=True,exist_ok=False)
rows={};raws={}
for name,want in SPECS.items():
 p=SOURCE/want['path'];before=p.lstat();need(p.resolve(strict=True)==p and stat.S_ISREG(before.st_mode)and before.st_nlink==1,'independent original regular file')
 raw=p.read_bytes();need(pin(raw)==dict(bytes=want['bytes'],sha256=want['sha256'])and ident(p.lstat())==ident(before),'entire frozen original record')
 rows[name]=dict(path=str(p),**pin(raw),mode=stat.S_IMODE(before.st_mode),physical=ident(before));raws[name]=raw
n=json.loads(raws['native/report.json']);c=json.loads(raws['coordinator/report.json']);o=json.loads(raws['native/original-report.json']);v=json.loads(raws['native/observer-report.json']);controls=json.loads(raws['native/controls.json']);strict=json.loads(raws['native/strict.json'])
need(n['status']=='PASS'and n['cases']==35 and n['frames']==6344 and n['compared_values']==2590274 and n['positive_controls']==4 and n['negative_controls']==18 and n['oracle_provenance_checks']==11 and n['failures']==[],'entire original current35 report')
need(c['status']=='PASS_ACTUAL_CURRENT35_COMPLETE_ORACLE_ASSEMBLY'and len(c['stages'])==2 and c['qualification_sha256']==pin(raws['native/report.json'])['sha256'],'complete original coordinator')
need(o['status']==v['status']=='PASS'and o['cases']==len(o['rows'])==35 and o['failed_cases']==0 and all(r['status']=='PASS'for r in o['rows']),'every actual original case row')
need(controls['status']=='PASS_OBSERVER_CONTROLS_ONLY'and len(controls['positive_rows'])==4 and len(controls['negative_rows'])==18 and controls['failures']==0,'all original controls')
need(strict['status']=='PASS_EXACT_ORIGINAL_AND_ADDITIVE_REPORT_BINDING'and strict['original_report_sha256']==pin(raws['native/original-report.json'])['sha256']and strict['observer_report_sha256']==pin(raws['native/observer-report.json'])['sha256'],'complete original strict binding')
body=encoded(dict(schema='heptatorch.current35.seven-complete-original-math-records.v1',files={k:dict(**rows[k],base64=base64.b64encode(v).decode())for k,v in raws.items()},physical_identity_transfer=False))
archive=gzip.compress(body,compresslevel=9,mtime=0);decoder=zlib.decompressobj(31);restored=decoder.decompress(archive)+decoder.flush();need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and restored==body,'whole single gzip CRC/EOF')
restored=json.loads(restored);need(set(restored['files'])==set(raws),'whole original denominator')
for k,v in raws.items():
 need(base64.b64decode(restored['files'][k]['base64'],validate=True)==v,'whole original raw byte restoration')
 p=Path(rows[k]['path']);need(p.read_bytes()==v and ident(p.lstat())==rows[k]['physical'],'all originals unchanged after whole archive readback')
(OUT/'complete-seven-records.json.gz').write_bytes(archive);parts=[]
for i,start in enumerate(range(0,len(archive),524288)):
 raw=archive[start:start+524288];b=base64.b64encode(raw)+b'\n';name='part-%04d.b64'%i;(OUT/name).write_bytes(b);parts.append(dict(path=name,raw=pin(raw),encoded=pin(b)))
manifest=dict(schema='heptatorch.current35.complete-seven-record-parts.v1',archive=pin(archive),payload=pin(body),parts=parts,files=rows,original_files=7,source_total_bytes=sum(map(len,raws.values())),whole_raw_originals_verified=True,whole_single_gzip_CRC_and_EOF=True,all_original_physical_inputs_unchanged=True,audit=audit,native_executed=False,Torch_executed=False,full_native_wire_payload_included=False)
(OUT/'manifest.json').write_bytes(encoded(manifest))
print(json.dumps(dict(status='PASS_COMPLETE_SEVEN_ORIGINAL_MATH_RECORDS',root=str(OUT),archive=pin(archive),manifest=pin(encoded(manifest)),parts=len(parts),files=7,source_bytes=sum(map(len,raws.values())),audit=audit),sort_keys=True),flush=True)
