import ast,hashlib,json
from pathlib import Path

D=Path(__file__).resolve().parent
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(name,b):
 p=D/name
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())

raw=(D/'RECOVER_COMPLETE_ORIGINAL_INPUTS.py').read_bytes()
ast.parse(raw);compile(raw,'RECOVER_COMPLETE_ORIGINAL_INPUTS.py','exec')
remote=H+'/r54-smallint-semantic-input-recovery-controls-v1/RECOVER_COMPLETE_ORIGINAL_INPUTS.py'
row=dict(path=remote,**pin(raw))
q=dict(schema='r54.smallint.complete-original-semantic-input-recovery-request.v1',controller=row,output=H+'/r54-smallint-semantic-input-recovery-v1',resource=dict(cpu_seconds=15,wall_seconds=30,memory_bytes=536870912))
qraw=enc(q);request=save('RECOVERY_REQUEST.json',qraw)
launch=dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B',remote],cwd=H,stdin=qraw.decode(),timeout_seconds=35,memory_max_bytes=536870912,nice=19,idempotency_key='r54-smallint-semantic-input-recovery-v1')
launch_row=save('RECOVERY_LAUNCH.json',enc(launch))
delivery=save('RECOVERY_CREATE_ONLY_DELIVERY.json',enc(dict(schema='r54.smallint.original-semantic-input-recovery-create-only.v1',files=[dict(row=row,whole_utf8=raw.decode())],request=q,launch=launch,host_process_executed=False,full_SOURCE_admission=None)))
print(json.dumps(dict(controller=row,request=request,launch=launch_row,delivery=delivery,local_AST_compile=True,host_process_executed=False),sort_keys=True))
