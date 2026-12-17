#!/usr/bin/env python3
"""Emit the fixed reference's Z0 tanh arithmetic using public glibc coefficients.

Coefficient source: glibc-2.41, svml_d_tanh8_core_avx512.S, LGPL-2.1-or-later.
The complete original source, copyright and license accompany this generator.
No tensor observations or native-library coefficient bytes are read here.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct

HERE = Path(__file__).resolve().parent
NAME = "f64ad_precise_tanh_word"
PARENT = dict(bytes=10069571, sha256="f885d6362c2b5c04b160a857ce161b132f91d32d71b479e28daefeeb1dbd6007")
ORIGINAL_SHA256 = "33a8071dca205d266ac4586b4a94d8c84bc667abbe721aadde09e8986779f72e"
PUBLIC_FILE = "glibc-2.41-svml_d_tanh8_core_avx512.S"
PUBLIC_SHA256 = "83efa33b1e91c7c71536fda7699038b639457eceb77e1b9d6117d828c47ea30f"
PUBLIC_GIT_BLOB = "763d0de2260e7d87139241770bf2b141d78e5bd0"
TABLE_SHA256 = "0600eec6c3a0af2eb2dca7d3fdb1a4ab2359c2bb04dade0d9817df3ea343f458"
PATTERN = r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n"


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    raw = raw.encode() if isinstance(raw, str) else raw
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def functions(text):
    matches = list(re.finditer(PATTERN, text, re.M))
    result = {match[1]: match[0] for match in matches}
    need(len(result) == len(matches) == len(re.findall(r"^fn ", text, re.M)), "complete unique functions")
    return result


class Function:
    def __init__(self):
        self.lines, self.labels, self.edges, self.counter = [], {}, [], 0

    def block(self, label, names):
        need(label not in self.labels, "unique block")
        self.labels[label] = len(names)
        arguments = [label + "_" + name for name in names]
        self.lines.append("block " + label + "(" + ",".join(x + ":u64" for x in arguments) + ")")
        return arguments

    def emit(self, operation, values=(), attrs=None, kind="u64"):
        self.counter += 1
        name = "nz" + str(self.counter)
        line = "  " + name + ":" + kind + " = " + operation + "(" + ",".join(values) + ")"
        if attrs is not None:
            line += " " + json.dumps(attrs, separators=(",", ":"))
        self.lines.append(line)
        return name

    def const(self, value):
        return self.emit("const", attrs=dict(value=value))

    def call(self, name, *values):
        return self.emit("call", values, dict(function=name))

    def op(self, name, *values):
        return self.emit(name, values, kind="bool" if name.startswith("compare.") else "u64")

    def branch(self, condition, left, lv, right, rv):
        self.edges.extend([(left, len(lv)), (right, len(rv))])
        self.lines.append("  branch " + condition + " " + left + "(" + ",".join(lv) + ") "
                          + right + "(" + ",".join(rv) + ")")

    def jump(self, label, values):
        self.edges.append((label, len(values)))
        self.lines.append("  jump " + label + "(" + ",".join(values) + ")")

    def ret(self, value):
        self.lines.append("  ret(" + value + ")")

    def done(self):
        need(all(self.labels.get(name) == count for name, count in self.edges), "all block arities")
        need(all(count <= 16 for count in self.labels.values()), "pinned HIA block parameter limit")
        return ("fn " + NAME + "(start_x:u64) -> (u64) effects(read,write,trap) entry(start)\n"
                + "\n".join(self.lines) + "\nend\n")


def coefficients():
    raw = (HERE / PUBLIC_FILE).read_bytes()
    need(pin(raw) == dict(bytes=21259, sha256=PUBLIC_SHA256), "complete fixed public source")
    need(hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == PUBLIC_GIT_BLOB,
         "exact upstream public Git object")
    text = raw.decode().split("__svml_dtanh_data_internal:", 1)[1]
    quad_lines = re.findall(r"^\s*\.quad\s+([^\n]+)", text, re.M)
    table = [int(x, 16) for line in quad_lines for x in re.findall(r"0x[0-9A-Fa-f]+", line)][:304]
    need(len(table) == 19 * 16, "all nineteen columns and sixteen public intervals")
    packed = struct.pack("<304Q", *table)
    need(pin(packed)["sha256"] == TABLE_SHA256, "complete public coefficient identity")
    return table, pin(raw), pin(packed)


def kernel(table):
    f = Function(); x, = f.block("start", ["x"])
    magnitude = f.op("bit.and", x, f.const(0x7fffffffffffffff))
    f.branch(f.op("compare.gt", magnitude, f.const(0x7ff0000000000000)), "nan", [x],
             "infinity_test", [x, magnitude])
    x, = f.block("nan", ["x"]); f.ret(f.call("add64", x, x))
    x, magnitude = f.block("infinity_test", ["x", "magnitude"])
    f.branch(f.op("compare.eq", magnitude, f.const(0x7ff0000000000000)), "infinity", [x],
             "interval", [x, magnitude])
    x, = f.block("infinity", ["x"])
    f.ret(f.op("bit.or", f.op("bit.and", x, f.const(1 << 63)), f.const(0x3ff0000000000000)))
    x, magnitude = f.block("interval", ["x", "magnitude"])
    high = f.op("bit.and", f.op("int.shr.checked", magnitude, f.const(32)), f.const(0x7ff80000))
    minimum, maximum = f.const(0x3fc00000), f.const(0x780000)
    delta = f.op("int.sub.wrap", high, minimum)
    delta = f.emit("select", (f.op("compare.lt", high, minimum), f.const(0), delta))
    delta = f.emit("select", (f.op("compare.gt", delta, maximum), maximum, delta))
    index = f.op("int.shr.checked", delta, f.const(19))
    f.jump("range_0_15", [x, magnitude, index])

    def evaluate(x, magnitude, values):
        center, high, low = values[:3]; terms = values[3:]
        reduced = f.call("sub64", magnitude, center)
        p = terms[-1]
        for term in reversed(terms[1:-1]):
            p = f.call("native_elu_fma64", p, reduced, term)
        # Preserve every rounded operation in the split-constant reconstruction.
        p = f.call("mul64", p, reduced)
        p = f.call("native_elu_fma64", p, reduced, low)
        p = f.call("native_elu_fma64", reduced, terms[0], p)
        p = f.call("add64", p, high)
        f.ret(f.op("bit.or", p, f.op("bit.and", x, f.const(1 << 63))))

    def select(low, high):
        x, magnitude, index = f.block("range_" + str(low) + "_" + str(high), ["x", "magnitude", "index"])
        if low == high:
            # Constants stay in the selected block: HIA admits at most sixteen
            # block parameters, while this public polynomial has nineteen words.
            evaluate(x, magnitude, [f.const(table[column * 16 + low]) for column in range(19)])
            return
        middle = (low + high) // 2
        f.branch(f.op("compare.le", index, f.const(middle)), "range_" + str(low) + "_" + str(middle),
                 [x, magnitude, index], "range_" + str(middle + 1) + "_" + str(high), [x, magnitude, index])
        select(low, middle); select(middle + 1, high)

    select(0, 15)
    return f.done()


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    options = parser.parse_args()
    raw = options.parent.read_bytes(); need(pin(raw) == PARENT, "exact complete integrated 3070 parent")
    text = raw.decode(); before = functions(text)
    need(len(before) == 3070 and pin(before[NAME])["sha256"] == ORIGINAL_SHA256, "unchanged original full tanh body")
    table, public, coefficient_pin = coefficients(); replacement = kernel(table)
    source = text.replace(before[NAME], replacement, 1)
    need(source.count(replacement) == 1 and source.replace(replacement, before[NAME], 1) == text,
         "whole exact source inverse")
    after = functions(source)
    need(list(before) == list(after) and [name for name in before if before[name] != after[name]] == [NAME],
         "only one complete mathematical function changes")
    arities = {name: len(re.match(r"^fn \w+\(([^)]*)\)", body)[1].split(","))
               if re.match(r"^fn \w+\(([^)]*)\)", body)[1] else 0 for name, body in after.items()}
    edges = {name: set() for name in after}; external = set(); old_external = set()
    for name, body in after.items():
        for match in re.finditer(r'\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}', body):
            target = match[2]; count = len(match[1].split(",")) if match[1] else 0
            if target in after:
                need(count == arities[target], ("native call arity", name, target)); edges[name].add(target)
            else:
                external.add((target, count))
    for body in before.values():
        for match in re.finditer(r'\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}', body):
            if match[2] not in before:
                old_external.add((match[2], len(match[1].split(",")) if match[1] else 0))
    need(external == old_external, "no external ABI changes or new runtime dependencies")
    active, done = set(), set()

    def visit(name):
        need(name not in active, ("native call cycle", name))
        if name in done:
            return
        active.add(name)
        for child in edges[name]:
            visit(child)
        active.remove(name); done.add(name)

    for name in after:
        visit(name)
    report = dict(schema="heptatorch.current3070.f64-tanh-z0.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
                  parent=pin(raw), source=pin(source), functions=len(after), changed_functions=[NAME],
                  added_functions=[], removed_functions=[], whole_parent_inverse=True,
                  original_kernel=pin(before[NAME]), replacement_kernel=pin(replacement),
                  public_source=public, public_git_blob=PUBLIC_GIT_BLOB, public_coefficients=coefficient_pin,
                  public_license="LGPL-2.1-or-later", public_intervals=16, public_coefficient_words=304,
                  native_call_arity_checked=True, native_call_DAG_checked=True, external_ABI_unchanged=True,
                  source_only=True, native_executed=False, actual_oracle_inputs_read_by_producer=False,
                  native_library_coefficients_read_by_producer=False, fixed_profile="ATen AVX2 with actual MKL Z0 HA tanh",
                  other_MKL_math_profiles_qualified=False, full_pytorch_rewrite_complete=False)
    import importlib.util
    import stat
    import sys
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "isolated original arithmetic generation")
    inverse_raw = (HERE / "composer-inverse.json").read_bytes()
    inverse = json.loads(inverse_raw)
    basis = (HERE / "basis-compose.py").read_bytes()
    need(pin(basis) == inverse["basis"], "whole original source generator")
    restored = Path(__file__).read_text()
    for change in reversed(inverse["edits"]):
        need(restored.count(change["after"]) == change["count"], "counted full generator inverse")
        restored = restored.replace(change["after"], change["before"])
    need(restored.encode() == basis, "every original arithmetic and admission predicate recovered")
    checker_path = HERE / "basis-source-checker.py"
    need(pin(checker_path.read_bytes()) == dict(bytes=9493, sha256="9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"), "unchanged complete source checker")
    spec = importlib.util.spec_from_file_location("tanh3070_original_checker", checker_path)
    checker = importlib.util.module_from_spec(spec); spec.loader.exec_module(checker)
    for name, body in after.items():
        checker.check_function(name, body.encode("ascii"))
    need((HERE / "original-kernel.hepta").read_bytes() == before[NAME].encode(), "whole original current tanh body")
    need((HERE / "complete-delta.hepta").read_bytes() == replacement.encode(), "unmodified full public-coefficient generator output")
    need(options.parent.read_bytes() == raw, "whole current parent unchanged")
    inputs = {}
    for path in sorted(HERE.iterdir()):
        need(path.is_file() and not path.is_symlink() and stat.S_ISREG(path.lstat().st_mode), "ordinary complete source package")
        inputs[str(path)] = pin(path.read_bytes())
    report.update(complete_parent_inverse=True, all_function_SSA_and_block_arities_checked=True,
                  original_composer_full_inverse=True, original_math_generator_unchanged=True,
                  original_admission_predicates_unchanged=True, inputs=inputs,
                  runtime_qualified=False, numerical_qualification_transferred=False,
                  original_unchanged_functions=len(before)-1)
    options.output.mkdir(parents=True, exist_ok=False)
    (options.output / "aggregate.hepta").write_text(source)
    (options.output / "complete-delta.hepta").write_text(replacement)
    (options.output / "original-kernel.hepta").write_text(before[NAME])
    (options.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source", "functions", "changed_functions")}), flush=True)


if __name__ == "__main__":
    main()
