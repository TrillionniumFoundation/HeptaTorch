"""Execute only bounded packet/metadata predicates; no Tensor, compiler or process calls."""
import copy
import struct
import tempfile
import types
from pathlib import Path


def run(C, inputs, spec):
    base=C.ROOT
    protocol_pin=spec["installed_package"]["heptatorch/_optimizer/protocol.py"]
    reader_path="tests/public_tensor_training_f64_mse_main3908_v1/training_readback.py"
    reader_pin=spec["production_files"][reader_path]
    P=inputs.module(C.relative(base,protocol_pin["path"]),protocol_pin,"optimizer3924_control_protocol")
    R=inputs.module(C.relative(base,reader_path),reader_pin,"optimizer3924_control_reader")
    rows=[]
    def positive(name, action, predicate=lambda value: True):
        value=action()
        C.need(predicate(value),"NON_NATIVE positive predicate: "+name)
        rows.append(dict(name=name,status="PASS",classification="NON_NATIVE_PROTOCOL_OR_SAVED_METADATA"))
        return value
    def reject(name, action):
        try:
            action()
        except (ValueError,TypeError) as error:
            rows.append(dict(name=name,status="EXPECTED_REFUSAL",error_type=type(error).__name__,
                complete_error=str(error),classification="NON_NATIVE_PROTOCOL_OR_SAVED_METADATA"))
        else:
            raise ValueError("missing explicit NON_NATIVE refusal: "+name)
    def changed(raw, offset, word):
        value=bytearray(raw);struct.pack_into("<Q",value,offset,word);return bytes(value)
    def decoded(raw):
        return R.decode_request(C,raw)
    def config(algorithm,groups=1):
        width=6 if algorithm==0 else 8
        raw=P.qwords([word for ordinal in range(groups) for word in (ordinal,*([0]*width))])
        return P.packet([(60201,123,algorithm,groups,P.Payload(raw),0,0,0)])
    def state(algorithm,mask,handles,occurrence=0):
        return P.packet([(60202,123,algorithm,0,occurrence,mask,P.Payload(P.qwords(handles)),0)])

    empty=struct.pack("<8s3Q",b"HTORCH03",0,32,0)
    empty_response=struct.pack("<8s3Q",b"HTORSP03",3,0,0)
    positive("exact-initial-empty-bootstrap",lambda:R.decode_request(
        C,empty,frame_index=0,response=empty_response),lambda value:value==([],[]))
    for name,request,ordinal,response in (
        ("empty-without-owner-context",empty,None,empty_response),
        ("empty-later-frame",empty,1,empty_response),
        ("empty-bool-frame-index",empty,False,empty_response),
        ("empty-wide-header",b"HTOPT067"+empty[8:],0,empty_response),
        ("empty-reserved-word",changed(empty,24,1),0,empty_response),
        ("empty-with-extra-body",changed(empty,16,40)+b"12345678",0,empty_response),
        ("empty-wrong-response-magic",empty,0,b"UNKNOWN!"+empty_response[8:]),
        ("empty-wrong-response-version",empty,0,changed(empty_response,8,2)),
        ("empty-refusal-response",empty,0,changed(empty_response,16,1)),
        ("empty-response-record",empty,0,changed(empty_response,24,1)),
        ("empty-response-tail",empty,0,empty_response+b"x")):
        reject(name,lambda request=request,ordinal=ordinal,response=response:
            R.decode_request(C,request,frame_index=ordinal,response=response))
    ordinary=P.packet([(73,123,0,0)])
    positive("ordinary-v3-record",lambda:decoded(ordinary),
        lambda value:value[0]==[(73,123,0,0,0,0,0,0)] and value[1]==[])
    for opcode in (71,72,79):
        raw=P.packet([(opcode,123,0,0)],versioned=True)
        positive("original-wide-"+str(opcode),lambda raw=raw:decoded(raw),
            lambda value,opcode=opcode:value[0][0][0]==opcode and not value[1])
    configurations=[config(0),config(2),config(0,2)]
    for index,raw in enumerate(configurations):
        positive("complete-config-"+str(index),lambda raw=raw:decoded(raw),
            lambda value:len(value[1])==1 and value[1][0]["opcode"]==60201)
    states=[state(0,0,[0,0,0,0]),state(0,1,[10,0,0,0]),
            state(2,0,[0,0,0,0]),state(2,14,[10,11,12,0]),
            state(2,30,[10,11,12,13])]
    for index,raw in enumerate(states):
        positive("complete-state-"+str(index),lambda raw=raw:decoded(raw),
            lambda value:len(value[1])==1 and value[1][0]["opcode"]==60202)
    combined=P.packet([
        (60202,123,2,0,0,0,P.Payload(P.qwords([0,0,0,0])),0),
        (60201,123,2,1,P.Payload(P.qwords([0]*9)),0,0,0),
        (60202,123,2,0,0,30,P.Payload(P.qwords([10,11,12,13])),0)])
    positive("clear-config-rebind-one-original-frame",lambda:decoded(combined),
        lambda value:[x["opcode"] for x in value[1]]==[60202,60201,60202])
    reject("boolean-word-refused",lambda:P.packet([(73,True)]))
    reject("negative-word-refused",lambda:P.packet([(73,-1)]))
    reject("overflow-word-refused",lambda:P.packet([(73,1<<64)]))
    reject("foreign-opcode-refused",lambda:P.packet([(99,1)]))
    reject("empty-command-population-refused",lambda:P.packet([]))
    reject("wide-two-records-refused",lambda:P.packet([(71,1),(71,2)],versioned=True))
    reject("wide-foreign-record-refused",lambda:P.packet([(73,1)],versioned=True))
    reject("wide-selector-not-bool-refused",lambda:P.packet([(71,1)],versioned=1))
    reject("one-MiB-payload-bound",lambda:P.packet([(71,P.Payload(b"x"*(1<<20)))],versioned=True))
    reject("request-not-bytes",lambda:decoded(bytearray(ordinary)))
    reject("short-header",lambda:decoded(ordinary[:31]))
    reject("unknown-header-magic",lambda:decoded(b"UNKNOWN!"+ordinary[8:]))
    reject("declared-size-mismatch",lambda:decoded(changed(ordinary,16,len(ordinary)+1)))
    reject("zero-command-count",lambda:decoded(changed(ordinary,8,0)))
    reject("record-population-exceeds-body",lambda:decoded(changed(ordinary,8,2)))
    reject("original-reserved-nonzero",lambda:decoded(changed(ordinary,24,1)))
    wide=P.packet([(71,123)],versioned=True)
    reject("wide-reserved-zero",lambda:decoded(changed(wide,24,0)))
    reject("wide-record-opcode-mismatch",lambda:decoded(changed(wide,32,73)))

    sg=configurations[0];ad=configurations[1]
    for name,raw,offset,value in (
        ("config-zero-handle",sg,40,0),("config-foreign-algorithm",sg,48,1),
        ("config-zero-count",sg,56,0),("config-over-count",sg,56,1025),
        ("config-count-extent",sg,56,2),("config-record-offset",sg,64,88),
        ("config-unaligned-offset",sg,64,97),("config-tail-extent",sg,64,len(sg)),
        ("config-first-group-not-zero",sg,96,1),("config-reserved-five",sg,72,1),
        ("config-reserved-six",sg,80,1),("config-reserved-seven",sg,88,1),
        ("config-second-group-order",configurations[2],152,0)):
        reject(name,lambda raw=raw,offset=offset,value=value:decoded(changed(raw,offset,value)))
    st=states[3]
    for name,raw,offset,value in (
        ("state-zero-handle",st,40,0),("state-foreign-algorithm",st,48,1),
        ("state-nonzero-native-group",st,56,1),("state-invalid-Adam-mask",st,72,1),
        ("state-unaligned-offset",st,80,97),("state-record-offset",st,80,88),
        ("state-tail-extent",st,80,len(st)),("state-reserved-word",st,88,1),
        ("state-missing-step-handle",st,96,0),("state-extra-max-handle",st,120,13),
        ("state-duplicate-field-handle",st,104,10),
        ("state-invalid-SGD-mask",states[1],72,2),
        ("state-SGD-extra-slot",states[1],104,11),
        ("state-clear-with-live-field",states[0],96,10)):
        reject(name,lambda raw=raw,offset=offset,value=value:decoded(changed(raw,offset,value)))

    frame=struct.pack("<8sQ",b"HTOWNR01",len(ordinary))+ordinary
    positive("whole-original-frame",lambda:R.frames(C,frame,b"HTOWNR01"),lambda value:value==[ordinary])
    reject("frame-truncated-header",lambda:R.frames(C,frame[:15],b"HTOWNR01"))
    reject("frame-wrong-magic",lambda:R.frames(C,frame,b"HTOWNS01"))
    reject("frame-truncated-body",lambda:R.frames(C,frame[:-1],b"HTOWNR01"))
    reject("frame-over-cap",lambda:R.frames(C,struct.pack("<8sQ",b"HTOWNR01",(1<<20)+1),b"HTOWNR01"))

    # This exercises the actual read_owner success branch, not a copied predicate.
    # Every byte/event below is artificial, explicitly NON_NATIVE and never sent.
    native_pin=C.identity(b"NON_NATIVE_SYNTHETIC_EXECUTABLE_ID")
    source_pin=spec["candidate_source"]
    response=b"NON_NATIVE_RESPONSE_BODY".ljust(32,b"\0")
    response_pin=C.identity(response)
    event=dict(opcodes=[73],ordinal=0,native_frame=1,response=response_pin,
               native_status=0,response_records=1,status="SUCCESS")
    event_raw=C.encode(dict(explicit_NON_NATIVE=True,complete_event=event))
    saved=dict(identity=C.identity(event_raw),started=1,finished=1,complete_request_events=[event])
    native=dict(complete_request_events=[event],status="CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO",
        native_exit_code=0,closed=True,broken_transport=False,errors=[],native=native_pin,
        source=source_pin,native_frames=1)
    terminal=dict(status=native["status"])
    transport=dict(exit_code=0,executable_sha256=native_pin["sha256"],
        responses_before_stdin_eof=True,frames=1,pid=123,
        rows=[dict(frame=1,pid=123,response_bytes=len(response),stdin_open=True)])
    def owner_case(change=None,bootstrap=False):
        values=copy.deepcopy(dict(native=native,terminal=terminal,transport=transport,saved=saved,
                                   request=ordinary,response=response,event_raw=event_raw))
        if bootstrap:
            values["request"]=empty;values["response"]=empty_response
            event=dict(opcodes=[],ordinal=0,native_frame=1,response=C.identity(empty_response),
                       native_status=0,response_records=0,status="SUCCESS")
            values["saved"]["complete_request_events"]=[event]
            values["native"]["complete_request_events"]=[event]
            values["transport"]["rows"][0]["response_bytes"]=len(empty_response)
            values["event_raw"]=C.encode(dict(explicit_NON_NATIVE=True,complete_event=event))
            values["saved"]["identity"]=C.identity(values["event_raw"])
        if change:change(values)
        with tempfile.TemporaryDirectory(prefix="hepta-optimizer-NON_NATIVE-") as directory:
            root=Path(directory).resolve(strict=True)
            table={"runtime.json":C.encode(values["native"]),
                "runtime-state.json":C.encode(values["terminal"]),
                "session/transport.json":C.encode(values["transport"]),
                "request-events-readback.json":C.encode(values["saved"]),
                "request-events.jsonl":values["event_raw"],
                "session/requests.frames.bin":struct.pack("<8sQ",b"HTOWNR01",len(values["request"]))+values["request"],
                "session/responses.frames.bin":struct.pack("<8sQ",b"HTOWNS01",len(values["response"]))+values["response"]}
            class Bytes:
                def read(self,path,expected=None):
                    raw=table[Path(path).relative_to(root).as_posix()]
                    if expected is not None:
                        C.need(C.identity(raw)=={k:expected[k] for k in ("bytes","sha256")},
                               "synthetic whole stored metadata identity")
                    return raw
            def event_reader(path,expected,require_terminal):
                C.need(Path(path)==root/"request-events.jsonl" and require_terminal is True
                       and expected==values["saved"]["identity"],"synthetic original journal bridge")
                return values["saved"]
            def response_reader(raw):
                C.need(raw==values["response"],"synthetic complete response bridge")
                return 0,([] if bootstrap else [dict(opcode=73,value=123,payload=b"")])
            result=R.read_owner(C,Bytes(),types.SimpleNamespace(read_event_log=event_reader),
                types.SimpleNamespace(parse=response_reader),root,native_pin,source_pin)
            C.need(result["rows"][0]["commands"]==([] if bootstrap else [(73,123,0,0,0,0,0,0)])
                   and result["rows"][0]["status"]==0,"whole actual reader success path")
            return len(result["rows"])
    positive("original-saved-owner-success-branch",lambda:owner_case(),lambda value:value==1)
    positive("initial-empty-bootstrap-complete-saved-owner",lambda:owner_case(bootstrap=True),lambda value:value==1)
    reject("saved-owner-foreign-source",lambda:owner_case(
        lambda value:value["native"].update(source=C.identity(b"FOREIGN_SOURCE"))))
    reject("saved-owner-incomplete-exit",lambda:owner_case(
        lambda value:value["transport"].update(exit_code=1)))
    reject("saved-owner-broken-transport",lambda:owner_case(
        lambda value:value["native"].update(broken_transport=True)))
    reject("saved-owner-missing-frame",lambda:owner_case(
        lambda value:value["transport"].update(frames=0)))
    reject("saved-owner-wrong-frame-pid",lambda:owner_case(
        lambda value:value["transport"]["rows"][0].update(pid=124)))
    reject("saved-owner-malformed-command-header",lambda:owner_case(
        lambda value:value.update(request=changed(value["request"],16,1))))
    custody=reference_custody_controls(C,inputs,spec)
    return dict(schema="heptatorch.optimizer3924.typed-state.protocol-source-controls.v1",
        status="PASS_EXPLICIT_NON_NATIVE_PROTOCOL_AND_SAVED_METADATA_CONTROLS",
        complete_controls=rows,controls=len(rows),
        complete_reference_custody_controls=custody,
        actual_Python_SOURCE=True,actual_tensor_math=False,actual_compiler=False,
        actual_native=False,actual_Torch=False,actual_Owner_started=False,
        fixed_production_protocol=protocol_pin,fixed_production_reader=reader_pin,
        complete_inputs=inputs.rows,complete_inputs_after=inputs.recheck(),
        qualification_granted=False)


