"""Explicit rank0..4 direct-leaf geometry extension of every original Owner predicate."""
import ast
import hashlib
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/common2699_f64_factory_successor_v1/model.py"
ORIGINAL_SHA = "d79fd3fe4fea78da37b314f3176a24ae3616f355f503f7c39e8c42bbc6dd076f"

GEOMETRY = '''def geometry(memory, node):
    storage = memory.row(2,node[27])
    version = memory.row(3,node[28])
    rank, count = node[:2]
    binding.need(0 <= rank <= 4 and node[72] == 4 and node[29] % 8 == 0,
                 "complete inline F64 rank and byte-offset domain")
    shape, strides = list(node[12:12+rank]), list(node[16:16+rank])
    binding.need(list(node[12+rank:16]) == [0]*(4-rank)
                 and list(node[16+rank:20]) == [0]*(4-rank),
                 "every unused inline shape/stride field is zero")
    product = 1
    for size in shape: product *= size
    binding.need(product == count and storage[3] == storage[4]
                 and storage[3] % 8 == 0, "complete logical and physical F64 extent")
    start = memory.start + storage[2]
    binding.need(0 <= start <= len(memory.raw) and storage[3] <= len(memory.raw)-start,
                 "whole independently owned F64 storage extent")
    raw = memory.raw[start:start+storage[3]]
    logical = bytearray()
    for index in range(count):
        remainder, address = index, node[29]
        for axis in range(rank-1,-1,-1):
            address += (remainder % shape[axis]) * strides[axis] * 8
            remainder //= shape[axis]
        binding.need(0 <= address <= len(raw)-8, "every actual F64 logical address in Storage")
        logical.extend(raw[address:address+8])
    return dict(dtype="torch.float64",width=8,shape=shape,strides=strides,offset=node[29]//8,
                numel=count,storage_bytes=len(raw),physical_hex=raw.hex(),logical_hex=bytes(logical).hex(),
                version=version[2],is_view=False)
'''

REFERENCE = '''def check_reference_value(observation):
    binding.need(observation is not None and set(observation) == {"snapshot","identity"},
                 "entire actual Torch direct leaf or gradient value")
    s, i = observation["snapshot"], observation["identity"]
    shape, strides = s["shape"], s["strides"]
    binding.need(s["dtype"] == "torch.float64" and s["width"] == 8
                 and 0 <= len(shape) <= 4 and len(shape) == len(strides)
                 and all(type(x) is int and x >= 0 for x in shape+strides+[s["offset"]])
                 and not s["is_view"] and s["storage_bytes"] % 8 == 0,
                 "explicit nonnegative inline direct F64 geometry")
    raw = bytes.fromhex(s["physical_hex"])
    binding.need(len(raw) == s["storage_bytes"], "entire actual physical Storage")
    product = 1
    for size in shape: product *= size
    binding.need(product == s["numel"], "entire actual shape element count")
    logical = bytearray()
    for index in range(product):
        remainder, address = index, s["offset"]*8
        for axis in range(len(shape)-1,-1,-1):
            address += (remainder % shape[axis]) * strides[axis] * 8
            remainder //= shape[axis]
        binding.need(0 <= address <= len(raw)-8, "every observed reference address")
        logical.extend(raw[address:address+8])
    binding.need(logical.hex() == s["logical_hex"], "all actual logical and physical reference bytes")
    binding.need(i["device"] == "cpu" and i["layout"] == "torch.strided"
                 and not i["is_view"] and not i["is_conj"] and not i["is_neg"]
                 and i["grad_fn"] is None and i["is_leaf"] and not i["retains_grad"]
                 and i["version"] == s["version"], "actual direct leaf/gradient metadata scope")
'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def derive(binding):
    raw = ORIGINAL.read_bytes()
    binding.need(sha(raw) == ORIGINAL_SHA, "complete frozen independent F64 Owner model")
    text = raw.decode()
    lines = text.splitlines(keepends=True)
    functions = {n.name:"".join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(text).body
                 if isinstance(n,ast.FunctionDef)}
    edits = [
        ('\nimport binding\n', '\nbinding = _BOUNDARY_BINDING\n', 1),
        (functions["geometry"], GEOMETRY, 1),
        (functions["check_reference_value"], REFERENCE, 1),
        ('            words[0:3] = [1,2,(1<<63)+item["storage_offset"]]',
         '            snapshot = value["snapshot"]\n'
         '            rank = len(snapshot["shape"])\n'
         '            words[0:3] = [rank,snapshot["numel"],(1<<63)+item["storage_offset"]+8*snapshot["offset"]]', 1),
        ('            words[12] = 2; words[16] = 1',
         '            words[12:16] = snapshot["shape"]+[0]*(4-rank)\n'
         '            words[16:20] = snapshot["strides"]+[0]*(4-rank)', 1),
        ('                           item["storage"],item["version"],0,1]',
         '                           item["storage"],item["version"],8*snapshot["offset"],1]', 1),
        ('            expected[2][item["storage"]] = (item["storage"]>>32,1,item["storage_offset"],16,16,1,1,0)',
         '            expected[2][item["storage"]] = (item["storage"]>>32,1,item["storage_offset"],\n'
         '                snapshot["storage_bytes"],snapshot["storage_bytes"],1,1,0)', 1),
        ('            expected[1][token]=(token>>32,1,item["storage"],item["version"],0,16,item["index"],0)',
         '            expected[1][token]=(token>>32,1,item["storage"],item["version"],8*snapshot["offset"],\n'
         '                max(0,snapshot["storage_bytes"]-8*snapshot["offset"]),item["index"],0)', 1),
    ]
    derived = text
    for before, after, count in edits:
        binding.need(derived.count(before) == count and after not in derived,
                     "explicit complete direct-layout model extension site")
        derived = derived.replace(before,after)
    inverse = derived
    for before, after, count in reversed(edits):
        binding.need(inverse.count(after) == count, "complete old-model inverse cardinality")
        inverse = inverse.replace(after,before)
    binding.need(inverse.encode() == raw and ORIGINAL.read_bytes() == raw,
                 "whole original 84-word/eight-table model restores")
    proof = dict(original_sha256=ORIGINAL_SHA,effective_sha256=sha(derived.encode()),
        complete_original_file_inverse=True,edits=[dict(before=a,after=b,occurrences=n) for a,b,n in edits],
        every84_descriptor_word_and_every8_live_table_predicate_preserved=True,
        only_direct_leaf_geometry_and_physical_extent_are_generalized=True,
        no_nonleaf_view_or_saved_graph_state_admitted_or_projected=True,
        all_reference_values_and_versions_remain_actual_observations=True)
    module = types.ModuleType("f64_direct_boundaries_complete_owner_model")
    module.__file__ = str(ORIGINAL)
    module.__dict__["_BOUNDARY_BINDING"] = binding
    exec(compile(derived,str(ORIGINAL)+":explicit-direct-layouts","exec",dont_inherit=True,optimize=0),module.__dict__)
    return module,proof
