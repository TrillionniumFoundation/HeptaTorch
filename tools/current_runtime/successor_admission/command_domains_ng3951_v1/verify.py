"""Independently restore every byte and repeat the source proof (no native)."""
from pathlib import Path
import argparse,base64,gzip,hashlib,io,json,os,subprocess,sys,tarfile,time
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--package',type=Path,default=Path(__file__).resolve().parent);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
 args.output.mkdir(parents=True,exist_ok=False);index_raw=(args.package/'archive-index.json').read_bytes();index=json.loads(index_raw);at=0;chunks=[]
 for row in index['parts']:
  encoded=(args.package/row['path']).read_bytes();assert len(encoded)==row['encoded_bytes']and sha(encoded)==row['encoded_sha256']
  assert encoded.endswith(b'\n')and b'\n'not in encoded[:-1]
  raw=base64.b64decode(encoded[:-1],validate=True);assert row['offset']==at and len(raw)==row['bytes']and sha(raw)==row['sha256'];at+=len(raw);chunks.append(raw)
 archive=b''.join(chunks);assert len(archive)==index['archive']['bytes']and sha(archive)==index['archive']['sha256']
 # zlib's explicit EOF/unused-data checks reject concatenated gzip streams.
 import zlib
 decoder=zlib.decompressobj(31);tar_raw=decoder.decompress(archive)+decoder.flush()
 assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
 assert len(tar_raw)==index['raw_tar']['bytes']and sha(tar_raw)==index['raw_tar']['sha256']
 restored=args.output/'restored';restored.mkdir();seen={}
 with tarfile.open(fileobj=io.BytesIO(tar_raw),mode='r:')as t:
  for member in t:
   name=member.name;p=Path(name);assert member.isfile()and not p.is_absolute()and'..'not in p.parts and name not in seen and name in index['members']
   row=index['members'][name];raw=t.extractfile(member).read();assert member.mode==row['mode']and len(raw)==member.size==row['bytes']and sha(raw)==row['sha256']
   out=restored/p;out.parent.mkdir(parents=True,exist_ok=True)
   with out.open('xb')as f:f.write(raw)
   out.chmod(row['mode']);assert out.read_bytes()==raw;seen[name]=dict(bytes=len(raw),sha256=sha(raw),mode=member.mode)
 assert set(seen)==set(index['members'])and len(seen)==index['member_count']
 actual=json.loads((restored/'evidence/increment-actual-v1/report.json').read_bytes())
 assert actual['status']=='PASS_INDEPENDENT_INCREMENT_WITH_POPULATION_HOLD'and actual['native_executed']is False and actual['full_source33_admission']=='HOLD'
 command=[sys.executable,'-I','-S','-B',str(restored/'scripts/run_increment.py'),'--basis',str(restored/'basis'),'--actual',str(restored/'inputs/actual.hepta'),'--previous',str(restored/'inputs/previous.hepta'),'--canonical',str(restored/'inputs/canonical.hepta'),'--modules',str(restored/'source'),'--output',str(args.output/'independent-source-recheck')]
 at=time.monotonic();process=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False,timeout=120)
 (args.output/'source-recheck.stdout').write_bytes(process.stdout);(args.output/'source-recheck.stderr').write_bytes(process.stderr)
 receipt=dict(argv=command,exit_code=process.returncode,elapsed_seconds=time.monotonic()-at,stdout=dict(bytes=len(process.stdout),sha256=sha(process.stdout)),stderr=dict(bytes=len(process.stderr),sha256=sha(process.stderr)),native_executed=False)
 (args.output/'source-recheck-receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
 assert process.returncode==0 and process.stderr==b''
 repeated=json.loads((args.output/'independent-source-recheck/report.json').read_bytes())
 assert repeated['status']==actual['status']and repeated['proofs']==actual['proofs']and repeated['negative_controls']==actual['negative_controls']and repeated['all_inputs_unchanged']is True
 report=dict(schema='heptatorch.ng3951.command-source-independent-reader.v1',status='PASS_COMPLETE_BYTES_AND_INDEPENDENT_SOURCE_RECHECK',archive_index_sha256=sha(index_raw),archive_sha256=sha(archive),raw_tar_sha256=sha(tar_raw),members=len(seen),member_bytes=sum(x['bytes']for x in seen.values()),complete_inventory=seen,source_recheck=receipt,actual_report_sha256=sha((restored/'evidence/increment-actual-v1/report.json').read_bytes()),independent_report_sha256=sha((args.output/'independent-source-recheck/report.json').read_bytes()),whole_proofs_and_negative_controls_identical=True,full_source33_admission='HOLD',native_executed=False,runtime_qualification_transferred=False)
 (args.output/'reader.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k not in('complete_inventory','source_recheck')},sort_keys=True))
if __name__=='__main__':main()
