import ast,base64,hashlib,importlib.util,json,os,resource,signal,struct,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
S=Path('/home/qq/HeptaTorch-work/precision-f64-seed-bridge-r69-v1');D=Path('/home/qq/HeptaTorch-work/precision-leaf-seed12-controls-r68-v1/df393-baseline-v1');O=S/'baseline-custody-v1';O.mkdir(exist_ok=False)
def p(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def put(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert path.read_bytes()==b
raw=(D/'result/REPORT.json').read_bytes();assert p(raw)['sha256']=='455e43f3d5a2afcbaba3bb3b6c14e067406e928ad6038cec481d656e14e4648e'
report=json.loads(raw);hp=D/'prepared/PROC_EXIT_NATIVE_HELPERS.v2.py';hb=hp.read_bytes();assert p(hb)['sha256']=='1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13'
sp=importlib.util.spec_from_file_location('capture_original_seed_frames',hp);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
tails=[];inputs=[]
for row in report['cases']:
 d=D/'result'/('case-%02d'%row['case']);qb=(d/'requests.frames.bin').read_bytes();rb=(d/'responses.frames.bin').read_bytes();tb=(d/'transport.json').read_bytes()
 assert p(qb)==row['complete_saved_files']['requests.frames.bin']and p(rb)==row['complete_saved_files']['responses.frames.bin']and p(tb)==row['complete_saved_files']['transport.json']
 qs=P.frames(qb,b'HTOWNR01');rs=P.frames(rb,b'HTOWNS01')
 refusals=[i for i,((q,_),(r,_))in enumerate(zip(qs,rs))if struct.unpack_from('<Q',r,24)[0]==2]
 tails.append(dict(case=row['case'],transport=json.loads(tb),after_original_status2=[dict(frame=i+1,request_words=list(struct.unpack_from('<8Q',q,32)),request_hex=q.hex(),response_hex=r.hex())for i,((q,_),(r,_))in enumerate(zip(qs,rs))if refusals and i>refusals[0]]))
 inputs.extend([(d/'requests.frames.bin',qb),(d/'responses.frames.bin',rb),(d/'transport.json',tb)])
client=Path('/home/qq/HeptaTorch-work/owner-cast56-followup-r68-v1/client-cast14-v1/client/heptatorch/_tensor.py');cb=client.read_bytes();text=cb.decode();tree=ast.parse(text);lines=text.splitlines(keepends=True);methods=[]
for cl in tree.body:
 if isinstance(cl,ast.ClassDef)and cl.name in('_OwnedGraphNativeSession','TensorSession'):
  for f in cl.body:
   if isinstance(f,ast.FunctionDef)and f.name in('_observed','_graph_probe','_sync_native_graph_owners'):
    b=''.join(lines[f.lineno-1:f.end_lineno]).encode();methods.append(dict(class_name=cl.name,name=f.name,content=p(b),text=b.decode()))
put(O/'EXACT_ORIGINAL_POSTERROR_TAILS.json',enc(dict(schema='heptatorch.seed64.original-posterror-custody.v1',cases=tails,whole_source_methods=methods,native_executed=False,original_status=report['status'])))
rows=[]
for name,path in [('BASELINE_REPORT.json',D/'result/REPORT.json'),('BASELINE_TERMINAL.json',D/'process/TERMINAL.json')]:
 b=path.read_bytes();pieces=[]
 for offset in range(0,len(b),32000):
  piece=b[offset:offset+32000];dest=O/'fragments'/name/('%08d.txt'%offset);put(dest,piece);pieces.append(dict(path=str(dest),offset=offset,content=p(piece)))
 rows.append(dict(name=name,original_path=str(path),content=p(b),fragments=pieces))
for path,b in inputs:assert path.read_bytes()==b
assert client.read_bytes()==cb and (D/'result/REPORT.json').read_bytes()==raw and hp.read_bytes()==hb
index=enc(dict(schema='heptatorch.seed64.original-baseline-raw-fragments.v1',rows=rows,posterror_census=p((O/'EXACT_ORIGINAL_POSTERROR_TAILS.json').read_bytes()),native_executed=False,physical_fields_not_reencoded=True));put(O/'INDEX.json',index);signal.alarm(0)
print(json.dumps(dict(status='PASS_EXACT_ORIGINAL_CAPTURE_ONLY',index=p(index),rows=[dict(name=x['name'],content=x['content'],fragments=len(x['fragments']))for x in rows],posterror_census=p((O/'EXACT_ORIGINAL_POSTERROR_TAILS.json').read_bytes()))),flush=True)
