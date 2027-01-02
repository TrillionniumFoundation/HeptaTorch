import sys,json,hashlib,pathlib,os,ast,time,resource,signal,zlib,base64
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
start=time.monotonic();cpu=time.process_time()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
raw=sys.stdin.buffer.read(1048577);assert len(raw)<=1048576 and hashlib.sha256(raw).hexdigest()==sys.argv[1]
q=json.loads(raw);root=pathlib.Path(q['root']);assert str(root)=="/home/qq/HeptaTorch-work/source-adagrad-f64-native17-r71-v1" and not root.exists() and q['schema']=='heptatorch.adagrad-f64.native17-frozen-input-packet.v1'
assert all(not p.is_symlink()for p in root.parents);assert len(q['files'])==16 and len({x['path']for x in q['files']})==16
decoded=[];total=0
for x in q['files']:
 p=pathlib.PurePosixPath(x['path']);assert str(p)==x['path']and not p.is_absolute()and '..'not in p.parts and '\\'not in x['path']
 want=x['content'];assert type(want['bytes'])is int and 0<=want['bytes']<=2097152
 z=base64.b64decode(x['zlib_base64'],validate=True);assert base64.b64encode(z).decode()==x['zlib_base64']
 d=zlib.decompressobj();b=d.decompress(z,want['bytes']+1);assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(b)==want
 b.decode('utf-8');total+=len(b);assert total<=5242880
 if p.suffix=='.py':ast.parse(b);compile(b,str(p),'exec')
 decoded.append((p,b,want))
root.mkdir();rows=[]
for p,b,want in decoded:
 out=root/p;out.parent.mkdir(parents=True,exist_ok=True)
 with out.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert pin(out.read_bytes())==want;rows.append(dict(path=str(out),content=want))
with(root/'MATERIALIZATION_REQUEST.json').open('xb')as f:assert f.write(raw)==len(raw)
r=dict(status='PASS_CREATE_ONLY_COMPLETE_NATIVE17_FROZEN_INPUTS',files=rows,decoded_bytes=total,packet=pin(raw),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,compiler_executed=False,native_executed=False,Torch_executed=False,HIA_executed=False)
assert r['CPU_seconds']<=10 and r['wall_seconds']<=15
rb=(json.dumps(r,sort_keys=True,indent=2)+'\n').encode()
with(root/'MATERIALIZATION_REPORT.json').open('xb')as f:assert f.write(rb)==len(rb)
print(json.dumps(dict(status=r['status'],report=pin(rb),files=len(rows),CPU_seconds=r['CPU_seconds'],wall_seconds=r['wall_seconds'])),flush=True)
