"""Materialize exact frozen source, bind completed9420, run one original1200 readonly J."""
import base64,gzip,hashlib,importlib.util,json,os,stat,sys,zlib
from pathlib import Path
ROOT=Path('/tmp/HeptaTorch-saved3840-public-consumer-binding-H-v1')
GZIP={'bytes': 346521, 'sha256': 'ac8f1aa57db9663864fa461363f6e22dc74a527aed716bfdd3eab67836da7893'}
RAW={'bytes': 1404769, 'sha256': '1a8a51053eb7babef4cbd9d9bf363498a1be957710ad00fb0bd0b01a466e4357'}
SOURCE_GATE={'bytes': 36567, 'sha256': 'aeda8ae80f2c1f9c4d82fa0ee83bbe57b684aea5aba6c5b2983d2c799fdfee70'}
SUPERVISOR=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(b)
 path.chmod(0o644);need(path.read_bytes()==b,'entire materialized bytes '+str(path))
def read(path,want=None):
 s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,'ordinary original file '+str(path));b=path.read_bytes();need(ident(s)==ident(path.lstat())and len(b)==s.st_size,'stable entire original file')
 if want is not None:need(pin(b)=={k:want[k]for k in('bytes','sha256')},'whole expected identity '+str(path))
 return b
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated original checked execution');os.umask(0o022)
 payload=base64.b64decode(sys.stdin.buffer.read(1048577),validate=True);need(pin(payload)==GZIP,'entire immutable compressed source transfer')
 d=zlib.decompressobj(31);raw=d.decompress(payload,RAW['bytes']+1);need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==RAW,'whole source gzip CRC EOF length SHA');value=json.loads(raw)
 need(value['schema']=='heptatorch.saved3840.consumer-binding-transfer.v1'and len(value['files'])==71,'complete frozen71 consumer source transfer')
 need(not ROOT.exists(),'new immutable readonly admission root');ROOT.mkdir()
 package=ROOT/'package';package.mkdir();names=set()
 for row in value['files']:
  name=row['path'];relative=Path(name);need(not relative.is_absolute()and '..'not in relative.parts and name not in names and row['mode']==0o644,'unique ordinary package member');names.add(name)
  b=base64.b64decode(row['content'],validate=True);need(pin(b)=={k:row[k]for k in('bytes','sha256')},'entire transferred source member');put(package/relative,b)
 lock=json.loads(read(package/'source-lock.json',dict(bytes=13595,sha256='79ce6c76d7d3dbee0c620cde0efd3a6b253ea39e6823cb050dbe80dbc0b8c01d')))
 need(names=={r['path']for r in lock['files']}|{'source-lock.json'}and len(lock['files'])==70,'complete frozen71 consumer source closure')
 for row in lock['files']:read(package/row['path'],row)
 JROOT=Path('/tmp/HeptaTorch-saved3840-complete-admission-H-v2');JREPORT=dict(bytes=6499520,sha256='33fa1abf371a5583679f64c43bbaf481875b976c0a7fdfdb0d32f7112c7ed422')
 read(JROOT/'actual/admission.json',JREPORT);read(JROOT/'package/source-lock.json',dict(bytes=15335,sha256='b0a2de96c519b9e1b86cdbaa4c6f9a302e4eb146c2752a7543117253d85117bc'))
 read(package/'inputs/process.py',SUPERVISOR);P=module(package/'inputs/process.py','original_consumer_source_supervisor')
 argv=[sys.executable,'-I','-S','-B',str(package/'prepare_consumers.py')]
 values=[('observer',package/'inputs/observer'),('native36',package/'inputs/native36'),('comparison84',package/'inputs/comparison84'),('comparison36',package/'inputs/comparison36'),('admission',JROOT/'package'),('guard84',package/'inputs/guard84.py'),('guard36',package/'inputs/guard36.py'),('guard36-inverse',package/'inputs/guard36-inverse.json'),('process',package/'inputs/process.py'),('source-root','/tmp/HeptaTorch-f32-saved-binary-retains3840-H-v1/actual/source'),('source-package','/tmp/HeptaTorch-f32-saved-binary-retains3840-H-v1/package/source-package'),('build-root','/tmp/HeptaTorch-f32-saved-binary-retains3840-H-v1/actual/native/build'),('basis','/tmp/HeptaTorch-joint3837-public-entry-H-v2/actual/parent/inputs/build-basis'),('admission-report',JROOT/'actual/admission.json'),('admission-report-bytes',JREPORT['bytes']),('admission-report-sha256',JREPORT['sha256']),('output',ROOT/'bound')]
 for key,item in values:argv+=['--'+key,str(item)]
 control=ROOT/'control';control.mkdir();put(control/'request-intent.json',encode(dict(argv=argv,cwd=str(ROOT),timeout_seconds=1200)));terminal=P.execute(argv,control,1200,cwd=ROOT,mirror_stderr=False);put(control/'terminal.json',encode(terminal))
 okay=terminal.get('started')and terminal.get('exit_code')==0 and terminal.get('stdout_EOF')and terminal.get('stderr_EOF')and terminal.get('stderr_bytes')==0 and not any(terminal.get(k)for k in BAD);proof=None
 if okay:
  b=read(ROOT/'bound/report.json');report=json.loads(b);need(report['status']=='PASS_ACTUAL3840_ORIGINAL84_AND36_READY_SOURCE_BINDINGS_ONLY'and report['ready']is True and report['complete_actual_admission']==JREPORT and report['original_phase_seconds']==1200 and report['original_outer_seconds']==3600,'entire actual current consumer binding');proof=pin(b)
 result=dict(status='PASS_ACTUAL_ORIGINAL84_AND36_BINDINGS_ONLY'if okay else'FAIL_ACTUAL_ORIGINAL84_AND36_BINDINGS',original_J=JREPORT,process=terminal,preparation=proof,native_executed=False,Torch_executed=False,reference_reexecuted=False,numeric_qualification_granted=False);put(ROOT/'report.json',encode(result));print(json.dumps({k:v for k,v in result.items()if k!='process'},sort_keys=True),flush=True);need(okay,'whole original1200 preparation failed')
if __name__=='__main__':main()
