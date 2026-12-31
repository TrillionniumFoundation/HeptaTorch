"""Compare complete HIA stores with an independent ordered-byte oracle.

Every case checks the full mutated buffer, the attempted-store sequence, and
the first trap. The original complete address-mapping readers also execute
after header writes. This bounded source model gives no native admission.
"""
from pathlib import Path
import argparse
import collections
import gzip
import hashlib
import json
import resource
import signal
import struct
import time

MASK = (1 << 64) - 1
BASE = 139264
VM_PIN = {"bytes": 8723, "sha256": "f002243264b88de4401019b53d0a0f1124d74302b0a86e92ee1292c1e981c128"}
RUNTIME_PIN = {"bytes": 15697409, "sha256": "38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6"}


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def derive_vm(raw):
    need(pin(raw) == VM_PIN, "entire original reader VM")
    source = raw.decode()
    edits = [
        ("def __init__(self,offset,length):self.data={'operation':'buffer.load','offset':offset,'buffer_bytes':length}",
         "def __init__(self,operation,offset,length):self.data={'operation':operation,'offset':offset,'buffer_bytes':length}"),
        ("self.f=funcs;self.reads=[];self.calls=[];self.steps=0",
         "self.f=funcs;self.reads=[];self.writes=[];self.calls=[];self.steps=0"),
        ("raise Trap(i,len(b))", "raise Trap('buffer.load',i,len(b))"),
        ("elif op=='int.cast':v=int(args[0])&MASK",
         "elif op=='buffer.store':\n"
         "                    b,i,stored=args;valid=0<=i<len(b)\n"
         "                    self.writes.append({'offset':i,'before':b[i] if valid else None,'value':stored,'completed':valid})\n"
         "                    if not valid:raise Trap('buffer.store',i,len(b))\n"
         "                    b[i]=stored;v=None\n"
         "                elif op=='int.cast':\n"
         "                    dtype=left.split(':',1)[1];need(dtype in ('u8','u64','usize'),'exact unsigned width')\n"
         "                    v=int(args[0])&((1<<(8 if dtype=='u8' else 64))-1)"),
    ]
    for old, new in edits:
        need(source.count(old) == 1, "unique complete VM edit")
        source = source.replace(old, new)
    reverse = source
    for old, new in reversed(edits):
        need(reverse.count(new) == 1, "unique complete VM inverse")
        reverse = reverse.replace(new, old)
    need(reverse.encode() == raw, "entire VM restored")
    namespace = {"__name__": "complete_ordered_store_vm"}
    exec(compile(source, "<complete-original-reader-with-typed-stores>", "exec"), namespace)
    return namespace, {"before": {**pin(raw), "whole_utf8": raw.decode()}, "after": {**pin(source.encode()), "whole_utf8": source}, "exact_edits": [{"before": a, "after": b} for a, b in edits]}


def bytes_from_recipe(recipe):
    if recipe["kind"] == "zero-prefix-tail":
        return bytes(recipe["prefix_bytes"]) + bytes.fromhex(recipe["tail_hex"])
    need(recipe["kind"] == "affine", "complete input recipe")
    raw = bytearray((i * recipe["multiply"] + recipe["add"]) & 255 for i in range(recipe["bytes"]))
    for patch in recipe["patches"]:
        body = bytes.fromhex(patch["hex"])
        raw[patch["offset"]:patch["offset"] + len(body)] = body
    return bytes(raw)


def oracle(raw, offset, word):
    output = bytearray(raw)
    writes = []
    encoded = word.to_bytes(8, "little")
    for byte_offset, value in enumerate(encoded):
        index = (BASE + offset + byte_offset) % (1 << 64)
        valid = index < len(output)
        writes.append({"offset": index, "before": output[index] if valid else None, "value": value, "completed": valid})
        if not valid:
            return output, {"return": None, "trap": {"operation": "buffer.store", "offset": index, "buffer_bytes": len(output)}}, writes
        output[index] = value
    return output, {"return": 0, "trap": None}, writes


def execute(V, functions, raw, offset, word):
    output = bytearray(raw)
    vm = V["VM"](functions)
    try:
        outcome = {"return": vm.run("so_uput", [output, offset, word]), "trap": None}
    except V["Trap"] as error:
        outcome = {"return": None, "trap": error.data}
    return output, {"outcome": outcome, "writes": vm.writes, "reads": vm.reads, "calls": vm.calls, "instructions": vm.steps}


def equal(V, before, after, raw, offset, word):
    a, x = execute(V, before, raw, offset, word)
    b, y = execute(V, after, raw, offset, word)
    reference, outcome, writes = oracle(raw, offset, word)
    need(a == b == reference, "entire buffer including partial writes equals independent oracle")
    need(x["outcome"] == y["outcome"] == outcome, "return and first trap equal independent oracle")
    need(x["writes"] == y["writes"] == writes, "all ordered successful and failed store attempts equal")
    need(x["reads"] == y["reads"] == [] and x["calls"] == y["calls"] == ["so_uput"], "unchanged exact reader and call traces")
    return a, x, y


