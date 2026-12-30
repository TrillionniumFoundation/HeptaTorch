"""Preserve the original installation envelope and complete metadata inverse."""
import base64,hashlib,json,pathlib,types,zlib
P=pathlib.Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def put(n,b):
 p=P/n
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
 assert p.read_bytes()==b
raw=(P/'ORIGINAL_INSTALL_LAUNCH.json').read_bytes();assert pin(raw)==dict(bytes=378119,sha256='e8cc1357d33ee3ba4077bc17aa19ad08e30689638860f6f31b382d2d3e26b6ec')
source=(P/'MATERIALIZE_SOURCE110.v2.py').read_bytes();packet=(P/'PACKET.json').read_bytes();old=json.loads(raw);new=dict(old)
assert pin(source)==dict(bytes=39823,sha256='5e4e68f8c2f1d6f882a73ba001749259a90799a84a09341703e8fa0ace48208f')
new.update(args=['-I','-S','-B','-c',source.decode()],stdin=packet.decode(),idempotency_key='r54-matching-inspection-source110-materialize-v1')
assert {k for k in old if old[k]!=new[k]}=={'args','stdin','idempotency_key'}and set(old)==set(new)
assert (new['timeout_seconds'],new['memory_max_bytes'],new['nice'],new['host'])==(35,268435456,19,'ai395')
m=types.ModuleType('_inverse');exec(compile(source,'materializer','exec'),m.__dict__)
assert m.PACKET_PIN==pin(packet)
after=enc(new);inverse=enc(m.metadata_inverse(raw,after));z=zlib.compress(inverse,9);d=zlib.decompressobj();assert d.decompress(z,len(inverse)+1)==inverse and d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b''
env=enc(dict(schema='r54.matching-inspection.complete-launch-inverse-envelope.v1',encoding='base64+zlib',compressed=pin(z),decoded=pin(inverse),data_base64=base64.b64encode(z).decode(),whole_decoded_inverse_verified=True,original_resources_unchanged=True))
for n,b in [('MATERIALIZATION_EXECUTION_ARGS.v2.json',after),('MATERIALIZATION_LAUNCH_WHOLE_INVERSE.v2.json',inverse),('MATERIALIZATION_LAUNCH_WHOLE_INVERSE.v2.zlib.json',env)]:put(n,b)
print(json.dumps(dict(launch=pin(after),inverse=pin(inverse),envelope=pin(env)),sort_keys=True))
