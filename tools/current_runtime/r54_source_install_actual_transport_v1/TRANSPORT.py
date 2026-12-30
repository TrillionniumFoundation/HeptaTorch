"""Read three exact original files and atomically publish a lossless transport copy."""
import hashlib
import json
import os
import resource
import signal
import sys
import zlib

PACKET_PIN = {"bytes":90495,"sha256":"b3359a5c41df17dc3a349b265f8ea06c680839afaf9bb74a9faa3104b6569ae9"}
RECOVERY_PIN = {"bytes":83530,"sha256":"ca5ed6af7ca7f3e26ab80020a7fb715f3928f5426a876e60dbf7ead2b158a598"}

def need(value,message):
 if not value:raise ValueError(message)

def pin(raw):
 need(type(raw)is bytes,"whole original bytes")
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def unique(pairs):
 out={}
 for key,value in pairs:
  need(key not in out,"duplicate JSON key");out[key]=value
 return out

def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def encoded(value):return(json.dumps(value,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode()
def ident(row):return dict(bytes=row["bytes"],sha256=row["sha256"])

def complete_compression(raw):
 packed=zlib.compress(raw,9);d=zlib.decompressobj();restored=d.decompress(packed,len(raw)+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and restored==raw,"complete bounded one-stream byte-for-byte inverse")
 return packed

def main():
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original bounded isolated transport interpreter")
 raw=sys.stdin.buffer.read(1048577);need(pin(raw)==PACKET_PIN,"whole frozen transfer request")
 q=parse(raw);need(q["schema"]=="r54.unified.source27-three-originals-lossless-transport.v1"and q["ready"]is True,"exact transport only")
 need(q["resource"]==dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456,nice=19),"original unchanged archival budget")
 need(q["SOURCE_executed"]is False and q["native_executed"]is False and q["full_SOURCE_admission"]is None,"no SOURCE or native qualification")
 recovery=q["original_recovery_utf8"].encode();need(pin(recovery)==RECOVERY_PIN,"whole original recovery source")
 ns={"__name__":"original_recovery_definitions_for_transport_only"}
 exec(compile(recovery,"<whole-original-exact-recovery>","exec"),ns)
 helpers=ns["bootstrap_original"]();need(helpers==q["original_helpers"],"all fourteen original whole helper definitions")
 R=ns["Reader"]();inputs=q["originals"]
 need([x["role"]for x in inputs]==["REPORT","HANDOFF","SOURCE"]and len({x["input"]["path"]for x in inputs})==3,"only three exact actual originals")
 sources={};versions={}
 for item in inputs:
  b=R.read(item["input"]);v=ns["token_version"](item["version"])
  need(R.records[-1]["version"]==v,"exact original immutable-read version")
  sources[item["role"]]=b;versions[item["input"]["path"]]=v
 report_packed=complete_compression(sources["REPORT"])
 payloads={"REPORT.original.json.zlib":report_packed,"HANDOFF.original.json":sources["HANDOFF"],"SOURCE_EXECUTION_ARGS.original.json":sources["SOURCE"],"REQUEST.original.json":raw}
 output=ns["ordinary"](q["output"]);staging=ns["ordinary"](q["staging"])
 need(output.parent==staging.parent and str(staging)==str(output)+".staging"and output.parent.is_dir()and not os.path.lexists(output)and not os.path.lexists(staging),"fresh separate create-only transfer directory")
 need(all(not x["input"]["path"].startswith(str(output)+"/")and not x["input"]["path"].startswith(str(staging)+"/")for x in inputs),"all originals outside the transfer namespace")
 staging.mkdir(mode=0o700);ns["fsync_dir"](staging.parent)
 expected={}
 for name,b in payloads.items():
  ns["write"](staging,name,b);expected[name]=pin(b)
 S=ns["Reader"]()
 for name in sorted(payloads):need(S.read(dict(path=str(staging/name),**expected[name]))==payloads[name],"complete staged transport bytes")
 R.finish();ns["all_read_versions"](R.records)
 need(len(R.records)==6 and all(rec["version"]==versions[rec["input"]["path"]]for rec in R.records),"all three originals fully re-read with unchanged five integer versions")
 report=dict(schema="r54.unified.source27-three-originals-lossless-transport.actual.v1",status="PASS_THREE_COMPLETE_SOURCE27_INSTALL_FILES_LOSSLESS_TRANSPORT_ONLY",request=pin(raw),original_installer_job=q["original_installer_job"],original_helpers=helpers,original_source_reads=R.records,staging_readback=S.records,outputs={name:dict(path=str(output/name),**p)for name,p in expected.items()},report_compression=dict(codec="zlib",original=inputs[0]["input"],original_version=inputs[0]["version"],compressed=dict(path=str(output/"REPORT.original.json.zlib"),**pin(report_packed)),complete_byte_for_byte_inverse_checked=True),all_original_bytes_and_versions_unchanged=True,all_outputs_create_only=True,resource=q["resource"],SOURCE_executed=False,native_executed=False,full_SOURCE_admission=None)
 rb=encoded(report);ns["write"](staging,"TRANSPORT_REPORT.json",rb);expected["TRANSPORT_REPORT.json"]=pin(rb)
 handoff=encoded(dict(status=report["status"],transport_report=dict(path=str(output/"TRANSPORT_REPORT.json"),**pin(rb)),compressed_report=report["report_compression"]["compressed"],original_report=inputs[0]["input"],original_handoff=inputs[1]["input"],original_source_launch=inputs[2]["input"],resource=q["resource"],full_SOURCE_admission=None))
 ns["write"](staging,"HANDOFF.json",handoff);expected["HANDOFF.json"]=pin(handoff)
 need(ns["closed_tree"](staging,list(expected))==sorted(expected),"all six complete private transport outputs")
 ns["fsync_dir"](staging);ns["publish"](staging,output);ns["fsync_dir"](output.parent)
 F=ns["Reader"]()
 for name in sorted(expected):F.read(dict(path=str(output/name),**expected[name]))
 need(len(F.records)==6,"all six complete final files read after atomic publication")
 signal.alarm(0);print(handoff.decode(),end="",flush=True)

if __name__=="__main__":main()