def reference_custody_controls(C,inputs,spec):
    """Run the real consumer envelope on explicit NON_NATIVE process metadata."""
    import ast
    import json
    import stat
    run_path="tests/public_tensor_training_f64_mse_main3908_v1/training_run.py"
    helper_pin=spec["reference_dependencies"]["custody"]
    runner=inputs.read(C.relative(C.ROOT,run_path),spec["production_files"][run_path])
    helper_raw=inputs.read(C.relative(C.ROOT,helper_pin["path"]),helper_pin)
    original=inputs.module(C.relative(C.ROOT,helper_pin["path"]),helper_pin,
                           "training_original_custody_SOURCE_controls")
    selected=[node for node in ast.parse(runner).body
              if isinstance(node,ast.FunctionDef) and node.name=="read_reference_custody"]
    C.need(len(selected)==1 and not selected[0].decorator_list,
           "one complete actual consumer custody adapter")
    scope={}
    exec(compile(ast.Module(body=selected,type_ignores=[]),
                 "<EXACT_CONSUMER_CUSTODY_NON_NATIVE>","exec",
                 dont_inherit=True,optimize=0),scope)
    adapter=scope["read_reference_custody"]
    contract_path="tools/public_tensor_training_f64_mse_main3908_v1/contract.json"
    contract=inputs.read(C.relative(C.ROOT,contract_path))
    worker_path="tests/public_tensor_training_f64_mse_main3908_v1/training_worker.py"
    worker=inputs.read(C.relative(C.ROOT,worker_path),spec["production_files"][worker_path])
    supervisor_pin=spec["reference_dependencies"]["supervisor"]
    supervisor=inputs.read(C.relative(C.ROOT,supervisor_pin["path"]),supervisor_pin)
    results=[]
    with tempfile.TemporaryDirectory(prefix="hepta-custody-NON_NATIVE-") as name:
        repo=Path(name).resolve(strict=True)
        child=repo/"captured"/"reference"
        execution=repo/"process"
        capsule=child/"reference-custody"
        static={repo/run_path:runner,repo/worker_path:worker,
                repo/helper_pin["path"]:helper_raw,
                repo/supervisor_pin["path"]:supervisor,repo/contract_path:contract}
        for path,raw in static.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(raw)
        def entity(path,raw,mode=None):
            return dict(path=str(path),bytes=len(raw),sha256=C.identity(raw)["sha256"],
                        mode=stat.S_IMODE(path.stat().st_mode) if mode is None else mode)
        python_raw=b"\x7fELF"+b"EXPLICIT_NON_NATIVE_INTERPRETER_METADATA"
        python=entity(repo/"model-python",python_raw,0o755)
        parent_python=entity(repo/"model-parent-python",python_raw,0o755)
        flags=dict(isolated=0,no_site=0,no_user_site=0,ignore_environment=0,
                   dont_write_bytecode=1,optimize=0)
        base_environment=dict(original.BASE_ENVIRONMENT)
        arguments=dict(reference_python=python["path"],
            contract_sha256=C.identity(contract)["sha256"],
            installation=repo/"installation.json",build=repo/"build",
            dtype_runtime=repo/"dtype",native_repository=repo/"native-repository")
        def model(population,change=None,legacy=False):
            argv=[python["path"],"-B",str(repo/worker_path),
                "--contract-sha256",arguments["contract_sha256"],
                "--installation",str(arguments["installation"]),
                "--build",str(arguments["build"]),
                "--dtype-runtime",str(arguments["dtype_runtime"]),
                "--repository",str(arguments["native_repository"]),
                "--backend","reference","--population",population,
                "--side","a","--output",str(child)]
            initial=dict(schema="heptatorch.pinned-reference.actual-process.v1",
                name="fixed_reference",pid=101,ppid=100,argv=argv,cwd=str(repo),
                python=copy.deepcopy(python),script=entity(repo/worker_path,worker),
                flags=copy.deepcopy(flags),environment=copy.deepcopy(base_environment),
                python_runtime=dict(implementation="cpython",version=[3,12],
                                    full_version="EXPLICIT_NON_NATIVE"),
                platform=dict(sys_platform="linux",machine="x86_64"))
            actual=copy.deepcopy(initial)
            actual["environment"]=dict(base_environment,ATEN_CPU_CAPABILITY="avx2",
                TORCHINDUCTOR_CACHE_DIR=str(capsule/"torchinductor-cache"))
            context=dict(schema="heptatorch.pinned-reference.context.v1",
                local_observed_oracle=False,
                paths=dict(repository=str(repo),output=str(child),script=str(repo/worker_path)),
                initial_process=initial,initialized_process=actual,
                helper=entity(repo/helper_pin["path"],helper_raw))
            parent=dict(schema=initial["schema"],name="supervisor",pid=100,ppid=99,
                argv=[parent_python["path"],"-I","-S","-B",str(repo/run_path)],
                cwd=str(repo),python=parent_python,script=entity(repo/run_path,runner),
                flags=dict(flags,isolated=1,no_site=1,no_user_site=1,ignore_environment=1),
                environment=None,python_runtime=initial["python_runtime"],
                platform=initial["platform"])
            intent=dict(schema="heptatorch.pinned-reference.intent.v1",
                argv=list(argv),cwd=str(repo),environment=copy.deepcopy(base_environment),
                timeout_seconds=600,python=copy.deepcopy(python),supervisor=parent,
                source_supervisor=entity(repo/supervisor_pin["path"],supervisor),
                started=False,stdout_EOF=False,stderr_EOF=False)
            process=dict(argv=list(argv),pid=101,timeout_seconds=600,started=True,exit_code=0,
                stdout_EOF=True,stderr_EOF=True,forced_cleanup=False,timed_out=False,
                error=None,execution_error=None,cleanup_errors=[],
                running_descendants_after_cleanup=[],terminated_process_groups=[],
                stdout_bytes=0,stdout_sha256=C.identity(b"")["sha256"],
                stderr_bytes=0,stderr_sha256=C.identity(b"")["sha256"])
            receipt=dict(distribution=dict(root=str(repo/"installed")))
            receipt_raw=C.encode(receipt)
            report=dict(actual_process=dict(pid=101,argv=list(argv),python=copy.deepcopy(python)),
                oracle_provenance=dict(explicit_NON_NATIVE=True),
                reference_custody=dict(path="reference-custody/reference-inputs.json",
                    sha256=C.identity(receipt_raw)["sha256"],
                    original_eleven_checks_recomputed_from_raw_inputs=True,
                    full_installation_provenance_verified=True,production_oracle_qualified=True))
            values=dict(context=context,intent=intent,process=process,runner=copy.deepcopy(process),
                report=report,receipt=receipt,installed=dict(distribution_root=str(repo/"installed")),
                stdout=b"",stderr=b"",core_refusal=False,wheel_refusal=False,
                arguments=dict(arguments,population=population))
            if change is not None:change(values)
            table=dict(static)
            table.update({
                capsule/"context.json":C.encode(values["context"]),
                execution/"reference-intent.json":C.encode(values["intent"]),
                execution/"supervisor-python.bin":python_raw,
                execution/"supervisor-script.py":runner,
                execution/"process.json":C.encode(values["process"]),
                execution/"runner.json":C.encode(values["runner"]),
                execution/"runner.stdout":values["stdout"],
                execution/"runner.stderr":values["stderr"],
                capsule/"reference-inputs.json":C.encode(values["receipt"]),
                capsule/"installed-before.json":C.encode(values["installed"]),
                capsule/"reference-inputs/python.bin":python_raw,
                capsule/"reference-inputs/pip-install.json":b"NON_NATIVE_PIP",
                capsule/"reference-inputs/numpy-pip-install.json":b"NON_NATIVE_NUMPY"})
            read_calls=[];delegates=[]
            def bind(path,expected=None):
                key=Path(path)
                C.need(key in table,"NON_NATIVE exact bound input role")
                raw=table[key];read_calls.append(key)
                if expected is not None:
                    C.need(type(expected) is str and C.identity(raw)["sha256"]==expected,
                           "NON_NATIVE exact complete raw digest")
                return raw
            def core(read_raw,core_report,core_context,observed):
                delegates.append("original-eleven-and-wheel-provenance")
                C.need(core_context==dict(local_observed_oracle=False,
                    paths=dict(repository=str(repo)),script_relative=worker_path)
                    and core_report==dict(oracle_provenance=values["report"]["oracle_provenance"],
                                         allow_unverified_local=False)
                    and observed==values["context"]["initialized_process"],
                    "unchanged strict original provenance delegate arguments")
                C.need(read_raw("inputs/runtime/python.bin")==python_raw
                    and read_raw("inputs/repository/build/pytorch-install.json")==b"NON_NATIVE_PIP"
                    and read_raw("inputs/repository/build/pytorch-reference-support-install.json")==b"NON_NATIVE_NUMPY"
                    and read_raw("inputs/repository/"+worker_path)==worker,
                    "complete unchanged raw role mapping")
                try:read_raw("UNSUPPORTED")
                except ValueError:pass
                else:raise ValueError("unknown custody role was accepted")
                C.need(not values["core_refusal"],"explicit NON_NATIVE original core refusal")
                return dict(explicit_NON_NATIVE=True,qualification_granted=False)
            def wheel(local_repo,local_capsule,callback,observed):
                delegates.append("original-complete-installed-wheel")
                C.need(local_repo==repo and local_capsule==capsule and callback is bind
                    and observed==values["context"]["initialized_process"],
                    "unchanged whole installed-wheel delegate arguments")
                C.need(not values["wheel_refusal"],"explicit NON_NATIVE installed-wheel refusal")
                return dict(explicit_NON_NATIVE_installed_delegate=True)
            H=types.SimpleNamespace(__file__=str(repo/helper_pin["path"]),
                require=original.require,sha=original.sha,
                normalized_absolute=original.normalized_absolute,
                BASE_ENVIRONMENT=original.BASE_ENVIRONMENT,SUPERVISOR=original.SUPERVISOR,
                read_reference=core,read_wheel_entities=wheel)
            if legacy:
                return original.read(repo,child,execution,report,bind,worker_path,False)
            result=adapter(H,repo,child,execution,values["report"],bind,**values["arguments"])
            C.need(delegates==["original-eleven-and-wheel-provenance","original-complete-installed-wheel"]
                and result["qualification_granted"] is False
                and result["native_executed_by_reader"] is False
                and result["Torch_executed_by_reader"] is False
                and result["actual_supervisor_intent_verified"] is True,
                "real envelope reached both explicitly NON_NATIVE original delegate doubles")
            return dict(population=population,delegates=delegates,complete_reads=len(read_calls))
        def positive(population):
            value=model(population)
            results.append(dict(name="exact-worker-"+population,status="PASS",
                classification="NON_NATIVE_EXACT_CUSTODY_ENVELOPE",result=value))
        def reject(label,change=None,legacy=False):
            try:model("training",change,legacy)
            except ValueError as error:
                results.append(dict(name=label,status="EXPECTED_REFUSAL",
                    classification="NON_NATIVE_EXACT_CUSTODY_ENVELOPE",
                    error_type=type(error).__name__,complete_error=str(error)))
            else:raise ValueError("missing custody envelope refusal: "+label)
        for population in ("optimizer","linear","cumsum","training"):positive(population)
        reject("original-reference-py-contract-rejects-real-worker",legacy=True)
        def argv_change(index,value):
            def mutate(v):
                for row in (v["intent"],v["context"]["initial_process"],
                            v["context"]["initialized_process"],v["process"],v["runner"],
                            v["report"]["actual_process"]):
                    row["argv"][index]=value
            return mutate
        for label,index,value in (
            ("foreign-python",0,str(repo/"foreign-python")),
            ("reference-basename-spoof",2,str(repo/"tests/public_tensor_training_f64_mse_main3908_v1/reference.py")),
            ("foreign-source-contract",4,"0"*64),
            ("foreign-installation",6,str(repo/"foreign-installation.json")),
            ("native-backend",14,"native"),
            ("wrong-population",16,"optimizer"),
            ("wrong-side",18,"b")):
            reject(label,argv_change(index,value))
        def missing_argument(v):
            for row in (v["intent"],v["context"]["initial_process"],
                        v["context"]["initialized_process"],v["process"],v["runner"],
                        v["report"]["actual_process"]):
                del row["argv"][9:11]
        reject("missing-real-worker-argument",missing_argument)
        def wrong_timeout(v):
            for key in ("intent","process","runner"):v[key]["timeout_seconds"]=300
        reject("legacy300-does-not-admit-worker600",wrong_timeout)
        def wrong_flags(v):
            for key in ("initial_process","initialized_process"):
                v["context"][key]["flags"]["isolated"]=1
        reject("foreign-reference-isolation-flags",wrong_flags)
        reject("undeclared-environment",lambda v:v["context"]["initialized_process"]["environment"].update(EXTRA="1"))
        reject("helper-identity",lambda v:v["context"]["helper"].update(sha256="0"*64))
        reject("parent-process",lambda v:v["intent"]["supervisor"].update(pid=98))
        reject("parent-runner-source",lambda v:v["intent"]["supervisor"]["script"].update(sha256="0"*64))
        reject("supervisor-source",lambda v:v["intent"]["source_supervisor"].update(bytes=1))
        def process_change(field,value):
            def mutate(v):
                for key in ("process","runner"):v[key][field]=value
            return mutate
        for label,field,value in (
            ("stdout-no-EOF","stdout_EOF",False),
            ("stderr-no-EOF","stderr_EOF",False),
            ("timeout","timed_out",True),
            ("nonzero-exit","exit_code",1),
            ("forced-cleanup","forced_cleanup",True),
            ("cleanup-error","cleanup_errors",["NON_NATIVE"]),
            ("living-descendant","running_descendants_after_cleanup",[102]),
            ("terminated-group","terminated_process_groups",[103]),
            ("incomplete-stream","stdout_bytes",1)):
            reject(label,process_change(field,value))
        def dirty_stderr(v):
            v["stderr"]=b"NON_NATIVE_DIAGNOSTIC"
            for key in ("process","runner"):
                v[key]["stderr_bytes"]=len(v["stderr"])
                v[key]["stderr_sha256"]=C.identity(v["stderr"])["sha256"]
        reject("nonempty-stderr",dirty_stderr)
        reject("original-eleven-refusal-propagates",lambda v:v.update(core_refusal=True))
        reject("whole-installed-wheel-refusal-propagates",lambda v:v.update(wheel_refusal=True))
        reject("distribution-identity-mismatch",lambda v:v["installed"].update(distribution_root=str(repo/"foreign-installed")))
        reject("report-custody-identity",lambda v:v["report"]["reference_custody"].update(sha256="0"*64))
    return dict(schema="heptatorch.training-unified.reference-worker-custody-controls.v1",
        status="PASS_EXPLICIT_NON_NATIVE_REFERENCE_CUSTODY_ENVELOPE",
        complete_results=results,cases=len(results),
        complete_runner_source=C.identity(runner),complete_original_helper_source=C.identity(helper_raw),
        original_core_functions_unchanged=True,original_core_functions_executed=False,
        actual_Python_SOURCE=True,actual_Torch=False,actual_native=False,
        actual_process_started=False,actual_tensor_math=False,qualification_granted=False)


