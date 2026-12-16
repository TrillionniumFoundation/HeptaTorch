#!/usr/bin/env python3
"""Complete original41 object controls with exact eleven-export metadata specialization."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / "tests/public_dtype_shared_linker_v1/cases.py"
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
    "bytes": 3635,
    "sha256": "aa6d6df977d0f3021a7e2ce199df31f1ca9719037e067a94304afcddd9cb95b9"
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
      "after": "    # Preserve all eleven actual symbol values/sizes while duplicating exactly\n    # one name and retaining every other complete unique symbol spelling.\n    original_names = []\n    for index in range(count):\n        offset = struct.unpack_from(\"<I\",raw,sym+48+24*index)[0]\n        end = raw.index(b\"\\0\",strings+offset)\n        original_names.append(raw[strings+offset:end])\n    need(count == 11 and len(set(original_names)) == 11,\n         \"whole actual eleven-export layout-memory-format object before duplicate-name control\")\n    altered = bytearray(raw[:strings])\n    table = bytearray(b\"\\0\")\n    for index,name in enumerate(original_names):\n        if index == 1:\n            name = original_names[0]\n        struct.pack_into(\"<I\",altered,sym+48+24*index,len(table))\n        table.extend(name+b\"\\0\")\n    altered += table\n    new_names = len(altered)\n    altered += raw[names:names+60]\n    while len(altered)%8:\n        altered.append(0)\n    new_sh = len(altered)\n    struct.pack_into(\"<Q\",altered,40,new_sh)\n    sections[3][5] = len(table)\n    sections[4][4] = new_names\n    sections[5][4] = new_names+60\n    sections[6][4] = new_sh\n    for section in sections:\n        altered += struct.pack(\"<IIQQQQIIQQ\",*section)\n"
    }
  ],
  "original_controls": 41,
  "eleven_export_constructor_controls_preserve_all_fields": True
}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def derive():
    raw = ORIGINAL.read_bytes()
    need(identity(raw) == LEDGER["original_module"],"complete original shared object input-controls source")
    tree = ast.parse(raw)
    nodes = [node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name == "refused_objects"]
    need(len(nodes) == 1,"one complete original actual-object control factory")
    lines = raw.splitlines(keepends=True)
    node = nodes[0]
    original = b"".join(lines[node.lineno-1:node.end_lineno])
    need(identity(original) == LEDGER["original_function"],"entire original41 control body")
    current,positions = original,[]
    for edit in LEDGER["edits"]:
        before,after = edit["before"].encode(),edit["after"].encode()
        need(current.count(before) == 1,"one full eleven-export fixture metadata edit")
        at = current.index(before)
        positions.append(at)
        current = current[:at]+after+current[at+len(before):]
    need(identity(current) == LEDGER["receiving_function"],"whole current eleven-export controls")
    reverse = current
    for edit,at in reversed(list(zip(LEDGER["edits"],positions))):
        before,after = edit["before"].encode(),edit["after"].encode()
        need(reverse[at:at+len(after)] == after,"entire positioned metadata specialization inverse")
        reverse = reverse[:at]+before+reverse[at+len(after):]
    need(reverse == original,"every original41 object-control source byte retained")
    ast.parse(current)
    return current,dict(schema="heptatorch.layout-memory-format.object-controls-inverse.v1",
        original=LEDGER["original_function"],receiving=LEDGER["receiving_function"],
        whole_inverse=True,original_controls=41,actual_export_count=11,literal_edits=3)


def refused_objects(raw):
    source,proof = derive()
    namespace = {"need":need}
    exec(compile(source,str(ORIGINAL),"exec",dont_inherit=True,optimize=0),namespace)
    rows = namespace["refused_objects"](raw)
    need(len(rows) == 41 and derive() == (source,proof),"complete eleven-export object-control population")
    return rows
