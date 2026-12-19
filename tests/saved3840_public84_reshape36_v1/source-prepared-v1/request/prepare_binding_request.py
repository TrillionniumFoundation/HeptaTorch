from pathlib import Path
import ast,base64,gzip,hashlib,json
R=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b
files=[]
for p in sorted((R/'source-package').rglob('*')):
 if p.is_file():
  b=p.read_bytes();files.append(dict(path=p.relative_to(R/'source-package').as_posix(),mode=0o644,**pin(b),content=base64.b64encode(b).decode()))
assert len(files)==71
raw=enc(dict(schema='heptatorch.saved3840.consumer-binding-transfer.v1',files=files));z=gzip.compress(raw,mtime=0);stdin=base64.b64encode(z).decode();assert len(stdin)<1048576
basis=Path('/run/heptatorch-contract-saved3840-admission-v1/stage_and_admit_v2.py').read_text()
code=basis[:basis.index(' checker=module(')]
code=code.replace("/tmp/HeptaTorch-saved3840-complete-admission-H-v2","/tmp/HeptaTorch-saved3840-public-consumer-binding-H-v1")
for name,value in [('GZIP',pin(z)),('RAW',pin(raw))]:
 line=next(x for x in code.splitlines()if x.startswith(name+'='));assert code.count(line)==1;code=code.replace(line,name+'='+repr(value))
code=code.replace('heptatorch.saved3840.admission-source-transfer.v1','heptatorch.saved3840.consumer-binding-transfer.v1').replace("len(value['files'])==78","len(value['files'])==71").replace('complete frozen78 source transfer','complete frozen71 consumer source transfer')
code+=''' lock=json.loads(read(package/'source-lock.json',dict(bytes=13595,sha256='79ce6c76d7d3dbee0c620cde0efd3a6b253ea39e6823cb050dbe80dbc0b8c01d')))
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
'''
ast.parse(code);put(R/'stage_binding.py',code.encode());put(R/'binding-payload-pins.json',enc(dict(gzip=pin(z),uncompressed=pin(raw),source_files=71,stdin_bytes=len(stdin))))
req=dict(host='desktop',executable='/usr/bin/python3',args=['-I','-S','-B','-c',code],cwd='/tmp',timeout_seconds=1800,idempotency_key='heptatorch-saved3840-original84-and36-binding-v1-'+pin(code.encode())['sha256'][:16],stdin=stdin)
put(R/'binding-request.json',enc(req));rows=[]
for name in('stage_binding.py','binding-payload-pins.json','binding-request.json','prepare_binding_request.py'):
 b=(R/name).read_bytes();rows.append(dict(path=name,**pin(b),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),base64=base64.b64encode(b).decode()))
put(R/'publication-request-rows.json',enc(rows));print(json.dumps(dict(request=pin(enc(req)),stage=pin(code.encode()),key=req['idempotency_key'],stdin_bytes=len(stdin)),sort_keys=True))
