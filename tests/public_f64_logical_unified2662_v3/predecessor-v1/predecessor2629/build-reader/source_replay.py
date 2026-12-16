#!/usr/bin/env python3
"""Independent complete eighteen-stage source replay for the exact unified clone image."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import traceback

SOURCE = {"bytes":8346775,"sha256":"f1ba50912c3c28fce27fbc88eaa1748b37e877623a4f36e8522d7a03cf4674b0"}
COMPOSITOR = {"bytes":12622,"sha256":"6d49f5174cdaa42bf7c2048f1b3494ad382b70f2729f0ca661fbd3a954a83d30"}
STATUS = "PASS_COMPLETE_UNIFIED_CLONE_RETAINED_SOURCE_INVERSES"

def need(value, message):
    if not value:
        raise ValueError(message)

def identity(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def unique(pairs):
    value = {}
    for key,item in pairs:
        need(key not in value, "no duplicate JSON key")
        value[key] = item
    return value

def decode(raw):
    return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda value:(_ for _ in ()).throw(ValueError(value)))

def same_json(left, right):
    return json.dumps(left,sort_keys=True,separators=(",",":"),allow_nan=False)==json.dumps(right,sort_keys=True,separators=(",",":"),allow_nan=False)

def normalize(value, current_root, recorded_root, omit_inputs=False):
    if isinstance(value,dict):
        return {normalize(key,current_root,recorded_root):normalize(item,current_root,recorded_root,omit_inputs)
                for key,item in value.items() if not (omit_inputs and key=="inputs")}
    if isinstance(value,list):
        return [normalize(item,current_root,recorded_root,omit_inputs) for item in value]
    if isinstance(value,str):
        return value.replace(str(current_root),str(recorded_root))
    return value

def maps(value, location=()):
    found = {}
    if isinstance(value,dict):
        for key,item in value.items():
            if key=="inputs":
                need(isinstance(item,dict),"every source input map is complete")
                found[location+(key,)] = item
            else:
                found.update(maps(item,location+(key,)))
    elif isinstance(value,list):
        for index,item in enumerate(value):
            found.update(maps(item,location+(index,)))
    return found

def complete_source_replay(top_path, top, bind, original_report, source_package):
    compositor = bind(top["compositor"]["path"],COMPOSITOR)
    need({key:top["compositor"][key] for key in SOURCE}==COMPOSITOR,"fixed whole compositor report identity")
    configuration_path = bind(top["configuration"]["path"],top["configuration"])
    configuration = decode(configuration_path.read_bytes())
    stored_path = Path(top["child_reports"]["compose"]["path"]).resolve(strict=True)
    recorded = original_report(stored_path,top["child_reports"]["compose"])
    need(recorded["status"]==STATUS and recorded["source"]==SOURCE and recorded["functions"]==2629
         and recorded["source_composition_stages"]==18
         and recorded["complete_parent_inverse"] and recorded["complete_clone_donor_reconstruction"]
         and recorded["all_six_wrappers_and_eleven_additions_exact"]
         and recorded["all_original_logical_functions_unchanged"] and recorded["shared_VML_kernel_unchanged"]
         and recorded["original_partition_parser_full_source_admission"]
         and recorded["all_complete_inputs_unchanged"],"complete original source admission")
    persistent = {}
    recorded_maps = maps(recorded)
    for table in recorded_maps.values():
        for path,pin in table.items():
            resolved = bind(path,pin)
            need(persistent.setdefault(str(resolved),pin)==pin,"whole original source input joins agree")
    spec = importlib.util.spec_from_file_location("unified_complete_native_envelope_regeneration",compositor)
    producer = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = producer
    spec.loader.exec_module(producer)
    scratch = Path(tempfile.mkdtemp(prefix="heptatorch-unified-source-replay-")).resolve()
    fresh_root = scratch/"composed"
    recorded_root = stored_path.parent
    previous_cwd = Path.cwd()
    succeeded = False
    try:
        os.chdir(Path(source_package).resolve(strict=True).parents[2])
        source, proof = producer.compose(configuration,fresh_root)
        os.chdir(previous_cwd)
        proof_bytes = (json.dumps(proof,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
        need((fresh_root/"source-admission.json").read_bytes()==proof_bytes,
             "entire returned producer proof exactly equals its complete serialized original")
        proof = decode(proof_bytes)
        need(identity(source)==SOURCE and proof["source"]==SOURCE,"entire regenerated source bytes")
        fresh_maps = maps(proof)
        need(set(fresh_maps)==set(recorded_maps),"every nested original source input map retained")
        fresh_inputs = {}
        generated_json = set()
        for location,table in fresh_maps.items():
            old = recorded_maps[location]
            translated = {normalize(path,fresh_root,recorded_root):pin for path,pin in table.items()}
            need(len(translated)==len(table) and set(translated)==set(old),
                 "complete source input path census after exact output-root translation")
            for path,pin in table.items():
                path = Path(path).resolve(strict=True)
                raw = path.read_bytes()
                need(identity(raw)==pin,"complete newly regenerated source input bytes")
                need(fresh_inputs.setdefault(str(path),pin)==pin,"repeated full fresh source input agrees")
                original_path = Path(normalize(str(path),fresh_root,recorded_root))
                old_pin = old[str(original_path)]
                if path.is_relative_to(fresh_root):
                    old_raw = original_path.read_bytes()
                    need(identity(old_raw)==old_pin,"complete original generated source input bytes")
                    if path.suffix==".json":
                        generated_json.add(path)
                        need(same_json(normalize(decode(raw),fresh_root,recorded_root,True),
                             normalize(decode(old_raw),recorded_root,recorded_root,True)),
                             "all regenerated JSON source semantics agree after path translation")
                    else:
                        need(raw==old_raw and pin==old_pin,"all regenerated non-JSON bytes identical")
                else:
                    need(pin==old_pin and identity(path.read_bytes())==pin,
                         "all persistent source inputs identical to the cold build")
        need(same_json(normalize(proof,fresh_root,recorded_root,True),
             normalize(recorded,recorded_root,recorded_root,True)),
             "whole fresh source proof semantics equal the original proof")
        fresh_files = {}
        for path in sorted(fresh_root.rglob("*")):
            need(not path.is_symlink(),"no generated source replay symlink")
            if path.is_file():
                raw = path.read_bytes()
                fresh_files[str(path.relative_to(fresh_root))] = identity(raw)
                old_path = recorded_root/path.relative_to(fresh_root)
                need(old_path.is_file() and not old_path.is_symlink(),"every fresh source artifact has an exact old path")
                old_raw = old_path.read_bytes()
                bind(old_path,identity(old_raw))
                if path.suffix==".json":
                    need(same_json(normalize(decode(raw),fresh_root,recorded_root,True),
                         normalize(decode(old_raw),recorded_root,recorded_root,True)),
                         "every complete generated JSON artifact retains all non-input fields")
                    new_maps,old_maps = maps(decode(raw)),maps(decode(old_raw))
                    need(set(new_maps)==set(old_maps),"every generated JSON input map retained")
                    for location,table in new_maps.items():
                        prior=old_maps[location]
                        need({normalize(key,fresh_root,recorded_root) for key in table}==set(prior),
                             "every generated JSON full input map census")
                        for name,pin in table.items():
                            item=Path(name).resolve(strict=True)
                            need(identity(item.read_bytes())==pin,"every generated JSON input whole bytes")
                            original_name=normalize(str(item),fresh_root,recorded_root)
                            bind(original_name,prior[original_name])
                            if not item.is_relative_to(fresh_root):
                                need(pin==prior[original_name],"every persistent nested generated input pin unchanged")
                else:
                    need(raw==old_raw,"every complete generated non-JSON artifact identical")
        recorded_census={str(path.relative_to(recorded_root)) for path in recorded_root.rglob("*") if path.is_file()}
        need(set(fresh_files)==recorded_census,"whole regenerated source directory census")
        for relative,pin in fresh_files.items():
            need(identity((fresh_root/relative).read_bytes())==pin,"all regenerated source files unchanged after complete replay")
        for path,pin in persistent.items():
            bind(path,pin)
        inverse=dict(source=SOURCE,functions=2629,complete_parent_inverse=True,inputs=persistent,
            source_composition_stages=18,complete_clone_donor_reconstruction=True,
            all_six_wrappers_and_eleven_additions_exact=True,
            original_partition_parser_full_source_admission=True,
            complete_source_proof_semantics_rechecked=True,complete_nested_input_maps=len(recorded_maps),
            complete_fresh_source_files_rechecked=len(fresh_files),original_report_modified=False,
            native_executed=False,torch_executed=False)
        succeeded=True
        return source,inverse
    except BaseException as error:
        failure=dict(status="FAIL_COMPLETE_FRESH_UNIFIED_SOURCE_REPLAY",error=type(error).__name__,
            message=str(error),traceback=traceback.format_exc(),scratch=str(scratch),
            original_source_report=str(stored_path),original_report_modified=False)
        (scratch/"source-replay-failure.json").write_text(json.dumps(failure,sort_keys=True,indent=2)+"\n")
        raise ValueError("complete source replay failed; original fresh evidence retained at "+str(scratch)) from error
    finally:
        os.chdir(previous_cwd)
        if succeeded:
            shutil.rmtree(scratch)
