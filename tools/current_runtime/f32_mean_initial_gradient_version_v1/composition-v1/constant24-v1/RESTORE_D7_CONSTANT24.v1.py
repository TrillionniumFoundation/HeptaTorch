#!/usr/bin/env python3
"""Restore all public24 original bytes and independently re-read complete stages and wire; execute no Torch/native."""
import argparse,base64,binascii,hashlib,io,json,os,resource,signal,stat,struct,time,zipfile,zlib,runpy,types
from pathlib import Path,PurePosixPath
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def safe(s):
 p=PurePosixPath(s);assert s==p.as_posix()and not p.is_absolute()and '..'not in p.parts and '\\'not in s
 return p
def main():
 a=argparse.ArgumentParser();a.add_argument('--frozen',type=Path,required=True);a.add_argument('--output',type=Path,required=True);x=a.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20));signal.alarm(90);os.nice(max(0,19-os.nice(0)))
 start,cpu=time.monotonic(),time.process_time();assert x.output.is_absolute()and not x.output.exists();x.output.mkdir(parents=True)
 raw=(x.frozen/'INDEX.json').read_bytes();assert pin(raw)=={'bytes': 2398, 'sha256': 'f9d70e70595cb0ac8183997276c800aa64e713dd381a554f4c1c901df4f64fb9', 'git_blob_sha': '0f8c5407ac434969dbdbf28b0578531eaac84f03'};index=json.loads(raw);parts=[];offset=0
 for i,row in enumerate(index['parts']):
  raw=(x.frozen/safe(row['path'])).read_bytes();assert pin(raw)==row['content'];p=json.loads(raw)
  assert p['index']==row['index']==i and p['offset']==row['offset']==offset
  b=base64.b64decode(p['base64'],validate=True);assert pin(b)==p['content']==row['decoded'];parts.append(b);offset+=len(b)
 carrier=b''.join(parts);del parts;assert pin(carrier)==index['archive'];tail=struct.unpack_from('<IHHHHIIH',carrier,len(carrier)-22)
 assert tail[:5]==(0x06054b50,0,0,221,221)and tail[-1]==0 and tail[5]+tail[6]==len(carrier)-22
 with zipfile.ZipFile(io.BytesIO(carrier))as z:
  infos=z.infolist();assert len(infos)==len(set(z.namelist()))==221 and z.start_dir==tail[6]
  mb=z.read('MANIFEST.json');assert pin(mb)==index['manifest'];m=json.loads(mb);records={r['path']:r for r in m['records']};assert len(records)==220 and set(z.namelist())==set(records)|{'MANIFEST.json'}
  cursor=0
  for zi in sorted(infos,key=lambda v:v.header_offset):
   safe(zi.filename);assert zi.header_offset==cursor and not zi.is_dir()and zi.flag_bits==0
   h=struct.unpack_from('<IHHHHHIIIHH',carrier,cursor);assert h[0]==0x04034b50 and h[2]==0 and h[3]==zi.compress_type and (h[6],h[7],h[8])==(zi.CRC,zi.compress_size,zi.file_size)
   ns=cursor+30;assert carrier[ns:ns+h[9]]==zi.filename.encode();cs=ns+h[9]+h[10];ce=cs+zi.compress_size;assert ce<=z.start_dir;c=carrier[cs:ce]
   if zi.compress_type==8:
    d=zlib.decompressobj(-15);b=d.decompress(c,zi.file_size+1)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail
   else:assert zi.compress_type==0;b=c
   assert len(b)==zi.file_size and binascii.crc32(b)&0xffffffff==zi.CRC and z.read(zi.filename)==b
   if zi.filename=='MANIFEST.json':assert b==mb
   else:
    r=records[zi.filename];assert pin(b)==r['content']and '%08x'%zi.CRC==r['CRC32'];mode=int(r['physical']['st_mode']);assert stat.S_ISREG(mode)and zi.external_attr>>16==mode
    p=x.output/'restored'/safe(zi.filename);put(p,b);os.chmod(p,stat.S_IMODE(mode));assert pin(p.read_bytes())==r['content']
   cursor=ce
  assert cursor==z.start_dir;assert sum(i.file_size for i in infos)==index['expanded_bytes'];put(x.output/'ORIGINAL_MANIFEST.json',mb)
 root=x.output/'restored';nc=root/'native-controls-v1';p=root/'actual-native24-v1/result';r=root/'actual-reference24-v1/result'
 worker=nc/'CHECK_NATIVE_CONSTANT24.v1.py';helper=nc/'PROC_EXIT_NATIVE_HELPERS.v2.py'
 assert pin(worker.read_bytes())['sha256']=='43aa208227ec45aa49b4fe7fec56b72836c951968c3bb4d279fbbf4375d369a9'
 assert pin(helper.read_bytes())['sha256']=='1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13'
 W=runpy.run_path(str(worker),run_name='complete_pure_constant_wire_reader');P=types.SimpleNamespace(**runpy.run_path(str(helper),run_name='complete_original_pure_wire_helpers'))
 native=json.loads((p/'REPORT.json').read_bytes());reference=json.loads((r/'REPORT.json').read_bytes());nt=json.loads((root/'actual-native24-v1/TERMINAL.json').read_bytes());rt=json.loads((root/'actual-reference24-v1/TERMINAL.json').read_bytes())
 assert native['status']=='PASS_ACTUAL_NATIVE_CONSTANT24_ALL183_FIXED_TORCH_STAGES'and reference['status']=='PASS_ACTUAL_FIXED_TORCH_CONSTANT_REFERENCE'
 assert len(native['cases'])==len(reference['cases'])==24
 for terminal in (nt,rt):assert terminal['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['cleanup_complete']and terminal['protocol_pass']
 assert native['observed_original_resource_bounds']and native['observed_aggregate_CPU_seconds']<=90 and native['wall_seconds']<=120
 failure=json.loads((root/'actual-native24-preflight-failure-v1/result/REPORT.json').read_bytes());ft=json.loads((root/'actual-native24-preflight-failure-v1/TERMINAL.json').read_bytes())
 assert failure['status']=='FAIL' and failure['native_executed'] is False and not failure['cases']
 assert ft['exit_code']==1 and ft['status']=='FAIL' and ft['stdout_EOF'] and ft['stderr_EOF'] and ft['cleanup_complete']
 for parent,terminal in ((root/'actual-native24-v1',nt),(root/'actual-native24-preflight-failure-v1',ft)):
  for name in ('stdout.original.log','stderr.original.log'):assert pin((parent/name).read_bytes())==terminal[name]
 binding=json.loads((root/'external-fixed-inputs/NATIVE_IMAGE_BINDING.json').read_bytes());machine=json.loads((root/'external-fixed-inputs/MACHINE_REPORT.json').read_bytes())
 assert binding['schema']=='heptatorch.integrated240d4341.native65-image-binding.v1' and binding['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'
 assert binding['runtime']['content']['sha256']=='240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7' and binding['image']['content']['sha256']=='dc7da3f55fe58a7ce9512760f89ce2d5bc2e5426822659d5fe13f6cb2f94e9c4'
 assert binding['source_counts']==dict(functions=4671,blocks=45335,instructions=215204,units_planned=64)
 assert machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY' and machine['units_decoded']==64 and machine['imported_call_occurrences']==27476 and machine['original14_limits']==binding['original14_limits']
 cm=json.loads((root/'client-source-v1/MANIFEST.json').read_bytes());assert len(cm)==16
 for name,want in cm.items():assert pin((root/'client-source-v1/client/heptatorch'/safe(name)).read_bytes())==want
 proof=[];stages=frames=schedules=updates=audits=0
 for actual,expected in zip(native['cases'],reference['cases']):
  assert actual['case']==expected['case']and actual['spec']==expected['spec']and actual['finish_ok']is True
  assert len(actual['stages'])==len(expected['stages'])
  for lhs,rhs in zip(actual['stages'],expected['stages']):assert W['differences'](lhs,rhs)==[]
  wire=W['audit_trace'](P,p/('case-%02d'%actual['case']),actual)
  assert wire==actual['wire'];stages+=len(actual['stages']);frames+=wire['frames'];schedules+=len(wire['scheduler_commands']);updates+=len(wire['SGD_updates']);audits+=len(wire['public53_frames'])
  proof.append(dict(case=actual['case'],stages=len(actual['stages']),wire=wire,all_type_sensitive_complete_stages_equal=True))
 assert (stages,frames,schedules,updates,audits)==(183,5747,314,83,183)
 put(x.output/'COMPLETE_READONLY_WIRE_STAGE_PROOF.json',enc(dict(schema='heptatorch.constantlr.public24.independent-complete-wire-and-stage-proof.v1',cases=proof,stages=stages,frames=frames,scheduler_commands=schedules,SGD_updates=updates,public53_successes=audits,original_native_session=27875,original_reference_session=44434,new_native_Torch_VM_execution=False)))
 elapsed,total=time.monotonic()-start,time.process_time()-cpu;assert elapsed<=90 and total<=60
 report=dict(schema='heptatorch.d7.constantlr.public221-independent-readback.v1',status='PASS_COMPLETE221_BYTES_AND183_STAGES',archive=index['archive'],manifest=index['manifest'],logical_files=220,ZIP_members=221,expanded_bytes=index['expanded_bytes'],all_CRC_SHA_Git_DEFLATE_EOF_full_readback=True,all183_type_sensitive_stages_equal=True,all5747_wire_frames_reaudited=True,CPU_seconds=total,wall_seconds=elapsed,limits=dict(CPU=60,wall=90,AS=512<<20),original_physical_identity_inherited=False,original_reference_session=44434,original_native_session=27875,model_native_Torch_executed=False)
 put(x.output/'REPORT.json',enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
