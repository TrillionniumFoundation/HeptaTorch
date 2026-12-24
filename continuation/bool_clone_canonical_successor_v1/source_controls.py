#!/usr/bin/env python3
"""Restore the exact original canonical Bool store; fixed synthetic imports, SOURCE only."""
import hashlib
import json
import re

U64 = (1 << 64) - 1
NAME = "rankn_clone_common_store"
WIDTHS = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2}
HEADER = re.compile(r"fn " + NAME + r"\(s:mutbuf,node:u64,index:u64,word:u64\) -> \(u64\) effects\(read,write,trap\) entry\(start\)")
BLOCK = re.compile(r"block ([A-Za-z0-9_]+)\(([^)]*)\)")
VALUE = re.compile(r"  ([A-Za-z0-9_]+):(u64|bool) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (.*))?")
EDGE = re.compile(r"([A-Za-z0-9_]+)\(([^)]*)\)")


def need(ok, label):
    if not ok:
        raise ValueError(label)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def arguments(text):
    return [] if not text else text.split(",")


def program(raw):
    text = raw.decode("ascii")
    lines = text.splitlines()
    need(lines and HEADER.fullmatch(lines[0]) and lines[-1] == "end", "one exact store function and ABI")
    blocks, current = {}, None
    for line in lines[1:-1]:
        match = BLOCK.fullmatch(line)
        if match:
            name, args = match.groups()
            need(name not in blocks, "unique block")
            typed = [part.split(":") for part in arguments(args)]
            need(all(len(part) == 2 and part[1] in ("mutbuf", "u64", "bool") for part in typed),
                 "typed block parameters")
            need(len({part[0] for part in typed}) == len(typed), "unique block parameters")
            blocks[name] = (typed, [])
            current = blocks[name][1]
        else:
            need(current is not None and line.startswith("  "), "instruction inside block")
            current.append(line)
    need(list(blocks) == ["start", "offset", "write", "corrupt"], "original four blocks")
    return blocks


class Imports:
    def __init__(self, dtype, available, encoded, store_result):
        self.dtype, self.available, self.encoded = dtype, available, encoded
        self.store_result = store_result
        self.calls, self.stores, self.error = [], [], None

    def __call__(self, name, args):
        self.calls.append(dict(function=name, args=[hex(v) if type(v) is int else v for v in args]))
        need(args and args[0] == "STATE" or name == "dtype_width", "original import state")
        if name == "rankn_clone_common_available":
            need(args == ["STATE", 37], "available target")
            return self.available
        if name == "dptr":
            need(args == ["STATE", 37], "descriptor target")
            return 4096
        if name == "r43_local_getw_scan3920v1_08":
            need(len(args) == 2 and args[1] in (4096, 4672, 4112), "only original descriptor fields")
            return {4096: 5, 4672: self.dtype, 4112: 16384}[args[1]]
        if name == "rankn_shape_base":
            need(args == ["STATE", 37], "source shape target")
            return 8192
        if name == "rankn_stride_base":
            need(args == ["STATE", 37], "source stride target")
            return 12288
        if name == "rankn_checked_linear_offset":
            need(args == ["STATE", 5, 8192, 12288, 3, self.available], "complete original offset import")
            return self.encoded
        if name == "dtype_width":
            need(args == [self.dtype] and self.dtype in WIDTHS, "fixed admitted scalar dtype")
            return WIDTHS[self.dtype]
        if name == "typed_store":
            need(len(args) == 4 and type(args[1]) is int and type(args[2]) is int
                 and type(args[3]) is int, "typed whole storage call")
            self.stores.append(dict(address=args[1], width=args[2],
                                    word_hex=args[3].to_bytes(8, "little").hex(),
                                    physical_hex=(args[3] & ((1 << (args[2] * 8)) - 1))
                                    .to_bytes(args[2], "little").hex()))
            return self.store_result
        if name == "terror":
            need(args == ["STATE", 9], "unchanged corrupt status")
            self.error = 9
            return 0
        raise ValueError("unexpected store import " + name)


