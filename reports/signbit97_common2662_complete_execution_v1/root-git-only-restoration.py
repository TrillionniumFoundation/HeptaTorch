import argparse,base64,hashlib,io,json,lzma,stat,sys,tarfile,types
from pathlib import Path
config=json.loads("{\"root\":\"/data/heptatorch-26f138-root-signbit97-final-git-only-restore-v1\",\"package\":\"/data/heptatorch-26f138-root-signbit97-public-git12-readback-v1/repository/reports/signbit97_common2662_complete_execution_v1\",\"files\":[{\"blob\":\"d01a3bb1b31c23f7ed7287642f71e70eaa822d31\",\"bytes\":1533157,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-archive-v4/package/manifest.json\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/manifest.json\",\"sha256\":\"e55932e663ef3705a1d4c77d001d8934e6936746fca4a43ebf03989ac1866c6a\"},{\"blob\":\"2fe48fc81a0d324886ed7ad563c7906e073c58bc\",\"bytes\":5161,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-archive-v4/package/qualification.json\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/qualification.json\",\"sha256\":\"70c6ec4c84e2c36da9a676eb3786f7d48261a3109e02cbc6a8534fe3934bb689\"},{\"blob\":\"7f5976f5b0306b80350f844831d9c5dec34fa18b\",\"bytes\":98585,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-archive-v4/package/selection.json\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/selection.json\",\"sha256\":\"308397a85e726102f2821f4f54083355268ac1f981fd2194be48d23eeac7fddb\"},{\"blob\":\"24e14d08909e5f9264d29638a63291bd63e30da7\",\"bytes\":19167,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-archive-v4/package/archive.py\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/archive.py\",\"sha256\":\"b5057b5af3ccd7ee9cb142f4894f252875cad908e9ac11916e24b70cc25cdd0d\"},{\"blob\":\"0aab6ac398fb192ffbd5564f3bc818e014d56171\",\"bytes\":22934,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-archive-v4/package/archive-source-inverse.json\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/archive-source-inverse.json\",\"sha256\":\"977a85e35d85383a8eeed00507bfca6bec300b72e040b2aa91f9a34700bc1de1\"},{\"blob\":\"c16f4365cefb5062627c7b12c1111ce9f00348f3\",\"bytes\":8388608,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-archive-v4/package/complete-cas.tar.xz.part-000\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/complete-cas.tar.xz.part-000\",\"sha256\":\"3a0170ccd9e1a6b8b7781fb42a2c9eba4f6dadd8db28fe1b81ebc60709571e43\"},{\"blob\":\"f1ea70ed05ffba44f833bb8f8a9441a78393f65d\",\"bytes\":8184608,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-archive-v4/package/complete-cas.tar.xz.part-001\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/complete-cas.tar.xz.part-001\",\"sha256\":\"e4aea5a1efe0da753e1c6ce44a1e886512bfc3e1e0ca1d4260a3bbdbb2918d68\"},{\"blob\":\"d86d830450b69c555dafc3fc758f3cf94cf6b1ba\",\"bytes\":19686,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-git-v1/inputs/restore.py\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/restore.py\",\"sha256\":\"ad5e3b3a0fec281d171fe0998f7451c97f1482251d8f58e90112c15ccfdb2fa8\"},{\"blob\":\"232c9eae41617e4ce9208d17abbc3312166f995a\",\"bytes\":4215,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-git-v1/inputs/root-capture-authority.json\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/root-capture-authority.json\",\"sha256\":\"63b75d5aed25a430e7c33651790710e7320b8a886cc6217b43c0e6d30de2a80d\"},{\"blob\":\"73ce2c1ddadde0604ef9b2b39455287b4d8b9a6f\",\"bytes\":1695,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-git-v1/inputs/README.md\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/README.md\",\"sha256\":\"2f148ac76c1840cfd34cfc80307a53e547e7e95217b210dfe8c2f7dcd73b18ea\"},{\"blob\":\"44b57f553644abb9358416b57134cb2ac7131575\",\"bytes\":5746,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-archive-v4/restored-originals/report.json\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/root-original-capture-restoration.json\",\"sha256\":\"80fadfcb35f716bec3db06cab86d483b6f352d2ee9f9d76bb3fc022d570b20d6\"},{\"blob\":\"3678252ba223d2b29df9bc7156a2535ace027b2d\",\"bytes\":734525,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-capture-transport-v4/runner.py\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/root-complete-capture-controller.py\",\"sha256\":\"c07bf8553cebcf4e197337ef85ec3945bc68deb94026e71f0fd1549697df099f\"}]}")
def need(v,m):
 if not v:raise ValueError(m)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def whole(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),'ordinary complete fetched Git body')
 raw=path.read_bytes();b=path.lstat()
 need((a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_size,b.st_mtime_ns,b.st_ctime_ns) and len(raw)==a.st_size,'stable full Git body')
 return raw
