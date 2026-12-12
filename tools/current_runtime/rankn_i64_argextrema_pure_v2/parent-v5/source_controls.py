#!/usr/bin/env python3
"""Strict recorded-schema/authority rejection controls; no native or Torch."""
import argparse,copy,gzip,hashlib,importlib.util,json,os,stat,struct,sys,zlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    sys.modules[name]=m;spec.loader.exec_module(m);return m
reader=load(HERE/"read_record.py","dims152_pure_controls_reader")
replay=load(HERE/"replay.py","dims152_pure_controls_replay");E=replay.E;need=E.need
B=HERE.parents[3]
FAILED_PRODUCER=reader.PRODUCER.with_name("rankn_i64_dims_reduce_qualification_v1")
FAILED_CONTRACT="ee7d7b2a35ce314ce83ec5e51cb703ee99307dc569e1162dac398b6aaad5a01e"
def full_record(path):
    s=path.stat();raw=path.read_bytes()
    return dict(bytes=len(raw),sha256=E.sha(raw),mode=stat.S_IMODE(s.st_mode),
                physical_metadata=[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink])
def fixture(directory,wire,change=None,owner=b""):
    label="synthetic-format-only";h=E.sha(owner);rel="owners/"+h+".bin.gz"
    packed=gzip.compress(owner,compresslevel=1,mtime=0)
    request=wire.packet([(152,0,1,0)]);response=struct.pack("<8s3Q",b"HTORSP03",3,0,7)
    def owner_event(frame,suffix):
        return dict(kind="owner",label=label+suffix,frame=frame,pointer=4096 if owner else 0,
                    length=len(owner),live=1,sha256=h,file=rel)
    events=[owner_event(0,"-before"),dict(kind="exchange",frame=1,request_bytes=len(request),
      response_bytes=len(response),request_sha256=E.sha(request),response_sha256=E.sha(response)),owner_event(1,"-after")]
    owners=[{k:v for k,v in row.items()if k!="kind"}for row in events if row["kind"]=="owner"]
    frame=dict(frame=1,label=label,expected_status=7,observed_status=7,commands=None,
               request_sha256=E.sha(request),response_sha256=E.sha(response))
    value=dict(requests=[request],responses=[response],events=events,
      objects={h:dict(file=rel,bytes=len(owner),sha256=h,compressed_bytes=len(packed),compressed_sha256=E.sha(packed))},
      cas={rel:packed},observations=dict(frames=[frame],owners=owners,structural=[],rollback_bytes=len(owner),readonly_bytes=0),
      transport=dict(pid=12345,frames=1,executable_sha256="1"*64,exit_code=0,responses_before_stdin_eof=True,
                     rows=[dict(frame=1,pid=12345,response_bytes=len(response),stdin_open=True)]),
      process_patch={},extras={})
    if change is not None:change(value)
    child=directory/"protocol-controls";child.mkdir(parents=True)
    files={"events.json":E.canonical(value["events"]),"owner-objects.json":E.canonical(value["objects"]),
      "observations.json":E.canonical(value["observations"]),"transport/transport.json":E.canonical(value["transport"])}
    for role,magic in(("requests",b"HTOWNR01"),("responses",b"HTOWNS01")):
        files["transport/"+role+".frames.bin"]=b"".join(magic+struct.pack("<Q",len(x))+x for x in value[role])
    files.update(value["cas"]);files.update(value["extras"])
    for name,raw in files.items():
        path=child/name;path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("xb")as stream:stream.write(raw)
    census={"protocol-controls/"+n:full_record(child/n)for n in files}
    process=dict(name="protocol-controls",path="protocol-controls",geometry_index=None,frames=1,owner_observations=2,
      owner_objects=1,exit_code=0,native_sha256="1"*64,rollback_bytes=len(owner),readonly_bytes=0,
      files={n:census["protocol-controls/"+n]for n in replay.PRINCIPAL},final={"schema_control_only":True})
    process.update(value["process_patch"])
    return process,census,request,label

