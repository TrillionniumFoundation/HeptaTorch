#!/usr/bin/env python3
"""Connect the ordinary low-rank F64 gradient binding to native SGD opcode 9.

The Python producer only emits HIA and proves its complete parent inverse.
Parameter reads, fused arithmetic, writes and Version updates execute in HIA.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PARENT_SHA256 = "e5678a0dce4cf6c7d7db67fc0b369532eab7b779233ff9f4208365e573a540fa"
PARENT_BYTES = 9709380
PARENT_FUNCTIONS = 2971
DSL_SHA256 = "22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77"
PREFIX = "f64sgd2971_"
WRAPPED = ("command_argument", "sgd")
PATTERN = r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def pin(raw):
    raw = raw.encode() if isinstance(raw, str) else raw
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def functions(source):
    matches = list(re.finditer(PATTERN, source, re.M))
    result = {m[1]: m[0] for m in matches}
    need(len(result) == len(matches) == len(re.findall(r"^fn ", source, re.M)), "complete unique functions")
    return result


def load_dsl():
    path = HERE.parent / "f64_unary_input_matmul_ad_v1/basis-hia-dsl.py"
    raw = path.read_bytes()
    need(pin(raw)["sha256"] == DSL_SHA256, "unchanged HIA source emitter")
    spec = importlib.util.spec_from_file_location("f64_sgd_fixed_dsl", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.PREFIX = PREFIX
    return module


def replacements():
    d = load_dsl()
    F, args = d.Function, d.args
    result = {}

    f = F("selected", args("s", "node"))
    s, node = f.start
    dtype = f.call("tensor_dtype", s, node)
    p = f.call("dptr", s, node)
    rank = f.load(s, p)
    match = f.op("bool.and", f.op("compare.eq", dtype, f.const(4)), f.op("compare.le", rank, f.const(4)))
    f.ret(f.choose(match, f.const(1), f.const(0)))
    result[f.name] = f.done()

    f = F("value", args("parameter", "gradient", "alpha"))
    parameter, gradient, alpha = f.start
    mask, infinity = f.const(0x7fffffffffffffff), f.const(0x7ff0000000000000)
    pm = f.op("bit.and", parameter, mask)
    gm = f.op("bit.and", gradient, mask)
    am = f.op("bit.and", alpha, mask)
    has_nan = f.op("bool.or", f.op("compare.gt", pm, infinity), f.op("compare.gt", gm, infinity))
    f.branch(has_nan, "generic", [parameter, gradient, alpha], "infinities", [parameter, gradient, alpha, pm, gm, am])
    parameter, gradient, alpha, pm, gm, am = f.block("infinities", args("parameter", "gradient", "alpha", "pm", "gm", "am"))
    f.branch(f.op("compare.eq", gm, f.const(0x7ff0000000000000)), "infinite_gradient", [parameter, gradient, alpha, pm, am],
             "parameter_test", [parameter, gradient, alpha, pm])
    parameter, gradient, alpha, pm, am = f.block("infinite_gradient", args("parameter", "gradient", "alpha", "pm", "am"))
    f.branch(f.op("compare.eq", am, f.const(0)), "invalid", [], "infinite_product", [parameter, gradient, alpha, pm])
    parameter, gradient, alpha, pm = f.block("infinite_product", args("parameter", "gradient", "alpha", "pm"))
    product_sign = f.op("bit.and", f.op("bit.xor", gradient, alpha), f.const(1 << 63))
    parameter_sign = f.op("bit.and", parameter, f.const(1 << 63))
    opposite = f.op("compare.ne", product_sign, parameter_sign)
    invalid = f.op("bool.and", f.op("compare.eq", pm, f.const(0x7ff0000000000000)), opposite)
    product = f.op("bit.or", product_sign, f.const(0x7ff0000000000000))
    f.branch(invalid, "invalid", [], "return_word", [product])
    parameter, gradient, alpha, pm = f.block("parameter_test", args("parameter", "gradient", "alpha", "pm"))
    f.branch(f.op("compare.eq", pm, f.const(0x7ff0000000000000)), "return_word", [parameter],
             "generic", [parameter, gradient, alpha])
    parameter, gradient, alpha = f.block("generic", args("parameter", "gradient", "alpha"))
    f.ret(f.call("native_elu_fma64", gradient, alpha, parameter))
    word, = f.block("return_word", args("word"))
    f.ret(word)
    # x86 invalid FMA produces the negative indefinite quiet NaN. Existing NaN
    # operands retain the original HIA propagation path instead of this value.
    d.result(f, "invalid", 0xfff8000000000000)
    result[f.name] = f.done()

    f = F("step", args("s", "node", "lr"))
    s, node, lr = f.start
    valid = f.call("f64ad_node_valid", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "leaf", [s, node, lr], "invalid", [s])
    s, node, lr = f.block("leaf", args("s", "node", "lr"))
    p = f.call("dptr", s, node)
    leaf = f.op("compare.eq", f.load(s, p, 40), f.const(0))
    requires = f.op("compare.eq", f.load(s, p, 32), f.const(1))
    f.branch(f.op("bool.and", leaf, requires), "learning_rate", [s, node, lr], "not_leaf", [s])
    s, node, lr = f.block("learning_rate", args("s", "node", "lr"))
    finite_nonnegative = f.op("compare.le", lr, f.const(0x7f7fffff))
    negative_zero = f.op("compare.eq", lr, f.const(0x80000000))
    f.branch(f.op("bool.or", finite_nonnegative, negative_zero), "layout", [s, node, lr], "unsupported", [s])
    s, node, lr = f.block("layout", args("s", "node", "lr"))
    contiguous = f.call("is_contiguous", s, node)
    f.branch(f.op("compare.eq", contiguous, f.const(1)), "binding", [s, node, lr], "unsupported", [s])
    s, node, lr = f.block("binding", args("s", "node", "lr"))
    gradient = f.call("gradient_binding", s, node)
    error = f.load(s, f.const(0))
    f.branch(f.op("compare.eq", error, f.const(0)), "present", [s, node, lr, gradient], "zero", [])
    s, node, lr, gradient = f.block("present", args("s", "node", "lr", "gradient"))
    f.branch(f.op("compare.eq", gradient, f.const(0)), "yes", [], "version", [s, node, lr, gradient])
    s, node, lr, gradient = f.block("version", args("s", "node", "lr", "gradient"))
    capacity = f.call("version_can_bump", s, node, f.const(1))
    f.branch(f.op("compare.eq", capacity, f.const(1)), "begin", [s, node, lr, gradient], "zero", [])
    s, node, lr, gradient = f.block("begin", args("s", "node", "lr", "gradient"))
    p = f.call("dptr", s, node)
    count = f.load(s, p, 8)
    alpha = f.op("bit.xor", f.call("widen32", lr), f.const(1 << 63))
    f.jump("loop", [s, node, gradient, alpha, count, f.const(0)])
    s, node, gradient, alpha, count, index = f.block("loop", args("s", "node", "gradient", "alpha", "count", "index"))
    f.branch(f.op("compare.lt", index, count), "element", [s, node, gradient, alpha, count, index], "done", [s, node])
    s, node, gradient, alpha, count, index = f.block("element", args("s", "node", "gradient", "alpha", "count", "index"))
    parameter_word = f.call("tget", s, node, index)
    gradient_word = f.call("tget", s, gradient, index)
    value = f.own("value", parameter_word, gradient_word, alpha)
    address = f.call("taddr", s, node, index)
    f.call("typed_store", s, address, f.const(8), value)
    f.jump("loop", [s, node, gradient, alpha, count, f.op("int.add.wrap", index, f.const(1))])
    s, node = f.block("done", args("s", "node"))
    f.ret(f.call("bump_version", s, node))
    d.error(f, "invalid", 9)
    d.error(f, "not_leaf", 5)
    d.error(f, "unsupported", 7)
    d.result(f, "yes", 1)
    d.result(f, "zero", 0)
    result[f.name] = f.done()

    f = F("command_argument", args("s", "opcode", "position", "handle"))
    s, opcode, position, handle = f.start
    selected = f.op("bool.and", f.op("compare.eq", opcode, f.const(9)), f.op("compare.eq", position, f.const(1)))
    f.branch(selected, "lookup", [s, opcode, position, handle], "previous", [s, opcode, position, handle])
    s, opcode, position, handle = f.block("lookup", args("s", "opcode", "position", "handle"))
    node = f.call("rankn_previous_public_node", s, handle)
    f.branch(f.op("compare.ne", node, f.const(0)), "select", [s, opcode, position, handle, node], "zero", [])
    s, opcode, position, handle, node = f.block("select", args("s", "opcode", "position", "handle", "node"))
    match = f.own("selected", s, node)
    f.branch(f.op("compare.eq", match, f.const(1)), "accepted", [node], "previous", [s, opcode, position, handle])
    node, = f.block("accepted", args("node"))
    f.ret(node)
    s, opcode, position, handle = f.block("previous", args("s", "opcode", "position", "handle"))
    f.ret(f.own("previous_command_argument", s, opcode, position, handle))
    d.result(f, "zero", 0)
    result["command_argument"] = f.done().replace("fn " + PREFIX + "command_argument(", "fn command_argument(", 1)

    f = F("sgd", args("s", "node", "lr"))
    s, node, lr = f.start
    match = f.own("selected", s, node)
    f.branch(f.op("compare.eq", match, f.const(1)), "typed", [s, node, lr], "previous", [s, node, lr])
    s, node, lr = f.block("typed", args("s", "node", "lr"))
    f.ret(f.own("step", s, node, lr))
    s, node, lr = f.block("previous", args("s", "node", "lr"))
    f.ret(f.own("previous_sgd", s, node, lr))
    result["sgd"] = f.done().replace("fn " + PREFIX + "sgd(", "fn sgd(", 1)
    return result


def generate(raw):
    need(pin(raw) == dict(bytes=PARENT_BYTES, sha256=PARENT_SHA256), "exact full 2971 parent")
    source = raw.decode()
    before = functions(source)
    need(len(before) == PARENT_FUNCTIONS and PREFIX not in source, "unmodified parent namespace")
    emitted = replacements()
    modified = source
    appended = []
    for name in WRAPPED:
        modified = modified.replace(before[name], emitted[name], 1)
        alias = before[name].replace("fn " + name + "(", "fn " + PREFIX + "previous_" + name + "(", 1)
        appended.append(alias)
    appended.extend(body for name, body in emitted.items() if name not in WRAPPED)
    tail = "".join(appended)
    modified += tail
    recovered = modified[:-len(tail)]
    for name in WRAPPED:
        recovered = recovered.replace(emitted[name], before[name], 1)
    need(recovered == source, "whole source byte inverse")
    after = functions(modified)
    need(len(after) == PARENT_FUNCTIONS + 5, "bounded function additions")
    need({name for name in before if after[name] != before[name]} == set(WRAPPED), "only two original function bodies change")
    arities = {name: len(re.match(r"^fn \w+\(([^)]*)\)", body)[1].split(","))
               if re.match(r"^fn \w+\(([^)]*)\)", body)[1] else 0 for name, body in after.items()}
    edges = {name: set() for name in after}
    external = set()
    old_external = set()
    for name, body in after.items():
        for match in re.finditer(r'\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}', body):
            count = len(match[1].split(",")) if match[1] else 0
            target = match[2]
            if target in after:
                need(count == arities[target], ("native call arity", name, target))
                edges[name].add(target)
            else:
                external.add((target, count))
    for body in before.values():
        for match in re.finditer(r'\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}', body):
            if match[2] not in before:
                old_external.add((match[2], len(match[1].split(",")) if match[1] else 0))
    need(external == old_external, "no new external runtime dependencies")
    active, done = set(), set()

    def visit(name):
        need(name not in active, ("native call cycle", name))
        if name in done:
            return
        active.add(name)
        for target in edges[name]:
            visit(target)
        active.remove(name)
        done.add(name)

    for name in after:
        visit(name)
    report = dict(schema="heptatorch.f64-sgd-source.v1", status="PASS_SOURCE_INVERSE_ONLY",
                  parent=pin(raw), source=pin(modified), functions=len(after),
                  changed_functions=list(WRAPPED), added_functions=[name for name in after if name not in before],
                  whole_parent_inverse=True, native_call_arity_checked=True, native_call_DAG_checked=True,
                  external_ABI_unchanged=True, native_executed=False, fixed_reference_executed=False,
                  learning_rate_wire="unchanged opcode9 binary32 bits, widened exactly to binary64",
                  full_pytorch_rewrite_complete=False)
    return modified, "".join(emitted.values()), report


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    options = parser.parse_args()
    source, delta, report = generate(options.parent.read_bytes())
    options.output.mkdir(parents=True, exist_ok=False)
    (options.output / "aggregate.hepta").write_text(source)
    (options.output / "complete-delta.hepta").write_text(delta)
    (options.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source", "functions")}), flush=True)


if __name__ == "__main__":
    main()
