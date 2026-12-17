#!/usr/bin/env python3
"""Independent complete raw-word, geometry, identity and AD replay of fresh AD48."""
import argparse
import copy
import gzip
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import stat
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
REFERENCE = Path("/tmp/HeptaTorch-inplace-logical-ad-reference-v2")
CONTROL = Path("/tmp/HeptaTorch-inplace-logical-ad-reference-control-v2")
REPORT_SHA = "1ae4c32a47bd434ac3e36cb9f20e0ab5ff32fd8e6f5bd03e5a04a6cc7c57c3f7"
RAW_SHA = "2429d14aa6b529ed63c83708eebed7feb3a1f9a0eff8cdffc566189ce1770a83"
PROCESS_SHA = "89aa40494c95b62ef0f350f36b67c75a7c077aba86d433c9256b5bc2cda8779c"
SPECS = {
    0: ("f32", 4, 23, 127, "torch.float32", "torch.FloatTensor"),
    4: ("f64", 8, 52, 1023, "torch.float64", "torch.DoubleTensor"),
    5: ("f16", 2, 10, 15, "torch.float16", "torch.HalfTensor"),
    6: ("bf16", 2, 7, 127, "torch.bfloat16", "CPUBFloat16Type"),
}
MODES = ("leaf", "nonleaf-neg", "detached-leaf", "leaf-no-grad")
GEOMETRIES = (("scalar", [], []), ("vector", [4], [1]), ("holes", [2, 3], [4, 1]))
LABELS = ("before-constant", "before-saved", "after-first-constant", "after-first-saved",
          "after-second-constant", "after-second-saved", "direct-subject",
          "direct-subject-accumulate")
NAMES = ("value", "alias", "leaf", "subject", "seed")
IDENTITY_KEYS = {"tensor_impl", "storage_impl", "data_pointer", "storage_pointer"}

def need(value, message):
    if not value:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key " + key)
        result[key] = value
    return result

def parse(raw):
    return json.loads(raw, object_pairs_hook=unique_pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON " + value)))

def pin(path, physical=False):
    path = Path(path)
    first = path.lstat()
    need(stat.S_ISREG(first.st_mode) and not path.is_symlink(), "ordinary complete input " + str(path))
    digest = hashlib.sha256()
    count = 0
    with path.open("rb") as stream:
        while True:
            block = stream.read(1 << 20)
            if not block:
                break
            digest.update(block)
            count += len(block)
        need(stream.read(1) == b"", "full input EOF")
    last = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(first, name) == getattr(last, name) for name in fields)
         and count == first.st_size, "stable complete physical input " + str(path))
    result = dict(bytes=count, sha256=digest.hexdigest())
    if physical:
        result.update({name: getattr(last, name) for name in fields})
    return result

def exact(actual, expected, label):
    need(actual == expected, label + ": " + repr(actual)[:360] + " != " + repr(expected)[:360])

def word(dtype, signed_integer, negative_zero=False):
    _, width, fraction, bias, _, _ = SPECS[dtype]
    negative = signed_integer < 0 or (signed_integer == 0 and negative_zero)
    magnitude = abs(signed_integer)
    raw = int(negative) << (width * 8 - 1)
    if magnitude:
        exponent = magnitude.bit_length() - 1
        need(exponent <= fraction, "all modeled finite integers exactly representable")
        raw |= (exponent + bias) << fraction
        raw |= (magnitude - (1 << exponent)) << (fraction - exponent)
    return raw.to_bytes(width, "little").hex()

def decode(dtype, encoded):
    _, width, fraction, bias, _, _ = SPECS[dtype]
    raw = int.from_bytes(bytes.fromhex(encoded), "little")
    need(len(encoded) == width * 2, "exact word width")
    sign = raw >> (width * 8 - 1)
    magnitude = raw & ((1 << (width * 8 - 1)) - 1)
    if magnitude == 0:
        return sign, 0
    exponent = (magnitude >> fraction) - bias
    significand = (1 << fraction) | (magnitude & ((1 << fraction) - 1))
    shift = exponent - fraction
    if shift < 0:
        need(significand % (1 << -shift) == 0, "fixture is an exact finite integer")
        value = significand >> -shift
    else:
        value = significand << shift
    need(word(dtype, -value if sign else value) == encoded, "finite integer word inverse")
    return sign, value

