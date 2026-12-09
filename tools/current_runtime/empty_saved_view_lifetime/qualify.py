#!/usr/bin/env python3
"""Public Tensor lifecycle checks for empty views; no process-memory writes."""
import argparse
import importlib.util
import json
import lzma
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WITNESS_SOURCE = "e9b94818e0200c62c9a019ebaec692a8d909cf87d7fc140eb0aef5b6c45d3368"
FIXTURES_SOURCE = "c6d5083c7aa9d57dfd88ba088c3cc36bb1994a07cc02af1be0355c3df0281bf7"
WITNESS_REPORT = "43b626b2527b5879b315ba814e61b6df6a89a698a47a552508ee956536965ac8"

def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec)
    sys.modules[name]=result
    spec.loader.exec_module(result)
    return result

witness=module(HERE/"witness_replay.py","empty_saved_bound_witness")
witness.read(HERE/"witness_replay.py",WITNESS_SOURCE)
fixtures=witness.load(HERE/"fixtures.py","empty_saved_fixed_fixtures",FIXTURES_SOURCE)
need,read,dump,sha=witness.need,witness.read,witness.dump,witness.sha

def helpers():
    layout=witness.load(ROOT/"tools/current_runtime/opt_in_round_strided/qualify.py",
        "empty_saved_lifecycle_dependencies",
        "03261c8e2c44393ef7c294a237f6a6284ce6e23c3abddfd1a828ecd1b8303196")
    mods=layout.dependencies(ROOT)
    wire=witness.load(ROOT/"tests/integer_tensor_review/wire/protocol.py",
                      "empty_saved_lifecycle_wire",witness.WIRE)
    read(ROOT/"tests/integer_tensor_review/wire/owner_client.py",witness.CLIENT)
    sys.path.insert(0,str(ROOT/"tests"))
    import half_logical.native as memory
    read(Path(memory.__file__),"9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f")
    return dict(wire=wire,prod=mods["prod"],count=mods["count"],life=mods["life"],
                old=mods["round"],Memory=memory.Memory,
                modules=[layout,wire,memory,*mods.values(),witness,fixtures])

class Owners:
    def __init__(self,output):
        self.output=output
        self.directory=output/"owners"
        self.directory.mkdir()
        self.records={}
    def save(self,value):
        raw=value["bytes"];digest=sha(raw)
        path=self.directory/(digest+".owner.xz")
        if digest not in self.records:
            packed=lzma.compress(raw,preset=0)
            with path.open("xb") as f:f.write(packed)
            self.records[digest]=dict(path=str(path.relative_to(self.output)),
                bytes=len(raw),sha256=digest,compressed_bytes=len(packed),compressed_sha256=sha(packed))
        return dict(self.records[digest],pointer=value["pointer"],length=value["length"],live=value["live"])

def capture_session_class(wire):
    class Capture(wire.Session):
        def __init__(self,executable,directory,owners):
            super().__init__(executable,directory=directory)
            self.owners=owners
            self.events=[]
            self.phase="initialization"
            self.event_file=(directory/"owner-events.jsonl").open("x")
            self.finished=False
        def exchange(self,body):
            before=self.owner()
            response=super().exchange(body)
            after=self.owner()
            row=dict(frame=self.frames,pid=self.pid,phase=self.phase,
                request_bytes=len(body),request_sha256=sha(body),
                response_bytes=len(response),response_sha256=sha(response),
                before=self.owners.save(before),after=self.owners.save(after))
            self.events.append(row)
            self.event_file.write(json.dumps(row,sort_keys=True)+"\n")
            self.event_file.flush()
            return response
        def finish(self):
            if self.finished:return
            super().finish()
            self.event_file.close()
            need(self.input is self.output is self.stderr is None and self.exit_code==0,
                 "actual native transport closed after both EOF assertions")
            raw=read(self.directory/"owner-events.jsonl")
            dump(self.directory/"native-terminal.json",dict(
                pid=self.pid,exit_code=self.exit_code,frames=self.frames,
                stdin_closed=True,stdout_EOF_observed_by_frozen_finish=True,
                stderr_EOF_observed_by_frozen_finish=True,
                frozen_finish_source_sha256=witness.CLIENT,
                executable_sha256=self.binary_sha256,
                owner_events_bytes=len(raw),owner_events_sha256=sha(raw)))
            self.finished=True
    return Capture