def main(a):
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original interpreter flags")
    c=reader.verify_sources(a.expected_contract_sha256)
    a.output.mkdir(parents=True,exist_ok=False)
    sys.addaudithook(reader.execution_guard)
    admit=reader.load(reader.PRODUCER/"admit.py","dims152_pure_control_admit",reader.PRODUCER_ADMIT)
    pc,ledger=admit.verify_local(reader.PRODUCER_CONTRACT)
    native=reader.load(reader.PRODUCER/"native.py","dims152_pure_control_native",pc["local_inputs"]["native.py"]["sha256"])
    wire,observe=native.framework()
    positive=[];negative=[];controls=[]
    def reject(name,call):
        try:call()
        except (AssertionError,ValueError,KeyError,TypeError,OSError,EOFError,zlib.error)as error:
            negative.append(dict(name=name,error_type=type(error).__name__,error=str(error)));return
        raise AssertionError("accepted altered complete record: "+name)
    def run_fixture(path,change=None,owner=b""):
        process,census,request,label=fixture(path,wire,change,owner)
        session=replay.ReplaySession(path,process,census,"1"*64)
        run=native.CapturedRun(wire,observe,Path("/not-executed"),path/"protocol-controls",session=session,persist=False)
        run.raw_refusal(request,label=label,error=7)
        run.finish();session.check_reconstruction(run,{"schema_control_only":True},None)
        return dict(frames=session.frames,owners=len(run.owners),objects=len(run.owner_objects))
    for name,owner in(("empty-initial",b""),("full-byte-owner",bytes(range(64)))):
        positive.append(dict(name=name,**run_fixture(a.output/("positive-"+name),owner=owner)))
    def add(name,fn):controls.append((name,fn))
    def field(container,key,value):
        def edit(v):v[container][key]=value
        return edit
    for key,value in(("pid",0),("pid",True),("frames",2),("frames",True),("exit_code",1),
                      ("exit_code",False),("executable_sha256","0"*64),("responses_before_stdin_eof",False)):
        add("transport-"+key+"-"+str(value),field("transport",key,value))
    add("extra-transport-field",lambda v:v["transport"].update(extra=1))
    add("missing-transport-row",lambda v:v["transport"]["rows"].clear())
    add("extra-transport-row",lambda v:v["transport"]["rows"].append(dict(v["transport"]["rows"][0])))
    for key,value in(("frame",2),("pid",12346),("response_bytes",33),("stdin_open",False)):
        add("transport-row-"+key,lambda v,key=key,value=value:v["transport"]["rows"][0].update({key:value}))
    for key,value in(("frame",1),("pointer",True),("length",1),("live",0),("live",True),
                      ("sha256","0"*64),("file","owners/wrong.bin.gz")):
        add("owner-event-"+key+"-"+str(value),lambda v,key=key,value=value:v["events"][0].update({key:value}))
    add("owner-extra-field",lambda v:v["events"][0].update(extra=1))
    add("owner-missing-field",lambda v:v["events"][0].pop("pointer"))
    add("owner-label-reordered",lambda v:v["events"][0].update(label="different"))
    add("exchange-before-owner",lambda v:v["events"].reverse())
    add("missing-last-owner",lambda v:v["events"].pop())
    add("extra-last-owner",lambda v:v["events"].append(dict(v["events"][-1])))
    for key,value in(("frame",2),("request_bytes",1),("response_bytes",1),
                      ("request_sha256","0"*64),("response_sha256","0"*64)):
        add("exchange-"+key,lambda v,key=key,value=value:v["events"][1].update({key:value}))
    add("missing-exchange-field",lambda v:v["events"][1].pop("request_bytes"))
    add("extra-request-frame",lambda v:v["requests"].append(v["requests"][0]))
    add("missing-response-frame",lambda v:v["responses"].clear())
    add("request-body-changed",lambda v:v["requests"].__setitem__(0,b"X"+v["requests"][0][1:]))
    add("response-body-changed",lambda v:v["responses"].__setitem__(0,b"X"+v["responses"][0][1:]))
    add("truncated-envelope",lambda v:v["extras"].update({"transport/requests.frames.bin":b"HTOWNR01"}))
    add("oversize-envelope",lambda v:v["extras"].update({"transport/responses.frames.bin":b"HTOWNS01"+struct.pack("<Q",1<<30)}))
    add("wrong-envelope-magic",lambda v:v["extras"].update({"transport/responses.frames.bin":b"BADMAGIC"+struct.pack("<Q",32)+v["responses"][0]}))
    add("extra-unbound-child-file",lambda v:v["extras"].update({"unbound.bin":b"x"}))
    for key,value in(("frames",2),("owner_observations",3),("owner_objects",2),("exit_code",1),
                      ("native_sha256","0"*64),("readonly_bytes",1),("rollback_bytes",1),
                      ("final",{"changed":True})):
        add("process-"+key,field("process_patch",key,value))
    add("observations-owner-changed",lambda v:v["observations"]["owners"][0].update(pointer=123))
    add("observations-frame-changed",lambda v:v["observations"]["frames"][0].update(observed_status=0))
    add("observations-structural-extra",lambda v:v["observations"]["structural"].append({"unrecorded":True}))
    add("observations-missing-field",lambda v:v["observations"].pop("rollback_bytes"))
    def alter_packed(v,fn):
        key=next(iter(v["objects"]));row=v["objects"][key];raw=fn(v["cas"][row["file"]])
        v["cas"][row["file"]]=raw;row["compressed_bytes"]=len(raw);row["compressed_sha256"]=E.sha(raw)
    add("gzip-trailing",lambda v:alter_packed(v,lambda raw:raw+b"tail"))
    add("gzip-concatenated",lambda v:alter_packed(v,lambda raw:raw+raw))
    add("gzip-bad-crc",lambda v:alter_packed(v,lambda raw:raw[:-8]+bytes([raw[-8]^1])+raw[-7:]))
    add("gzip-truncated",lambda v:alter_packed(v,lambda raw:raw[:-1]))
    add("gzip-expands-beyond-bound",lambda v:alter_packed(v,lambda raw:gzip.compress(b"x"*4096,compresslevel=1,mtime=0)))
    for key,value in(("bytes",1),("sha256","0"*64),("compressed_sha256","0"*64),("file","../owner.bin")):
        add("cas-"+key,lambda v,key=key,value=value:next(iter(v["objects"].values())).update({key:value}))
    def unused_cas(v):
        raw=b"unused";h=E.sha(raw);rel="owners/"+h+".bin.gz";packed=gzip.compress(raw,compresslevel=1,mtime=0)
        v["cas"][rel]=packed;v["objects"][h]=dict(file=rel,bytes=len(raw),sha256=h,
          compressed_bytes=len(packed),compressed_sha256=E.sha(packed))
        v["process_patch"]["owner_objects"]=2
    add("extra-valid-but-unconsumed-cas",unused_cas)
    for index,(name,change)in enumerate(controls):
        reject(name,lambda index=index,change=change:run_fixture(a.output/("bad-%03d"%index),change))
    need(len(negative)==len(controls),"every declared semantic recorded-schema corruption refused")
    schema_negative_count=len(negative)

    # The successful SOURCE authority is used only to check the raw text/EOF
    # decoder. It never supplies native qualification.
    root=E.jsonfile(admit.AUTH,admit.AUTH_SHA);source=root["source"]
    job="1a2690a17c9-10ced-cf0f"
    state,streams=E.complete_h_authority(source["status_response"],[source["complete_output_response"]],job)
    need(len(streams["stdout"])==975 and not streams["stderr"],"actual complete SOURCE authority control")
    positive.append(dict(name="actual-source-authority-format-only",job_id=job,stdout_bytes=975))
    terminal=E.unpack_raw_tool(source["status_response"]);output=E.unpack_raw_tool(source["complete_output_response"])
    for key,value in(("job_id","wrong"),("state","failed"),("exit_code",1),("exit_code",False),
                      ("output_complete",False),("output_durable",False),("terminal_publication_confirmed",False),
                      ("timed_out",True),("cancelled",True)):
        bad=copy.deepcopy(terminal);bad[key]=value
        reject("authority-"+key,lambda bad=bad:E.complete_h_authority(json.dumps(bad),[json.dumps(output)],job))
    for key,value in(("offset",1),("next_offset",974),("size",974),("eof",False),("bytes_hex","00"),("text","bad")):
        bad=copy.deepcopy(output);bad["stdout"][key]=value
        reject("authority-stream-"+key,lambda bad=bad:E.complete_h_authority(json.dumps(terminal),[json.dumps(bad)],job))
    for key,value in(("log_synced",False),("log_truncated",True),("log_errors","bad")):
        bad=copy.deepcopy(terminal);bad[key]["stdout"]=value
        reject("authority-"+key,lambda bad=bad:E.complete_h_authority(json.dumps(bad),[json.dumps(output)],job))
    failed_path=B/"rankn-i64-dims1409-native-qualification-v1/actual-authority-raw-v1.json"
    failed=E.jsonfile(failed_path,"de1a7277685339ff7368d93b8dd2db9f2453b4e77965e427fa6a8f30b134621c")
    reject("actual-d2dd-failed-terminal-never-native-pass",
      lambda:E.complete_h_authority(failed["terminal_raw"],failed["output_pages_raw"],failed["job_id"]))
    launch_proof=E.verify_actual_launch(failed["launch_raw"],failed["job_id"],failed["request"])
    need(launch_proof["job_id"]==failed["job_id"],"actual nested native launch schema; terminal remains failed")
    launch=E.unpack_raw_tool(failed["launch_raw"])
    for key,value in(("id","wrong"),("host","wrong"),("launch_state","failed"),("launch_error","bad"),
                      ("executable","/wrong"),("args",[]),("cwd","/wrong"),("env_keys",["OTHER"]),
                      ("execution_mode","different")):
        bad_launch=copy.deepcopy(launch);bad_launch["job"][key]=value
        reject("nested-launch-"+key,lambda bad_launch=bad_launch:E.verify_actual_launch(json.dumps(bad_launch),failed["job_id"],failed["request"]))
    for key,value in(("audit_recorded",False),("local_record_pending",True),("reused",0)):
        bad_launch=copy.deepcopy(launch);bad_launch[key]=value
        reject("launch-"+key,lambda bad_launch=bad_launch:E.verify_actual_launch(json.dumps(bad_launch),failed["job_id"],failed["request"]))
    bad_launch=copy.deepcopy(launch);bad_launch["launch"]["ok"]=False
    reject("launch-not-ok",lambda:E.verify_actual_launch(json.dumps(bad_launch),failed["job_id"],failed["request"]))
    destination=B/"rankn-i64-dims1409-native-qualification-v1"
    need(E.verify_native_request(failed["request"],destination,FAILED_PRODUCER,FAILED_CONTRACT,admit.NATIVE),
         "original actual launch arguments, budgets and environment")
    for key,value in(("executable","/wrong/python"),("timeout_seconds",7201),("cwd",str(B)),("env",{"OMP_NUM_THREADS":"2"}),
                      ("cpu_quota_percent",101),("memory_max_bytes",8589934593)):
        bad=copy.deepcopy(failed["request"]);bad[key]=value
        reject("native-request-"+key,lambda bad=bad:E.verify_native_request(bad,destination,FAILED_PRODUCER,FAILED_CONTRACT,admit.NATIVE))
    bad=copy.deepcopy(failed["request"]);bad["args"]=bad["args"][:-1]+["wrong"]
    reject("native-request-output",lambda:E.verify_native_request(bad,destination,FAILED_PRODUCER,FAILED_CONTRACT,admit.NATIVE))
    small=dict(index=0,status="PASS",value=[1,2])
    line=(json.dumps(small,sort_keys=True,allow_nan=False)+"\n").encode()
    replay.compare_actual_row(line,copy.deepcopy(small),small)
    for name,observed in(("missing-index",{"status":"PASS","value":[1,2]}),("reordered-index",dict(small,index=1)),
                         ("extra-field",dict(small,extra=1)),("changed-value",dict(small,value=[1,3]))):
        reject("actual-row-"+name,lambda observed=observed:replay.compare_actual_row(line,observed,small))
    reject("actual-row-noncanonical-bytes",lambda:replay.compare_actual_row(line+b" ",small,small))
    for name,raw in(("truncated-line",line[:-1]),("extra-blank-line",line+b"\n"),("not-json",b"!\n")):
        path=a.output/(name+".jsonl");path.write_bytes(raw)
        reject("JSONL-"+name,lambda path=path,raw=raw:list(E.iter_jsonline_records(path,E.sha(raw),len(raw))))
    path=a.output/"valid.jsonl";path.write_bytes(line)
    need(list(E.iter_jsonline_records(path,E.sha(line),len(line)))==[(line,small)],"complete canonical small stream")
    reject("JSONL-wrong-full-sha",lambda:list(E.iter_jsonline_records(path,"0"*64,len(line))))
    for name in("../escape","/absolute"):
        reject("relative-path-"+name,lambda name=name:E.inside(a.output,name))
    link=a.output/"bad-link";link.symlink_to(path)
    reject("symlink-file",lambda:E.read(link))
    hard=a.output/"bad-hardlink";os.link(path,hard)
    reject("hardlink-file",lambda:E.read(hard))
    # Remove only the two synthetic links after their actual refusals; the
    # rejected construction and exception remain in the complete control report.
    link.unlink();hard.unlink()
    for event,args in(("os.fork",()),("os.exec",("",(),{})),("subprocess.Popen",("",(),None,None)),
                       ("socket.connect",(None,None)),("ctypes.dlopen",(None,)),
                       ("import",("torch",None,[],[],[])),("open",("/proc/1/mem","r",0))):
        reject("pure-execution-guard-"+event,lambda event=event,args=args:sys.audit(event,*args))
    reject("wrong-pure-contract",lambda:reader.verify_sources("0"*64))
    # These are complete source-binding controls only; the numerical gate is
    # still the separately fixed producer and no native record is fabricated.
    v4_contract=E.jsonfile(HERE/"origins/pure-v4-source-contract.json",reader.PREVIOUS_PAGINATION_PURE_CONTRACT)
    v5_migration=E.jsonfile(HERE/"transport-binding-derivation.json",c["local_inputs"]["transport-binding-derivation.json"]["sha256"])
    v5_current={name:(HERE/name).read_text()for name in v4_contract["local_inputs"]}
    v4_sources=reader.recover_transport_binding(v4_contract,v5_current,v5_migration)
    v3_contract=json.loads(v4_sources["origins/pure-v3-source-contract.json"])
    v4_migration=json.loads(v4_sources["pagination-derivation.json"])
    v4_current={name:v4_sources[name]for name in v3_contract["local_inputs"]}
    v3_sources=reader.recover_pagination_binding(v3_contract,v4_current,v4_migration)
    previous=json.loads(v3_sources["origins/pure-v2-source-contract.json"])
    migration=json.loads(v3_sources["page-binding-derivation.json"])
    current={name:v3_sources[name]for name in previous["local_inputs"]}
    recovered=reader.recover_page_binding(previous,current,migration)
    need(set(recovered)==set(previous["local_inputs"]),"full v2 source inverse positive")
    positive.append(dict(name="whole-v2-source-inverse",files=len(recovered)))
    for key,value in(("schema","wrong"),("before_contract_sha256","0"*64),
                      ("producer_before_sha256","0"*64),("producer_after_sha256","0"*64)):
        bad=copy.deepcopy(migration);bad[key]=value
        reject("page-binding-"+key,lambda bad=bad:reader.recover_page_binding(previous,current,bad))
    for name in("read_record.py","source_controls.py","README.md","producer-source-contract.json","framework-derivation.json"):
        bad=dict(current);bad[name]+="\n"
        reject("page-binding-changed-full-source-"+name,lambda bad=bad:reader.recover_page_binding(previous,bad,migration))
    bad=dict(current);bad["replay.py"]+="\n"
    reject("page-binding-undeclared-replay-change",lambda:reader.recover_page_binding(previous,bad,migration))
    bad=dict(current);bad.pop("evidence.py")
    reject("page-binding-missing-original-source",lambda:reader.recover_page_binding(previous,bad,migration))
    bad=dict(current);bad["extra.py"]=""
    reject("page-binding-extra-source",lambda:reader.recover_page_binding(previous,bad,migration))
    bad=copy.deepcopy(migration);bad["edits"].pop("read_record.py")
    reject("page-binding-missing-inverse",lambda:reader.recover_page_binding(previous,current,bad))
    bad=copy.deepcopy(migration);bad["edits"]["read_record.py"]["mode"]^=1
    reject("page-binding-mode-change",lambda:reader.recover_page_binding(previous,current,bad))
    bad=copy.deepcopy(migration);bad["edits"]["read_record.py"]["ndiff"].append("+ not-the-source\n")
    reject("page-binding-altered-inverse",lambda:reader.recover_page_binding(previous,current,bad))
    need(len(negative)==139,"all original139 controls retained")
    multi=E.jsonfile(HERE/"fixtures/actual-v3-controls-authority.json",
                    "3ef5343ca95411f7d21b9cce257583160e6a9e4414b71d8c5d0a4a05a25c43da")
    multi_report=E.jsonfile(HERE/"fixtures/actual-v3-controls-report.json",
                           "c059dc58c351933ff085c98651fa478a14eb58e9fb48fad9f8b67cc4b2da384a")
    multi_job="1a2694d63c3-10ced-d5d0"
    need(multi["schema"]=="heptatorch.original-H-authority.v1"and multi["job_id"]==multi_job
         and len(multi["output_pages_raw"])==2,"original actual two-page SOURCE authority")
    multi_state,multi_streams=E.complete_h_authority(multi["terminal_raw"],multi["output_pages_raw"],multi_job)
    need(len(multi_streams["stdout"])==18842 and multi_streams["stderr"]==b""
         and json.loads(multi_streams["stdout"])==multi_report
         and multi_report["negative_count"]==139 and multi_report["native_executed"]is False,
         "full actual SOURCE stdout bytes/report, never numerical credit")
    positive.append(dict(name="actual18842-two-page-SOURCE-authority-only",job_id=multi_job,
                         pages=2,stdout_bytes=18842,stderr_bytes=0))
    old_namespace={"__name__":"recovered_complete_v3_evidence"}
    need(E.sha(v3_sources["evidence.py"].encode())==v3_contract["local_inputs"]["evidence.py"]["sha256"],
         "whole old decoder recovered from inverse")
    exec(compile(v3_sources["evidence.py"],"complete-v3-source-recovered-from-pagination-inverse","exec",
                 dont_inherit=True,optimize=0),old_namespace)
    try:old_namespace["complete_h_authority"](multi["terminal_raw"],multi["output_pages_raw"],multi_job)
    except AssertionError as error:
        baseline_false_rejection=dict(job_id=multi_job,error_type=type(error).__name__,error=str(error),
          original_source_sha256=v3_contract["local_inputs"]["evidence.py"]["sha256"],
          original_source_outcome="SOURCE139_PASSED_BUT_VALID_MULTIPAGE_AUTHORITY_WAS_FALSELY_REJECTED")
    else:raise AssertionError("original multipage false rejection not reproduced")
    reader.dump(a.output/"historical-v3-pagination-failure.json",baseline_false_rejection)
    multi_pages=[E.unpack_raw_tool(x)for x in multi["output_pages_raw"]]
    need([x["stdout"]["size"]for x in multi_pages]==[18842,18842]
         and [x["stdout"]["offset"]for x in multi_pages]==[0,16384]
         and [x["stdout"]["next_offset"]for x in multi_pages]==[16384,18842],
         "actual total-size and page cursor evidence")
    pagination_start=len(negative)
    def reject_pages(name,mutate):
        changed=copy.deepcopy(multi_pages);mutate(changed)
        reject("multipage-"+name,lambda:E.complete_h_authority(multi["terminal_raw"],
               [json.dumps(x)for x in changed],multi_job))
    reject_pages("missing-final",lambda p:p.pop())
    reject_pages("reordered",lambda p:p.reverse())
    reject_pages("duplicated-first",lambda p:p.insert(1,copy.deepcopy(p[0])))
    reject_pages("extra-final-EOF",lambda p:p.append(copy.deepcopy(p[-1])))
    reject_pages("wrong-job",lambda p:p[1].update(job_id="wrong"))
    for index,key,value in((0,"size",16384),(1,"size",2458),(1,"size",18843),
                            (1,"offset",16385),(1,"offset",0),(0,"next_offset",16383),
                            (0,"offset",True),(0,"eof",True),(1,"eof",False),
                            (0,"text","wrong"),(1,"bytes_hex","zz"),(0,"size",True)):
        reject_pages("%d-%s-%s"%(index,key,value),
          lambda p,index=index,key=key,value=value:p[index]["stdout"].update({key:value}))
    reject_pages("nonadvancing",lambda p:p[0]["stdout"].update(next_offset=0,text="",bytes_hex="",eof=False))
    reject_pages("stderr-size",lambda p:p[1]["stderr"].update(size=1))
    reject_pages("stderr-eof",lambda p:p[1]["stderr"].update(eof=False))
    reject_pages("missing-channel",lambda p:p[1].pop("stderr"))
    for name,mutate in(
      ("seen-drift",lambda t:t["log_bytes"]["stdout"].update(seen=18843)),
      ("stored-drift",lambda t:t["log_bytes"]["stdout"].update(stored=18841)),
      ("truncated",lambda t:t["log_truncated"].update(stdout=True)),
      ("unsynced",lambda t:t["log_synced"].update(stdout=False)),
      ("boolean-seen",lambda t:t["log_bytes"]["stderr"].update(seen=False))):
        changed=copy.deepcopy(multi_state);mutate(changed)
        reject("multipage-terminal-"+name,lambda changed=changed:E.complete_h_authority(
               json.dumps(changed),multi["output_pages_raw"],multi_job))
    pagination_rejections=len(negative)-pagination_start
    need(pagination_rejections==26,"all original actual-multipage corruptions refused")
    need(len(negative)==165,"all original165 strict controls retained")
    transport=reader.load(HERE/"transport.py","dims152_transport_controls",c["local_inputs"]["transport.py"]["sha256"])
    tm=E.jsonfile(HERE/"h-transport-metadata.json",c["local_inputs"]["h-transport-metadata.json"]["sha256"])
    marker=tm["directory_entry"]["path"]
    def bind_transport(root,manifest=tm,names=None,authority=None):
        return transport.bind(root,root/transport.AUTHORITY if authority is None else authority,manifest,
          tm["native_job_id"],tm["native_report_sha256"],tm["authority_sha256"],
          {"recorded.bin"}if names is None else names)
    def transport_fixture(name,kind=None):
        root=a.output/("transport-"+name);root.mkdir()
        (root/"recorded.bin").write_bytes(b"synthetic-record-only")
        (root/transport.AUTHORITY).write_bytes(b"synthetic-authority-location-only")
        if kind!="missing":
            if kind=="symlink":(root/marker).symlink_to(root/"recorded.bin")
            elif kind=="hardlink":
                (root/"hardlink-target").write_bytes(b"");os.link(root/"hardlink-target",root/marker)
            else:(root/marker).write_bytes(b"x"if kind=="nonempty"else b"")
            if kind not in("symlink","hardlink"):os.chmod(root/marker,0o640 if kind=="mode"else 0o600)
        if kind=="extra-lock":(root/".hepta-lock-unbound").write_bytes(b"")
        if kind=="extra-file":(root/"unbound.txt").write_bytes(b"x")
        if kind=="missing-record":(root/"recorded.bin").unlink()
        return root
    def exact_transport_census(root,manifest=tm,names=None,authority=None):
        binding,identity=bind_transport(root,manifest,names,authority)
        expected={"recorded.bin",transport.AUTHORITY,marker}
        need(E.file_census(root)==expected,"all native and explicit H metadata entries; any other entry rejected")
        return binding,identity
    good=transport_fixture("positive")
    good_binding,good_identity=exact_transport_census(good)
    need(good_binding["content_opened"]is False and good_binding["bytes"]==0,
         "reserved provider metadata not opened as a content target")
    positive.append(dict(name="exact-empty-H-directory-entry-format-only",binding=good_binding))
    transport_start=len(negative)
    for key,value in(("schema","wrong"),("native_job_id","wrong"),("native_report_sha256","0"*64),
                      ("authority_sha256","0"*64),("authority_relative_path","other.json")):
        changed=copy.deepcopy(tm);changed[key]=value
        reject("transport-manifest-"+key,lambda changed=changed:exact_transport_census(good,changed))
    for key,value in(("path",".hepta-lock-other"),("bytes",1),("sha256","0"*64),("mode",0o640),
                      ("regular",False),("single_link",False),("bytes",False),("mode",True)):
        changed=copy.deepcopy(tm);changed["directory_entry"][key]=value
        reject("transport-entry-%s-%s"%(key,value),lambda changed=changed:exact_transport_census(good,changed))
    reject("transport-authority-outside-root",lambda:exact_transport_census(good,authority=a.output/transport.AUTHORITY))
    reject("transport-not-native-record",lambda:exact_transport_census(good,names={"recorded.bin",marker}))
    reject("transport-authority-not-native-record",lambda:exact_transport_census(good,names={"recorded.bin",transport.AUTHORITY}))
    for kind in("missing","nonempty","mode","symlink","hardlink","extra-lock","extra-file","missing-record"):
        root=transport_fixture("negative-"+kind,kind)
        reject("transport-physical-"+kind,lambda root=root:exact_transport_census(root))
        if kind=="symlink":(root/marker).unlink()
        if kind=="hardlink":
            (root/marker).unlink();(root/"hardlink-target").unlink()
    # Keep the prior synthetic inode linked while replacing only the test marker.
    (good/marker).rename(a.output/"previous-synthetic-empty-inode")
    (good/marker).write_bytes(b"");os.chmod(good/marker,0o600)
    def verify_original_transport_identity():
        new_binding,new_identity=exact_transport_census(good)
        need(new_binding==good_binding and new_identity==good_identity,"transport inode changed after initial binding")
    reject("transport-replaced-empty-inode",verify_original_transport_identity)
    need(len(negative)-transport_start==25,"all25 exact transport-boundary controls")
    old_failure=E.jsonfile(HERE/"fixtures/actual-pure-v4-failed-authority.json",
                          "8dacd59332935f987406911ae58cdb019deb1ea5234842cf94ca4b4e259e3aa4")
    reject("actual-v4-census-failed-terminal-preserved",lambda:E.complete_h_authority(
      old_failure["terminal_raw"],old_failure["output_pages_raw"],old_failure["job_id"]))
    native_root=B/"rankn-i64-dims1409-native-qualification-v3"
    native_report=E.jsonfile(native_root/"report.json",tm["native_report_sha256"])
    native_catalog=E.jsonfile(native_root/"records.json",native_report["records_sha256"])
    actual_binding,actual_identity=transport.bind(native_root,native_root/transport.AUTHORITY,tm,
      tm["native_job_id"],tm["native_report_sha256"],tm["authority_sha256"],set(native_catalog["files"]))
    need(E.file_census(native_root)==set(native_catalog["files"])|{"records.json","report.json",transport.AUTHORITY,marker},
         "actual25295 native census plus exact report/catalog/authority/transport metadata")
    positive.append(dict(name="actual-native-directory-census-only",native_record_files=len(native_catalog["files"]),
                         all_directory_files=25299,binding=actual_binding,numerical_replay=False))
    transport_rejections=len(negative)-transport_start
    need(transport_rejections==26 and len(negative)==191,"original165 plus26 exact transport controls")
    admit.finish_inputs(ledger);reader.verify_sources(a.expected_contract_sha256)
    for name in c["local_inputs"]:
        if name.endswith(".py"):compile((HERE/name).read_bytes(),str(HERE/name),"exec",dont_inherit=True,optimize=0)
    report=dict(schema="heptatorch.rankn-i64-dims1409.pure-source-controls.v1",
      status="PASS_INDEPENDENT_RECORDED_SCHEMA_AUTHORITY_AND_SOURCE_CONTROLS_ONLY",
      pure_contract_sha256=a.expected_contract_sha256,producer_contract_sha256=reader.PRODUCER_CONTRACT,
      source_sha256=admit.SOURCE,native_sha256=admit.NATIVE,positive_controls=positive,
      semantic_record_corruptions=schema_negative_count,negative_count=len(negative),negative_controls=negative,
      original_evidence_io_functions=7,whole_file_inverses=len(json.loads((HERE/"framework-derivation.json").read_bytes())["full_file_inverses"]),
      actual_failed_native_job_preserved="1a269337765-10ced-d2dd",
      original139_controls_preserved=True,actual_multipage_negative_controls=pagination_rejections,
      original165_controls_preserved=True,transport_negative_controls=transport_rejections,
      actual_v4_census_failure_preserved=True,
      historical_v3_false_rejection=baseline_false_rejection,actual_multipage_job_id=multi_job,
      synthetic_fixture_bytes_are_schema_controls_only=True,
      native_executed=False,Torch_executed=False,reference_rerun=False,numerical_matrix_qualified=False,
      all_original_producer_and_reference_predicates_unchanged=True)
    reader.dump(a.output/"complete-input-census.json",E.FILES)
    reader.dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--expected-contract-sha256",required=True)
    p.add_argument("--output",type=lambda x:Path(x).absolute(),required=True);main(p.parse_args())
