#!/usr/bin/env python3
"""Strict finite-source, unchanged replay-schema and actual pagination controls.
Synthetic record-format fixtures are never native qualification.
"""
import argparse,ast,copy,gzip,hashlib,importlib.util,json,os,stat,struct,sys,types,zlib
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

reader=load(HERE/"read_record.py","finite1433_source_reader")
replay=load(HERE/"replay.py","finite1433_source_replay");E=replay.E;need=E.need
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

def check(output,expected_contract,profile,ledger,c,reference,recipes,selected):
    a=types.SimpleNamespace(output=Path(output));a.output.mkdir(parents=True,exist_ok=False)
    admit=reader.load(HERE/"admit.py","finite1433_controls_admit",reader.PRODUCER_ADMIT)
    pc,oldledger=admit.BASE.verify_local(admit.OLD_CONTRACT)
    native=reader.load(admit.OLD/"native.py","finite1433_controls_original_native",pc["local_inputs"]["native.py"]["sha256"])
    gate=reader.load(admit.OLD/"gate.py","finite1433_controls_original_gate",c["original_gate_sha256"])
    wire,observe=native.framework();positive=[];negative=[];controls=[]
    sys.addaudithook(reader.execution_guard)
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

    snapshot_start=len(negative)
    for item in selected:
        row=item["row"]
        for field in("before","output","input_after"):
            gate.wire_expected(row[field]);gate.compare_capture(row[field],copy.deepcopy(row[field]),"actual-fixed-reference-schema")
        packet=wire.packet([gate.command(wire,row["spec"],4311744513)])
        need(type(packet)is bytes and len(packet)>=96,"every selected original request is completely encoded")
    good=selected[0]["row"]["before"]
    def different(value):
        if type(value)is bool:return not value
        if type(value)is int:return value+1
        if value is None:return "changed"
        if type(value)is str:return value+"changed"
        if type(value)is list:return value+[987]
        raise AssertionError("unhandled complete snapshot field")
    for key in sorted(gate.SNAPSHOT_FIELDS):
        bad=copy.deepcopy(good);bad[key]=different(bad[key])
        reject("original17-field-"+key,lambda bad=bad:gate.compare_capture(bad,good,"altered"))
    for key in sorted(gate.SNAPSHOT_FIELDS):
        bad=copy.deepcopy(good);bad.pop(key)
        reject("missing-original-field-"+key,lambda bad=bad:gate.compare_capture(bad,good,"missing"))
    need(len(negative)-snapshot_start==34,"all17 changed and17 omitted original fields refused")
    positive.append(dict(name="all99-complete17-field-fixed-reference-schemas",cases=len(selected),snapshots=297,native_executed=False))
    contract_start=len(negative)
    for key,value in(("schema","wrong"),("native_cases",98),("original_reference_cases",99),("original_selected_cases",95),
      ("supplemental_cases",2),("protocol_refusals",116),("late_failure_transactions",7),("snapshot_fields",16),
      ("native_processes",99),("original_producer_contract_sha256","0"*64),("original_reference_observations_sha256","0"*64),
      ("supplemental_reference_observations_sha256","0"*64),("original_selected_raw_sha256","0"*64),
      ("native_timeout_seconds",1801),("pure_timeout_seconds",1801),("cpu_quota_percent",201),("memory_max_bytes",4294967297),
      ("session_timeout_seconds",121),("native_qualification_transferred",True),("full135318_native_qualified",True),
      ("OOM_qualified",True),("all_original_gate_functions_byteidentical",False),("authority_outside_native_record",False)):
        bad=copy.deepcopy(c);bad[key]=value
        reject("finite-contract-"+key,lambda bad=bad:admit.verify_contract(bad))
    for key in sorted(c["candidate"]):
        bad=copy.deepcopy(c);bad["candidate"][key]="wrong"if type(bad["candidate"][key])is str else bad["candidate"][key]+1
        reject("candidate-"+key,lambda bad=bad:admit.verify_contract(bad))
    reject("missing-finite-candidate",lambda:admit.verify_contract({k:v for k,v in c.items()if k!="candidate"}))
    contract_refusals=len(negative)-contract_start
    future=dict(host="ai395",executable=str(HERE.parents[3]/"native-activation-oracle-v1/python-base/bin/python3.12"),
      args=["-I","-S","-B",str(HERE/"qualify.py"),"--expected-contract-sha256",expected_contract,
            "--expected-native-sha256",admit.NATIVE,"--output",str(a.output/"never-executed")],
      cwd=str(HERE.parents[2]),env={},timeout_seconds=1800,cpu_quota_percent=200,memory_max_bytes=4294967296)
    need(E.verify_native_request(future,a.output/"never-executed",HERE,expected_contract,admit.NATIVE),"explicit request format positive only")
    request_start=len(negative)
    for key,value in(("executable","/wrong"),("cwd","/wrong"),("host","wrong"),("timeout_seconds",1801),
      ("cpu_quota_percent",201),("memory_max_bytes",4294967297),("env",{"OMP_NUM_THREADS":"2"}),("args",[])):
        bad=copy.deepcopy(future);bad[key]=value
        reject("future-native-request-"+key,lambda bad=bad:E.verify_native_request(bad,a.output/"never-executed",HERE,expected_contract,admit.NATIVE))
    need(len(negative)-request_start==8,"all explicit future request fields refused")
    def assignment(path,name):
        tree=ast.parse(path.read_text())
        nodes=[n.value for n in ast.walk(tree)if isinstance(n,ast.Assign)and len(n.targets)==1
               and isinstance(n.targets[0],ast.Name)and n.targets[0].id==name]
        need(len(nodes)==1,"one actual complete report constructor "+name)
        return ast.Expression(nodes[0])
    # Execute all report field accesses without any backend or record.
    # The synthetic values are discarded; only source-schema agreement is retained.
    fake_paths=("source-proof.json","reference-binding.json","selection.json","actual.jsonl","records.json")
    fake_pins={name:hashlib.sha256(("format-only:"+name).encode()).hexdigest()for name in fake_paths}
    fake=types.SimpleNamespace(SOURCE=admit.SOURCE,NATIVE=admit.NATIVE,BUILD=admit.BUILD,REF_REPORT=admit.REF_REPORT,OBS_SHA=admit.OBS_SHA,
      file_digest=lambda path:{"sha256":fake_pins[Path(path).name]})
    proc=[dict(frames=1,owner_observations=2,rollback_bytes=0,readonly_bytes=64)]*100
    counts=gate.counters();counts.update(cases=99,geometries=99,success=99,output_releases=99,input_releases=99,
      successful_batches=99,protocol_refusals=117,late_failure_transactions=8,by_operation=reference["selected_counts"])
    env=dict(admit=fake,a=types.SimpleNamespace(output=Path("/format-only"),expected_contract_sha256=expected_contract),
      reference=reference,totals=counts,processes=proc,owners=[{}],census={name:{"sha256":pin}for name,pin in fake_pins.items()})
    producer_report=eval(compile(assignment(HERE/"qualify.py","report"),"finite-producer-report-schema-only","eval"),env)
    env.update(reconstructed_processes=proc,reconstructed_objects=[{}],record_report={"records_sha256":fake_pins["records.json"]},
      actual_pin={"sha256":fake_pins["actual.jsonl"]})
    expected_report=eval(compile(assignment(HERE/"read_record.py","expected_report"),"finite-reader-report-schema-only","eval"),env)
    need(producer_report==expected_report,"all complete producer/reader report constructors agree")
    need(producer_report["full135318_native_qualified"]is False and producer_report["other_candidate_qualification_transferred"]is False
      and producer_report["original_reference_cases"]==135318 and producer_report["selected_original_cases"]==96
      and producer_report["selected_supplemental_cases"]==3,"explicit report scope remains finite")
    positive.append(dict(name="complete-producer-and-reader-report-source-only",fields=sorted(producer_report),
      constructed_values_are_synthetic_not_native_results=True))
    need(profile["source_sha256"]==admit.SOURCE and profile["native_sha256"]==admit.NATIVE and profile["functions"]==1433,
      "actual current source/cold, not previous numerical qualification")
    report=dict(schema="heptatorch.singleton1433.finite99.source-controls.v1",status="PASS_SOURCE_AND_REPLAY_FORMAT_CONTROLS_ONLY",
      original_selected=96,independent_selected=3,reference_snapshot_fields=17,reference_snapshots_validated=297,
      original_replay_schema_refusals=schema_negative_count,actual_pagination_refusals=pagination_rejections,
      snapshot_refusals=34,contract_refusals=contract_refusals,request_refusals=8,
      positives=positive,negative_count=len(negative),negatives=negative,
      preserved_original_gate_sha256=c["original_gate_sha256"],native_executed=False,Torch_executed=False,
      HIA_interpreter_used=False,synthetic_records_are_schema_controls_only=True,full135318_native_qualified=False)
    reader.dump(a.output/"report.json",report);return report
