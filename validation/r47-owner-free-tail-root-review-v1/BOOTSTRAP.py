import hashlib,json,os,stat,sys
from pathlib import Path
Q=json.loads("{\"parts\":[{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-owner-free-tail-root-transport-v1.part000.bin\",\"offset\":0,\"bytes\":524288,\"sha256\":\"7ea9fa4ecc0478788c7d08de938275235043822e442fc55085facd02ea0516d3\"},{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-owner-free-tail-root-transport-v1.part001.bin\",\"offset\":524288,\"bytes\":524288,\"sha256\":\"71b50038a2ad55c88e557a23ccbea00be9e559f38ef1222fb1a4a60b11ae2b8a\"},{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-owner-free-tail-root-transport-v1.part002.bin\",\"offset\":1048576,\"bytes\":524288,\"sha256\":\"754d6f2020f56a6d0219df50496ee1dd53915f48224b51dd55dbaec38a0ea9c5\"},{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-owner-free-tail-root-transport-v1.part003.bin\",\"offset\":1572864,\"bytes\":524288,\"sha256\":\"4e532a5a8884e63d739908ba0acdd7dd6084e66ca3c7136ed82072359b73a768\"},{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-owner-free-tail-root-transport-v1.part004.bin\",\"offset\":2097152,\"bytes\":172874,\"sha256\":\"22da34f902d1027293e96723e232448fee1c8feae08f0313ab3890476598c821\"}],\"transport\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-owner-free-tail-root-transport-v1.json\",\"bytes\":2270026,\"sha256\":\"50891f88255c0a708d1e48db648d8cd4bd2e217340701dcc312c058f30f19cd8\"},\"entry\":\"/home/qian-qi/HeptaTorch-work/r47-owner-free-tail-root-entry-v1.py\"}")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
chunks=[]
for e in Q['parts']:
 p=Path(e['path']);assert not any(x.is_symlink()for x in(p,*p.parents));b=p.read_bytes();assert pin(b)=={k:e[k]for k in('bytes','sha256')};chunks.append(b)
b=b''.join(chunks);assert pin(b)=={k:Q['transport'][k]for k in('bytes','sha256')}
p=Path(Q['transport']['path'])
with p.open('xb')as f:f.write(b)
assert p.read_bytes()==b
T=json.loads(b);e=T['entry'];assert e['path']==Q['entry'];code=e['whole_utf8'].encode();assert pin(code)=={k:e[k]for k in('bytes','sha256')}
with Path(Q['entry']).open('xb')as f:f.write(code)
assert Path(Q['entry']).read_bytes()==code
os.execv(sys.executable,[sys.executable,'-I','-S','-B',Q['entry'],Q['transport']['path'],Q['transport']['sha256']])
