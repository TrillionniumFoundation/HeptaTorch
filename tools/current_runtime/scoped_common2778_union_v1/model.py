#!/usr/bin/env python3
"""Pure integer/control-flow checks of the complete scoped223 HIA source."""
import re


MASK = (1 << 64) - 1


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


class Machine:
    def __init__(self, bodies, hooks):
        self.bodies = bodies
        self.hooks = hooks
        self.cache = {}

    def parse(self, name):
        if name in self.cache:
            return self.cache[name]
        raw = self.bodies[name].decode("ascii")
        header = re.match(r"^fn \w+\([^)]*\) -> \(([^)]*)\).* entry\((\w+)\)\n", raw)
        need(header is not None, "whole source-model function header")
        blocks, block = {}, None
        for line in raw[header.end():].rstrip("\n").split("\n"):
            if line == "end":
                continue
            found = re.fullmatch(r"block (\w+)\(([^)]*)\)", line)
            if found:
                need(found[1] not in blocks, "unique source-model block")
                block = dict(arguments=[part.split(":")[0] for part in found[2].split(",")] if found[2] else [],
                             lines=[])
                blocks[found[1]] = block
            else:
                need(block is not None and line.startswith("  "), "complete source-model statement")
                block["lines"].append(line[2:])
        result = dict(entry=header[2], blocks=blocks)
        self.cache[name] = result
        return result

    def execute(self, name, arguments, trace=None, budget=None):
        if trace is None:
            trace = []
        if budget is None:
            budget = [100000]
        if name in self.hooks:
            trace.append(name)
            return self.hooks[name](*arguments)
        function = self.parse(name)
        at = function["entry"]
        while True:
            block = function["blocks"][at]
            need(len(arguments) == len(block["arguments"]), "exact source-model block ABI")
            local = dict(zip(block["arguments"], arguments))
            def values(encoded):
                names = encoded.split(",") if encoded else []
                need(all(value in local for value in names), "defined source-model operands")
                return [local[value] for value in names]
            next_block = False
            for line in block["lines"]:
                budget[0] -= 1
                need(budget[0] >= 0, "finite source-model instruction budget")
                result = re.fullmatch(r"ret\(([^)]*)\)", line)
                if result:
                    returned = values(result[1])
                    need(len(returned) == 1, "one source-model result")
                    return returned[0]
                jump = re.fullmatch(r"jump (\w+)\(([^)]*)\)", line)
                if jump:
                    at, arguments, next_block = jump[1], values(jump[2]), True
                    break
                branch = re.fullmatch(r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)", line)
                if branch:
                    choice = local[branch[1]]
                    need(type(choice) is bool, "exact source-model branch boolean")
                    at = branch[2] if choice else branch[4]
                    arguments = values(branch[3] if choice else branch[5])
                    next_block = True
                    break
                assignment = re.fullmatch(r"(\w+|_)(?::(\w+))? = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?", line)
                need(assignment is not None, "known complete source-model instruction")
                output, dtype, operation, encoded, attributes = assignment.groups()
                operands = values(encoded)
                if operation == "const":
                    number = re.fullmatch(r'\{"value":(-?\d+)\}', attributes or "")
                    need(number is not None, "exact arbitrary-precision source integer")
                    value = bool(int(number[1])) if dtype == "bool" else int(number[1])
                elif operation == "call":
                    callee = re.fullmatch(r'\{"function":"([^"]+)"\}', attributes or "")
                    need(callee is not None, "exact source-model callee")
                    value = self.execute(callee[1], operands, trace, budget)
                elif operation == "compare.eq":
                    value = operands[0] == operands[1]
                elif operation == "compare.ne":
                    value = operands[0] != operands[1]
                elif operation == "compare.lt":
                    value = operands[0] < operands[1]
                elif operation == "compare.le":
                    value = operands[0] <= operands[1]
                elif operation == "compare.gt":
                    value = operands[0] > operands[1]
                elif operation == "compare.ge":
                    value = operands[0] >= operands[1]
                elif operation == "bool.and":
                    value = operands[0] and operands[1]
                elif operation == "bool.or":
                    value = operands[0] or operands[1]
                elif operation == "bool.not":
                    value = not operands[0]
                elif operation == "bit.or":
                    value = operands[0] | operands[1]
                elif operation == "bit.and":
                    value = operands[0] & operands[1]
                elif operation == "int.add.wrap":
                    value = (operands[0] + operands[1]) & MASK
                elif operation == "int.sub.wrap":
                    value = (operands[0] - operands[1]) & MASK
                elif operation == "int.mul.wrap":
                    value = (operands[0] * operands[1]) & MASK
                elif operation == "int.mul.checked":
                    value = operands[0] * operands[1]
                    need(0 <= value <= MASK, "source-model checked multiplication")
                elif operation == "int.div.checked":
                    need(operands[1] != 0, "source-model checked division")
                    value = operands[0] // operands[1]
                elif operation == "int.cast":
                    widths = {"u8": 8, "u32": 32, "u64": 64, "usize": 64}
                    need(dtype in widths and attributes == '{"mode":"wrap"}', "source-model wrapping cast")
                    value = operands[0] & ((1 << widths[dtype]) - 1)
                elif operation == "select":
                    value = operands[1] if operands[0] else operands[2]
                elif operation == "buffer.len":
                    value = operands[0]["length"]
                else:
                    raise ValueError("unsupported source-model instruction: " + operation)
                if output != "_":
                    local[output] = value
            need(next_block, "source-model complete terminator")