def run(raw, dtype, word, *, available=17, encoded=4, store_result=1):
    need(type(dtype) is int and dtype in WIDTHS and type(word) is int and 0 <= word <= U64,
         "finite complete input word")
    blocks = program(raw)
    imports = Imports(dtype, available, encoded, store_result)
    block, supplied, visits = "start", ["STATE", 37, 3, word], []
    for _ in range(8):
        need(block in blocks, "known destination block")
        parameters, lines = blocks[block]
        need(len(supplied) == len(parameters), "complete branch arity")
        values = {}
        for (name, typ), value in zip(parameters, supplied):
            need((typ == "mutbuf" and value == "STATE") or
                 (typ == "bool" and type(value) is bool) or
                 (typ == "u64" and type(value) is int and 0 <= value <= U64),
                 "typed block input")
            values[name] = value
        visits.append(block)
        transferred = False
        for position, line in enumerate(lines):
            match = VALUE.fullmatch(line)
            if match:
                name, typ, op, operands, attribute = match.groups()
                need(name not in values, "SSA value assigned once per block")
                args = [values[n] for n in arguments(operands)]
                attrs = {} if attribute is None else json.loads(attribute)
                if op == "const":
                    need(not args and list(attrs) == ["value"] and type(attrs["value"]) is int,
                         "whole integer constant")
                    result = attrs["value"]
                elif op == "call":
                    need(list(attrs) == ["function"], "exact import attribute")
                    result = imports(attrs["function"], args)
                elif op.startswith("compare."):
                    need(not attrs and len(args) == 2 and all(type(x) is int for x in args),
                         "unsigned comparison")
                    suffix = op[len("compare."):]
                    need(suffix in ("eq", "ne"), "original comparison domain")
                    result = args[0] == args[1] if suffix == "eq" else args[0] != args[1]
                elif op in ("int.add.wrap", "int.sub.wrap", "int.mul.wrap"):
                    need(not attrs and len(args) == 2 and all(type(x) is int for x in args),
                         "whole unsigned arithmetic")
                    result = ((args[0] + args[1]) if op == "int.add.wrap" else
                              (args[0] - args[1]) if op == "int.sub.wrap" else
                              (args[0] * args[1])) & U64
                elif op == "select":
                    need(not attrs and len(args) == 3 and type(args[0]) is bool
                         and type(args[1]) is type(args[2]), "typed select")
                    result = args[1] if args[0] else args[2]
                else:
                    raise ValueError("unexpected exact store instruction " + op)
                need((typ == "bool" and type(result) is bool) or
                     (typ == "u64" and type(result) is int and 0 <= result <= U64),
                     "typed complete result")
                values[name] = result
                continue
            if line.startswith("  ret("):
                need(position == len(lines) - 1 and line.endswith(")"), "terminal return")
                names = arguments(line[6:-1])
                need(len(names) == 1 and type(values[names[0]]) is int, "one unsigned result")
                return dict(result=values[names[0]], calls=imports.calls, stores=imports.stores,
                            error=imports.error, blocks=visits)
            if line.startswith("  branch "):
                need(position == len(lines) - 1, "terminal branch")
                cond, yes, no = line[len("  branch "):].split(" ")
                need(type(values[cond]) is bool, "boolean branch")
                edge = EDGE.fullmatch(yes if values[cond] else no)
                need(edge is not None, "whole branch destination")
                block, operands = edge.groups()
                supplied = [values[n] for n in arguments(operands)]
                transferred = True
                break
            raise ValueError("unparsed exact store line")
        need(transferred, "every source block returns or transfers")
    raise ValueError("fixed acyclic store exceeded block bound")


