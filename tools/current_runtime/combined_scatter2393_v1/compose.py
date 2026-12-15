#!/usr/bin/env python3
"""Compose the exact six-dtype select_scatter and F32 slice_scatter HIA parents."""
import argparse
import hashlib
import json
from pathlib import Path
import re

PARENTS = {
    "ancestor": {"bytes":7420722,"sha256":"741f0cba373884735f6324eac63e0288c57783d8df207b858312662baf735d5b","git_blob_sha1":"17a1ae4f7099c4878c27105e604e8715aa3c6bff"},
    "select": {"bytes":7420955,"sha256":"a3db78b30af433974d357309e38810144ea5c16c607f892eff353436f8073df0","git_blob_sha1":"806a554770ce3d90a588411eabe1efc9856610fc"},
    "slice": {"bytes":7436579,"sha256":"943f9cae27d9798a520ec6b5ff8839f921a8d6837a919640f263d4b480982266","git_blob_sha1":"7ac3fec4bf85fe420970b1afba351545be4e5c09"},
}
SELECT_CHANGES = ("rankn_select_scatter60006_base_admit", "rankn_select_scatter60006_tensor")
SLICE_ADDITIONS = (
    "rankn_slice_scatter60007_shape_match",
    "rankn_slice_scatter60007_fill",
    "rankn_slice_scatter60007_tensor",
    "rankn_slice_scatter60007_command",
    "rankn_slice_scatter60007_emit_response",
    "rankn_slice_scatter60007_previous_command",
)
FUN = re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n", re.M)

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode("utf-8")
    return {
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "git_blob_sha1": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
    }

def functions(raw):
    text = raw.decode("utf-8") if isinstance(raw, bytes) else raw
    found = list(FUN.finditer(text))
    bodies = {m[1]:m[0] for m in found}
    need(found and len(found) == len(bodies) == len(re.findall(r"^fn ",text,re.M)), "complete unique functions")
    header = text[:found[0].start()]
    need(header + "".join(m[0] for m in found) == text, "whole source segmentation")
    return header, bodies, list(bodies)

def complete_json(value):
    return json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n"

