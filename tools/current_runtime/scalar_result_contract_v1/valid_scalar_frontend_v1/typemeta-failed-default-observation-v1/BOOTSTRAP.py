import hashlib,json,os,pathlib,stat,sys
EXPECTED={"bytes":253592,"sha256":"264d79303db2b511b81cafb25f629cdbbc814ca50f36a31313d056163bae6b43"}
ROOT=pathlib.Path("/home/qq/HeptaTorch-work/scalar-result-contract-v1/typemeta-failed-default-observation-v1")
raw=sys.stdin.buffer.read(1048577)
assert len(raw)<=1048576 and {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}==EXPECTED
bundle=json.loads(raw);assert bundle['schema']=='heptatorch.typemeta-failed-default.materialized-source-bundle.v1'and bundle['root']==str(ROOT)
assert len(bundle['files'])==10 and all(pathlib.PurePosixPath(n).name==n and n not in ('.','..')for n in bundle['files'])
assert os.getpriority(os.PRIO_PROCESS,0)==19
groups=[l[3:]for l in pathlib.Path('/proc/self/cgroup').read_text().splitlines()if l.startswith('0::')];assert len(groups)==1
cg=pathlib.Path('/sys/fs/cgroup')/groups[0].lstrip('/');assert (cg/'memory.max').read_text().strip()=='4294967296'
assert str(pathlib.Path(sys.executable).resolve())=='/home/qq/.local/share/uv/python/cpython-3.12.16-linux-x86_64-gnu/bin/python3.12'
ROOT.mkdir(mode=0o700,parents=True,exist_ok=False)
for name,row in bundle['files'].items():
 b=row['whole_utf8'].encode();assert len(b)==row['bytes']and hashlib.sha256(b).hexdigest()==row['sha256']
 with (ROOT/name).open('xb')as f:assert f.write(b)==len(b)
 assert (ROOT/name).read_bytes()==b
with (ROOT/'BOOTSTRAP_INPUT_BUNDLE.json').open('xb')as f:f.write(raw)
source=sys.orig_argv[sys.orig_argv.index('-c')+1]
(ROOT/'ACTUAL_BOOTSTRAP.py').write_bytes(source.encode())
(ROOT/'BOOTSTRAP_RECEIPT.json').write_text(json.dumps({'status':'MATERIALIZED_COMPLETE_NEW_OBSERVATION_INPUTS','files':10,'input':EXPECTED,'cgroup':groups[0],'memory_max':4294967296,'nice':19,'executable':sys.executable,'old_reference_rerun':False},indent=2)+'\n')
print(json.dumps({'phase':'materialized_complete_new_inputs','root':str(ROOT),'files':10}),flush=True)
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(ROOT/'OBSERVE_FIXED_TYPEMETA_FAILURE.py')])
