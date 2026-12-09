#!/usr/bin/env python3
"""Replay the exact public page-boundary stream and every offline corrupted owner."""
import argparse,hashlib,importlib.util,json,lzma,struct,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(path,name,wanted):
 raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==wanted
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
old=load(HERE/"threshold_tail_readback.py","page_boundary_base_reader","f479b1be8dc0fd24d656ffab4081ec57b388e0a72ee280bde39500db764635ad")
lib=old.lib
read,sha,need,inside,dump=lib.read,lib.sha,lib.need,lib.inside,lib.dump
def run(a):
 need(__debug__ and not sys.flags.optimize,"all offline assertions enabled")
 q=load(HERE.parent/"qualify.py","page_boundary_base_q","9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7")
 cleanup=load(HERE/"descriptor_page_cleanup.py","page_boundary_fixed_cleanup","6fe0f38757726e5e60f31b8cb1f4dff5079673ef9da0dd93128ea57b2af954e3")
 ctx=q.helpers();life,Memory,wire,prod=(ctx[k] for k in ("life","Memory","wire","prod"))
 report=lib.jsonfile(a.directory/"report.json",a.expected_report_sha256)
 terminal=lib.jsonfile(a.metadata/"terminal-status.json")
 need(terminal["job_id"]==a.expected_job_id and terminal["state"]=="succeeded" and terminal["exit_code"]==0
      and terminal["output_complete"] and terminal["output_durable"] and terminal["terminal_publication_confirmed"]
      and not terminal["timed_out"] and not terminal["cancelled"],"authoritative successful original witness")
 for channel in ("stdout","stderr"):
  need(terminal["log_synced"][channel] and not terminal["log_truncated"][channel] and terminal["log_errors"][channel] is None,
       "complete actual original durable streams")
  stream=read(a.metadata/channel)
  need(len(stream)==terminal["log_bytes"][channel]["seen"]==terminal["log_bytes"][channel]["stored"],"full original stream extent")
 need(not read(a.metadata/"stderr"),"empty original witness stderr")
 need(report["status"]=="PASS_PUBLIC_CROSS_PAGE_AND_TEN_OFFLINE_REJECTIONS" and report["native_exit_code"]==0
      and report["stdout_EOF"] and report["stderr_EOF"] and report["original_full_threshold_run_still_FAIL"]
      and report["native_executed"] and not report["pytorch_executed"],"exact declared original witness scope")
 read(a.build_directory/"runtime.hepta",report["source_sha256"]);read(a.build_directory/"heptatorch",report["native_sha256"])
 read(a.build_directory/"build.json",report["build_sha256"])
 sources=lib.jsonfile(a.directory/"source-input-manifest.json")
 need(len(sources)==report["source_inputs"],"complete original source input count")
 for row in sources:
  need(len(read(inside(a.directory,row["snapshot"]),row["sha256"]))==row["bytes"],"every exact executed source snapshot")
 capture=lib.jsonfile(a.directory/"capture/capture.json");need(capture==report["capture"],"full capture identity")
 owners=old.Owners(a.directory/"capture",capture,life,Memory)
 events=[json.loads(x) for x in read(a.directory/"capture/owner-events.jsonl",capture["owner-events.jsonl"]["sha256"]).splitlines()]
 requests=old.frames(read(a.directory/"capture/requests.frames.bin",capture["requests.frames.bin"]["sha256"]),b"HTOWNR01")
 responses=old.frames(read(a.directory/"capture/responses.frames.bin",capture["responses.frames.bin"]["sha256"]),b"HTOWNS01")
 tr=lib.jsonfile(a.directory/"native/transport.json")
 allreq=old.frames(read(a.directory/"native/requests.frames.bin"),b"HTOWNR01")
 allres=old.frames(read(a.directory/"native/responses.frames.bin"),b"HTOWNS01")
 need(tr["pid"]==report["native_pid"]==capture["pid"] and tr["executable_sha256"]==report["native_sha256"]
      and tr["exit_code"]==0 and tr["responses_before_stdin_eof"] is True
      and tr["frames"]==report["native_frames"]==len(allreq)==len(allres)==len(tr["rows"])==516,
      "complete actual main native transport")
 for i,r in enumerate(tr["rows"],1):
  need(r==dict(frame=i,pid=tr["pid"],response_bytes=len(allres[i-1]),stdin_open=True),"every physical response preceded EOF")
 first,last=capture["first_native_frame"],capture["last_native_frame"]
 need(len(events)==len(requests)==len(responses)==capture["frames"]==last-first+1
      and allreq[first-1:last]==requests and allres[first-1:last]==responses,"exact entire original capture stream range")
 active=None;baseline=None;prior=None;creates=releases=stale=audits=0;proofs=[];cross_before=cross_after=None
 for i,(event,request,response) in enumerate(zip(events,requests,responses,strict=True),1):
  need(event["window_frame"]==i and event["native_frame"]==first+i-1 and event["pid"]==tr["pid"]
       and event["request_bytes"]==len(request) and event["request_sha256"]==sha(request)
       and event["response_bytes"]==len(response) and event["response_sha256"]==sha(response),"exact frame and payload identities")
  before,after=owners.owner(event["before"]),owners.owner(event["after"])
  if prior is not None:need(prior==before,"one physical owner state chain")
  commands=old.command_words(request);status,records=wire.parse(response)
  need(len(commands)==1,"one declared public command per frame")
  c=commands[0]
  if status:
   need(status==1 and c==(13,report["crossing_public_handle"],0,0,0,0,0,0)
        and not records and before==after and active is None,"original stale handle full-owner rollback")
   stale+=1;prior=after;continue
  need(len(records)==1 and records[0]["opcode"]==c[0],"exact successful public response")
  r=records[0]
  if c[0]==97:
   need(active is None and c==(97,0,96,0,0,0,0,0)
        and struct.unpack_from("<8Q",request,96)==(1,0,0,0,0,0,160,0)
        and len(request)==160 and not r["payload"],"exact canonical empty F32 factory bytes")
   baseline=before;active=r["value"];creates+=1
   node=Memory(after["bytes"]).node(active)
   need(node[0]==1 and node[1]==0 and node[72]==0,"actual owned empty F32 Tensor")
   if event["native_frame"]==report["crossing_native_frame"]:
    need(active==report["crossing_public_handle"] and Memory(before["bytes"]).q(8)==256
         and Memory(after["bytes"]).q(8)==257,"declared real page boundary creation")
    cross_before=before
  elif c[0]==41:
   need(active is not None and c==(41,active,0,0,0,0,0,0) and r["value"]==1 and not r["payload"],
        "release the preceding actual live public handle")
   p=cleanup.check(baseline,after,life,Memory);proofs.append(p)
   need(p["newly_allocated_descriptors"]==1,"one allocation and complete cleanup per pair")
   if active==report["crossing_public_handle"]:cross_after=after
   releases+=1;active=None
  elif c[0]==13:
   need(active==report["crossing_public_handle"] and c[1]==active,"only the declared crossing metadata read")
   meta=wire.meta(r);node=Memory(after["bytes"]).node(active)
   need(meta["numel"]==meta["storage_bytes"]==meta["requires_grad"]==0
        and tuple(meta["shape"][:meta["rank"]])==(0,) and node[72]==0,"complete empty public metadata identity")
  elif c[0]==98:
   need(c==(98,active,0,0,0,0,0,0) and r["value"]==0 and not r["payload"],"empty public logical read")
  elif c[0]==53:
   need(active is None and r["value"]==1 and not r["payload"],"actual final public owner audit")
   audits+=1
  else:raise AssertionError("unexpected command "+str(c[0]))
  prior=after
 need(active is None and creates==releases==255 and stale==audits==1,"complete original public witness denominator")
 crossing=cleanup.check(cross_before,cross_after,life,Memory)
 need(crossing==report["crossing"] and [p["added_pages"] for p in proofs]==[0]*254+[1],
      "exact single allocation-boundary transition and all255 cleanup predicates replayed")
 rejected=[]
 for row in report["negative_controls"]:
  packed=read(inside(a.directory,row["path"]),row["compressed_sha256"])
  d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw=d.decompress(packed,max_length=row["raw_bytes"]+1)
  need(len(packed)==row["compressed_bytes"] and d.eof and not d.unused_data
       and len(raw)==row["raw_bytes"] and sha(raw)==row["raw_sha256"],"full corrupted-owner fixture bytes")
  mutated=dict(cross_after,bytes=raw)
  try:cleanup.check(cross_before,mutated,life,Memory)
  except (AssertionError,ValueError) as error:
   need(type(error).__name__==row["error_type"] and str(error)==row["error"] and row["rejected"],
        "same exact independent negative predicate refusal")
   rejected.append(row["name"])
  else:raise AssertionError("corrupted owner accepted")
 need(len(rejected)==len(set(rejected))==10,"ten distinct corrupted owner fixtures rejected")
 for digest in owners.rows:owners.get(digest)
 need(owners.seen==set(owners.rows),"every complete physical owner was decoded")
 result=dict(schema="heptatorch.descriptor-page-boundary-independent-readback.v1",
  status="PASS_ALL_PUBLIC_FRAMES_OWNERS_AND_TEN_BAD_OWNER_REPLAYS",report_sha256=a.expected_report_sha256,
  actual_source_sha256=report["source_sha256"],actual_native_sha256=report["native_sha256"],
  native_frames=516,captured_frames=len(events),public_creates=255,successful_releases=255,
  full_cleanup_replays=255,owner_files=len(owners.seen),owner_raw_bytes=capture["owner_raw_bytes"],
  negative_names=rejected,source_snapshots=len(sources),crossing=crossing,
  native_executed_by_reader=False,Torch_executed_by_reader=False,original_full_threshold_run_still_FAIL=True,
  complete_archive_verified=False)
 dump(a.output/"read-files.json",lib.FILES);result["read_files_sha256"]=sha((a.output/"read-files.json").read_bytes())
 dump(a.output/"report.json",result);print(json.dumps(result,sort_keys=True))
def main():
 p=argparse.ArgumentParser()
 for name in ("directory","metadata","build-directory","output"):p.add_argument("--"+name,type=lambda x:Path(x).absolute(),required=True)
 p.add_argument("--expected-job-id",required=True);p.add_argument("--expected-report-sha256",required=True)
 a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 try:run(a)
 except BaseException:
  dump(a.output/"failure.json",dict(status="FAIL",traceback=traceback.format_exc()));raise
if __name__=="__main__":main()
