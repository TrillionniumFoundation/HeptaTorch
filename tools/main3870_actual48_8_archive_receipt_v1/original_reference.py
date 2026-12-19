"""Restore full historical48/8 reference bytes and source evidence; never run archived programs."""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
import importlib.util
HERE=Path(__file__).resolve().parent
def load_common():
    path=HERE/"common.py";raw=path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=="8bc9f2810179c9124affacbb60c2cdc95e0006eec3035985d48caa91eaea38f8"
    m=importlib.util.module_from_spec(importlib.util.spec_from_file_location("wide3870_reference_complete_helpers",path))
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);assert path.read_bytes()==raw
    return m
G=load_common()
def main():
    G.environment()
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--historical-root",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    result=dict(schema="heptatorch.wide3870.complete-historical48-8-reference-receipt.v1",
        status="FAIL_COMPLETE_HISTORICAL_REFERENCE_RESTORATION",source=G.SOURCE,
        original_archived_reference_qualified_for_new_image=False,current_native_executed=False,
        Torch_executed=False,archived_code_executed=False,full_current_private_custody=False)
    inputs=G.Inputs();code=1
    try:
        c,cpin=G.contract()
        for name,pin in c["local_inputs"].items():inputs.read(G.relative(HERE,name),pin)
        historical=a.historical_root.absolute()
        G.need(historical.resolve(strict=True)==historical,"canonical fixed historical checkout")
        fixed=c["historical_reference"];root=G.relative(historical,fixed["consumer_path"])
        manifest_raw=inputs.read(root/"publication-manifest.json",fixed["publication"])
        manifest=G.decode(manifest_raw)
        G.need(manifest["archive"]==fixed["archive"] and manifest["archive_index"]==fixed["index"],"whole historical archive/index identities")
        G.need(manifest["complete_original_files"]==fixed["original_files"]==1630 and manifest["total_original_file_bytes"]==fixed["original_bytes"]==263679133,"complete archived population")
        for name,pin in manifest["files"].items():inputs.read(G.relative(root,name),pin)
        transport_raw=inputs.read(root/"transport-index.json",fixed["transport"])
        transport=G.decode(transport_raw)
        G.need(transport["archive"]==fixed["archive"] and transport["index"]==fixed["index"] and len(transport["parts"])==76,"complete fixed76 transport")
        original=G.module(HERE/"archive_reader.py","wide3870_unchanged_historical_archive_reader",c["local_inputs"]["archive_reader.py"])
        original_inputs={}
        got_root,got_manifest=original.publication(historical,dict(path=fixed["consumer_path"],manifest=fixed["publication"]),original_inputs)
        G.need(got_root==root and got_manifest==manifest,"original full-publication reader bound to exactly selected checkout")
        def select(name):
            if name in ("inputs/fixed48-reference.json","inputs/fixed65-wide8-reference.json"):return name
            if name.startswith(("public48-v2/","legacy65-wide8-package-v1/")):return name
            if name=="consumer-binding-inverses.json":return name
            return None
        restored=out/"complete-originals";restored.mkdir()
        receipt=original.restore_encoded(root,restored,original_inputs,selection=select,expected_archive=fixed["archive"])
        G.need(receipt["status"]=="PASS_COMPLETE_ARCHIVE_AND_SELECTED_RESTORATION" and receipt["archive"]==fixed["archive"] and receipt["index"]==fixed["index"],"full original reader succeeded")
        G.need(receipt["verified_files"]==1630 and receipt["verified_file_bytes"]==263679133 and receipt["all_complete_members_and_modes_verified"] is True,"every full archived member, mode and byte identity")
        selected={}
        for row in receipt["selected"]:
            path=G.relative(restored,row["destination"]);raw,fact=G.read(path,row)
            G.need(row["original"]==row["destination"],"all original reference/harness paths retained")
            selected[row["original"]]=dict(identity=G.identity(raw),current_file=fact,original_mode=row["mode"])
        references={}
        for profile in ("public48","wide8"):
            spec=c["profiles"][profile];name=spec["reference_path"];path=G.relative(restored,name)
            raw,fact=G.read(path,spec["reference"]);ref=G.decode(raw)
            case_raw=inputs.read(HERE/profile/"cases.json",spec["cases"]);plan=G.decode(case_raw)
            G.need(ref["status"]==spec["reference_status"] and ref["case_source"]==G.identity(case_raw),"original complete observation and exact case source")
            G.need(ref["cases"]==len(ref["rows"])==spec["case_count"] and ref["cycles"]==spec["cycle_count"] and ref["snapshots"]==spec["snapshot_count"],"complete frozen reference population")
            G.need(ref["rng_unchanged"] is True and ref["inputs_unchanged"] is True and ref["audit"]["process_attempts"]==ref["original_audit"]["process_attempts"]==0,"unchanged original reference assertions")
            G.need(ref["original_tensor_fields"]==plan["original_tensor_fields"] and len(ref["original_tensor_fields"])==14,"all fourteen original archived tensor fields")
            for index,(case,row) in enumerate(zip(plan["cases"],ref["rows"],strict=True)):
                G.need(row["spec"]==case and row["name"]==case["name"] and row["status"]=="PASS_COMPLETE_REFERENCE_OBSERVATION" and len(row["cycles"])==8 and row["snapshot_count"]==case["expected_snapshot_count"],"complete archived case "+profile+"/"+str(index))
            references[profile]=dict(path=str(path),identity=G.identity(raw),current_file=fact,cases=ref["cases"],cycles=ref["cycles"],snapshots=ref["snapshots"],
                complete_original_reference_metadata={key:value for key,value in ref.items() if key!="rows"},
                original_tensor_fields=ref["original_tensor_fields"],
                historical_physical_records_preserved=True,current_private_custody_reconstructed=False)
        G.need(all(name in selected for name in ("inputs/fixed48-reference.json","inputs/fixed65-wide8-reference.json","public48-v2/run_native.py","public48-v2/compare_component.py","legacy65-wide8-package-v1/run_native.py","legacy65-wide8-package-v1/compare_component.py")),"all complete original reference and harness entrances restored")
        for path,pin in original_inputs.items():inputs.read(path,pin)
        before_after=inputs.finish()
        result.update(status="PASS_COMPLETE_HISTORICAL_REFERENCE_BYTES_AND_SOURCE_ONLY",
            contract=cpin,historical_publication_commit=fixed["commit"],historical_full_custody_commit=fixed["original_fixed_Torch_full_custody_commit"],
            original_consumer_qualification_scope="Historical3811 archive transport only; no3802 or current3870 native qualification transferred",
            whole_publication=G.identity(manifest_raw),whole_transport_index=G.identity(transport_raw),
            complete_original_archive_receipt=receipt,complete_selected_file_bindings=selected,
            complete_references=references,complete_inputs=before_after,all_inputs_unchanged=True,
            original48_and8_case_objects_unchanged=True,reference_original_fields_archived=14,public_fields_to_be_compared=12,
            current_native_image=None,current_numeric_qualification=False,
            original_four_platform_ULP_differences=c["historical_four_ULP_differences"],
            existing_Adam16_gate_unchanged=True,all_historical_full_reports_retained=True)
        code=0
    except BaseException:
        result["failure"]=traceback.format_exc()
    finally:
        G.save(out/"report.json",result)
        print(json.dumps({key:result.get(key) for key in ("schema","status","whole_publication","whole_transport_index","failure","Torch_executed","current_native_executed")},sort_keys=True),flush=True)
    return code
if __name__=="__main__":raise SystemExit(main())
