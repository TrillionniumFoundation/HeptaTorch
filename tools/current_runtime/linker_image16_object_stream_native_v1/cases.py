"""Finite compiler-authored relocation populations; no hand-authored ELF objects."""
import re
import struct

MIB = 1 << 20
COUNTS = (32767, 32768, 32769)
WORKERS = 12
FUNCTIONS_PER_WORKER = 3
CALLS_PER_FUNCTION = 900
ROOT_TARGETS = tuple("worker_" + str(i) + "_" + str(j)
                     for i in range(WORKERS) for j in range(FUNCTIONS_PER_WORKER)) + ("worker_tail",)
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\(", re.M)
CALL = re.compile(rb'\{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}')


def need(ok, why):
    if not ok:
        raise ValueError(why)


def leaf(wrong_abi=False):
    param = "u16" if wrong_abi else "u8"
    body = ('  answer:u8 = const() {"value":0}\n' if wrong_abi else
            '  one:u8 = const() {"value":1}\n  answer:u8 = int.add.wrap(x,one)\n')
    return ("hia-asm.v1 hepta.hia.program.v8 stream_capacity_leaf\nexports(capacity_leaf)\n"
            "fn capacity_leaf(x:" + param + ") -> (u8) effects() entry(b0)\n"
            "block b0(x:" + param + ")\n" + body + "  ret(answer)\nend\n").encode()


def chain_function(name, calls):
    need(1 <= calls <= 900, "bounded ordinary function call population")
    rows = ["fn " + name + "(x:u8) -> (u8) effects() entry(b0)",
            "block b0(x:u8)"]
    previous = "x"
    for index in range(calls):
        result = "v" + str(index)
        rows.append("  " + result + ":u8 = call(" + previous + ') {"function":"capacity_leaf"}')
        previous = result
    rows.extend(["  ret(" + previous + ")", "end"])
    return "\n".join(rows) + "\n"


def worker(index, tail_calls=None):
    names = ("worker_tail",) if tail_calls is not None else tuple(
        "worker_" + str(index) + "_" + str(j) for j in range(FUNCTIONS_PER_WORKER))
    count = tail_calls if tail_calls is not None else CALLS_PER_FUNCTION
    prefix = ("hia-asm.v1 hepta.hia.program.v8 stream_capacity_" + str(index) + "\n"
              "exports(" + ",".join(names) + ")\n"
              "fn capacity_leaf(x:u8) -> (u8) effects() external()\n")
    return (prefix + "".join(chain_function(name, count) for name in names)).encode()


def entry():
    rows = ["hia-asm.v1 hepta.hia.program.v8 stream_capacity_entry", "exports(step,close)"]
    rows.extend("fn " + name + "(x:u8) -> (u8) effects() external()" for name in ROOT_TARGETS)
    rows.extend([
        "fn step(s:readbuf,o:mutbuf,state:buffer,entropy:readbuf) -> (buffer,u32) effects(alloc,read,write,trap) entry(b0)",
        "block b0(s:readbuf,o:mutbuf,state:buffer,entropy:readbuf)",
        '  z:usize = const() {"value":0}', "  value:u8 = buffer.load(s,z)"])
    previous = "value"
    for index, name in enumerate(ROOT_TARGETS):
        result = "v" + str(index)
        rows.append("  " + result + ":u8 = call(" + previous + ') {"function":"' + name + '"}')
        previous = result
    rows.extend(['  zero:u8 = const() {"value":0}', "  _ = buffer.fill(o,zero)",
                 "  _ = buffer.store(o,z," + previous + ")", '  size:u32 = const() {"value":32}',
                 "  ret(state,size)", "end",
                 "fn close(state:buffer) -> () effects(alloc,trap) entry(b0)",
                 "block b0(state:buffer)", "  _ = owner.drop(state)", "  ret()", "end"])
    return ("\n".join(rows) + "\n").encode()


def source_metrics(raw):
    lines = raw.splitlines()
    functions = FUNCTION.findall(raw)
    imports = {FUNCTION.match(line).group(1).decode() for line in lines
               if line.startswith(b"fn ") and line.endswith(b"external()")}
    calls = [name.decode() for name in CALL.findall(raw)]
    instructions = sum(line.startswith(b"  ") and b" = " in line for line in lines)
    terminals = sum(line.startswith((b"  ret(", b"  jump ", b"  branch ")) for line in lines)
    blocks = sum(line.startswith(b"block ") for line in lines)
    need(len(functions) == len(set(functions)) <= 65 and blocks <= 1000
         and instructions + terminals <= 3600 and len(raw) <= MIB,
         "unchanged conservative source-unit packing limits")
    need(len(functions) <= 256 and instructions <= 8192 and blocks <= 2560,
         "unchanged native compiler hard limits")
    return dict(functions=len(functions), imports=sorted(imports), blocks=blocks,
                assignment_instructions=instructions, terminators=terminals,
                conservative_instructions=instructions + terminals,
                all_call_sites=len(calls), external_call_sites=sum(name in imports for name in calls))


def sources():
    result = {"entry": entry(), "leaf": leaf(), "wrong-abi-leaf": leaf(True)}
    for i in range(WORKERS):
        result["worker-" + str(i)] = worker(i)
    for total in COUNTS:
        tail = total - WORKERS * FUNCTIONS_PER_WORKER * CALLS_PER_FUNCTION - len(ROOT_TARGETS)
        result["tail-" + str(total)] = worker("tail", tail)
    need(len(result) == 18, "exact full source population")
    for raw in result.values():
        source_metrics(raw)
    return result


def specifications():
    common = ["entry", "leaf"] + ["worker-" + str(i) for i in range(WORKERS)]
    specs = [dict(name="relocations-" + str(count), objects=common + ["tail-" + str(count)],
                  relocation_count=count, ordinary_compiler_objects=True,
                  old_accept=count <= 32768, candidate_accept=True,
                  executed_additions=count - len(ROOT_TARGETS)) for count in COUNTS]
    at = common + ["tail-32768"]
    specs.append(dict(name="relocations-32768-reverse-order", objects=list(reversed(at)),
                      relocation_count=32768, ordinary_compiler_objects=True,
                      old_accept=True, candidate_accept=True, executed_additions=32768 - len(ROOT_TARGETS)))
    specs.extend([
        dict(name="missing-symbol-provider", objects=[name for name in at if name != "leaf"],
             old_accept=False, candidate_accept=False, refusal="unresolved ordinary import"),
        dict(name="provider-ABI-mismatch", objects=["wrong-abi-leaf" if name == "leaf" else name for name in at],
             old_accept=False, candidate_accept=False, refusal="ordinary compiled provider has different parameter type"),
        dict(name="duplicate-provider", objects=at + ["leaf"], old_accept=False, candidate_accept=False,
             refusal="same ordinary export is supplied by two objects"),
        dict(name="trailing-request-byte", objects=at, old_accept=False, candidate_accept=False,
             refusal="full bounded request EOF", trailing_byte=True),
    ])
    need(len(specs) == 8 and all(len(row["objects"]) <= 64 for row in specs), "finite population and original object bound")
    return specs


def request(objects, trailing=False):
    need(1 <= len(objects) <= 64 and all(0 < len(obj) <= MIB for obj in objects),
         "original object count and per-object byte limits")
    raw = (b"HIACGS01" + struct.pack("<3Q", len(objects), 4, 0) + b"step"
           + b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects))
    if trailing:
        raw += b"\0"
    need(len(raw) <= 32 << 20, "original complete input32 request bound")
    return raw


def wire():
    return b"".join(b"HTOWNR01" + struct.pack("<Q", 1) + bytes([value]) for value in (0x5a, 0xa3))


def expected(additions):
    return b"".join(b"HTOWNS01" + struct.pack("<Q", 32) + bytes([(value + additions) & 255]) + bytes(31)
                    for value in (0x5a, 0xa3))
