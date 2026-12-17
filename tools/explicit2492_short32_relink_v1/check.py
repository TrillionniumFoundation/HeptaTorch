#!/usr/bin/env python3
"""Run every complete original source gate and check only the isolated receiving derivation; execute no native tool."""
import argparse
import ast
import hashlib
import importlib.util
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
_raw=(HERE/"binding.py").read_bytes()
if hashlib.sha256(_raw).hexdigest()!="2393846c285e840935f55d67b9e63dc04400d85142c118834eec2fbecd48e3da":
    raise AssertionError("complete isolated source binding")
_spec=importlib.util.spec_from_file_location("short32_relink_source_binding",HERE/"binding.py")
b=importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(HERE/"binding.py"),"exec",dont_inherit=True,optimize=0),b.__dict__)
if (HERE/"binding.py").read_bytes()!=_raw:
    raise AssertionError("source binding changed during import")


def check():
    value=b.contract()
    before=b.source_inventory()
    checker_fact=value["fixed_inputs"][b.ORIGINAL_CHECK]
    original=b.module(ROOT/b.ORIGINAL_CHECK,checker_fact["sha256"],"short32_whole_original_runtime_source_gate")
    original_report=original.check()
    b.need(original_report["status"]=="PASS_COMPLETE_EXPLICIT2492_RUNTIME_SOURCE_ONLY"
           and original_report["native_executed"] is original_report["Torch_executed"] is False
           and original_report["compiler_executed"] is False
           and original_report["sources"]==b.old().sources(),
           "entire original inherited source, all bodies, all controls and complete CodeType gates")
    ledger=b.parse(b.read(HERE/"source-edits.json"))
    b.need(ledger["schema"]=="heptatorch.explicit2492.short32-relink-source-edits.v1",
           "whole explicit receiving source inverse ledger")
    checked=[]
    for record in ledger["whole_sources"]:
        prior=b.read(ROOT/b.normalized(record["original_path"]),record["original"])
        current=b.read(ROOT/b.normalized(record["path"]),record["current"])
        b.need(prior==record["original_text"].encode("utf-8"),"entire current original physical before-image")
        original.inverse(prior,current,record)
        olddefs,newdefs=original.definitions(prior),original.definitions(current)
        for name,fact in record["preserved_complete_definitions"].items():
            b.need(name in olddefs and name in newdefs and olddefs[name]==newdefs[name]
                   and b.identity(olddefs[name])==fact,
                   "complete qualified preserved original definition including decorators: "+name)
        checked.append(dict(path=record["path"],original=record["original"],current=record["current"],
            complete_edits=len(record["edits"]),
            complete_preserved_definitions=record["preserved_complete_definitions"]))
    copied=[]
    for record in ledger["whole_helpers"]:
        prior=b.read(ROOT/b.normalized(record["original_path"]),record["original_source"])
        current=b.read(ROOT/b.normalized(record["path"]),record["current_source"])
        oldbody=original.definitions(prior)[record["original_name"]]
        newbody=original.definitions(current)[record["name"]]
        b.need(oldbody==newbody==record["body"].encode("utf-8")
               and b.identity(oldbody)==record["identity"],
               "one entire original subprocess/Owner helper body copied unchanged")
        copied.append(dict(path=record["path"],name=record["name"],identity=record["identity"]))
    definitions={}
    for name,fact in ledger["current_sources"].items():
        raw=b.read(ROOT/b.normalized(name),fact)
        if name.endswith(".py"):
            ast.parse(raw,filename=name)
            compile(raw,str(ROOT/b.normalized(name)),"exec",dont_inherit=True,optimize=0)
            definitions[name]={key:b.identity(body) for key,body in original.definitions(raw).items()}
    spec=b.selected_spec()
    census=b.old().census()
    b.need(spec==b.ORIGINAL_SPEC and len(value["original_object_files"])==45
           and sum(row["bytes"] for row in value["original_object_files"].values())==11962400
           and value["original_request"]["identity"]["bytes"]==11962817
           and 32+25+45*8+11962400==11962817,
           "entire actual observed45-object/request extent; no invented object data")
    controls=dict(inactive_gate_checked=False,missing_actual_identity_not_invented=True)
    if value["activation"] is False:
        try:
            b.enabled(value)
        except AssertionError as error:
            b.need(str(error).startswith("HOLD:"),"explicit actual two-cold hard gate")
            controls["inactive_gate_checked"]=True
        else:
            raise AssertionError("inactive source draft cannot execute")
    else:
        b.enabled(value)
    b.need(b.source_inventory()==before and b.old().census()==census,
           "all complete source identities and original CodeTypes unchanged after pure source checking")
    return dict(schema="heptatorch.explicit2492.short32-relink-source.v1",
        status="PASS_COMPLETE_SHORT32_RELINK_SOURCE_ONLY",
        contract=value,sources=before,original_complete_source_guard=original_report,
        complete_receiving_source_inverses=checked,complete_original_helper_copies=copied,
        complete_current_definitions=definitions,original_predicates=census,
        original_selected_case=spec,source_controls=controls,
        actual_new_tool_locked=value["activation"],original_failed_run_remains="failure",
        native_executed=False,compiler_executed=False,Torch_executed=False,
        experimental_application_qualified=False,old_qualification_transferred=False,
        runtime_qualified=False,public_qualification="HOLD")


def main():
    b.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "literal Python -I -S -B and assertions")
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    b.need(not args.output.exists(),"fresh full pure source report")
    result=check()
    b.save(args.output,result)
    print(b.canonical(dict(status=result["status"],activation=result["contract"]["activation"],
        native_executed=False,compiler_executed=False,Torch_executed=False,
        public_qualification="HOLD")).decode(),flush=True)


if __name__=="__main__":
    main()