def product(dtype, left, right):
    ls, lm = decode(dtype, left)
    rs, rm = decode(dtype, right)
    negative = ls ^ rs
    result = lm * rm
    return word(dtype, -result if negative else result, negative_zero=bool(negative and result == 0))

def negate(dtype, value):
    width = SPECS[dtype][1]
    raw = int.from_bytes(bytes.fromhex(value), "little") ^ (1 << (width * 8 - 1))
    return raw.to_bytes(width, "little").hex()

def dense(shape):
    stride, answer = 1, []
    for size in reversed(shape):
        answer.append(stride)
        stride *= size
    return list(reversed(answer))

def locations(shape, strides, offset):
    return [offset + sum(i * s for i, s in zip(index, strides, strict=True))
            for index in itertools.product(*(range(size) for size in shape))]

def chunks(raw, width):
    need(len(raw) % width == 0, "whole storage words")
    return [raw[i:i + width].hex() for i in range(0, len(raw), width)]

def recipes():
    answer = []
    for dtype, spec in SPECS.items():
        name, width = spec[:2]
        physical = [word(dtype, value, negative_zero=negative)
                    for value, negative in ((-2, False), (-1, False), (0, True), (0, False),
                                            (1, False), (2, False), (3, False), (-3, False))]
        for mode in MODES:
            for geometry, shape, strides in GEOMETRIES:
                count = math.prod(shape)
                answer.append(dict(id=name + "-" + mode + "-" + geometry, dtype=dtype, width=width,
                    mode=mode, geometry=geometry, shape=shape, strides=strides, offset=3,
                    physical_hex="".join(physical[i % 8] for i in range(32)),
                    seed_hex="".join(word(dtype, 1 if i % 2 == 0 else -2) for i in range(count))))
    need(len(answer) == len({x["id"] for x in answer}) == 48, "exact 48-case population")
    return answer

def snapshot(dtype, shape, strides, offset, physical, version, requires_grad, grad_fn):
    width = SPECS[dtype][1]
    storage = chunks(bytes.fromhex(physical), width)
    indexes = locations(shape, strides, offset)
    need(all(0 <= i < len(storage) for i in indexes), "modeled whole storage bounds")
    return dict(dtype=SPECS[dtype][4], element_bytes=width, grad_fn=grad_fn,
        logical_words=[storage[i] for i in indexes], numel=math.prod(shape), offset=offset,
        physical_hex=physical, requires_grad=requires_grad, shape=shape, strides=strides, version=version)

def properties(requires_grad, grad_fn, retains_grad=False):
    return dict(grad_fn=grad_fn, is_leaf=grad_fn is None,
                requires_grad=requires_grad, retains_grad=retains_grad)

def valid_identity(identity, tensor, label):
    exact(set(identity), IDENTITY_KEYS, label + " identity fields")
    need(all(type(value) is int and value > 0 for value in identity.values()), label + " positive native identities")
    exact(identity["data_pointer"], identity["storage_pointer"] + tensor["offset"] * tensor["element_bytes"],
          label + " complete data offset")

def independent(left, right, label):
    need(left["tensor_impl"] != right["tensor_impl"] and left["storage_impl"] != right["storage_impl"]
         and left["storage_pointer"] != right["storage_pointer"], label + " independent Tensor and Storage")

def error_message(case, expected):
    dtype = SPECS[case["dtype"]][5]
    shape = "[" + ", ".join(str(x) for x in case["shape"]) + "]"
    nonleaf = ", which is output 0 of Neg," if case["mode"] == "nonleaf-neg" else ""
    return ("one of the variables needed for gradient computation has been modified by an inplace operation: "
            "[" + dtype + " " + shape + "]" + nonleaf +
            " is at version 2; expected version " + str(expected) +
            " instead. Hint: enable anomaly detection to find the operation that failed to compute its gradient, "
            "with torch.autograd.set_detect_anomaly(True, check_nan=False).")

