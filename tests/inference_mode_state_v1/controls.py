#!/usr/bin/env python3
"""Preserve all original41 malformed-object controls, adapting only the exact nine-export census."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / "tests/public_dtype_shared_linker_v1/cases.py"
PARENT = ROOT / "tests/public_dtype_arguments_v1/controls.py"
PARENT_PIN = {"bytes":5579,"sha256":"07759e8c012566ff68a2b57e6590f0900ee9ada2a8444b95fe522fe68f970cdf"}
CURRENT_FUNCTION = {"bytes":3618,"sha256":"50af519db0367214e4ee534de848b4a2b9692090cdc04b65137b889810fd89e8"}
ADAPTATION = {"before":"    need(count == 5 and len(set(original_names)) == 5,\n         \"whole actual five-export argument object before duplicate-name control\")","after":"    need(count == 9 and len(set(original_names)) == 9,\n         \"whole actual nine-export inference object before duplicate-name control\")"}
LEDGER = {
  "original_module": {
    "bytes": 16670,
    "sha256": "e5d2d99046a0b94095635e65032c2da373dbaa6b2d707fe7bb46032c47727d3d"
  },
  "original_function": {
    "bytes": 3155,
    "sha256": "9a23e5591de58a2857b9d62b0b140bb1c39cda2201e19091a5426cb79641c1ab"
  },
  "receiving_function": {
    "bytes": 3617,
    "sha256": "f94e521185ae76af2476760b12518b55618f3e4dc40dbdf52446632f64084bd0"
  },
  "edits": [
    {
      "before": "    sym,strings,string_bytes,names = sections[2][4],sections[3][4],sections[3][5],sections[4][4]\n",
      "after": "    sym,strings,string_bytes,names = sections[2][4],sections[3][4],sections[3][5],sections[4][4]\n    count = sections[2][5]//24-2\n"
    },
    {
      "before": "(\"symbol-last-tail\",sym+88,7,8)",
      "after": "(\"symbol-last-tail\",sym+48+24*(count-1)+16,7,8)"
    },
    {
      "before": "    # Preserve every actual text/value/size byte while changing only the two\n    # symbol names and the canonical metadata positions needed for equal names.\n    first_end = raw.index(b\"\\0\",strings+1)\n    first = raw[strings+1:first_end]\n    table = b\"\\0\"+first+b\"\\0\"+first+b\"\\0\"\n    altered = bytearray(raw[:strings])\n    struct.pack_into(\"<I\",altered,sym+72,len(first)+2)\n    altered += table\n    new_names = len(altered)\n    altered += raw[names:names+60]\n    while len(altered)%8:\n        altered.append(0)\n    new_sh = len(altered)\n    struct.pack_into(\"<Q\",altered,40,new_sh)\n    sections[3][5] = len(table)\n    sections[4][4] = new_names\n    sections[5][4] = new_names+60\n    sections[6][4] = new_sh\n    for section in sections:\n        altered += struct.pack(\"<IIQQQQIIQQ\",*section)\n",
      "after": "    # Preserve all five actual symbol values/sizes while duplicating exactly\n    # one name and retaining every other complete unique symbol spelling.\n    original_names = []\n    for index in range(count):\n        offset = struct.unpack_from(\"<I\",raw,sym+48+24*index)[0]\n        end = raw.index(b\"\\0\",strings+offset)\n        original_names.append(raw[strings+offset:end])\n    need(count == 5 and len(set(original_names)) == 5,\n         \"whole actual five-export argument object before duplicate-name control\")\n    altered = bytearray(raw[:strings])\n    table = bytearray(b\"\\0\")\n    for index,name in enumerate(original_names):\n        if index == 1:\n            name = original_names[0]\n        struct.pack_into(\"<I\",altered,sym+48+24*index,len(table))\n        table.extend(name+b\"\\0\")\n    altered += table\n    new_names = len(altered)\n    altered += raw[names:names+60]\n    while len(altered)%8:\n        altered.append(0)\n    new_sh = len(altered)\n    struct.pack_into(\"<Q\",altered,40,new_sh)\n    sections[3][5] = len(table)\n    sections[4][4] = new_names\n    sections[5][4] = new_names+60\n    sections[6][4] = new_sh\n    for section in sections:\n        altered += struct.pack(\"<IIQQQQIIQQ\",*section)\n"
    }
  ],
  "original_controls": 41,
  "five_export_constructor_controls_preserve_all_fields": True
}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def derive():
    parent_raw = PARENT.read_bytes()
    need(identity(parent_raw) == PARENT_PIN, "whole immutable original five-export control adapter")
    specification = importlib.util.spec_from_file_location("inference_original41_controls", PARENT)
    parent = importlib.util.module_from_spec(specification)
    exec(compile(parent_raw, str(PARENT), "exec", dont_inherit=True, optimize=0), parent.__dict__)
    original, original_proof = parent.derive()
    need(original_proof["original_controls"] == 41
         and original_proof["actual_export_count"] == 5
         and original_proof["whole_inverse"] is True
         and identity(original) == LEDGER["receiving_function"],
         "all original malformed-object predicates and the complete original three-edit inverse")
    before, after = ADAPTATION["before"].encode(), ADAPTATION["after"].encode()
    need(original.count(before) == 1, "one exact original five-export census predicate")
    position = original.index(before)
    current = original[:position] + after + original[position+len(before):]
    need(identity(current) == CURRENT_FUNCTION and current.count(after) == 1
         and current.replace(after, before) == original
         and current[:position] + before + current[position+len(after):] == original,
         "the complete nine-export fixture restores the whole five-export body by both inverses")
    ast.parse(current)
    need(PARENT.read_bytes() == parent_raw and parent.derive() == (original, original_proof),
         "the complete original control source and all its parent predicates remain unchanged")
    return current, dict(schema="heptatorch.inference-mode-state.object-controls-inverse.v1",
        complete_original_control_inverse=original_proof,
        original=identity(original), receiving=identity(current), adaptation=ADAPTATION,
        position=position, whole_inverse=True, whole_global_inverse=True,
        original_controls=41, actual_export_count=9, literal_edits=1)


def refused_objects(raw):
    source,proof = derive()
    namespace = {"need":need}
    exec(compile(source,str(ORIGINAL),"exec",dont_inherit=True,optimize=0),namespace)
    rows = namespace["refused_objects"](raw)
    need(len(rows) == 41 and derive() == (source,proof),"complete nine-export object-control population with all original41 malformed cases")
    return rows
