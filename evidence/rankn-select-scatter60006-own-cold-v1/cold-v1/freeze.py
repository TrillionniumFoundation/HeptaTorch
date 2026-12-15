import ast,base64,hashlib,json,os,stat,types
from pathlib import Path
R=Path('/tmp/heptatorch_scope_public_gap2379_v1')
P=Path('/workspace/scratch/96be4b2d4f31/root_recovery_v973/diagonal_ci_v1/repository/tools/current_runtime/rankn_diagonal_backward60005_successor_v2/repository')
E=json.loads("{\"cold-v1/build.py\":{\"bytes\":16201,\"sha256\":\"760334bebc1b23a2ed0aeee92949d3662c9a69d28c16b208afbca13dae1de2d7\",\"git_blob_sha1\":\"c516fee54fcaf6d1dda50961b68df75a0daf871c\"},\"cold-v1/artifacts43.py\":{\"bytes\":4258,\"sha256\":\"96870ce77d3042b8383a7d8295f406afe37835d87d784ccc723566dd0668d28b\",\"git_blob_sha1\":\"f8074acef7276e52ce9668cd2a7e30cccd846c41\"},\"cold-v1/whole-inverse.json\":{\"bytes\":58735,\"sha256\":\"bed27983d07749f36509e39ea2167d2e8168755f42fe61d036091245c0f7ea27\",\"git_blob_sha1\":\"7d1e120efa60a92522b9ecc76cd7ad2fa8d0feab\"},\"cold-v1/tool-transfer.json\":{\"bytes\":1582137,\"sha256\":\"fe2e0ae5fb1c0a54a1b5af2867e3680c809533dc50d64256ec8532d560f70dcb\",\"git_blob_sha1\":\"911b6ff1a179b58390d71dea24cbb96d8b870141\"}}")
m=types.ModuleType('new_cold');m.__file__=str(R/'cold-v1/build.py')
exec(compile((R/'cold-v1/build.py').read_bytes(),m.__file__,'exec'),m.__dict__)
for p,e in E.items():m.need(m.pin(m.read(R/p))==e,'new source '+p)
def put(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
 with os.fdopen(fd,'wb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 m.need(m.read(p)==b and stat.S_IMODE(p.lstat().st_mode)==mode,'whole new copy')
copied={}
for p,sha in m.FIXED.items():
 dst=R/'repository'/p
 if not dst.exists():put(dst,m.read(P/p,sha))
 m.read(dst,sha);copied[str(dst.relative_to(R))]=m.pin(m.read(dst))
tr=json.loads(m.read(R/'cold-v1/tool-transfer.json'))
for src,dst in [('stack-module-compiler','stack-module-compiler'),('stack-linker-session','generator-session-linker-image16')]:
 x=tr['tools'][src];raw=bytearray()
 m.need(x['original_before']==x['original_after'],'original unchanged')
 for c in x['chunks']:
  b=base64.b64decode(c['data_base64'],validate=True)
  m.need(c['offset']==len(raw)and c['next_offset']==len(raw)+len(b)and hashlib.sha256(b).hexdigest()==c['chunk_sha256'],'chunk');raw.extend(b)
 m.need(m.pin(raw)=={k:x[k]for k in ('bytes','sha256','git_blob_sha1')}and x['sha256']==m.TOOLS[dst],'whole tool')
 put(R/'tools'/dst,raw,0o500);copied['tools/'+dst]=m.pin(raw)
inv=json.loads(m.read(R/'cold-v1/whole-inverse.json'))
for k in ('build','reader'):
 x=inv[k];s=x['after']
 for e in reversed(x['edits']):
  for p in reversed(e['after_offsets']):
   m.need(s[p:p+len(e['after'])]==e['after'],'exact inverse span')
   s=s[:p]+e['before']+s[p+len(e['after']):]
 m.need(s==x['before'],'whole inverse')
paths=['cold-v1/build.py','cold-v1/artifacts43.py','source-lock.json','source-v1/report.json','source-v1/partition/manifest.json']+['repository/'+x for x in m.FIXED]+['tools/'+x for x in m.TOOLS]
m.need(len(paths)==len(set(paths))==17,'all cold17')
for p in paths:
 if p.endswith('.py'):compile(m.read(R/p),str(R/p),'exec',dont_inherit=True,optimize=0)
proof=m.module(R/'cold-v1/artifacts43.py','reader').proof(R/'repository')
lock=dict(schema='heptatorch.select-scatter60006.frozen-cold-source.v1',files={p:m.pin(m.read(R/p))for p in sorted(paths)},source=m.pin(m.read(R/'generated-v1/aggregate.hepta')),objects=43,tool_processes=44,artifacts=135,new_native=None,original_tool_transport=tr['original_sdk_capsule'])
lp=m.dump(R/'cold-v1/lock.json',lock)
report=dict(status='FROZEN_NOT_EXECUTED',lock=lp,whole_inverse=True,AST=True,copies=copied,original_reader_proof=proof,compiler_executed=False,native_executed=False)
rp=m.dump(R/'cold-v1/freeze-report.json',report)
print(json.dumps(dict(status=report['status'],lock=lp,report=rp),sort_keys=True))
