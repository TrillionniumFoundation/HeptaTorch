#!/usr/bin/env python3
"""Replay both complete unchanged eight-case unactivated isolation programs from actual raw transports and Owners."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
_raw=(HERE/"common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest() != "9ac19b846549cf1aeee0e94d4fb37a2f37bc1c3bf2ed147b85c98e0dd90cec72":
    raise AssertionError("complete pure isolation common source")
_spec=importlib.util.spec_from_file_location("coexist_isolation_common",HERE/"common.py")
common=importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(HERE/"common.py"),"exec",dont_inherit=True,optimize=0),common.__dict__)
if (HERE/"common.py").read_bytes() != _raw:
    raise AssertionError("common changed during import")
need,identity=common.need,common.identity
ISOLATION=ROOT/"tests/unified_autograd_isolation_v1/run.py"
BRANCHING=ROOT/"tests/typed_backward_branching_v1"
ISO_SHA="e88ae70119673dafd05104bedd28f5459cd4028ed8e3903a1010bc4f40dc2d12"
BRANCH_SHA="1ecc722f74226bdddf1dc1c5933816aeee8b17edd1138ba8a3b1f5cc88f51c58"
SCENARIOS_SHA="0350ff3a08fdcff70af093e5c5391523df548b0625cd77282b104bdc8cad6db1"


class ReplaySession:
    def __init__(self, directory, binary):
        self.directory=directory
        self.binary=Path(binary).resolve(strict=True)
        self.transport=json.loads((directory/"transport/transport.json").read_bytes())
        self.calls=json.loads((directory/"calls.json").read_bytes())
        self.owners=json.loads((directory/"owners.json").read_bytes())
        self.events=json.loads((directory/"events.json").read_bytes())
        self.pid=self.transport["pid"]
        self.frames=0
        self.used=set()
        self.request_stream=(directory/"transport/requests.frames.bin").open("rb")
        self.response_stream=(directory/"transport/responses.frames.bin").open("rb")
        need(self.transport["exit_code"] == 0 and self.transport["responses_before_stdin_eof"] is True
             and self.transport["executable_sha256"] == identity(binary)["sha256"]
             and len(self.calls) == self.transport["frames"] == len(self.transport["rows"]),
             "complete actual old isolation child and every raw frame")
        self.owner_by_frame=[]
        labels=[row["label"] for row in self.calls]
        need(len(labels) == len(set(labels)), "exact unique old isolation call labels")
        for index,call in enumerate(self.calls,1):
            rows=[row for row in self.owners if row["label"] == call["label"] + "-committed-mode"]
            need(len(rows) == 1, "every actual frame retains one complete committed Owner")
            self.owner_by_frame.append(rows[0])
            physical=self.transport["rows"][index-1]
            need(physical["frame"] == index and physical["pid"] == self.pid
                 and physical["stdin_open"] is True, "actual response before stdin EOF")
        for row in self.owners:
            need(set(row) == {"label","sha256","bytes","pointer","file"}
                 and row["file"] == "owners/" + row["sha256"] + ".bin.gz"
                 and row["bytes"] > 0 and row["pointer"] > 0,
                 "full original Owner row, exact source-derived name and actual pointer")
            raw=gzip.decompress((directory/row["file"]).read_bytes())
            need(len(raw) == row["bytes"] and hashlib.sha256(raw).hexdigest() == row["sha256"],
                 "every complete retained original Owner independently decoded")
        present={path.relative_to(directory).as_posix() for path in (directory/"owners").iterdir()}
        need(present == {row["file"] for row in self.owners}, "no missing or unlisted old Owner file")
        self.finished=False

    @staticmethod
    def frame(stream,magic):
        header=stream.read(16)
        need(len(header) == 16, "entire original framing header")
        actual,count=struct.unpack("<8sQ",header)
        need(actual == magic and 32 <= count <= 1<<20, "unchanged old frame envelope")
        raw=stream.read(count)
        need(len(raw) == count, "entire original raw frame")
        return raw

    def exchange(self, request):
        need(not self.finished and self.frames < len(self.calls), "next actual original frame")
        actual=self.frame(self.request_stream,b"HTOWNR01")
        response=self.frame(self.response_stream,b"HTOWNS01")
        row=self.calls[self.frames]
        need(actual == request and hashlib.sha256(request).hexdigest() == row["request_sha256"]
             and hashlib.sha256(response).hexdigest() == row["response_sha256"]
             and self.transport["rows"][self.frames]["response_bytes"] == len(response),
             "every actual original request and complete response matches the unchanged numerical program")
        self.frames+=1
        return response

    def owner(self):
        need(not self.finished and self.frames > 0, "actual complete Owner after a recorded frame")
        row=self.owner_by_frame[self.frames-1]
        raw=gzip.decompress((self.directory/row["file"]).read_bytes())
        need(len(raw) == row["bytes"] and hashlib.sha256(raw).hexdigest() == row["sha256"],
             "all actual original Owner bytes and pointer retained")
        self.used.add(row["file"])
        return dict(pointer=row["pointer"],length=row["bytes"],bytes=raw,live=1)

    def finish(self):
        need(not self.finished and self.frames == len(self.calls)
             and self.request_stream.read() == self.response_stream.read() == b"",
             "entire old request/response streams consumed through both EOFs")
        self.request_stream.close()
        self.response_stream.close()
        need(self.used == {row["file"] for row in self.owners},
             "every distinct original Owner image is exercised by actual full numerical replay")
        self.finished=True


def original_modules():
    scenarios=common.load(BRANCHING/"scenarios.py","coexist_original_branching_scenarios",SCENARIOS_SHA)
    absent=object()
    previous=sys.modules.get("scenarios",absent)
    previous_path=list(sys.path)
    try:
        sys.modules["scenarios"]=scenarios
        B=common.load(BRANCHING/"run.py","coexist_original_isolation_branching",BRANCH_SHA)
    finally:
        if previous is absent:
            sys.modules.pop("scenarios",None)
        else:
            sys.modules["scenarios"]=previous
        sys.path[:]=previous_path
    need(B.S is scenarios and Path(B.S.__file__).resolve(strict=True) == BRANCHING/"scenarios.py"
         and identity(Path(B.S.__file__))["sha256"] == SCENARIOS_SHA,
         "the whole original import resolves its exact physical scenarios while restoring host import state")
    old=common.load(ISOLATION,"coexist_original_complete_isolation",ISO_SHA)
    old.B=B
    return old,B


def read_side(directory,binary,output):
    original_inventory=common.inventory(directory)
    report=json.loads((directory/"report.json").read_bytes())
    need(report["schema"] == "heptatorch.unified-autograd.session-isolation.v1"
         and report["status"] == "PASS_NATIVE_AUTOGRAD_SESSION_ISOLATION"
         and report["complete8"] is True and report["cases_executed"] == 8
         and report["exact_owner_refusals"] == 200 and report["committed_backwards"] == 16
         and report["modern_view_positive_controls"] == 8 and report["complete_reclamations"] == 16
         and report["neutral_no_binding_checks"] == 48 and report["neutral_allocation_prefix_checks"] == 24
         and report["successful_compound_selection_frames"] == 8
         and report["actual_native_executed"] is True and report["actual_torch_executed"] is False
         and report["family_control_byte_offset"] == 4088 and report["tested_family_opcodes"] == [217,218,220,221]
         and report["family_interoperation_supported"] is False
         and report["opcode168_positive_control_executed"] is False
         and report["full_pytorch_rewrite_complete"] is False
         and report["binary"] == dict(path=str(binary),**identity(binary)),
         "all complete old unactivated isolation predicates, original scoped meaning and actual current image")
    need(identity(ISOLATION)["sha256"] == ISO_SHA and identity(BRANCHING/"run.py")["sha256"] == BRANCH_SHA
         and identity(BRANCHING/"scenarios.py")["sha256"] == SCENARIOS_SHA,
         "whole unchanged original isolation and branching files")
    old,B=original_modules()
    original_class=type("Runner",(old.Isolation,B.Case),{})
    wire,observer,dependencies=B.dependencies(ROOT)
    need(dependencies == report["dependencies"], "whole original four transport/reader inputs")
    expected_producers={str(p):dict(path=str(p),**identity(p)) for p in
                        (ISOLATION,BRANCHING/"run.py",BRANCHING/"scenarios.py")}
    need(report["producer_files"] == expected_producers, "complete old physical producer identities")
    for p in (ISOLATION,BRANCHING/"run.py",BRANCHING/"scenarios.py"):
        saved=directory/"producer"/("isolation" if p == ISOLATION else "branching")/p.name
        need(saved.read_bytes() == p.read_bytes(), "every complete retained unchanged numerical producer")
    predicates=common.program.predicates
    census={name:predicates.assert_actual_module(module) for name,module in
            (("isolation",old),("branching",B),("scenarios",B.S),("wire",wire),
             ("transport",wire.transport),("observer",observer),("arena",observer.arena))}
    specifications=[(d,r,f) for d in (5,6) for r in (5,64) for f in old.FAMILIES]
    need(len(report["cases"]) == len(specifications) == 8, "all eight original full cases")
    output.mkdir(parents=True,exist_ok=False)
    rows=[]
    for spec,expected in zip(specifications,report["cases"]):
        name="dtype%d-rank%d-family%d"%spec
        need(expected["name"] == name, "original complete dtype/rank/family order")
        replay=ReplaySession(directory/name,binary)
        def session_factory(actual_binary,*,directory):
            need(Path(actual_binary).resolve(strict=True) == binary
                 and directory == output/name/"transport", "whole original constructor uses expected replay/image path")
            return replay
        pure_wire=types.SimpleNamespace(Payload=wire.Payload,packet=wire.packet,parse=wire.parse,Session=session_factory)
        current=original_class(*spec,pure_wire,observer,binary,output/name)
        actual=current.execute()
        need(actual == expected and replay.finished, "entire unchanged original isolation case result reproduced")
        for filename in ("calls.json","owners.json","events.json"):
            need(json.loads((output/name/filename).read_bytes()) ==
                 json.loads((directory/name/filename).read_bytes()),
                 "every retained original call, lifetime event and exact actual Owner record reproduced")
        rows.append(actual)
    need({name:predicates.assert_actual_module(module) for name,module in
          (("isolation",old),("branching",B),("scenarios",B.S),("wire",wire),
           ("transport",wire.transport),("observer",observer),("arena",observer.arena))} == census
         and common.inventory(directory) == original_inventory,
         "every original numerical CodeType and every retained byte unchanged")
    return dict(original_report=identity(directory/"report.json"),original_inventory=original_inventory,
        original_predicates=census,cases=rows,complete8=True,exact_owner_refusals=200,
        committed_backwards=16,complete_reclamations=16,
        all_raw_frames_and_owners_consumed=True,native_executed_by_reader=False,Torch_executed_by_reader=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("parent-build","candidate-build","short-callers","native","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "literal -I -S -B, original assertions enabled")
    parent,candidate,short,root=(p.resolve(strict=True) for p in
        (args.parent_build,args.candidate_build,args.short_callers,args.native))
    output=args.output.resolve()
    need(root != output and root not in output.parents and not output.exists(),
         "separate fresh pure old-isolation output")
    before=common.builds(parent,candidate,short)
    binaries=common.binaries(parent,candidate,short)
    original=common.inventory(root)
    output.mkdir(parents=True,exist_ok=False)
    sides={name:read_side(root/name,binaries[name],output/name) for name in ("parent","candidate")}
    need(common.builds(parent,candidate,short) == before and common.inventory(root) == original,
         "all production/companion receipts and old numerical archives unchanged through complete replay")
    result=dict(schema="heptatorch.typed-view-coexistence.original-isolation-readback.v1",
        status="PASS_BOTH_COMPLETE_UNCHANGED_OLD_ISOLATION8_POPULATIONS",
        complete_build=before,sides=sides,actual_native_children=16,exact_owner_refusals=400,
        committed_backwards=32,complete_reclamations=32,
        complete_numerical_programs_replayed=True,all_old_scope_and_error_expectations_preserved=True,
        native_executed_by_reader=False,Torch_executed_by_reader=False,
        original_unactivated_scope_only=True,runtime_qualified=False,public_qualification="HOLD")
    common.write_json(output/"report.json",result)
    print(common.canonical({key:result[key] for key in
        ("status","actual_native_children","exact_owner_refusals","committed_backwards",
         "complete_reclamations","runtime_qualified","public_qualification")}),flush=True)


if __name__ == "__main__":
    main()