def check_row(row, case):
    exact(set(row), {"id", "original_recipe", "initial", "graph_events", "mutations", "backwards", "final",
        "alias_before_parent_release", "alias_after_parent_release",
        "alias_identity_before_release", "alias_identity_after_release"}, "complete row fields")
    exact(row["id"], case["id"], "fixed case order")
    exact(row["original_recipe"], case, "complete independent recipe")
    dtype, shape, width, mode = case["dtype"], case["shape"], case["width"], case["mode"]
    is_nonleaf = mode == "nonleaf-neg"
    is_detached = mode == "detached-leaf"
    leaf0 = snapshot(dtype, shape, case["strides"], 3, case["physical_hex"], 0, True, None)
    value0 = (snapshot(dtype, shape, dense(shape), 0,
                       "".join(negate(dtype, x) for x in leaf0["logical_words"]),
                       0, True, "NegBackward0") if is_nonleaf else
              snapshot(dtype, shape, case["strides"], 3, case["physical_hex"], 0, not is_detached, None))
    seed0 = snapshot(dtype, shape, dense(shape), 0, case["seed_hex"], 0, False, None)
    base_id = {name: row["initial"][name + "_identity"] for name in NAMES}
    initial_tensors = dict(value=value0, alias={**value0, "requires_grad": False, "grad_fn": None},
                           leaf=leaf0, subject=leaf0 if is_detached else value0, seed=seed0)
    for name in NAMES:
        valid_identity(base_id[name], initial_tensors[name], name)
    exact(base_id["subject"], base_id["leaf"] if is_detached else base_id["value"], "subject identity")
    if is_nonleaf:
        independent(base_id["value"], base_id["leaf"], "neg result")
    elif is_detached:
        need(base_id["value"]["tensor_impl"] != base_id["leaf"]["tensor_impl"], "detach has distinct Tensor")
        exact({k:v for k,v in base_id["value"].items() if k != "tensor_impl"},
              {k:v for k,v in base_id["leaf"].items() if k != "tensor_impl"}, "detach shared Storage")
    else:
        exact(base_id["value"], base_id["leaf"], "same direct leaf")
    need(base_id["alias"]["tensor_impl"] not in {base_id["value"]["tensor_impl"], base_id["leaf"]["tensor_impl"]},
         "new alias Tensor survives independently")
    exact({k:v for k,v in base_id["alias"].items() if k != "tensor_impl"},
          {k:v for k,v in base_id["value"].items() if k != "tensor_impl"}, "alias shared Storage and data")
    independent(base_id["seed"], base_id["leaf"], "seed/leaf")
    independent(base_id["seed"], base_id["value"], "seed/value")
    counts = dict(states=0, snapshots=0, physical_bytes=0, logical_words=0, inplace_stores=0,
                  graphs=0, backwards=0, backward_success=0, backward_errors=0)
    def equal_snapshot(actual, expected, label):
        exact(actual, expected, case["id"] + ":" + label)
        counts["snapshots"] += 1
        counts["physical_bytes"] += len(expected["physical_hex"]) // 2
        counts["logical_words"] += expected["numel"]
    values = [value0]
    for iteration in (1, 2):
        before = values[-1]
        data = chunks(bytes.fromhex(before["physical_hex"]), width)
        for address in locations(shape, before["strides"], before["offset"]):
            _, magnitude = decode(dtype, data[address])
            data[address] = word(dtype, int(magnitude == 0))
            counts["inplace_stores"] += 1
        values.append({**before, "physical_hex":"".join(data),
                       "logical_words":[data[j] for j in locations(shape,before["strides"],before["offset"])],
                       "version":iteration})
    def main_tensors(stage):
        value = values[stage]
        alias = {**value, "requires_grad":False, "grad_fn":None}
        leaf = leaf0 if is_nonleaf else {**value, "requires_grad":True, "grad_fn":None}
        subject = leaf if is_detached else value
        return dict(value=value, alias=alias, leaf=leaf, subject=subject, seed=seed0)
    def state_check(actual, stage, gradients, label):
        exact(set(actual), {*(name + suffix for name in NAMES for suffix in ("","_identity","_properties")),
                            "leaf_gradient","subject_gradient"}, label + " complete state fields")
        tensors = main_tensors(stage)
        for name in NAMES:
            expected = tensors[name]
            equal_snapshot(actual[name], expected, label + ":" + name)
            exact(actual[name + "_identity"], base_id[name], label + ":" + name + " identity unchanged")
            exact(actual[name + "_properties"],
                  properties(expected["requires_grad"], expected["grad_fn"],
                             is_nonleaf and name in ("value","subject")),
                  label + ":" + name + " graph flags")
        exact(actual["leaf_gradient"], gradients[0], label + " leaf gradient")
        exact(actual["subject_gradient"], gradients[1], label + " retained/same-leaf gradient")
        counts["states"] += 1
    state_check(row["initial"], 0, (None,None), "initial")
    exact(len(row["graph_events"]), 6, "six complete live graphs")
    exact(len(row["mutations"]), 2, "two complete inplace calls")
    graph_models = {}
    live = list(base_id.values())
    for stage, (phase, coefficient) in enumerate((("before",3),("after-first",5),("after-second",7))):
        subj = main_tensors(stage)["subject"]
        for j, kind in enumerate(("constant","saved")):
            event = row["graph_events"][2*stage+j]
            label = phase + "-" + kind
            exact(set(event), {"label","coefficient","operation","before","after","target",
                              "target_identity","target_properties"}, "complete graph event fields")
            exact(event["label"], label, "graph construction order")
            exact(event["coefficient"], coefficient, "recorded coefficient")
            exact(event["operation"], "multiply-constant" if kind=="constant" else "square", "graph operation")
            state_check(event["before"], stage, (None,None), label + ":before")
            state_check(event["after"], stage, (None,None), label + ":after")
            words = [product(dtype,x,word(dtype,coefficient)) if kind=="constant" else product(dtype,x,x)
                     for x in subj["logical_words"]]
            fn = "MulBackward0" if kind=="constant" else "PowBackward0"
            model = snapshot(dtype, shape, dense(shape), 0, "".join(words), 0, True, fn)
            equal_snapshot(event["target"], model, label + ":target")
            exact(event["target_properties"], properties(True,fn), label + ":target graph flags")
            ident = event["target_identity"]
            valid_identity(ident, model, label)
            for old in live:
                independent(ident, old, label + ":live object")
            live.append(ident)
            graph_models[label] = (model,ident)
            counts["graphs"] += 1
        if stage<2:
            event = row["mutations"][stage]
            exact(set(event), {"status","return_is_self","result","result_identity","iteration",
                              "before","after","grad_enabled_during_call"}, "complete mutation event fields")
            exact(event["status"], "success", "actual four-dtype mutation succeeds")
            exact(event["iteration"], stage+1, "mutation order")
            exact(event["return_is_self"], True, "inplace returns exact object")
            exact(event["grad_enabled_during_call"], mode!="leaf-no-grad", "actual explicit grad context")
            state_check(event["before"], stage, (None,None), "mutation-before")
            state_check(event["after"], stage+1, (None,None), "mutation-after")
            equal_snapshot(event["result"], values[stage+1], "mutation result")
            exact(event["result_identity"], base_id["value"], "inplace return identity")
    exact(len(row["backwards"]), 8, "all eight backwards")
    previous_gradients = (None,None)
    gradient_versions = []
    for index,label in enumerate(LABELS):
        event = row["backwards"][index]
        failure = label in ("before-saved","after-first-saved")
        common = {"label","retain_graph","before","after","target_before","target_after",
                  "target_identity_before","target_identity_after","status"}
        exact(set(event), common | ({"error_type","message"} if failure else {"returned_none"}),
              "whole backward event fields")
        exact(event["label"], label, "complete backward sequence")
        exact(event["retain_graph"], True, "same retained graphs")
        before_grads = previous_gradients if index==7 else (None,None)
        state_check(event["before"], 2, before_grads, label+":before")
        target, target_id = ((main_tensors(2)["subject"],base_id["subject"]) if index>=6 else graph_models[label])
        equal_snapshot(event["target_before"], target, label+":target-before")
        equal_snapshot(event["target_after"], target, label+":target-after")
        exact(event["target_identity_before"], target_id, label+":target identity")
        exact(event["target_identity_after"], target_id, label+":target identity retained")
        counts["backwards"] += 1
        if failure:
            exact(event["status"],"error","saved tensor must reject changed version")
            exact(event["error_type"],"RuntimeError","exact saved-tensor error type")
            exact(event["message"],error_message(case,0 if index==1 else 1),"complete saved-version error message")
            after_grads = (None,None)
            counts["backward_errors"] += 1
        else:
            exact(event["status"],"success","constant/identity/valid saved gradient succeeds")
            exact(event["returned_none"],True,"backward exact None result")
            if index in (0,2,4):
                coefficient = {0:3,2:5,4:7}[index]
                words = [product(dtype,x,word(dtype,coefficient)) for x in seed0["logical_words"]]
            elif index==5:
                words = [product(dtype,product(dtype,x,word(dtype,2)),seed)
                         for x,seed in zip(main_tensors(2)["subject"]["logical_words"],seed0["logical_words"],strict=True)]
            else:
                words = [product(dtype,x,word(dtype,2 if index==7 else 1)) for x in seed0["logical_words"]]
            leaf_words = [negate(dtype,x) for x in words] if is_nonleaf else words
            leaf_version = (int(case["geometry"]!="holes") if index>=6 and not is_nonleaf else 0) + int(index==7)
            def gradient_check(actual, values, version, label, old=None, same=False, new=False):
                exact(set(actual), {"snapshot","identity"}, label+" full gradient fields")
                model=snapshot(dtype,shape,dense(shape),0,"".join(values),version,False,None)
                equal_snapshot(actual["snapshot"],model,label+" gradient value/layout/version")
                ident=actual["identity"];valid_identity(ident,model,label+" gradient")
                for item in live:independent(ident,item,label+" gradient live input/target independence")
                if same:exact(ident,old["identity"],label+" accumulator preserves original object")
                if new:independent(ident,old["identity"],label+" retained accumulator is new object")
                return dict(snapshot=model,identity=ident)
            lg = gradient_check(event["after"]["leaf_gradient"],leaf_words,leaf_version,label+":leaf",
                                old=before_grads[0],same=index==7)
            if is_nonleaf:
                sg=gradient_check(event["after"]["subject_gradient"],words,0,label+":retained",
                                  old=before_grads[1],new=index==7)
                independent(lg["identity"],sg["identity"],label+" leaf versus retained gradient")
            else:
                sg=lg
            after_grads=(lg,sg)
            counts["backward_success"] += 1
        state_check(event["after"],2,after_grads,label+":after")
        previous_gradients=after_grads
        gradient_versions.append(dict(label=label,status=event["status"],
            leaf=None if after_grads[0] is None else after_grads[0]["snapshot"]["version"],
            retained=None if after_grads[1] is None else after_grads[1]["snapshot"]["version"]))
    state_check(row["final"],2,previous_gradients,"final")
    for key in ("alias_before_parent_release","alias_after_parent_release"):
        equal_snapshot(row[key],main_tensors(2)["alias"],key)
    exact(row["alias_identity_before_release"],base_id["alias"],"alias before releasing all graph parents")
    exact(row["alias_identity_after_release"],base_id["alias"],"alias survives every parent release")
    return dict(id=case["id"],counts=counts,gradient_versions=gradient_versions,
                complete_row_sha256=sha((json.dumps(row,sort_keys=True,separators=(",",":"))+"\n").encode()))