root=Path(config['root']);root.mkdir(parents=True,exist_ok=False);package=Path(config['package']);out=root/'restored';attempts=[]
for row in config['files']:
 raw=whole(package/Path(row['path']).name)
 need(ident(raw)=={k:row[k] for k in ('bytes','sha256')},'whole original Git file')
 need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==(row.get('blob') or row.get('blob_sha')),'complete Git blob identity')
def audit(event,args):
 if event in {'subprocess.Popen','os.system','os.exec','os.posix_spawn','os.posix_spawnp','os.fork','os.forkpty'}:
  attempts.append(event);raise RuntimeError('no process during Git-only restoration')
 if event=='import' and args and (args[0]=='torch' or args[0].startswith('torch.')):
  attempts.append('Torch');raise RuntimeError('no Torch during Git-only restoration')
 if event=='open' and args and isinstance(args[0],(str,bytes)):
  p=Path(args[0].decode() if isinstance(args[0],bytes) else args[0]).absolute()
  if str(p).startswith('/data/') and not(p.is_relative_to(package) or p.is_relative_to(root)):
   attempts.append(str(p));raise RuntimeError('all original data paths forbidden')
sys.addaudithook(audit)
source=whole(package/'restore.py');module=types.ModuleType('root_signbit97_complete_Git_restore');module.__file__=str(package/'restore.py')
exec(compile(source,str(package/'restore.py'),'exec',dont_inherit=True,optimize=0),module.__dict__)
restored=module.restore(package,out)

need(restored['files']==3658 and restored['original_bytes']==135431656 and restored['current_originals_compared'] is False and not attempts,'entire original signbit population and modes restored solely from fetched Git')
q=restored['qualification'];groups={r['variant']:r for r in q['groups']}
need(q['successful_cases']==97 and q['preserved_failed_original_scope_cases']==97 and
 sum(r['counts']['complete_Owner_archives'] for r in q['groups'])==852 and
 sum(r['counts']['complete_Owner_logical_bytes'] for r in q['groups'])==595044160,
 'all original cases and complete logical Owner bodies')
need(groups['u64max-successor']['numerical_qualification'] is True and groups['original-opcodes']['numerical_qualification'] is False and groups['original-opcodes']['original_native_failures']==['packet-controls'] and not groups['u64max-successor']['original_native_failures'],'failed original contract remains failed and explicit successor scope preserved')
report=dict(status='PASS_ROOT_GIT_ONLY_COMPLETE_SIGNBIT97_SUCCESSOR_AND_PRESERVED_ORIGINAL_FAILURES',restoration=restored,original_data_open_attempts=attempts,native_executed=False,Torch_executed=False,numerical_PASS_transferred=False,full_pytorch_rewrite_complete=False)
raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();path=root/'root-git-only-restoration.json';path.write_bytes(raw)
print(json.dumps(dict(status=report['status'],files=3658,bytes=135431656,proof=dict(path=str(path),**ident(raw)))),flush=True)
