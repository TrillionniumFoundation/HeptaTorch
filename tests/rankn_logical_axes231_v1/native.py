#!/usr/bin/env python3
"""Finite native opcode231 gate; actual reference, exact source and full Owner custody."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(path,name):
    spec = importlib.util.spec_from_file_location(name,path)
    loaded = importlib.util.module_from_spec(spec)
    sys.modules[name] = loaded
    spec.loader.exec_module(loaded)
    return loaded


compat = module(HERE/"compat230.py","axis231_unchanged230")
base = compat.native_module()
need,sha,identity,words = base.need,base.sha,base.identity,base.words
input_witness,grad_snapshot,Run,PINS = base.input_witness,base.grad_snapshot,base.Run,base.PINS
inputs = module(HERE/"cases.py","axis231_inputs")
bind_build = base.bind_build


def axis_command(wire,reduction,handle):
    dims = reduction["dim"]
    count = inputs.MASK if dims is None else len(dims)
    offset = 0 if not dims else wire.Payload(inputs.axis_payload(dims))
    return (231,1,reduction["action"],handle,count,offset,int(reduction["keepdim"]),0)


def bind_reference(directory):
    report_raw = (directory/"report.json").read_bytes()
    report = json.loads(report_raw)
    packed = (directory/"observations.jsonl.gz").read_bytes()
    raw = gzip.decompress(packed)
    need(report["schema"] == "heptatorch.rankn-logical231.reference.v1"
         and report["status"] == "PASS_PINNED_TORCH_REFERENCE"
         and identity(packed) == report["observations_archive"] and identity(raw) == report["observations"],
         "complete actual reference observations")
    need(report["torch_version"] == "2.15.0+cpu"
         and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and report["complete_installed_members_unchanged"] and report["installed_members"] == 12567,
         "actual fixed official Torch and all installed members")
    need((directory/"installed-before.json").read_bytes() == (directory/"installed-after.json").read_bytes(),
         "retained immutable-member census unchanged")
    capture_raw = (directory/"capture-process.json").read_bytes()
    capture = json.loads(capture_raw)
    stdout, stderr = (directory/"capture.stdout").read_bytes(), (directory/"capture.stderr").read_bytes()
    need(capture["started"] and capture["exit_code"] == 0 and not capture["timed_out"]
         and capture["stdout_EOF"] and capture["stderr_EOF"] and stderr == b""
         and capture["stdout"] == identity(stdout) and capture["stderr"] == identity(stderr)
         and json.loads(stdout.splitlines()[-1]) == report, "actual reference child clean complete capture")
    need(capture["producer"] == identity((HERE/"reference.py").read_bytes()), "exact actual reference producer")
    for path, pin in report["inputs"].items():
        need(identity(Path(path).read_bytes()) == {key:pin[key] for key in ("bytes", "sha256")},
             "unchanged reference input "+path)
    rows = [json.loads(line) for line in raw.splitlines()]
    expected = inputs.cases()
    need([row["input"] for row in rows] == expected and len(rows) == report["cases"] == 285
         and inputs.digest(expected) == report["cases_sha256"], "complete finite physical recipe population")
    grad_raw = (directory/"grad-observations.json").read_bytes()
    grad_rows = json.loads(grad_raw)
    need(identity(grad_raw)==report["grad_observations"]
         and [row["input"] for row in grad_rows]==inputs.grad_input_cases()
         and len(grad_rows)==report["grad_input_cases"]==5
         and inputs.digest(inputs.grad_input_cases())==report["grad_cases_sha256"],"complete grad-input reference")
    for row in rows:
        configurations = [{key:reduction[key] for key in ("action","name","form","dim","keepdim")}
                          for reduction in row["reductions"]]
        need(configurations==inputs.reductions(row["input"]),"complete exact axis-call population")
    refused_raw = (directory/"refused-observations.json").read_bytes()
    refused = json.loads(refused_raw)
    need(identity(refused_raw)==report["refused_observations"]
         and [row["input"] for row in refused]==inputs.invalid_axes()
         and len(refused)==report["refused_cases"],"actual normalized-axis refusals")
    calls = sum(len(row["reductions"]) for row in rows)
    grad_calls = sum(len(target["reductions"]) for row in grad_rows for target in row["targets"])
    need(calls==report["native_reduction_population"] and report["reduction_calls"]==2*calls
         and grad_calls==report["grad_input_reduction_calls"],"complete observed reduction denominator")
    for row in grad_rows:
        need([target["target"] for target in row["targets"]]==["leaf","view"],"both grad targets")
        for target in row["targets"]:
            need([{key:reduction[key] for key in ("action","name","form","dim","keepdim")}
                  for reduction in target["reductions"]]==inputs.reductions(row["input"]),
                 "complete grad-input dimension population")
    return rows, dict(report_sha256=sha(report_raw), observations_sha256=sha(raw),
        reduction_calls=calls,grad_reduction_calls=grad_calls,refused_cases=len(refused),
        refused_observations_sha256=sha(refused_raw),
        grad_observations_sha256=sha(grad_raw), grad_input_cases=5,
        process_sha256=sha(capture_raw), cases=len(rows), cases_sha256=inputs.digest(expected))

def numerical_case(run, reference):
    row, wire = reference["input"], run.wire
    label = row["id"]
    selected = True
    created = run.call([run.create(row), (147,1,2,wire.reference(1)), (147,1,3,wire.reference(1))],
                       label=label+"-create")
    create_frame = run.session.frames
    handle = created[0]["value"]
    source_q = run.metadata(created[1], created[2], handle, reference["source"], label+"-input")
    before = run.owner(label+"-before", selected)
    memory = run.observe.Memory(before["bytes"])
    witness = input_witness(memory, handle)
    source = memory.tensor(handle)
    need(source["dtype"] == row["dtype"] and source["physical_hex"] == row["physical_hex"],
         (label, "original complete native physical input"))
    commands = []
    for reduction in reference["reductions"]:
        ordinal = len(commands)+1
        commands += [axis_command(wire,reduction,handle), (147,1,2,wire.reference(ordinal)),
                     (147,1,3,wire.reference(ordinal))]
    commands += [(147,1,2,handle), (147,1,3,handle)]
    returned = run.call(commands, label=label+"-reductions")
    reduce_frame = run.session.frames
    handles, outputs = [], []
    for i, reduction in enumerate(reference["reductions"]):
        value, query, read = returned[3*i:3*i+3]
        need(value["opcode"] == 231 and not value["payload"], "logical231 result schema")
        q = run.metadata(query, read, value["value"], reduction["result"], label+"-"+reduction["name"])
        handles.append(value["value"])
        outputs.append(dict(handle=value["value"], storage=q[6], version=q[7], action=reduction["action"],
                            dtype=q[1], logical_hex=read["payload"].hex()))
    need(run.metadata(returned[-2], returned[-1], handle, reference["source"], label+"-after") == source_q,
         "all input query fields unchanged")
    after = run.owner(label+"-after", selected)
    memory = run.observe.Memory(after["bytes"])
    need(input_witness(memory, handle) == witness, "every input-owned byte unchanged")
    for output, reduction in zip(outputs, reference["reductions"]):
        actual = memory.tensor(output["handle"])
        for field in ("dtype","shape","strides","offset","numel","width","logical_hex","storage_bytes","version","requires_grad","is_view"):
            need(actual[field] == reduction["result"][field], (label, "physical result", field))
    for field, original in (("handle",handle),("storage",source_q[6]),("version",source_q[7])):
        values = [output[field] for output in outputs]
        need(len(set(values)) == len(reference["reductions"]) and original not in values, (label, "independent result "+field))
    run.call([(147,1,5,handle)], label=label+"-release-input")
    release_input_frame = run.session.frames
    survivors = run.call([command for h in handles for command in ((147,1,2,h),(147,1,3,h))],
                         label=label+"-results-survive")
    survive_frame = run.session.frames
    for i, (h,reduction) in enumerate(zip(handles, reference["reductions"])):
        run.metadata(survivors[i*2], survivors[i*2+1], h, reduction["result"], label+"-surviving")
    released = run.call([(147,1,5,h) for h in handles], label=label+"-release-results")
    need(all(value["value"] == 1 and not value["payload"] for value in released), "release every result")
    final = run.owner(label+"-released", selected)
    last = run.observe.Memory(final["bytes"])
    need(last.live_tensor_count() == 0 and not last.geometry_holds(), "all Tensor and geometry owners reclaimed")
    result = dict(id=label, status="PASS", batch=run.path.name, input_handle=handle, outputs=outputs,
        create_frame=create_frame, reduce_frame=reduce_frame, release_input_frame=release_input_frame,
        survive_frame=survive_frame, release_frame=run.session.frames,
        input_regions_before_sha256=inputs.digest(witness),
        input_regions_after_sha256=inputs.digest(input_witness(memory,handle)),
        structural_owner_archive=selected)
    if selected:
        result.update(before_owner_sha256=sha(before["bytes"]), after_owner_sha256=sha(after["bytes"]),
                      released_owner_sha256=sha(final["bytes"]))
        run.structural.append(result)
    return result


def grad_input_case(run,reference):
    row,wire = reference["input"],run.wire
    label = row["id"]
    if row["constructor"]=="legacy-f32":
        raw = bytes.fromhex(row["physical_hex"])
        leaf = run.call([wire.tensor(row["shape"],struct.unpack("<6f",raw),requires=1)],
                        label=label+"-leaf")[0]["value"]
        shape,strides = row["view_shape"],row["view_strides"]
        geometry = struct.pack("<10Q",len(shape),*shape,*([0]*(4-len(shape))),
                               *strides,*([0]*(4-len(strides))),row["offset"])
        view = run.call([(111,leaf,wire.Payload(geometry),len(geometry))],
                        label=label+"-view")[0]["value"]
        release_view = (147,1,5,view)
        release_leaf = (147,1,5,leaf)
    else:
        leaf = run.call([run.create(row)],label=label+"-leaf")[0]["value"]
        run.call([(202,1,1,leaf)],label=label+"-requires-grad")
        vr = dict(row,shape=row["view_shape"],strides=row["view_strides"])
        geometry = inputs.geometry(vr)
        view = run.call([(211,1,1,leaf,wire.Payload(geometry),len(geometry),0,0)],
                        label=label+"-view")[0]["value"]
        release_view = (211,1,4,view)
        release_leaf = (211,1,4,leaf)
    before_state = run.owner(label+"-before",True)
    before = run.observe.Memory(before_state["bytes"])
    need(grad_snapshot(before,leaf)==reference["source"]
         and grad_snapshot(before,view)==reference["view"],"actual grad leaf and view metadata/value")
    witnesses = [input_witness(before,h) for h in (leaf,view)]
    leaf_node = before.node(before.row(1,leaf)[6])
    view_node = before.node(before.row(1,view)[6])
    need(leaf_node[27:29]==view_node[27:29] and leaf_node[4] and view_node[4]
         and leaf_node[45]==0 and view_node[51],"shared grad leaf/view data and initially unbound gradient")
    commands = []
    expected = []
    for handle,target in zip((leaf,view),reference["targets"]):
        for reduction in target["reductions"]:
            ordinal = len(commands)+1
            commands += [axis_command(wire,reduction,handle),(147,1,2,wire.reference(ordinal)),
                         (147,1,3,wire.reference(ordinal))]
            expected.append(reduction)
    returned = run.call(commands,label=label+"-reduce-grad-inputs")
    reduce_frame = run.session.frames
    handles = []
    after_state = run.owner(label+"-after",True)
    after = run.observe.Memory(after_state["bytes"])
    need(witnesses==[input_witness(after,h) for h in (leaf,view)],"every original leaf/view/Version/Storage byte unchanged")
    for i,reduction in enumerate(expected):
        value,query,read = returned[i*3:i*3+3]
        q = run.metadata(query,read,value["value"],reduction["result"],label+"-nondifferentiable-tensor")
        need(q[6]!=leaf_node[27] and q[7]!=leaf_node[28],"grad result owns independent Storage/Version")
        actual = after.tensor(value["value"])
        need(not actual["requires_grad"] and not actual["is_view"] and actual["dtype"] in (1,2),
             "fresh tensor contains no graph or view edge")
        handles.append(value["value"])
    need(len(set(handles))==len(expected),"all distinct fresh grad-input reduction outputs")
    need(len({after.tensor(h)["storage"] for h in handles})==len(handles)
         and len({after.tensor(h)["version_handle"] for h in handles})==len(handles),
         "every grad-input output has distinct Storage and Version")
    run.call([(147,1,5,h) for h in handles]+[release_view,release_leaf],label=label+"-cleanup")
    final = run.observe.Memory(run.owner(label+"-released",True)["bytes"])
    need(final.live_tensor_count()==0 and not final.geometry_holds(),"grad-input cleanup")
    run.structural.append(dict(id=label,status="PASS",source=leaf,view=view,outputs=handles,
        reduce_frame=reduce_frame,before_owner_sha256=sha(before_state["bytes"]),
        after_owner_sha256=sha(after_state["bytes"]),actual_torch_reference=True))




def alias_lifetime(run,reference):
    wire,row = run.wire,reference["input"]
    label = "axis-alias-"+row["id"]
    source = run.call([run.create(row)],label=label+"-source")[0]["value"]
    alias = run.call([run.alias(source,inputs.alias_recipe(row))],label=label+"-alias")[0]["value"]
    run.call([(147,1,5,source)],label=label+"-release-base")
    before_state = run.owner(label+"-before",True)
    before = run.observe.Memory(before_state["bytes"])
    witness = input_witness(before,alias)
    selected = [r for r in reference["reductions"] if r["form"]=="int" and r["dim"]==[-1]]
    need(len(selected)==5,"all three operations with both supported keepdim modes")
    commands = []
    for reduction in selected:
        ordinal = len(commands)+1
        commands += [axis_command(wire,reduction,alias),(147,1,2,wire.reference(ordinal)),
                     (147,1,3,wire.reference(ordinal))]
    returned = run.call(commands,label=label+"-reduce")
    reduce_frame = run.session.frames
    after_state = run.owner(label+"-after",True)
    after = run.observe.Memory(after_state["bytes"])
    need(input_witness(after,alias)==witness,"retained alias input unchanged")
    handles = []
    for index,reduction in enumerate(selected):
        value,query,read = returned[3*index:3*index+3]
        q = run.metadata(query,read,value["value"],reduction["alias_result"],label+"-result")
        source_info = before.tensor(alias)
        need(q[6]!=source_info["storage"] and q[7]!=source_info["version_handle"],"alias result owns independent Storage/Version")
        handles.append(value["value"])
    need(len({after.tensor(h)["storage"] for h in handles})==len(handles)
         and len({after.tensor(h)["version_handle"] for h in handles})==len(handles),
         "distinct alias-result Storage and Version")
    run.call([(147,1,5,alias)],label=label+"-release-alias")
    retained = run.call([c for h in handles for c in ((147,1,2,h),(147,1,3,h))],
                        label=label+"-surviving-results",readonly=True)
    survive_frame = run.session.frames
    for index,reduction in enumerate(selected):
        run.metadata(retained[2*index],retained[2*index+1],handles[index],
                     reduction["alias_result"],label+"-survived")
    run.call([(147,1,5,h) for h in handles],label=label+"-cleanup")
    released_state = run.owner(label+"-released",True)
    released = run.observe.Memory(released_state["bytes"])
    need(released.live_tensor_count()==0 and not released.geometry_holds(),"alias/results reclaimed")
    run.structural.append(dict(id=label,reference_id=row["id"],kind="alias",alias=alias,outputs=handles,
        reduce_frame=reduce_frame,survive_frame=survive_frame,release_frame=run.session.frames,
        before_owner_sha256=sha(before_state["bytes"]),after_owner_sha256=sha(after_state["bytes"]),
        released_owner_sha256=sha(released_state["bytes"])))


def refusal_cases(run,sample):
    wire = run.wire
    source = run.call([run.create(sample["input"])],label="axis-refusal-source")[0]["value"]
    q = words(run.call([(147,1,2,source)],label="axis-refusal-query")[0]["payload"])
    valid = dict(action=1,name="any",dim=None,form="none",keepdim=False)
    for version in (0,2,inputs.MASK):
        run.call([(231,version,1,source,inputs.MASK,0,0,0)],label=f"axis-version-{version}",error=7)
    for action in (0,4,inputs.MASK):
        run.call([(231,1,action,source,inputs.MASK,0,0,0)],label=f"axis-action-{action}",error=7)
    for keep in (2,inputs.MASK):
        run.call([(231,1,1,source,inputs.MASK,0,keep,0)],label=f"axis-invalid-keep-{keep}",error=7)
    run.call([(231,1,3,source,inputs.MASK,0,1,0)],label="count-has-no-keepdim",error=7)
    for value in (1,inputs.MASK):
        run.call([(231,1,1,source,inputs.MASK,0,0,value)],label=f"axis-reserved-{value}",error=7)
    for count in (65,inputs.MASK-1):
        run.call([(231,1,1,source,count,0,0,0)],label=f"axis-count-{count}",error=2)
    for count in (0,inputs.MASK):
        run.call([(231,1,1,source,count,8,0,0)],label=f"axis-absent-payload-{count}",error=7)
    for offset in (0,8,95,97,inputs.MASK-7):
        run.call([(231,1,1,source,1,offset,0,0)],label=f"axis-span-{offset}",error=7)
    run.call([(231,1,1,source,2,wire.Payload(struct.pack("<q",0)),0,0)],
             label="axis-truncated-dimension-payload",error=7)
    for action in inputs.ACTIONS:
        for index,handle in enumerate((0,inputs.MASK,q[6],q[7],q[12],wire.reference(1))):
            run.call([axis_command(wire,dict(valid,action=action),handle)],
                     label=f"axis-private-invalid-{action}-{index}",error=1)
    for label,command,error in (
        ("version-before-handle",(231,0,1,0,inputs.MASK,0,0,0),7),
        ("keep-before-handle",(231,1,3,0,inputs.MASK,0,1,0),7),
        ("count-before-handle",(231,1,1,0,65,0,0,0),2),
        ("handle-before-axes",(231,1,1,0,1,wire.Payload(struct.pack("<q",64)),0,0),1)):
        run.call([command],label=label,error=error)

    dimension_handles = {}
    for rank in (0,2,64):
        row = inputs.base.recipe(0,rank,"dense","mixed")
        dimension_handles[rank] = run.call([run.create(row)],label=f"axis-domain-rank-{rank}")[0]["value"]
    for config in inputs.invalid_axes():
        run.call([axis_command(wire,config,dimension_handles[config["rank"]])],
                 label=config["id"],error=2)
    run.call([(147,1,5,h) for h in dimension_handles.values()],label="axis-domain-cleanup")
    stale = next(iter(dimension_handles.values()))
    run.call([axis_command(wire,valid,stale)],label="axis-stale-handle",error=1)
    run.call([axis_command(wire,valid,wire.reference(2)),run.create(sample["input"])],
             label="axis-forward-reference",error=1)

    leaf = run.call([wire.tensor((2,),(2,-3),requires=1)],label="axis-rollback-grad-leaf")[0]["value"]
    duplicate = dict(valid,dim=[0,-64],form="tuple")
    for label,commands,error in (
        ("allocated-result",[axis_command(wire,valid,source),axis_command(wire,duplicate,source)],2),
        ("released-result",[axis_command(wire,valid,source),(147,1,5,wire.reference(1)),
                            axis_command(wire,duplicate,source)],2),
        ("released-input",[(147,1,5,source),axis_command(wire,valid,source)],1),
        ("new-rank64-input",[run.create(sample["input"]),axis_command(wire,valid,wire.reference(1)),
                            (231,2,1,source,inputs.MASK,0,0,0)],7),
        ("new-retained-alias",[run.alias(source,inputs.alias_recipe(sample["input"])),
                              axis_command(wire,valid,wire.reference(1)),
                              axis_command(wire,duplicate,source)],2),
        ("mutated-grad-leaf",[(12,leaf,0,wire.bits(9)),axis_command(wire,valid,source),
                             axis_command(wire,duplicate,source)],2)):
        run.call(commands,label="axis-late-rollback-"+label,error=error)

    huge = run.call([run.create(inputs.huge_empty())],label="axis-huge-empty-source")[0]["value"]
    for action in inputs.ACTIONS:
        for keep in ((False,True) if action in (1,2) else (False,)):
            config = dict(action=action,dim=[0],keepdim=keep,form="int")
            run.call([axis_command(wire,valid,source),axis_command(wire,config,huge)],
                     label=f"axis-empty-huge-output-{action}-{int(keep)}",error=2)
    run.call([(147,1,2,huge),(147,1,3,huge)],label="axis-huge-empty-preserved",readonly=True)
    run.call([(147,1,5,huge),(147,1,5,leaf)],label="axis-huge-and-grad-cleanup")
    returned = run.call([(147,1,2,source),(147,1,3,source)],label="axis-source-preserved",readonly=True)
    run.metadata(*returned,source,sample["source"],"axis-source-preserved")
    run.call([(147,1,5,source)],label="axis-refusal-cleanup")
    final = run.observe.Memory(run.owner("axis-refusal-cleaned",True)["bytes"])
    need(final.live_tensor_count()==0 and not final.geometry_holds(),"all refusal inputs reclaimed")

    selected = next(r for r in sample["reductions"] if r["action"]==3 and r["dim"] is None)
    returned = run.call([run.create(sample["input"]),axis_command(wire,selected,wire.reference(1)),
                        (147,1,2,wire.reference(2)),(147,1,3,wire.reference(2))],
                       label="axis-same-frame-create-reduce-query")
    run.metadata(returned[2],returned[3],returned[1]["value"],selected["result"],"axis-same-frame-result")
    run.call([(147,1,5,returned[0]["value"]),(147,1,5,returned[1]["value"])],
             label="axis-same-frame-cleanup")
    final = run.observe.Memory(run.owner("axis-same-frame-cleaned",True)["bytes"])
    need(final.live_tensor_count()==0 and not final.geometry_holds(),"same-frame inputs/results reclaimed")


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build","reference","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args = parser.parse_args()
    for name,pin in PINS.items():
        need(sha((ROOT/name).read_bytes())==pin,"unchanged existing observer/protocol "+name)
    wire = module(ROOT/"tests/differentiable_view_native_review/protocol.py","axis231_wire")
    observe = module(ROOT/"tests/rankn_tensor/observer.py","axis231_observer")
    args.build,args.reference,args.output = args.build.resolve(),args.reference.resolve(),args.output.absolute()
    binary = args.build/"native/heptatorch"
    build_binding = bind_build(args.build,binary)
    rows,reference_binding = bind_reference(args.reference)
    samples = {row["input"]["id"]:row for row in rows}
    args.output.mkdir(parents=True,exist_ok=False)
    source_paths = [*sorted(HERE.glob("*.py")),
                    ROOT/"tests/rankn_logical_reduce230_v1/native.py",
                    ROOT/"tests/rankn_logical_reduce230_v1/replay.py",
                    ROOT/"tests/rankn_logical_reduce230_v1/cases.py"]
    sources = {str(path.resolve()):identity(path.read_bytes()) for path in source_paths}
    binding = dict(build=build_binding,reference=reference_binding,sources=sources,reused_sources=PINS)
    (args.output/"inputs.json").write_text(json.dumps(binding,indent=2,sort_keys=True)+"\n")
    report = dict(schema="heptatorch.rankn-logical231.native.v1",status="RUNNING",
        cases_planned=285,cases_completed=0,native_executed=False,actual_torch_in_native_process=False,
        runtime_qualified=False,full_pytorch_rewrite_complete=False,runs=[])
    started,active = time.monotonic(),None
    def save():
        report["elapsed_seconds"]=time.monotonic()-started
        (args.output/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    def finished():
        active.finish()
        report["runs"].append(dict(name=active.path.name,frames=active.session.frames,
            exit_code=active.session.exit_code,rollback_bytes=active.rollback_bytes,
            readonly_bytes=active.readonly_bytes,owners=len(active.owners)))
        save()
    save()
    try:
        with (args.output/"results.jsonl").open("x") as stream:
            for offset in range(0,len(rows),12):
                active = Run(wire,observe,binary,args.output/f"batch-{offset//12:03d}")
                report["native_executed"]=True
                for reference in rows[offset:offset+12]:
                    result = numerical_case(active,reference)
                    stream.write(json.dumps(result,sort_keys=True)+"\n")
                    stream.flush()
                    report["cases_completed"]+=1
                finished()
                active=None
                print(json.dumps(dict(stage="native-axis",completed=report["cases_completed"],cases=285)),flush=True)
        grad_rows = json.loads((args.reference/"grad-observations.json").read_bytes())
        for index,reference in enumerate(grad_rows):
            active = Run(wire,observe,binary,args.output/f"grad-input-{index:02d}")
            grad_input_case(active,reference)
            finished()
            active=None
        active = Run(wire,observe,binary,args.output/"structural")
        for dtype in inputs.WIDTH:
            alias_lifetime(active,samples[f"d{dtype}-r64-gapped-mixed"])
        refusal_cases(active,samples["d0-r64-gapped-mixed"])
        finished()
        active=None
        need(bind_build(args.build,binary)==build_binding,"whole cold-build/source binding unchanged")
        need(bind_reference(args.reference)[1]==reference_binding,"complete reference unchanged")
        for path,pin in sources.items():
            need(identity(Path(path).read_bytes())==pin,"every candidate/borrowed producer unchanged")
        report.update(status="PASS_FINITE_NATIVE_DIFFERENTIAL",finite_gate_passed=True,
            reduction_calls=reference_binding["reduction_calls"],grad_input_cases=5,
            grad_input_reduction_calls=reference_binding["grad_reduction_calls"],
            normalized_axis_refusals=reference_binding["refused_cases"],alias_lifetimes=6,
            alias_reduction_calls=30,results=identity((args.output/"results.jsonl").read_bytes()),
            inputs=identity((args.output/"inputs.json").read_bytes()),native=build_binding["native"],
            source_sha256=build_binding["source_sha256"],cases_sha256=reference_binding["cases_sha256"],
            qualification_scope="exact285 physical inputs, five grad leaf/view pairs, six retained aliases and explicit wire/axis/overflow rollback")
    except BaseException as error:
        report.update(status="FAIL",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
        if active is not None:
            report["failed_child_exit"]=active.failure()
        raise
    finally:
        save()
    print(json.dumps(report,sort_keys=True),flush=True)


if __name__ == "__main__":
    main()
