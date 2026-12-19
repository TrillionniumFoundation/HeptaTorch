#!/usr/bin/env python3
"""Archive complete already-finished reference originals; no Torch or native run."""
from pathlib import Path
import gzip,hashlib,io,json,os,stat,tarfile,zlib
ROOT=Path('/tmp/HeptaTorch-f64-reshape113-public24-fixed-reference-H-v1/reference')
OUT=Path('/tmp/HeptaTorch-f64-reshape113-reference-complete-originals-H-v1')
NAMES={'report.json','complete-source-gate.json','complete-private-before.json','complete-private-after.json','actual-provenance/report.json','actual-provenance/reshape113-report.json','process/runner.json','process/request-intent.json','process/runner.stdout','process/runner.stderr'}
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(s):return dict(dev=s.st_dev,ino=s.st_ino,size=s.st_size,mode=stat.S_IMODE(s.st_mode),nlink=s.st_nlink,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def read(path):
 s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1,'ordinary single-link completed output');raw=path.read_bytes();need(identity(s)==identity(path.lstat())and len(raw)==s.st_size,'stable complete original');return raw,identity(s)
def main():
 os.umask(0o022);OUT.mkdir(parents=True,exist_ok=False);need(not any(p.is_symlink()for p in ROOT.rglob('*'))and{p.relative_to(ROOT).as_posix()for p in ROOT.rglob('*')if p.is_file()}==NAMES,'complete closed ten original output files')
 files={};records=[];blobs={}
 for name in sorted(NAMES):
  raw,ident=read(ROOT/name);files[name]=raw;item=dict(path=name,**pin(raw),identity=ident);records.append(item);blobs[item['sha256']]=raw
 need(pin(files['report.json'])==dict(bytes=29058,sha256='de73e3205291a763bc57972f670d2d69f7c3a31ccf2e6710f45130aacecee41c'),'whole independently read actual outer')
 need(pin(files['actual-provenance/reshape113-report.json'])==dict(bytes=171643,sha256='3d899fc986e4e2dcbaab3cb4276bcb47629dc9d0e1c2220397122c2035c116a5'),'whole actual mathematics')
 need(pin(files['actual-provenance/report.json'])==dict(bytes=17750,sha256='377fef186eb74500152e0548b838eb73d6462d43f35e47162e9d7af8c053874f'),'whole actual eleven predicates')
 need(files['complete-private-before.json']==files['complete-private-after.json']and pin(files['complete-private-before.json'])==dict(bytes=13179663,sha256='e0cab6b08b685fad20f5fbef43b322cc75b05c579b08617daa087b80d468a8ea'),'all before and after custody bytes')
 outer=json.loads(files['report.json']);data=json.loads(files['actual-provenance/reshape113-report.json']);eleven=json.loads(files['actual-provenance/report.json']);terminal=json.loads(files['process/runner.json'])
 need(outer['status']=='PASS_FIXED_TORCH_F64_RESHAPE113_PUBLIC24_AND_FULL_CUSTODY'and outer['entire_before_after_custody_equal']and outer['lock_released_before_native_join'],'complete original reference result')
 need(eleven['status']=='PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES'and len(eleven['oracle_provenance']['checks'])==11 and all(x is True for x in eleven['oracle_provenance']['checks'].values()),'all original eleven actual predicates')
 need(outer['process']==terminal and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['timeout_seconds']==1200 and not any(terminal.get(k)for k in('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'whole original worker terminal and resource limits')
 need(files['process/runner.stderr']==b''and pin(files['process/runner.stdout'])==dict(bytes=terminal['stdout_bytes'],sha256=terminal['stdout_sha256']),'whole original worker streams')
 need(data['status']=='OBSERVED_FIXED_TORCH_F64_RESHAPE113_PUBLIC24'and data['cases']==len(data['rows'])==24 and data['snapshots']==160 and data['successful_backward']==data['saved_error_count']==0 and data['rng_unchanged']and data['inputs_unchanged'],'all new actual mathematical observations')
 need(data['actual_process']==eleven['actual_process']and data['original_eleven_report']==pin(files['actual-provenance/report.json']),'same actually proven process')
 for row in data['rows']:need(row['status']=='PASS_COMPLETE_REFERENCE_OBSERVATION'and row['error']is None and not row['warnings'],'every real actual reference case succeeded')
 manifest=dict(schema='heptatorch.complete-reference-originals.v1',original_job='1a28edc4c15-774e-8ee6',original_request_digest='511908e0c02329cf72a8c682650a64c75f8b9ab600e6ea7380e43c259d4637b8',original_root=str(ROOT),original_files=len(records),unique_blobs=len(blobs),original_bytes=sum(len(b)for b in files.values()),files=records,blobs={key:pin(value)for key,value in sorted(blobs.items())},outer=pin(files['report.json']),mathematics=pin(files['actual-provenance/reshape113-report.json']),cases=24,snapshots=160,original84_reference_resampled=False,reference_reexecuted=False,native_executed=False)
 manifest_raw=enc(manifest);stream=io.BytesIO()
 with tarfile.open(fileobj=stream,mode='w:',format=tarfile.USTAR_FORMAT)as archive:
  for name,raw in [('manifest.json',manifest_raw)]+[('blobs/'+key,value)for key,value in sorted(blobs.items())]:
   member=tarfile.TarInfo(name);member.size=len(raw);member.mode=0o644;member.mtime=0;member.uid=member.gid=0;archive.addfile(member,io.BytesIO(raw))
 tar=stream.getvalue();compressed=gzip.compress(tar,compresslevel=9,mtime=0);z=zlib.decompressobj(31);restored=z.decompress(compressed,len(tar)+1);need(z.eof and not z.unconsumed_tail and not z.unused_data and restored==tar,'whole original archive CRC EOF and bytes')
 target=OUT/'complete-originals.tar.gz'
 with target.open('xb')as file:file.write(compressed)
 target.chmod(0o644);need(target.read_bytes()==compressed,'complete compressed readback')
 for row in records:
  raw,ident=read(ROOT/row['path']);need(raw==files[row['path']]and ident==row['identity'],'all ten original bytes and identities rechecked')
 report=dict(status='PASS_COMPLETE_TEN_REFERENCE_ORIGINALS_ARCHIVED',archive=pin(compressed),tar=pin(tar),manifest=pin(manifest_raw),archive_members=1+len(blobs),original_files=len(records),unique_blobs=len(blobs),original_bytes=manifest['original_bytes'],cases=24,snapshots=160,outer=manifest['outer'],mathematics=manifest['mathematics'],all_original_bytes_identity_rechecked=True,reference_reexecuted=False,Torch_executed=False,native_executed=False)
 (OUT/'manifest.json').write_bytes(manifest_raw);(OUT/'report.json').write_bytes(enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