def observe(before, after):
    rows = []
    for word in range(256):
        old, new = run(before, 1, word), run(after, 1, word)
        expected = int(word != 0)
        need(old["result"] == new["result"] == 1 and old["error"] is new["error"] is None,
             "boolean store succeeds")
        need(old["stores"] == [dict(address=16387, width=1,
                                    word_hex=word.to_bytes(8, "little").hex(),
                                    physical_hex=bytes([word]).hex())],
             "entire retained wrong raw-store behavior")
        need(new["stores"] == [dict(address=16387, width=1,
                                    word_hex=expected.to_bytes(8, "little").hex(),
                                    physical_hex=bytes([expected]).hex())],
             "restored original canonical Bool store")
        need(old["calls"][:-1] == new["calls"][:-1] and old["blocks"] == new["blocks"],
             "all admission and address import calls retained")
        need(old["calls"][-1]["args"][:3] == new["calls"][-1]["args"][:3],
             "same output address and width")
        rows.append(dict(kind="bool_byte", word_hex=word.to_bytes(8, "little").hex(),
                         original=old, candidate=new))
    bit_patterns = (0, 1, 0x80, 0xFFFF, 0x80000000, 0x7FC12345,
                    0x8000000000000000, 0x7FF8123456789ABC, U64)
    for dtype in (0, 2, 4, 5, 6):
        for word in bit_patterns:
            old, new = run(before, dtype, word), run(after, dtype, word)
            need(old == new and new["result"] == 1, "every non-Bool source path remains exact")
            need(new["stores"][0]["physical_hex"] ==
                 (word & ((1 << (WIDTHS[dtype] * 8)) - 1)).to_bytes(WIDTHS[dtype], "little").hex(),
                 "independent same-width byte selection")
            rows.append(dict(kind="other_dtype", dtype=dtype, word_hex=word.to_bytes(8, "little").hex(),
                             original=old, candidate=new))
    for label, arguments_ in (("unavailable", dict(available=0)),
                              ("invalid_offset", dict(encoded=0)),
                              ("store_refusal", dict(store_result=0))):
        old, new = run(before, 1, 0, **arguments_), run(after, 1, 0, **arguments_)
        need(old == new and new["result"] == 0, "all original failure paths remain exact")
        if label != "store_refusal":
            need(new["error"] == 9 and new["stores"] == [], "guard fails before any write")
        else:
            need(new["error"] is None and len(new["stores"]) == 1, "original store result propagation")
        rows.append(dict(kind=label, original=old, candidate=new))
    need(len(rows) == 304, "complete source population 256 plus 45 plus 3")
    return rows


def verify_clone_functions(before_functions, after_functions):
    before, after = before_functions[NAME], after_functions[NAME]
    need(isinstance(before, bytes) and isinstance(after, bytes) and before != after, "complete actual bodies")
    observations = observe(before, after)
    changed = [row for row in observations if row["kind"] == "bool_byte"
               and row["original"]["stores"] != row["candidate"]["stores"]]
    need(len(changed) == 254, "exactly noncanonical Bool bytes change")
    mutants = [
        ("retained_wrong_raw_store", before),
        ("wrong_word", after.replace(b"call(wr_s,at,width,stored_word)", b"call(wr_s,at,width,width)")),
        ("wrong_offset", after.replace(b"int.sub.wrap(wr_encoded,one)", b"int.add.wrap(wr_encoded,one)")),
        ("bypass_available_guard", after.replace(b"compare.ne(available,zero)", b"compare.eq(available,zero)")),
        ("bypass_offset_guard", after.replace(b"compare.ne(encoded,of_zero)", b"compare.eq(encoded,of_zero)")),
    ]
    controls = []
    for name, raw in mutants:
        need(raw != after, "material whole-source mutant")
        try:
            observe(before, raw)
        except (ValueError, KeyError, TypeError) as error:
            controls.append(dict(name=name, complete_identity=identity(raw),
                                 expected_rejection=True, error_type=type(error).__name__,
                                 error_message=str(error)))
        else:
            raise ValueError("mutated actual source unexpectedly admitted " + name)
    return dict(schema="heptatorch.bool-clone.canonical-store-source-controls.v1",
                status="PASS_COMPLETE_CANONICAL_BOOL_CLONE_STORE_SOURCE_CONTROLS",
                before=identity(before), after=identity(after),
                observations=observations, observation_total=304,
                boolean_bytes=256, changed_boolean_bytes=254,
                unchanged_non_boolean_paths=45, original_failure_paths=3,
                mutation_controls=controls, all_five_mutations_rejected=True,
                source_semantics_only=True, synthetic_imports=True,
                restores_original_canonical_store=True, prior_raw_store_rejected=True,
                actual_HIA_execution=False, actual_Torch_execution=False,
                actual_Owner_observed=False, native_numeric_qualification=False,
                full_pytorch_rewrite=False)
