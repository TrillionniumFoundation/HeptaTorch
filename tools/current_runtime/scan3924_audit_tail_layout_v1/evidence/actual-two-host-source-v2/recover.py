"""Restore the exact two-host source-only layout evidence; execute no compiler or native."""
import argparse,base64,hashlib,io,json,pathlib,stat,tarfile,zlib
HERE=pathlib.Path(__file__).resolve().parent
def require(ok,what):
 if not ok:raise RuntimeError(what)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=pathlib.Path(p);s=p.lstat()
 require(stat.S_ISREG(s.st_mode) and not p.is_symlink(),'regular input')
 b=p.read_bytes();t=p.lstat()
 require((s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mode,t.st_mtime_ns,t.st_ctime_ns),'stable input')
 return b
def unpack_sdk(b):
 j=json.loads(b)
 require(j.get('isError') is not True,'SDK error')
 texts=[x['text'] for x in j['content'] if x.get('type')=='text']
 require(len(texts)==1,'one SDK result')
 return json.loads(texts[0])
def recover(output):
 index=json.loads(read(HERE/'archive-index.json'))
 require(index['schema']=='heptatorch.audit-layout-originals.v1','schema')
 pieces=[];at=0
 for part in index['archive']['parts']:
  name=pathlib.PurePosixPath(part['path'])
  require(not name.is_absolute() and '..' not in name.parts and name.parts[0]=='parts','part path')
  wire=read(HERE/name)
  require(pin(wire)==part['encoded'],'encoded part')
  b=base64.b64decode(wire.strip(),validate=True)
  require(pin(b)==part['decoded'] and at==part['compressed_offset'],'decoded part')
  at+=len(b);pieces.append(b)
 compressed=b''.join(pieces)
 require(pin(compressed)==index['archive']['gzip'],'whole gzip')
 z=zlib.decompressobj(31);raw=z.decompress(compressed)+z.flush()
 require(z.eof and not z.unused_data and not z.unconsumed_tail,'gzip CRC EOF')
 require(pin(raw)==index['archive']['tar'],'whole tar')
 records=index['records'];require(len(records)==index['record_count'],'record count')
 names=[r['path'] for r in records];require(len(names)==len(set(names)),'unique names')
 contents={}
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as tf:
  members=tf.getmembers();require([m.name for m in members]==names,'complete ordered members')
  for m,r in zip(members,records):
   p=pathlib.PurePosixPath(m.name)
   require(m.isfile() and not p.is_absolute() and '..' not in p.parts and m.name==str(p),'regular safe member')
   require(m.mode==r['mode'],'original mode')
   b=tf.extractfile(m).read();require(pin(b)=={'bytes':r['bytes'],'sha256':r['sha256']},'member bytes')
   contents[m.name]=b
 require(sum(len(b) for b in contents.values())==index['original_bytes'],'original byte population')
 require(contents['H/plan.json']==contents['Primary/plan.json'],'identical complete plans')
 status=unpack_sdk(contents['H/authority-sdk.json']);streams=unpack_sdk(contents['H/streams-sdk.json'])
 require(status['job_id']==streams['job_id']=='1a290e0e35b-774e-a51c','actual identity')
 require(status['state']=='succeeded' and status['exit_code']==0 and status['output_complete'] and status['output_durable'],'authority')
 require(status['timed_out'] is False and status['cancelled'] is False,'termination')
 for stream in ['stdout','stderr']:
  d=streams[stream];b=bytes.fromhex(d['bytes_hex'])
  require(d['offset']==0 and d['eof'] and d['next_offset']==d['size']==len(b),'whole original stream')
  require(contents['H/'+stream]==b and b.decode()==d['text'],'whole stream bytes')
  require(status['log_synced'][stream] and not status['log_truncated'][stream],'durable stream')
 require(len(contents['H/stdout'])==543 and contents['H/stderr']==b'','actual stream counts')
 require(json.loads(contents['Primary/terminal.json'])['exit_code']==0,'Primary terminal')
 for label in ['H','Primary']:
  report=json.loads(contents[label+'/report.json'])
  require(report['status']=='PASS_COMPLETE_ORIGINAL_SOURCE_GATES_SINGLE_FUNCTION_RELOCATION','source result')
  require(report['unit_count']==31 and report['external_calls']==31897,'original population')
  require(report['changed_units']==['scan3920v1_16','scan3920v1_20'],'two changed units')
  require(report['compiler_executed'] is False and report['native_executed'] is False and report['numerical_qualification'] is False,'source-only scope')
  require(report['audit']=={'process_attempts':0,'Torch_import_attempts':0},'original read-only audit')
  require(report['all_input_bytes_modes_identities_rechecked'] is True,'physical reread')
 require(not output.exists() and not output.is_symlink(),'fresh output')
 output.mkdir(parents=True)
 for r in records:
  p=output/r['path'];p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb') as f:f.write(contents[r['path']])
  p.chmod(r['mode']);require(pin(read(p))=={'bytes':r['bytes'],'sha256':r['sha256']},'restored readback')
 report=dict(status='PASS_COMPLETE_ORIGINAL_ARCHIVE_RESTORED',records=len(records),original_bytes=index['original_bytes'],gzip=index['archive']['gzip'],tar=index['archive']['tar'],whole_plans_identical=True,source_only=True,native_executed=False,numerical_qualification=False,output=str(output))
 (output/'recovery.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 return report
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output',type=pathlib.Path,required=True);a=ap.parse_args()
 print(json.dumps(recover(a.output),sort_keys=True))
if __name__=='__main__':main()