def compose(ancestor, select, slice_source):
    raw = {"ancestor":ancestor, "select":select, "slice":slice_source}
    for label, body in raw.items():
        need(pin(body) == PARENTS[label], "whole fixed parent " + label)
    ah, af, ao = functions(ancestor)
    sh, sf, so = functions(select)
    lh, lf, lo = functions(slice_source)
    need(ah == sh == lh and len(af) == len(sf) == 2387 and len(lf) == 2393, "fixed parent census and headers")
    need(so == ao and [n for n in ao if sf[n] != af[n]] == list(SELECT_CHANGES), "select changes exactly two existing bodies")
    need(lo == ao + list(SLICE_ADDITIONS), "slice keeps exact parent order and adds six bodies")
    need([n for n in ao if lf[n] != af[n]] == ["command"], "slice changes only the ancestor dispatcher")
    need(lf["rankn_slice_scatter60007_previous_command"].replace(
        "fn rankn_slice_scatter60007_previous_command(", "fn command(", 1) == af["command"], "whole ancestor dispatcher is retained")
    for name in SELECT_CHANGES:
        need(sf[name].splitlines()[0] == af[name].splitlines()[0] == lf[name].splitlines()[0], "unchanged select ABI " + name)
    need(sf["command"] == af["command"], "select route is unchanged")
    merged = lh + "".join(sf[n] if n in SELECT_CHANGES else lf[n] for n in lo)
    mh, mf, mo = functions(merged)
    need(mh == lh and mo == lo and len(mf) == 2393, "merged exact order and census")
    need([n for n in lo if mf[n] != lf[n]] == list(SELECT_CHANGES), "only two slice-parent bodies change")
    need(all(mf[n] == lf[n] for n in SLICE_ADDITIONS) and mf["command"] == lf["command"], "all six slice bodies and dispatcher unchanged")
    need(all(mf[n] == sf[n] for n in so if n != "command"), "every select-parent non-dispatch body unchanged")
    need(all(mf[n].splitlines()[0] == lf[n].splitlines()[0] for n in lo), "all 2393 declarations unchanged")
    # Exact inverse to each parent, independently including its complete header and function order.
    restore_slice = mh + "".join(lf[n] if n in SELECT_CHANGES else mf[n] for n in lo)
    restore_select = mh + "".join(sf["command"] if n == "command" else mf[n] for n in so)
    restore_ancestor = mh + "".join(af[n] if n in (*SELECT_CHANGES,"command") else mf[n] for n in ao)
    need(restore_slice.encode() == slice_source, "whole slice-parent inverse")
    need(restore_select.encode() == select, "whole select-parent inverse")
    need(restore_ancestor.encode() == ancestor, "whole common ancestor inverse")
    calls = lambda t: set(re.findall(r'"function":"([A-Za-z_][A-Za-z0-9_]*)"',t))
    need(calls(merged) - set(mf) == calls(slice_source.decode()) - set(lf), "no new unresolved external calls")
    affected = {"command":mf["command"], **{n:mf[n] for n in SELECT_CHANGES}, **{n:mf[n] for n in SLICE_ADDITIONS}}
    need(len(affected) == 9, "nine integrated bodies for independent typed check")
    for name, body in affected.items():
        blocks = re.findall(r"^block \w+\(([^\n]*)\)$", body, re.M)
        need(blocks and all(not b or len(b.split(",")) <= 16 for b in blocks), "16-parameter block bound " + name)
    proof = {
        "schema":"heptatorch.combined-scatter2393.complete-two-parent-inverse.v1",
        "parents":PARENTS,"candidate":pin(merged),"header":mh,"ancestor_order":ao,"slice_order":lo,
        "select_replacements":[{"name":n,"ancestor":af[n],"select":sf[n],"slice":lf[n],"merged":mf[n]} for n in SELECT_CHANGES],
        "dispatcher":{"ancestor":af["command"],"select":sf["command"],"slice":lf["command"],"merged":mf["command"]},
        "added_slice_full_bodies":{n:mf[n] for n in SLICE_ADDITIONS},
        "all_merged_body_pins":{n:pin(mf[n]) for n in mo},
        "whole_slice_parent_inverse":pin(restore_slice),"whole_select_parent_inverse":pin(restore_select),
        "whole_common_ancestor_inverse":pin(restore_ancestor),
        "all_2393_function_declarations_unchanged":True,
        "slice_dtype_guard_body_byte_unchanged":pin(mf["rankn_slice_scatter60007_tensor"]),
        "new_external_calls":[],
    }
    report = {
        "schema":"heptatorch.combined-scatter2393.composition.v1","status":"COMPOSED_NOT_EXECUTED",
        "parents":PARENTS,"candidate":pin(merged),"functions":2393,
        "relative_to_slice":{"changed":list(SELECT_CHANGES),"unchanged_full_bodies":2391,"added":[]},
        "relative_to_select":{"changed":["command"],"unchanged_full_bodies":2386,"added":list(SLICE_ADDITIONS)},
        "relative_to_ancestor":{"changed":[*SELECT_CHANGES,"command"],"unchanged_full_bodies":2384,"added":list(SLICE_ADDITIONS)},
        "typed_affected_bodies":list(affected),"all_abis_preserved":True,"complete_both_parent_and_ancestor_inverses":True,
        "public_operations":{
            "60006":{"operation":"select_scatter","dtypes":["Float32","Bool","Int64","Float64","Float16","BFloat16"],"source":"unchanged six-dtype parent implementation"},
            "60007":{"operation":"slice_scatter","dtypes":["Float32"],"source":"all six slice functions and its independent two-input F32 guard unchanged"},
        },
        "domain":"The exact canonical/full-storage CPU noAD finite domains of each original public operation are retained.",
        "official_pending":["output Version","output _is_view","noncanonical Bool bytes","floating signed-zero and NaN payload behavior"],
        "qualification":{"typed_source":None,"SOURCE":None,"cold":None,"native":None,"pure":None,"official":None},
        "parent_qualifications_transferred":False,"default_runtime_replaced":False,"complete_contract_counts":[0,0,0],
    }
    return merged, affected, proof, report

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ancestor",type=Path,required=True)
    parser.add_argument("--select-parent",type=Path,required=True)
    parser.add_argument("--slice-parent",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    source,affected,proof,report=compose(args.ancestor.read_bytes(),args.select_parent.read_bytes(),args.slice_parent.read_bytes())
    need(not args.output.exists(),"new generated output")
    args.output.mkdir();(args.output/"authored").mkdir()
    files={"aggregate.hepta":source,"whole-inverse.json":complete_json(proof),"source-report.json":complete_json(report)}
    files.update({"authored/"+name+".hepta":body for name,body in affected.items()})
    for name,text in files.items():
        raw=text.encode();path=args.output/name
        with path.open("xb") as f:f.write(raw)
        need(path.read_bytes()==raw,"complete generated readback "+name)
    print(json.dumps({"status":report["status"],"candidate":report["candidate"],"functions":2393,"typed_affected_bodies":9,"whole_parent_inverses":True,"outputs":{n:pin(t) for n,t in files.items()}},sort_keys=True))

if __name__=="__main__":
    main()
