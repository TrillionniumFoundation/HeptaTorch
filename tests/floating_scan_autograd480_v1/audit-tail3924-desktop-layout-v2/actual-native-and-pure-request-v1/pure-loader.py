import hashlib,json,os,stat,sys
from pathlib import Path
raw=sys.stdin.buffer.read(1048577)
assert len(raw)==1247 and hashlib.sha256(raw).hexdigest()=="4de1da4ddd962378ef19ecb576b25026b48286217eee490ad98d9c3bb5516b22"
root=Path("/tmp/HeptaTorch-scan3924-audit-tail480-layout-H-v1")
assert root.is_dir() and not root.is_symlink()
pure=root/'pure'
expected=json.loads("[{\"bytes\":4969,\"path\":\"basis-diagnose.py\",\"sha256\":\"c1346d2044f684feea8cd8875e2d1104a3256efbc974e9d6fa6d83d3f6062aa7\"},{\"bytes\":3288,\"path\":\"compare.py\",\"sha256\":\"74b7a85105500ecc435e498ee6c832dcc0c1e655eb8d46d9b335655184affef7\"},{\"bytes\":3376,\"path\":\"controls.py\",\"sha256\":\"192dbdeba22f7e02ffc5eb3b9abe94461f398608b424cf89f1690de1d217b998\"},{\"bytes\":4390,\"path\":\"replay.py\",\"sha256\":\"b59c65f116f370fa7c9f5b15d490e29abc3e0284fd6370fbee167b95fb96824d\"},{\"bytes\":7098,\"path\":\"run.py\",\"sha256\":\"c6c0a327de989101a16121d1c122ac5d0603a31a679f541e75617b198bd890b0\"},{\"bytes\":951,\"path\":\"source-lock.json\",\"sha256\":\"7e2fa717fcb550c277a13c354484d1781a1fb6d33c131ddd31d2ceef2095a887\"},{\"bytes\":3281,\"path\":\"source_check.py\",\"sha256\":\"5c1fe0034e749781778c42ee2f8c97a5e0c6cdf81915fe39a05d1be682f06417\"}]")
assert not any(p.is_symlink() for p in pure.rglob('*'))
assert {p.relative_to(pure).as_posix() for p in pure.rglob('*') if p.is_file()}=={r['path'] for r in expected}
for r in expected:
 p=pure/r['path'];s=p.lstat();b=p.read_bytes();t=p.lstat()
 assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644
 assert (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_mode,t.st_nlink,t.st_size,t.st_mtime_ns,t.st_ctime_ns)
 assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256']
p=root/'pure-request-v1.json'
with p.open('xb') as f:
 f.write(raw);f.flush();os.fsync(f.fileno())
assert p.read_bytes()==raw
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(pure/'run.py'),'--request',str(p)])