def phase(session,value):
    session.phase=value

def release(session,*handles):
    for handle in handles:
        session.run([(41,handle)])

def create(ctx,session,shape,raw,requires=0):
    return ctx["prod"].create(ctx["wire"],session,0,shape,raw,requires)

def metadata(ctx,session,handle):
    return ctx["prod"].meta(ctx["wire"],session,handle)

def view(ctx,session,root,spec):
    return session.run([ctx["old"].view_packet(ctx["wire"],root,
                       spec["shape"],spec["strides"],spec["offset"])])[0]["value"]

def read_empty(ctx,session,handle):
    row=session.run([(98,handle,0,0)])[0]
    need(row["value"]==0 and row["payload"]==b"","zero-span public logical read has no data bytes")

def check_view(ctx,session,handle,spec,root_meta,version=0):
    meta=metadata(ctx,session,handle)
    need(meta["rank"]==len(spec["shape"]) and meta["numel"]==0
         and tuple(meta["shape"][:meta["rank"]])==tuple(spec["shape"])
         and tuple(meta["strides"][:meta["rank"]])==tuple(spec["strides"])
         and meta["storage_offset"]==spec["offset"]*4
         and meta["storage_bytes"]==16 and meta["requires_grad"]==1
         and meta["storage_id"]==root_meta["storage_id"]
         and meta["version_id"]==root_meta["version_id"]
         and meta["version"]==version,"complete public empty-view geometry/Storage/Version")
    read_empty(ctx,session,handle)
    return meta

def check_root_gradient(ctx,session,root):
    result=session.run([(11,root)])[0]
    need(result["value"]==4 and result["payload"]==bytes(16),
         "empty view contributes the exact four positive-zero F32 root gradients")
    return result["payload"].hex()

def check_retained(ctx,session,view_handle,spec):
    records=session.run([(91,view_handle),(59,view_handle)])
    handle=records[0]["value"]
    need(handle!=0 and records[1]["value"]==1,"retained empty gradient is an owned public Tensor")
    meta=metadata(ctx,session,handle)
    need(meta["rank"]==len(spec["shape"]) and meta["numel"]==0
         and tuple(meta["shape"][:meta["rank"]])==tuple(spec["shape"])
         and meta["storage_bytes"]==0 and meta["storage_offset"]==0
         and meta["version"]==0 and meta["requires_grad"]==0,
         "complete retained empty gradient metadata")
    read_empty(ctx,session,handle)
    release(session,handle)
    return dict(shape=list(spec["shape"]),strides=meta["strides"][:meta["rank"]],
                storage_bytes=0,logical_hex="")

def terminal(ctx,session,baseline,stale):
    phase(session,"stale-public-handle-controls")
    for command in ((13,stale),(93,stale),(3,65541,stale,fixtures.ALPHA),(29,stale,0)):
        session.error([command],1)
    phase(session,"terminal-public-audit")
    need(session.run([(53,)])[0]["value"]==1,"final public owner audit")
    counts=ctx["life"].counts(session.owner(),ctx["Memory"])
    need(counts==baseline,"every object kind and descriptor count returns to the original baseline")
    session.finish()
    return counts