def reader(V, functions, raw, address):
    vm = V["VM"](functions)
    try:
        outcome = {"return": vm.run("getw", [raw, address]), "trap": None}
    except V["Trap"] as error:
        outcome = {"return": None, "trap": error.data}
    need(vm.writes == [], "reader has no writes")
    return {"outcome": outcome, "reads": vm.reads, "calls": vm.calls, "instructions": vm.steps}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--relation", type=Path, required=True)
    parser.add_argument("--reader-vm", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh model output")
    args.output.mkdir(parents=True)
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    def alarm(signum, frame):
        raise TimeoutError("original 90 second source-model bound")
    signal.signal(signal.SIGALRM, alarm)
    signal.alarm(90)
    started = time.monotonic()
    runtime = args.runtime.read_bytes()
    need(pin(runtime) == RUNTIME_PIN, "complete original 4470-body runtime")
    vm_source = args.reader_vm.read_bytes()
    V, vm_inverse = derive_vm(vm_source)
    relation_raw = args.relation.read_bytes()
    relation = json.loads(relation_raw)
    old, new = relation["before"]["whole_utf8"], relation["after"]["whole_utf8"]
    for key in ("before", "after"):
        need(pin(relation[key]["whole_utf8"].encode()) == {k: relation[key][k] for k in ("bytes", "sha256")}, "complete function inverse identity")
    before = V["parse"](runtime.decode())
    need(len(before) == 4470 and before["so_uput"]["text"] == old, "entire population and actual old writer")
    after = dict(before)
    replacement = V["parse"](new)
    need(set(replacement) == {"so_uput"}, "one candidate definition")
    after.update(replacement)
    closure = {"getw", "object_address", "so_uget", "so_data_base", "putw"}
    need(all(before[n] is after[n] for n in closure), "all original addressing and word helpers retained")
    need(before["so_uput"]["calls"] == after["so_uput"]["calls"] == [], "no added calls")
    recipes, materialized, cases = {}, {}, []
    instruction_pairs, trap_prefixes = collections.Counter(), collections.Counter()
    def one(label, recipe, offset, word, post_addresses=()):
        recipe_id = hashlib.sha256(enc(recipe)).hexdigest()
        if recipe_id not in recipes:
            recipes[recipe_id] = recipe
            materialized[recipe_id] = bytes_from_recipe(recipe)
        raw = materialized[recipe_id]
        need(0 <= offset <= MASK and 0 <= word <= MASK, "typed u64 inputs")
        output, x, y = equal(V, before, after, raw, offset, word)
        instruction_pairs[(x["instructions"], y["instructions"])] += 1
        if x["outcome"]["trap"] is not None:
            trap_prefixes[sum(row["completed"] for row in x["writes"])] += 1
        post = []
        for address in post_addresses:
            a = reader(V, before, output, address)
            b = reader(V, after, output, address)
            need(a == b, "complete tagged/ordinary reader after actual header mutation")
            post.append({"address": address, **a})
        cases.append({"label": label, "input_recipe": recipe_id, "input": pin(raw), "offset": offset, "word": word, "output": pin(output), "outcome": x["outcome"], "complete_writes": x["writes"], "complete_reads": x["reads"], "calls": x["calls"], "post_readers": post, "old_instructions": x["instructions"], "new_instructions": y["instructions"]})
    def tail(prefix, length):
        return {"kind": "zero-prefix-tail", "prefix_bytes": prefix, "tail_hex": bytes((i * 37 + 11) & 255 for i in range(length)).hex()}
    for prefix in (0, BASE):
        for length in range(81):
            recipe = tail(prefix, length)
            for address in range(96):
                offset = (address - BASE) & MASK if prefix == 0 else address
                one("short-%d-%d-%d" % (prefix, length, address), recipe, offset, 0xFEDCBA9876543210)
    for at in range(8):
        for value in range(256):
            one("byte-%d-%d" % (at, value), tail(BASE, 24), at, value << (8 * at))
    values = [0, 1, 255, 256, (1 << 63) - 1, 1 << 63, MASK, 0x0102030405060708]
    offsets = [0, 1, 7, 8, 15, 16, 17, 23, 24, (1 << 63) - 1, 1 << 63, MASK - BASE - 8, MASK - BASE - 7, MASK - BASE, MASK - BASE + 1, MASK - 7, MASK]
    for offset in offsets:
        for value in values:
            one("extreme-%d-%d" % (offset, value), tail(BASE, 96), offset, value)
    # Address mapping reads the freshly stored storage-count word at 139280.
    # This catches accidental cached mappings across metadata mutations.
    for previous in [0, 1, 4, 64, 65536, (1 << 63) - 1, MASK]:
        recipe = {"kind": "affine", "bytes": 300000, "multiply": 29, "add": 3, "patches": [{"offset": BASE + 16, "hex": previous.to_bytes(8, "little").hex()}]}
        for value in values:
            one("storage-count-%d-%d" % (previous, value), recipe, 16, value, [BASE + 16, 1 << 63, (1 << 63) | 7, MASK])
    for length in range(BASE + 12, BASE + 25):
        recipe = tail(0, 0)
        recipe["prefix_bytes"] = length
        one("partial-storage-header-%d" % length, recipe, 16, MASK, [1 << 63])
    mutants = [
        ("wrong-base", new.replace('storage_base:u64 = const() {"value":139264}', 'storage_base:u64 = const() {"value":139265}'), tail(BASE, 8), 0, 0x0102030405060708),
        ("wrong-increment", new.replace('one:u64 = const() {"value":1}', 'one:u64 = const() {"value":2}'), tail(BASE, 8), 0, 0x0102030405060708),
        ("wrong-byte-shift", new.replace('eight:u64 = const() {"value":8}', 'eight:u64 = const() {"value":16}'), tail(BASE, 8), 0, 0x0102030405060708),
        ("missing-eighth-store", new.replace('  _ = buffer.store(v0,index_7,byte_7)\n', ''), tail(BASE, 7), 0, MASK),
        ("wrong-return", new.replace('  ret(result)', '  ret(v2)'), tail(BASE, 8), 0, 7),
        ("early-last-store", new.replace('  _ = buffer.store(v0,index_0,byte_0)', '  early:u64 = const() {"value":7}\n  first:u64 = int.add.wrap(address_0,early)\n  first_index:usize = int.cast(first) {"mode":"wrap"}\n  _ = buffer.store(v0,first_index,byte_0)'), tail(BASE, 1), 0, 0x0102030405060708),
    ]
    refusals = []
    for name, text, recipe, offset, word in mutants:
        need(text != new, "actual mutated HIA source")
        functions = dict(before)
        parsed = V["parse"](text)
        need(set(parsed) == {"so_uput"}, "complete mutant function parses")
        functions.update(parsed)
        try:
            equal(V, before, functions, bytes_from_recipe(recipe), offset, word)
        except AssertionError as error:
            refusals.append({"name": name, "whole_mutant": text, "input_recipe": recipe, "offset": offset, "word": word, "rejection": str(error)})
        else:
            raise AssertionError("actual mutant accepted " + name)
    need(set(trap_prefixes) == set(range(8)), "every possible partial-write prefix exercised")
    proof = {"schema": "heptatorch.souput-fixed8.complete-source-model-proof.v1", "input_recipes": recipes, "cases": cases, "actual_mutants": refusals, "complete_vm_inverse": vm_inverse, "complete_helper_bodies": {n: before[n]["text"] for n in sorted(closure | {"so_uput"})}, "candidate_body": new}
    full = enc(proof)
    packed = gzip.compress(full, compresslevel=6, mtime=0)
    need(gzip.decompress(packed) == full, "complete proof lossless round trip")
    (args.output / "COMPLETE_PROOF.json.gz").write_bytes(packed)
    need(args.runtime.read_bytes() == runtime and args.relation.read_bytes() == relation_raw and args.reader_vm.read_bytes() == vm_source, "complete input final reads")
    signal.alarm(0)
    report = {"schema": "heptatorch.souput-fixed8.complete-source-model.v1", "status": "PASS_FULL_STATE_ORDERED_STORES_AND_FIRST_TRAP_SOURCE_MODEL", "cases": len(cases), "independent_oracle": "u64 address modulo, little-endian value bytes, sequential bounded writes", "first_trap_cases": sum(trap_prefixes.values()), "partial_write_prefixes": dict(sorted(trap_prefixes.items())), "actual_source_mutants_rejected": len(refusals), "full_buffer_equality": True, "all_ordered_store_attempts_equal": True, "all_original_helpers_unchanged": True, "input_recipe_count": len(recipes), "instruction_pairs": [{"old": a, "new": b, "cases": n} for (a, b), n in sorted(instruction_pairs.items())], "limits": {"CPU_seconds": 60, "wall_seconds": 90, "address_space_bytes": 1 << 30}, "runtime": pin(runtime), "relation": pin(relation_raw), "original_VM": VM_PIN, "proof": {"decoded": pin(full), "compressed": pin(packed)}, "elapsed_seconds": time.monotonic() - started, "native_executed": False, "fresh65_qualification": None, "original3043_qualification": None}
    (args.output / "REPORT.json").write_bytes(enc(report))
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