def reference_read():
    exact(pin(REFERENCE/"report.json"),dict(bytes=25599,sha256=REPORT_SHA),"fixed new reference report")
    report=parse((REFERENCE/"report.json").read_bytes())
    exact(report["status"],"PASS_COMPLETE_ACTUAL_AD_GRAPH_CAPTURE","new actual capture")
    exact(report["schema"],"heptatorch.inplace-logical-ad.actual-discovery.fresh-v2","fresh identity")
    exact(report["torch_version"],"2.15.0+cpu","fixed actual Torch")
    exact(report["torch_git"],"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","whole fixed Torch commit")
    exact(report["cpu_capability"],"AVX2","fixed CPU capability")
    need(report["fresh_execution"] is True and report["native_executed"] is False
         and report["pure_model_executed"] is False and report["prior_numeric_qualification_transferred"] is False
         and report["production_modified"] is False and report["full_pytorch_rewrite_complete"] is False,
         "retain exact capture scope, no moved native qualification")
    exact(report["previous_ephemeral_capture_status"],"RAW_LOST_AFTER_EXECUTION; NOT_RESTORED","old loss retained")
    paths={str(REFERENCE/"report.json"),*(str(REFERENCE/name)for name in report["outputs"])}
    actual={str(x)for x in REFERENCE.rglob("*")if x.is_file()}
    exact(actual,paths,"complete reference file census")
    for name,p in report["outputs"].items():exact(pin(REFERENCE/name),p,"whole original output "+name)
    exact(report["physical_sources_before"],report["physical_sources_after"],"full original sources before/after")
    exact(report["loaded_members_before"],report["loaded_members_after"],"whole actual loaded files before/after")
    exact(len(report["physical_sources_before"]),10,"all ten frozen sources")
    exact(len(report["loaded_members_before"]),3,"all three complete actual Torch files")
    freeze=parse((REFERENCE/"source-freeze.json").read_bytes())
    exact(freeze,dict(physical_sources=report["physical_sources_before"],captured_sources=report["captured_sources"]),
          "whole original physical/source capture map")
    for path,p in report["physical_sources_before"].items():
        exact(pin(path,True),p,"original physical source still exact")
        exact(pin(REFERENCE/report["captured_sources"][path]),{k:p[k]for k in ("bytes","sha256")},"whole captured source")
    loaded_fixed={
        "torch/__init__.py":(133486,"7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db"),
        "torch/_C.cpython-312-x86_64-linux-gnu.so":(10721,"b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0"),
        "torch/lib/libtorch_cpu.so":(440280512,"afe839bc112b41f97b82776675a0fc44425f7d755c58db700fe75efee0a36170")}
    for path,p in report["loaded_members_before"].items():
        suffix=[s for s in loaded_fixed if path.endswith("/"+s)]
        need(len(suffix)==1,"unique complete loaded file")
        exact((p["bytes"],p["sha256"]),loaded_fixed[suffix[0]],"official actual loaded file hash")
        exact(pin(path,True),p,"actual whole loaded file physical identity")
        for maps in ("maps-before.txt","maps-after.txt"):
            text=(REFERENCE/maps).read_text()
            need(path in text or path.endswith("/__init__.py"),"actual loaded ELF maps")
    cases=recipes();exact(parse((REFERENCE/"cases.json").read_bytes()),cases,"complete independently generated case list")
    rows=[]
    with gzip.open(REFERENCE/"observations.jsonl.gz","rb")as stream:
        for line in stream:
            need(line.endswith(b"\n") and len(line)<1<<20,"whole bounded complete observation line")
            rows.append(parse(line))
        need(stream.read(1)==b"","complete original gzip CRC/EOF")
    exact(pin(REFERENCE/"observations.jsonl.gz"),dict(bytes=129387,sha256=RAW_SHA),"complete fixed raw gzip")
    exact(len(rows),48,"all 48 raw rows")
    exact([r["id"]for r in rows],[c["id"]for c in cases],"entire raw order and uniqueness")
    exact(pin(CONTROL/"process.json"),dict(bytes=1144,sha256=PROCESS_SHA),"actual original process")
    process=parse((CONTROL/"process.json").read_bytes());request=parse((CONTROL/"request.json").read_bytes())
    exact(parse((CONTROL/"process/runner.json").read_bytes()),process,"complete process copy")
    argv=[report["interpreter"],"-I","-B","/tmp/HeptaTorch-inplace-logical-ad-discovery-source-v2/producer.py",
          "--output",str(REFERENCE),"--oracle-lock",
          "/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/build/strict-oracle.lock"]
    exact(process["argv"],argv,"exact actual original argv")
    exact(request["argv"],argv,"exact actual original requested argv")
    need(process["started"] is process["stdout_EOF"] is process["stderr_EOF"] is True
         and process["exit_code"]==0 and process["stderr_bytes"]==0
         and not process["cleanup_errors"] and not process["forced_cleanup"]
         and process["running_descendants_after_cleanup"]==[] and process["terminated_process_groups"]==[]
         and not process.get("resource_violation") and not process.get("timed_out"),
         "exact original successful PID/EOF/cleanup predicates")
    exact(process["termination_method"],"exact-PID-starttime-and-pidfd-signals","original PID incarnation mechanism")
    need(process["elapsed_seconds"]<process["timeout_seconds"]==300 and process["tracked_processes"]
         and any(x["pid"]==process["pid"] and x["start_ticks"]>0 for x in process["tracked_processes"]),
         "whole actual tracked PID identities")
    for name in ("stdout","stderr"):
        exact(pin(CONTROL/("process/runner."+name)),
              dict(bytes=process[name+"_bytes"],sha256=process[name+"_sha256"]),"complete original "+name)
    stdout=parse((CONTROL/"process/runner.stdout").read_bytes())
    exact(stdout,{k:report[k]for k in ("status","cases","observation_rows","counts")},"whole stdout/report agreement")
    resource=parse((CONTROL/"process/resource-report.json").read_bytes())
    limits=request["profile"];exact(resource["profile"],limits,"actual resource profile agreement")
    numeric={"startup_disk_bytes":640<<20,"startup_memory_bytes":1<<30,"disk_reserve_bytes":512<<20,
             "memory_reserve_bytes":512<<20,"group_output_cap_bytes":64<<20,"stop_before_group_bytes":56<<20,
             "sample_interval_seconds":0.25,"timeout_seconds":300}
    for key,value in numeric.items():exact(limits[key],value,"unchanged original resource threshold "+key)
    need(resource["actual_process_resource_violation"] is None and resource["final_resource_violation"] is None
         and resource["sample_count"]>0,"all actual continuous samples")
    for field,minimum in (("disk_free_bytes",limits["startup_disk_bytes"]),
                          ("memory_available_bytes",limits["startup_memory_bytes"])):
        need(request["initial"][field]>=minimum and resource["initial"][field]>=minimum,"original startup floors")
    for field,minimum in (("disk_free_bytes",limits["disk_reserve_bytes"]),
                          ("memory_available_bytes",limits["memory_reserve_bytes"])):
        need(resource["minima"][field]>=minimum and resource["final"][field]>=minimum,"original running reserves")
    need(resource["final"]["group_allocated_bytes"]<limits["group_output_cap_bytes"]
         and resource["peaks"]["group_allocated_bytes"]<limits["stop_before_group_bytes"],"complete output budget")
    inverse=parse((CONTROL/"process/complete-process-inverse.json").read_bytes())
    exact(inverse,resource["complete_original_process_inverse"],"complete process inverse record")
    derived=(CONTROL/"process/complete-process-derived.py").read_text()
    insertion=inverse["insertion"];need(derived.count(insertion["after"])==1,"unique process insertion")
    original=derived.replace(insertion["after"],insertion["before"],1).encode()
    exact(dict(bytes=len(original),sha256=sha(original)),
          dict(bytes=inverse["original_bytes"],sha256=inverse["original_sha256"]),"full original supervisor inverse")
    exact(dict(bytes=len(derived.encode()),sha256=sha(derived.encode())),
          dict(bytes=inverse["derived_bytes"],sha256=inverse["derived_sha256"]),"whole actually executed derived process")
    source=Path("/tmp/HeptaTorch-inplace-logical-ad-discovery-source-v2")
    resource_raw=(source/"resource.py").read_text()
    edits=parse((source/"resource-edits.json").read_bytes())["edits"]
    for old,new in reversed(edits):
        need(resource_raw.count(new)==1,"unique frozen reference resource specialization")
        resource_raw=resource_raw.replace(new,old,1)
    exact(resource_raw.encode(),(source/"previous-resource.py").read_bytes(),"whole previous discovery resource inverse")
    return cases,rows,report,process,resource

