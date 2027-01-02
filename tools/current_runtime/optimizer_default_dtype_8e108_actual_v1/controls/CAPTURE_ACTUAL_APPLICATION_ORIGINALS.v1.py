#!/usr/bin/env python3
"""Capture one already-terminated immutable application directory; no application or model execution."""
import argparse,base64,hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path
def need(c,m):
 if not c:raise AssertionError(m)
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'full create-only write')
 need(p.read_bytes()==b,'complete output readback')
def physical(st):return[str(getattr(st,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--request",type=Path,required=True);ap.add_argument("--request-sha256",required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.alarm(15)
 started=time.monotonic();cpu=time.process_time()
 request_raw=a.request.read_bytes();need(pin(request_raw)["sha256"]==a.request_sha256,"whole fixed custody request");q=json.loads(request_raw)
 need(pin(Path(__file__).read_bytes())==q["capture_control"]["content"],"whole fixed capture control")
 need(q["schema"]=="heptatorch.8e108.original-application-custody-request.v1"and q["limits"]==dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19),"fixed pure-read custody limits")
 A=Path(q["source_directory"]);O=Path(q["output_directory"]);need(A.is_absolute()and O.is_absolute()and A!=O and A not in O.parents,"separate absolute input/output")
 need(A.name in("default16","adagrad17","lowp12","leaf12","view12")and A.parent.name=="applications-v1","one complete explicitly prepared finite cohort directory")
 O.mkdir(parents=True,exist_ok=False);put(O/"REQUEST.json",request_raw)
 input_records=[]
 def checked(row):
  p=Path(row["path"]);st=p.stat();b=p.read_bytes();need(all(pin(b)[k]==v for k,v in row["content"].items())and physical(p.stat())==physical(st),"whole fixed input stable")
  input_records.append(dict(path=str(p),content=pin(b),physical_decimal_strings=physical(st)));return b
 application_raw=checked(q["application_request"]);application=json.loads(application_raw)
 need(application["limits"]==dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False),"original application limits")
 need(application["worker_report_path"]==str(A/"actual-native-v1/result/REPORT.json"),"actual prepared result path")
 job_raw=q["observed_job_status"]["raw_utf8"].encode();streams_raw=q["observed_job_streams"]["raw_utf8"].encode()
 need(pin(job_raw)==q["observed_job_status"]["content"]and pin(streams_raw)==q["observed_job_streams"]["content"],"whole unchanged original H observations")
 job=json.loads(job_raw);streams=json.loads(streams_raw)
 need(job["job_id"]==streams["job_id"]==q["original_job_id"],"same actual observed job")
 need(job["state"]in("succeeded","failed","cancelled","timed_out")and job["output_complete"]is True and job["output_durable"]is True and job["terminal_publication_confirmed"]is True,"terminal original job observation")
 need(streams["stdout"]["eof"]is True and streams["stderr"]["eof"]is True,"both complete original tool streams")
 def observed(path,key):
  spec=q[key]
  if spec.get("absent")is True:
   need(not path.exists(),"observed missing original remains missing");return dict(present=False,path=str(path))
  need(spec["path"]==str(path),"original observation exact path");raw=checked(spec);obj=json.loads(raw)
  return dict(present=True,path=str(path),content=pin(raw),status_as_reported=obj.get("status"),exit_code_as_reported=obj.get("exit_code"),completed_cases_as_reported=obj.get("completed_cases"),passed_cases_as_reported=obj.get("passed_cases"),completed_stages_as_reported=obj.get("completed_stages"),cleanup_complete_as_reported=obj.get("cleanup_complete"),stdout_EOF_as_reported=obj.get("stdout_EOF"),stderr_EOF_as_reported=obj.get("stderr_EOF"))
 observed_report=observed(A/"actual-native-v1/result/REPORT.json","original_report")
 observed_terminal=observed(A/"actual-native-v1/process/TERMINAL.json","original_terminal")
 observation=dict(schema="heptatorch.8e108.original-application-custody-observation.v1",original_job_id=q["original_job_id"],job_state_as_reported=job["state"],job_exit_code_as_reported=job.get("exit_code"),application_request=pin(application_raw),expected_cohort=application["cohort"],original_report=observed_report,original_terminal=observed_terminal,qualification_recomputed=False,application_status_rewritten=False,missing_originals_reconstructed=False)
 observation_raw=enc(observation);put(O/"ORIGINAL_OBSERVATION.json",observation_raw)
 core=[]
 for name,data in[("JOB_STATUS.original.json",job_raw),("JOB_STREAMS.original.json",streams_raw)]+[(name,Path(q[key]["path"]).read_bytes())for name,key in[("REPORT.json","original_report"),("TERMINAL.json","original_terminal")]if q[key].get("absent")is not True]:
  compressed=zlib.compress(data,9);d=zlib.decompressobj();again=d.decompress(compressed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and again==data,"whole original core zlib EOF inverse")
  core.append(dict(path=name,content=pin(data),encoding="zlib+base64",compressed_content=pin(compressed),data=base64.b64encode(compressed).decode()))
 core_raw=enc(dict(schema="heptatorch.8e108.original-report-terminal-whole-carrier.v1",original_job_id=q["original_job_id"],files=core,original_status_unchanged=True));put(O/"CORE_REPORT_TERMINAL_CARRIER.json",core_raw)
 files=sorted(p for p in A.rglob('*')if p.is_file());need(files and all(not p.is_symlink()for p in A.rglob('*')),'all regular original members no symlinks')
 members=[]
 for p in files:
  st=p.stat();need(stat.S_ISREG(st.st_mode),'regular only');b=p.read_bytes()
  members.append(dict(path=p.relative_to(A).as_posix(),content=pin(b),mode=stat.S_IMODE(st.st_mode),mtime_ns=str(st.st_mtime_ns),physical_decimal_strings=physical(st)))
 archive=O/'COMPLETE_ORIGINALS.zip'
 with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for row,p in zip(members,files):
   b=p.read_bytes();need(pin(b)==row['content'] and physical(p.stat())==row['physical_decimal_strings'],'original stable before archive')
   zi=zipfile.ZipInfo('originals/'+row['path'],(2020,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|row['mode'])<<16
   z.writestr(zi,b)
 whole=archive.read_bytes()
 with zipfile.ZipFile(archive)as z:
  infos=z.infolist();need(len(infos)==len(members) and len(set(i.filename for i in infos))==len(infos),'complete unique ZIP census')
  for row,info in zip(members,infos):
   need(info.filename=='originals/'+row['path'] and info.file_size==row['content']['bytes'],'complete ordered member')
   need(stat.S_IMODE(info.external_attr>>16)==row['mode'],'whole archived mode')
   b=z.read(info);need(pin(b)==row['content'] and zlib.crc32(b)&0xffffffff==info.CRC,'complete CRC and content')
   fields=struct.unpack_from('<IHHHHHIIIHH',whole,info.header_offset);need(fields[0]==0x04034b50 and fields[3]==8,'exact local DEFLATE header')
   need(whole[info.header_offset+30:info.header_offset+30+fields[-2]].decode('utf-8')==info.filename and not(fields[2]&1),'whole local member name and unencrypted flag')
   start=info.header_offset+30+fields[-2]+fields[-1];compressed=whole[start:start+info.compress_size]
   d=zlib.decompressobj(-15);restored=d.decompress(compressed)+d.flush()
   need(d.eof and not d.unused_data and not d.unconsumed_tail and restored==b,'whole raw DEFLATE EOF and byte inverse')
 for row,p in zip(members,files):
  need(physical(p.stat())==row['physical_decimal_strings'] and pin(p.read_bytes())==row['content'],'all originals stable after full inverse')
 need(sorted(p.relative_to(A).as_posix()for p in A.rglob('*')if p.is_file())==sorted(r['path']for r in members),'whole original census unchanged with same string ordering')
 parts=[];parts_dir=O/"parts";parts_dir.mkdir()
 for i,start in enumerate(range(0,len(whole),180000)):
  raw=whole[start:start+180000];encoded=base64.b64encode(raw)+b"\n";name="part-%03d.b64"%i;put(parts_dir/name,encoded)
  need(base64.b64decode(encoded,validate=False)==raw,"whole encoded part inverse")
  parts.append(dict(path="parts/"+name,offset=start,raw_content=pin(raw),content=pin(encoded)))
 for row in input_records:
  p=Path(row["path"]);need(pin(p.read_bytes())==row["content"]and physical(p.stat())==row["physical_decimal_strings"],"all observed original tool/report inputs unchanged")
 need(pin(a.request.read_bytes())==pin(request_raw),"original custody request unchanged")
 index=dict(schema="heptatorch.8e108.complete-original-application-custody.v1",source_directory=str(A),original_job_id=q["original_job_id"],application_status_as_observed=observed_report.get("status_as_reported"),terminal_status_as_observed=observed_terminal.get("status_as_reported"),archive=pin(whole),members=members,member_count=len(members),expanded_bytes=sum(x["content"]["bytes"]for x in members),parts=parts,all_crc_SHA_Git_mode_and_raw_DEFLATE_EOF_verified=True,all_originals_before_after_equal=True,complete_observation=pin(observation_raw),original_input_records=input_records,new_HIA_VM_execution=False,new_native_execution=False,new_Torch_execution=False,missing_originals_reconstructed=False,application_qualification_recomputed=False)
 ib=enc(index);put(O/"INDEX.json",ib)
 used=time.process_time()-cpu;elapsed=time.monotonic()-started;need(used<=10 and elapsed<=15,"original pure custody10/15/256 bounds")
 result=dict(schema="heptatorch.8e108.original-application-custody.actual-report.v1",status="PASS_COMPLETE_ORIGINAL_CUSTODY_STATUS_UNCHANGED",index=pin(ib),observation=pin(observation_raw),core_carrier=pin(core_raw),archive=pin(whole),members=len(members),parts=len(parts),expanded_bytes=index["expanded_bytes"],CPU_seconds=used,wall_seconds=elapsed,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19),new_native_execution=False,new_HIA_VM_execution=False,new_Torch_execution=False,application_qualification_recomputed=False)
 rb=enc(result);put(O/"REPORT.json",rb);signal.alarm(0);print(json.dumps(dict(directory=str(O),report=pin(rb),index=pin(ib),archive=pin(whole),parts=len(parts),members=len(members),status=result["status"])),flush=True)
if __name__=="__main__":main()
