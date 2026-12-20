"""Read every byte of the H transport and its complete original CAS without execution."""
from pathlib import Path, PurePosixPath
import hashlib,json,lzma,os,stat,sys,tarfile,time
XZ=Path('/run/heptatorch-fixed3924-H-v2-retrieval/originals.xz')
OUT=Path('/run/heptatorch-fixed3924-H-v2-retrieval/primary-readback')
XP=dict(bytes=5467400,sha256='2480aa96f750de56d76589a505cb19af7439ad8c502fccf894fa2184f6189d3b')
RP=dict(bytes=272885760,sha256='78bd0e4d7670d1c203ec14f415f7cfecd2973764545fb6882281090f95db1b0c')
MP=dict(bytes=1398728,sha256='b24325bacde8bca4ba8c3248c70f73a19266de6f6967e133c971b470c6b3922d')
NP=dict(bytes=13774848,sha256='393661764a92a71e63155589a9f5f357e4146744fdcd0b459afd79daa09cde91')
def need(v,m):
 if not v:raise ValueError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def rel(n):
 p=PurePosixPath(n);need(type(n)is str and n and not p.is_absolute()and'..'not in p.parts and'.'not in p.parts and p.as_posix()==n,'closed original path');return p
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole local saved bytes')
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'use -I -S -B')
 os.umask(0o022);OUT.mkdir(exist_ok=False);started=time.monotonic()
 s=XZ.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and pin(XZ.read_bytes())==XP,'complete received XZ bytes')
 d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);h=hashlib.sha256();n=0
 with XZ.open('rb')as f:
  for c in iter(lambda:f.read(65536),b''):
   b=d.decompress(c);h.update(b);n+=len(b)
   if d.eof:
    need(not d.unused_data and not f.read(1),'only exact XZ stream');break
 need(d.eof and d.check==lzma.CHECK_CRC64 and dict(bytes=n,sha256=h.hexdigest())==RP,'complete XZ CRC EOF and raw tar')
 selected={'actual/build/report.json','actual/build/paired-readback.json','actual/restored/report.json','actual/wrapper-prepared.json','control/terminal.json','setup/checkout.json','control/actual-result.json'}
 manifest=None;rows=None;blobs={};kept={};seen=set()
 with tarfile.open(XZ,'r|xz')as tar:
  for m in tar:
   need(m.isfile()and m.mode==0o644 and m.mtime==0 and m.name not in seen,'ordinary unique complete CAS member');seen.add(m.name);b=tar.extractfile(m).read();need(len(b)==m.size,'whole CAS data')
   if m.name=='manifest.json':
    need(manifest is None and len(seen)==1 and pin(b)==MP,'exact first manifest');manifest=json.loads(b);rows=manifest['files'];save(OUT/'manifest.json',b)
    need(len(rows)==manifest['logical_files']==3544 and manifest['logical_bytes']==390521208 and manifest['unique_blobs']==2244,'whole inventory')
    needed={r['sha256']for r in rows if r['path']in selected}
   else:
    need(manifest is not None and m.name.startswith('blobs/'),'manifest then blobs');digest=m.name[6:];need(len(digest)==64 and all(c in'0123456789abcdef'for c in digest)and hashlib.sha256(b).hexdigest()==digest,'whole addressed blob')
    blobs[digest]=pin(b)
    if digest in needed:kept[digest]=b
 need(rows is not None and len(blobs)==2244 and seen=={'manifest.json'}|{'blobs/'+r['sha256']for r in rows},'closed full CAS inventory')
 paths={}
 for r in rows:
  rel(r['path']);need(r['path']not in paths and type(r['mode'])is int and 0<=r['mode']<=0o777,'unique path with ordinary preserved mode');paths[r['path']]=r
  need(blobs[r['sha256']]=={k:r[k]for k in('bytes','sha256')},'every original joins complete addressed bytes')
 need(sum(r['bytes']for r in rows)==390521208 and selected<=set(paths),'all original bytes and complete selected reports')
 for name in sorted(selected):save(OUT/'reports'/rel(name),kept[paths[name]['sha256']])
 public=json.loads(kept[paths['actual/build/report.json']['sha256']])
 need(public['status']=='PASS_SOURCE_NATIVE_COLD_PAIR_AND_363_CASES'and public['numerical_cases']==363 and public['tool_processes']==64 and public['units_per_build']==31 and public['compared_native_products']==34 and public['native']==NP,'preserved finite actual public joins')
 need(public['all_inputs_unchanged']and not public['old_physical_qualification_transferred']and not public['default_runtime_promoted']and not public['full_pytorch_rewrite_complete'],'original scope remains finite')
 pair=paths['actual/build/paired-readback.json'];need({k:pair[k]for k in('bytes','sha256')}==public['paired_report'],'whole actual paired report')
 for build in('native-first','native-second'):
  r=paths['actual/build/'+build+'/heptatorch'];need({k:r[k]for k in('bytes','sha256')}==NP and r['mode']==0o500,'whole preserved actual image and mode')
 terminal=json.loads(kept[paths['control/terminal.json']['sha256']])
 need(terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0 and not terminal['forced_cleanup']and not terminal['cleanup_errors']and not terminal['running_descendants_after_cleanup'],'whole actual supervisor terminal')
 restored=json.loads(kept[paths['actual/restored/report.json']['sha256']])
 need(restored['status']=='PASS_COMPLETE_FIXED3924_BASIS_RESTORATION'and restored['restored_files']==69 and not restored['qualification_transferred'],'all restored original build inputs')
 prepared=json.loads(kept[paths['actual/wrapper-prepared.json']['sha256']])
 need(prepared['staged_input_files']==182 and prepared['reproduce'] and prepared['expected_reproduce_cases']==363 and prepared['original_phase_limits_unchanged'] and not prepared['root_makefile_modified']and not prepared['original_entry_and_profile_modified'],'complete unchanged public input staging')
 checkout=json.loads(kept[paths['setup/checkout.json']['sha256']]);need(checkout['commit']=='fdd6b11a809a2d3ce9505c4045cc6d9f3537f8ae'and not checkout['qualification_transferred'],'original exact fresh Git checkout')
 need(ident(s)==ident(XZ.lstat())and pin(XZ.read_bytes())==XP,'transport physical identity and whole bytes unchanged')
 report=dict(schema='heptatorch.fixed3924.H-transport-primary-whole-readback.v1',status='PASS_COMPLETE_XZ_RAW_TAR_AND_ALL_ORIGINAL_CAS_BYTES',xz=XP,raw_tar=RP,manifest=MP,logical_files=3544,logical_bytes=390521208,unique_blobs=2244,complete_modes_checked=True,strict_xz_crc_and_single_eof=True,all_control_and_raw_originals_retained=True,complete_actual_report_joins=True,actual_public_cases=363,actual_tool_processes=64,actual_units_per_build=31,actual_paired_products=34,actual_restored_basis_files=69,actual_staged_public_inputs=182,reader_native_or_Torch_or_network_executed=False,restored_physical_qualification_transferred=False,default_runtime_promoted=False,full_pytorch_rewrite_complete=False,elapsed_seconds=time.monotonic()-started)
 save(OUT/'report.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()