def corruption_controls(cases,rows):
    checks=[]
    def reject(name,index,change):
        bad=copy.deepcopy(rows[index]);change(bad)
        need(bad!=rows[index],"corruption truly changes raw case")
        try:check_row(bad,cases[index])
        except ValueError as error:checks.append(dict(name=name,status="REJECTED",reason=str(error)))
        else:raise ValueError("accepted corruption "+name)
    reject("mutated-data-bit",0,lambda r:r["mutations"][0]["after"]["value"]["logical_words"].__setitem__(0,"00000000"))
    reject("alias-version",0,lambda r:r["mutations"][1]["after"]["alias"].__setitem__("version",1))
    reject("constant-derivative-zeroed",0,lambda r:r["backwards"][0]["after"]["leaf_gradient"]["snapshot"]["logical_words"].__setitem__(0,"00000000"))
    reject("saved-counter-message",0,lambda r:r["backwards"][1].__setitem__("message",r["backwards"][1]["message"].replace("expected version 0","expected version 1")))
    reject("dense-direct-first-version",0,lambda r:r["backwards"][6]["after"]["leaf_gradient"]["snapshot"].__setitem__("version",0))
    reject("holes-direct-first-version",2,lambda r:r["backwards"][6]["after"]["leaf_gradient"]["snapshot"].__setitem__("version",1))
    reject("retained-accumulator-version",3,lambda r:r["backwards"][7]["after"]["subject_gradient"]["snapshot"].__setitem__("version",1))
    reject("retained-accumulator-reused-identity",3,lambda r:r["backwards"][7]["after"]["subject_gradient"].__setitem__("identity",copy.deepcopy(r["backwards"][7]["before"]["subject_gradient"]["identity"])))
    reject("release-alias-storage",0,lambda r:r["alias_identity_after_release"].__setitem__("storage_impl",1))
    reject("missing-backward",0,lambda r:r["backwards"].pop())
    reject("physical-hole-byte",2,lambda r:r["mutations"][1]["after"]["leaf"].__setitem__("physical_hex","00"*len(bytes.fromhex(r["mutations"][1]["after"]["leaf"]["physical_hex"]))))
    reject("graph-function-replaced",3,lambda r:r["mutations"][0]["after"]["value_properties"].__setitem__("grad_fn","LogicalNotBackward0"))
    return checks

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
         "isolated pure reader, no implicit runtime imports")
    need(not args.output.exists(),"fresh pure model output")
    args.output.mkdir(parents=True)
    started=time.monotonic()
    own={str(HERE/name):pin(HERE/name,True)for name in ("read_model.py","resource.py","resource-inverse.json")}
    (args.output/"inputs").mkdir()
    for path in own:(args.output/"inputs"/Path(path).name).write_bytes(Path(path).read_bytes())
    try:
        cases,rows,reference,process,resource=reference_read()
        results=[check_row(row,case)for row,case in zip(rows,cases,strict=True)]
        totals={key:sum(r["counts"][key]for r in results)for key in results[0]["counts"]}
        exact(totals["graphs"],288,"all independent graph models")
        exact(totals["backwards"],384,"all independent backwards")
        exact(totals["backward_success"],288,"whole success census")
        exact(totals["backward_errors"],96,"whole saved-version refusal census")
        actual_counts=dict(logical_not=96,logical_success=96,logical_errors=0,graph_construction=288,
                           nonleaf_neg=12,backward=384,backward_success=288,backward_errors=96)
        exact(reference["counts"],actual_counts,"all original actual call totals")
        categories={}
        for row in rows:
            for event in row["backwards"]:
                key=str(row["original_recipe"]["dtype"])+":"+row["original_recipe"]["mode"]+":"+event["label"]
                categories.setdefault(key,dict(success=0,error=0))[event["status"]]+=1
        exact(categories,reference["categories"],"all cross-row/category aggregation")
        negatives=corruption_controls(cases,rows)
        for path,p in reference["physical_sources_before"].items():exact(pin(path,True),p,"original producer after full pure")
        for path,p in reference["loaded_members_before"].items():exact(pin(path,True),p,"all loaded source bytes after full pure")
        exact({path:pin(path,True)for path in own},own,"all pure producer physical identities unchanged")
        result=dict(schema="heptatorch.inplace-logical-ad.fresh-v2.complete-pure-model.v1",
            status="PASS_ALL_48_COMPLETE_MODEL_AND_RAW_READBACK",elapsed_seconds=time.monotonic()-started,
            cases=48,dtypes=list(SPECS),modes=list(MODES),geometries=[x[0]for x in GEOMETRIES],
            actual_reference=pin(REFERENCE/"report.json"),actual_raw=pin(REFERENCE/"observations.jsonl.gz"),
            actual_process=pin(CONTROL/"process.json"),source_before=own,
            source_after={path:pin(path,True)for path in own},counts=actual_counts,model_totals=totals,
            all_case_results=results,corruption_controls=negatives,
            complete_rows_and_all_fields_checked=True,all_physical_and_logical_words_exact=True,
            full_identity_geometry_grad_flags_versions_and_release_checked=True,
            complete_original_sources_loaded_files_process_resources_unchanged=True,
            pure_integer_float_word_model=True,Torch_executed=False,native_executed=False,
            production_modified=False,previous_ephemeral_capture_restored=False,
            native_backward_qualification_granted=False,full_pytorch_rewrite_complete=False)
        (args.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
        print(json.dumps({key:result[key]for key in ("status","cases","counts","model_totals","elapsed_seconds")},sort_keys=True))
    except BaseException:
        (args.output/"failure.json").write_text(json.dumps(dict(traceback=traceback.format_exc(),
            elapsed_seconds=time.monotonic()-started,pure_model_passed=False,native_executed=False),sort_keys=True,indent=2)+"\n")
        raise

if __name__=="__main__":
    main()