def run_case(spec,session,ctx):
    phase(session,"initialize-public-owner")
    baseline=ctx["count"].initialize(ctx["prod"],ctx["wire"],session,ctx["Memory"],ctx["life"])
    phase(session,"create-root")
    root=create(ctx,session,(4,),fixtures.ROOT_RAW,1)
    root_meta=metadata(ctx,session,root)
    need(ctx["prod"].physical(session,ctx["Memory"],root,root_meta)[0]==fixtures.ROOT_RAW,
         "initial live root Storage bytes")
    result=dict(name=spec["name"],family=spec["family"],source_sha256=witness.SOURCE,
                native_sha256=witness.IMAGE,backward_successes=0,saved_version_refusals=0,
                nonempty_bounds_refusals=0,stale_handle_refusals=4,rounds=[])
    if spec["family"]=="nonempty_bounds":
        phase(session,"nonempty-view-bounds")
        request=ctx["old"].view_packet(ctx["wire"],root,spec["shape"],spec["strides"],spec["offset"])
        if spec["accepted"]:
            token=session.run([request])[0]["value"]
            meta=metadata(ctx,session,token)
            actual=session.run([(98,token,0,1)])[0]
            need(meta["numel"]==1 and meta["storage_offset"]==12
                 and actual["value"]==1 and actual["payload"]==struct.pack("<f",2.0),
                 "last legal nonempty storage element remains admitted")
            result["accepted_logical_hex"]=actual["payload"].hex()
            release(session,token)
            stale=token
        else:
            session.error([request],spec["expected_status"])
            need(metadata(ctx,session,root)==root_meta
                 and ctx["prod"].physical(session,ctx["Memory"],root,root_meta)[0]==fixtures.ROOT_RAW,
                 "nonempty rejected bounds leave complete original root intact")
            result["nonempty_bounds_refusals"]=1
            stale=root
        release(session,root)
        result["terminal_counts"]=terminal(ctx,session,baseline,stale)
        return result

    phase(session,"create-empty-view")
    token=view(ctx,session,root,spec)
    view_meta=check_view(ctx,session,token,spec,root_meta)
    phase(session,"public-retain-gradient")
    if spec["retain"]:
        need(session.run([(93,token)])[0]["value"]==1,"retain_grad setter succeeds")
    need(session.run([(94,token)])[0]["value"]==int(spec["retain"]),
         "public retain flag agrees with the requested state")
    need(session.run([(59,token)])[0]["value"]==0,
         "no gradient is materialized before the first backward")
    phase(session,"create-differentiable-output")
    target=token
    if spec["operation"]!="view":
        target=session.run([fixtures.activation_command(spec["operation"],token)])[0]["value"]
        output_meta=metadata(ctx,session,target)
        need(output_meta["numel"]==output_meta["storage_bytes"]==output_meta["storage_offset"]==0
             and output_meta["requires_grad"]==1 and output_meta["version"]==0
             and tuple(output_meta["shape"][:output_meta["rank"]])==tuple(spec["shape"])
             and output_meta["storage_id"]!=root_meta["storage_id"]
             and output_meta["version_id"]!=root_meta["version_id"],"fresh differentiable empty activation")
        read_empty(ctx,session,target)
    alias=None
    if spec["family"]=="saved_version" and spec["root_first"]:
        phase(session,"create-public-mutation-alias")
        alias=session.run([ctx["old"].view_packet(ctx["wire"],root,(4,),(1,),0)])[0]["value"]
    if spec["root_first"]:
        phase(session,"release-public-root-before-backward")
        release(session,root)
        check_view(ctx,session,token,spec,root_meta)
    phase(session,"create-empty-seed")
    seed=create(ctx,session,spec["shape"],b"",0)
    seed_meta=metadata(ctx,session,seed)

    def successful_backward(number):
        phase(session,"backward-success-"+str(number))
        need(session.run([(29,target,seed)])[0]["value"]==1,"public backward succeeds")
        row=dict(round=number,root_gradient_hex=None,retained_gradient=None)
        if not spec["root_first"]:
            row["root_gradient_hex"]=check_root_gradient(ctx,session,root)
            need(metadata(ctx,session,root)==root_meta
                 and ctx["prod"].physical(session,ctx["Memory"],root,root_meta)[0]==fixtures.ROOT_RAW,
                 "backward leaves input Storage and Version unchanged")
        if spec["retain"]:
            row["retained_gradient"]=check_retained(ctx,session,token,spec)
        need(check_view(ctx,session,token,spec,root_meta)==view_meta,
             "empty view still valid after backward and temporary gradient release")
        need(metadata(ctx,session,seed)==seed_meta,"public seed remains independently owned and unchanged")
        result["rounds"].append(row)
        result["backward_successes"]+=1

    if spec["family"]=="positive":
        for number in range(1,4):successful_backward(number)
    else:
        if spec["timing"]=="after_first":successful_backward(1)
        mutation_target=alias if spec["root_first"] else root
        phase(session,"public-inplace-add-increments-shared-Version")
        session.run([(95,mutation_target,0x3f800000)])
        changed=metadata(ctx,session,mutation_target)
        need(changed["version"]==1 and changed["storage_id"]==root_meta["storage_id"]
             and changed["version_id"]==root_meta["version_id"]
             and ctx["prod"].physical(session,ctx["Memory"],mutation_target,changed)[0]
                 ==fixtures.ROOT_AFTER_ADD_ONE,"actual public mutation changes data and the shared Version")
        check_view(ctx,session,token,spec,root_meta,version=1)
        for number in (1,2):
            phase(session,"saved-version-refusal-"+str(number))
            session.error([(29,target,seed)],6)
            result["saved_version_refusals"]+=1
        result["mutated_root_hex"]=fixtures.ROOT_AFTER_ADD_ONE.hex()
        result["shared_version"]=1
    phase(session,"release-output-view-seed-and-public-aliases")
    release(session,seed)
    if target!=token:release(session,target)
    release(session,token)
    if alias is not None:release(session,alias)
    if not spec["root_first"]:release(session,root)
    result["terminal_counts"]=terminal(ctx,session,baseline,token)
    return result

