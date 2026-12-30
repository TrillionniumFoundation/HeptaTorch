"""Freeze a new finite API test population and its exact native/source endpoints."""
import ast, hashlib, json, struct
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent/'precision-logical-not-v1/inputs/current110/client14'
def need(ok,msg):
    if not ok: raise ValueError(msg)
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v): return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(n,b):
    p=ROOT/n; p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
    need(p.read_bytes()==b,'entire local output')
def main():
    index=json.loads((ROOT/'SOURCE_INDEX.json').read_bytes()); patch=json.loads((ROOT/'PATCH.json').read_bytes())['files']
    binding=json.loads((ROOT/'BUILD_BINDING.json').read_bytes()); originals={}
    for n,row in index['client14'].items():
        b=(BASE/n).read_bytes();need(pin(b)=={k:row[k] for k in ('bytes','sha256')},'whole local member equals actual source index');originals[n]=b
    need(len(originals)==14,'complete original14');candidate=dict(originals)
    for change in patch:
        n=change['path'];need(candidate[n]==change['before']['whole_utf8'].encode(),'whole before endpoint')
        b=change['after']['whole_utf8'].encode();need(pin(b)=={k:change['after'][k] for k in ('bytes','sha256')},'whole after endpoint');candidate[n]=b
    for n,b in candidate.items():ast.parse(b,filename=n);compile(b,n,'exec',dont_inherit=True,optimize=0);put('candidate/'+n,b)
    cases=[]; groups=[]
    def group(name,raw,width,zero_flags,nonzero): groups.append((name,raw,width,zero_flags,nonzero))
    group('bool',bytes([0,1,0,1,1,0]),1,[1,0,1,0,0,1],1)
    group('uint8',bytes([0,1,255,127,128,0]),1,[1,0,0,0,0,1],1)
    for name,fmt,width in [('int8','b',1),('int16','h',2),('int32','i',4),('int64','q',8)]:
        values=[0,1,-1,-(1<<(8*width-1)),(1<<(8*width-1))-1,0]
        group(name,struct.pack('<6'+fmt,*values),width,[1,0,0,0,0,1],1)
    for name,fmt,width in [('float16','e',2),('float32','f',4),('float64','d',8)]:
        group(name,struct.pack('<6'+fmt,-0.,0.,3.,-2.,float('nan'),float('inf')),width,[1,1,0,0,0,0],2)
    group('bfloat16',struct.pack('<6H',0x8000,0,0x4040,0xc000,0x7fc0,0x7f80),2,[1,1,0,0,0,0],2)
    for name,fmt,width in [('complex64','f',8),('complex128','d',16)]:
        values=[0.,0.,-0.,-0.,0.,2.,-2.,0.,float('nan'),0.,0.,float('nan')]
        group(name,struct.pack('<12'+fmt,*values),width,[1,1,0,0,0,0],2)
    def add(name,label,raw,shape,expected,transpose=False,requires=False):
        result_shape=[3,2] if transpose else list(shape)
        cases.append(dict(id=f'{len(cases):03d}-{name}-{label}',dtype=name,input_hex=raw.hex(),shape=list(shape),expected_hex=bytes(expected).hex(),expected_shape=result_shape,transpose=transpose,requires_grad=requires))
    for name,raw,width,flags,nonzero in groups:
        add(name,'scalar-zero',raw[:width],[],[1])
        add(name,'scalar-nonzero',raw[nonzero*width:(nonzero+1)*width],[],[0])
        add(name,'rank1',raw,[6],flags)
        add(name,'transpose',raw,[2,3],[flags[i] for i in [0,3,1,4,2,5]],True)
        add(name,'rank5',raw,[1,1,1,1,6],flags)
        add(name,'rank64',raw,[1]*63+[6],flags)
        add(name,'empty-rank1',b'',[0],[])
        add(name,'empty-rank5',b'',[1,0,1,1,1],[])
        add(name,'empty-rank64',b'',[1]*63+[0],[])
    for name,raw,width,flags,nonzero in groups:
        if name in ('float16','bfloat16','float32','float64'):add(name,'requires-grad',raw,[6],flags,requires=True)
    need(len(cases)==112 and len(groups)==12,'whole finite case population')
    q=dict(schema='heptatorch.logical-not-public-api.request.v1',output='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-public-api-v1',**binding,base_clients=index['client14'],expected_clients={n:pin(b) for n,b in candidate.items()},patches=patch,cases=cases,resources=dict(cpu_seconds=90,alarm_seconds=120,timeout_seconds=130,memory_max_bytes=536870912,nice=19),out_storage_qualified=False,full_api_qualified=False)
    raw=enc(q);need(len(raw)<1048576,'complete stdin bound')
    template=(ROOT/'RUN_PUBLIC_API.template.py').read_text();need(template.count('__REQUEST_PIN__')==1,'one fixed request binding')
    controller=template.replace('__REQUEST_PIN__',repr(pin(raw))).encode();ast.parse(controller);compile(controller,'RUN_PUBLIC_API.py','exec',dont_inherit=True,optimize=0)
    launch=dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B','-c',controller.decode()],stdin=raw.decode(),cwd='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1',env={'PATH':'/usr/bin:/bin','LC_ALL':'C.UTF-8'},timeout_seconds=130,memory_max_bytes=536870912,nice=19,idempotency_key='r54-logical-not-public-api112-v1-complete-default-output')
    put('REQUEST.json',raw);put('RUN_PUBLIC_API.py',controller);put('LAUNCH.json',enc(launch));put('PLAN.json',enc(cases))
    for n,b in originals.items():need((BASE/n).read_bytes()==b,'all14 original final rereads')
    report=dict(schema='heptatorch.logical-not-public-api.preparation.v1',status='PASS_PREPARATION_ONLY',request=pin(raw),controller=pin(controller),cases=112,dtypes=12,client_files=14,changed_client_files=3,all14_AST=True,native_executed=False,full_api_qualified=False)
    put('PREPARATION.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