def check(original, current):
    families = [0, 217, 220, 223, 224, 1, 256, 473, 476, 479, MASK]
    opcodes = [0, 57, 168, 217, 218, 220, 221, 223, 229, 2300, 60011, 60027, 60028, 60029, MASK]
    versions = [0, 1, 2, 3, MASK]
    variants = [(opcode, version) for opcode in opcodes for version in versions]
    hooks = {"getw": lambda buffer, at: buffer.get(at, 0),
             "getr": lambda buffer, at: buffer.get(at, 0)}
    machine, previous = Machine(current, hooks), Machine(original, hooks)
    def frame(vm, name, family, requests):
        data, state = {8: len(requests)}, {4088: family}
        for index, (opcode, version) in enumerate(requests):
            data[32 + 64*index] = opcode
            data[40 + 64*index] = version
        return vm.execute(name, [data, state])
    def model(family, requests):
        if family not in (0, 217, 220, 223):
            return MASK
        selected, changed = family, False
        for opcode, version in requests:
            chosen = (217 if opcode in (168, 217, 218) else
                      220 if opcode in (220, 221) else
                      223 if opcode == 2300 and version == 1 else 0)
            if not chosen:
                continue
            if selected != 0 and selected != chosen:
                return MASK
            selected, changed = chosen, True
        return selected | 256 if changed else selected
    frame_cases = 0
    for family in families:
        for requests in [[], *[[variant] for variant in variants]]:
            need(frame(machine, "scoped2778_frame_family", family, requests) == model(family, requests),
                 "whole actual source frame classifier equals independent integer rule")
            frame_cases += 1
        for left in variants:
            for right in variants:
                requests = [left, right]
                need(frame(machine, "scoped2778_frame_family", family, requests) == model(family, requests),
                     "whole actual two-record source classifier equals independent integer rule")
                frame_cases += 1
    inherited = [row for row in variants if row != (2300, 1)]
    old_cases = 0
    for family in (0, 217, 220):
        for requests in [[], *[[row] for row in inherited], *[[left, right] for left in inherited for right in inherited]]:
            need(frame(machine, "scoped2778_frame_family", family, requests)
                 == frame(previous, "ua_frame_family", family, requests),
                 "all inherited actual opcode versions retain whole main classification")
            old_cases += 1
    need(frame(machine, "scoped2778_frame_family", 0, [(221, 1), (218, 1)]) == MASK,
         "unactivated case12 remains a refusal; coexistence is not qualified here")
    header_cases = 0
    for prior in (0, 1, 7, 9, MASK):
        for size in (0, 4096):
            for family in families:
                buffer = {"length": size, 4088: family}
                vm = Machine(current, {"getw": lambda b, at: b.get(at, 0),
                                       "ua2019_state_header": lambda b: prior})
                actual = vm.execute("state_header", [buffer])
                expected = prior if prior != 0 else 0 if size == 0 or family in (0, 217, 220, 223) else 7
                need(actual == expected, "complete old state-header precedence and strict mode domain")
                header_cases += 1
    admission_cases = 0
    for name in ("u1542_rankn_adview_descriptor_valid", "u1542_rankn_adview_public_state_valid",
                 "u1542_rankn_adview_or_original_descriptor_valid"):
        for family in families:
            for prior in (0, 1, 7, 9, MASK):
                for fallback in (0, 1, 2, MASK):
                    trace = []
                    vm = Machine(current, {"ua_family": lambda b: family,
                        "scoped2778_previous_"+name: lambda b, node: prior,
                        "cross217220_source_leaf": lambda b, node, scratch: fallback})
                    actual = vm.execute(name, [{}, 1], trace)
                    expected = int(fallback != 0) if prior == 0 and family == 223 else prior
                    need(actual == expected and ("cross217220_source_leaf" in trace) == (prior == 0 and family == 223),
                         "every raw prior admission result and only the declared fallback route")
                    admission_cases += 1
    release_cases = 0
    for name, target in (("tensor_row_release", "tb221_tensor_release"),
                         ("dtype_original_graph_node_release", "tb221_graph_node_release_ordered")):
        for family in families:
            for valid in (0, 1, 2, MASK):
                trace = []
                vm = Machine(current, {"ua_family": lambda b: family,
                    "cross217220_chain_leaf": lambda b, node, scratch: valid,
                    target: lambda b, node: 41,
                    "scoped2778_previous_"+name: lambda b, node: 37})
                actual = vm.execute(name, [{}, 1], trace)
                selected = family == 223 and valid != 0
                need(actual == (41 if selected else 37) and (target in trace) == selected,
                     "only a fully scoped valid chain selects the original typed release")
                release_cases += 1
    shape_cases = 0
    for family in families:
        for valid in (0, 1, 2, MASK):
            vm = Machine(current, {"ua_family": lambda b: family,
                "cross217220_canonical": lambda b, node: valid,
                "ua2077_gradient_shape_matches": lambda b, left, right: 31,
                "scoped2778_previous_gradient_shape_matches": lambda b, left, right: 17})
            need(vm.execute("gradient_shape_matches", [{}, 1, 2]) == (31 if family == 223 and valid == 1 else 17),
                 "only exact canonical223 descriptors select the proven shape route")
            shape_cases += 1
    metadata_cases = 0
    for family in families:
        vm = Machine(current, {"ua_family": lambda b: family,
            "scoped2778_metadata": lambda b, node: 19,
            "scoped2778_previous_tb221_metadata": lambda b, node: 11})
        need(vm.execute("tb221_metadata", [{}, 1]) == (19 if family == 223 else 11),
             "dual-tag parser is restricted to exact scoped223")
        metadata_cases += 1
    rejected_future225 = frame(machine, "scoped2778_frame_family", 225, []) == MASK
    need(rejected_future225, "separate proposed225 successor is not silently admitted")
    return dict(frameCases=frame_cases, oldFrameDifferentialCases=old_cases,
        headerCases=header_cases, admissionCases=admission_cases, releaseCases=release_cases,
        shapeCases=shape_cases, metadataCases=metadata_cases,
        unactivated_case12_still_refused=True, separate225_not_admitted=rejected_future225,
        pure_source_model_only=True, native_executed=False)