def bind_sources(ctx,output):
    found=witness.source_inventory([*ctx["modules"],*list(sys.modules.values())])
    for path in (Path(__file__).resolve(),HERE/"fixtures.py",HERE/"witness_replay.py",
                 HERE/"project.py",HERE/"source-contract.json",HERE/"source-review.json",HERE/"saved_live.hepta"):
        found[path]=read(path)
    directory=output/"source-inputs";directory.mkdir()
    rows={}
    for path,raw in found.items():
        target=directory/(sha(raw)+".bin")
        if not target.exists():target.write_bytes(raw);target.chmod(0o400)
        rows[str(path)]=dict(bytes=len(raw),sha256=sha(raw),snapshot=str(target.relative_to(output)))
    dump(output/"source-input-manifest.json",rows)
    return found,rows

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--build",required=True,type=Path)
    p.add_argument("--witness-report",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    a=p.parse_args()
    need(__debug__ and not sys.flags.optimize,"all public protocol and owner predicates enabled")
    a.build=a.build.absolute();a.output=a.output.absolute()
    a.output.mkdir(parents=True,exist_ok=False)
    active=None;completed=[]
    try:
        gate=json.loads(read(a.witness_report,WITNESS_REPORT))
        need(gate["status"]=="PASS_ORIGINAL_EIGHT_EMPTY_VIEW_LIFETIME_WITNESSES"
             and gate["cases"]==8 and gate["frames"]==100
             and gate["source_sha256"]==witness.SOURCE and gate["native_sha256"]==witness.IMAGE
             and gate["output_release_success_required"] is True,"completed unchanged original eight witnesses")
        read(a.build/"runtime.hepta",witness.SOURCE)
        read(a.build/"heptatorch",witness.IMAGE)
        ctx=helpers();watched,source_rows=bind_sources(ctx,a.output)
        plan=fixtures.cases();dump(a.output/"cases.json",plan)
        owners=Owners(a.output)
        Capture=capture_session_class(ctx["wire"])
        output=(a.output/"case-results.jsonl").open("x")
        process_rows=[]
        for index,spec in enumerate(plan):
            dump(a.output/"current-case.json",dict(index=index,case=spec))
            directory=a.output/"native"/str(index).zfill(4)
            active=Capture(a.build/"heptatorch",directory,owners)
            try:row=run_case(spec,active,ctx)
            finally:
                if active.poll() is None:active.finish()
            receipt=json.loads(read(directory/"transport.json"))
            terminal_row=json.loads(read(directory/"native-terminal.json"))
            row["index"]=index;row["native_directory"]=str(directory.relative_to(a.output))
            row["pid"]=receipt["pid"];row["frames"]=receipt["frames"]
            output.write(json.dumps(row,sort_keys=True)+"\n");output.flush()
            completed.append(row)
            process_rows.append(dict(path=row["native_directory"],pid=row["pid"],frames=row["frames"],
                transport_sha256=sha(read(directory/"transport.json")),
                requests_sha256=sha(read(directory/"requests.frames.bin")),
                responses_sha256=sha(read(directory/"responses.frames.bin")),
                terminal_sha256=sha(read(directory/"native-terminal.json")),
                owner_events_sha256=terminal_row["owner_events_sha256"]))
            active=None
            if index%16==0:print(json.dumps(dict(stage="public-lifecycle",completed=index+1,total=188)),flush=True)
        output.close()
        expected=fixtures.EXPECTED
        observed=dict(cases=len(completed),
            positive_cases=sum(r["family"]=="positive" for r in completed),
            version_cases=sum(r["family"]=="saved_version" for r in completed),
            bounds_cases=sum(r["family"]=="nonempty_bounds" for r in completed))
        for key in ("backward_successes","saved_version_refusals","nonempty_bounds_refusals","stale_handle_refusals"):
            observed[key]=sum(r[key] for r in completed)
        need(observed==expected and len({r["pid"] for r in process_rows})==188,
             "every fixed case, backward/refusal count, and distinct actual native child")
        for path,raw in watched.items():need(read(path)==raw,"qualification source changed")
        read(a.build/"runtime.hepta",witness.SOURCE);read(a.build/"heptatorch",witness.IMAGE)
        dump(a.output/"owner-manifest.json",dict(schema="heptatorch.empty-view-owner-captures.v1",
             files=owners.records,raw_bytes=sum(r["bytes"] for r in owners.records.values()),
             compressed_bytes=sum(r["compressed_bytes"] for r in owners.records.values())))
        dump(a.output/"native-processes.json",process_rows)
        result=dict(schema="heptatorch.empty-saved-view-public-lifecycle.v1",
            status="PASS_PUBLIC_LIFECYCLE_NATIVE_PREDICATES",source_sha256=witness.SOURCE,
            native_sha256=witness.IMAGE,counts=observed,native_processes=188,
            frames=sum(r["frames"] for r in completed),owner_snapshots=len(owners.records),
            owner_raw_bytes=sum(r["bytes"] for r in owners.records.values()),
            owner_compressed_bytes=sum(r["compressed_bytes"] for r in owners.records.values()),
            cases_sha256=sha(read(a.output/"cases.json")),
            case_results_sha256=sha(read(a.output/"case-results.jsonl")),
            native_processes_sha256=sha(read(a.output/"native-processes.json")),
            owner_manifest_sha256=sha(read(a.output/"owner-manifest.json")),
            source_inputs=source_rows,all_source_inputs_unchanged=True,
            original_eight_witness_report_sha256=WITNESS_REPORT,
            public_tensor_commands_only=True,process_memory_writes=False,
            owner_observation="unchanged bounded own-child snapshots after public requests",
            native_executed=True,torch_executed=False,
            reference_comparison_completed=False,physical_replay_completed=False,
            original_failed_runs_modified=False,full_pytorch_rewrite_complete=False)
        dump(a.output/"report.json",result)
        print(json.dumps(dict(status=result["status"],counts=observed,frames=result["frames"],
            report_sha256=sha(read(a.output/"report.json"))),sort_keys=True),flush=True)
        return 0
    except BaseException as error:
        dump(a.output/"failure.json",dict(status="FAIL",completed_cases=len(completed),
            current_case=json.loads(read(a.output/"current-case.json")) if (a.output/"current-case.json").exists() else None,
            phase=getattr(active,"phase",None),exception=type(error).__name__,message=str(error),
            traceback=traceback.format_exc(),source_sha256=witness.SOURCE,native_sha256=witness.IMAGE,
            original_failed_runs_modified=False))
        raise

if __name__=="__main__":
    raise SystemExit(main())
