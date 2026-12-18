"""Pure complete readback of the explicitly declared dense execution evidence."""
import collections

def need(ok,message):
    if not ok:raise AssertionError("complete dense evidence: "+message)

def checked_cache(O,current,empty):
    need(type(current) is dict and set(current)==set(empty),"whole fixed dense cache statistics")
    for key in ("limits","entire_immutable_input_bytes_in_key","whole_parse_graph_cached",
                "physical_reads_skipped","process_RSS_bound_claimed"):
        need(O.canonical(current[key])==O.canonical(empty[key]),"unchanged dense cache scope")
    retained=current["retained"];limits=current["limits"]
    need(type(retained) is dict and set(retained)=={"entries","payload_bytes","records"},
         "complete retained dense populations")
    for key,limit in (("entries","max_entries"),("payload_bytes","max_payload_bytes"),("records","max_records")):
        need(type(retained[key]) is int and 0<=retained[key]<=limits[limit],"bounded immutable dense cache")
    need(type(current["expressions"]) is dict and set(current["expressions"])==set(empty["expressions"]),
         "all three fixed regex identities")
    for tag,row in current["expressions"].items():
        need(type(row) is dict and set(row)==set(empty["expressions"][tag])
             and all(type(v) is int and v>=0 for v in row.values()),"strict complete dense counters")
        need(row["hits"]+row["misses"]<=row["calls"] and row["scans"]==row["calls"]-row["hits"]
             and row["scan_exceptions"]<=row["scans"] and row["bypasses"]<=row["calls"]
             and row["evictions"]<=row["misses"],"complete fixed dense scanner accounting")
    return current

def checked(O,current,context,nested,sources):
    expected=context.dense.report()
    need(type(current) is dict and set(current)==set(expected),"every dense execution report field")
    counts=current["execution_counts"];events=current["events"];installations=current["installations"]
    need(type(counts) is dict and set(counts)==set(context.dense.paths)
         and all(type(value) is int and value>0 for value in counts.values()),
         "all nine actual dense execution roles")
    need(type(events) is list and type(installations) is list,"entire ordered dense evidence sequences")
    common=O.load(sources["basis-nested/parent-common.py"],context.paths["parent-common"],
                  "complete_dense_original_common_readback")
    _,common_record=common.read(context.paths["parent-common"])
    observed=collections.Counter()
    for event in events:
        need(type(event) is dict and type(event.get("role")) is str,"ordinary whole dense event")
        role=event["role"]
        if role=="parent-common-physical-read":
            wanted=dict(role=role,input=common_record)
            need(O.canonical(event)==O.canonical(wanted),"whole physical common read for the additional fixed paths")
            continue
        need(role in context.dense.paths,"every fixed original dense role")
        path=str(context.dense.paths[role])
        filename=path+":explicit-immutable-pin-reuse-v1" if role=="cold-custody" else path
        mode=event["original_compile_defaults"]
        permitted=(False,True) if role in ("dense-partition","support-original") else (False,)
        need(type(mode) is bool and mode in permitted,"unchanged original declared compile policy")
        wanted=dict(role=role,path=path,original_source=O.pin(context.dense.bases[role]),
            executed_source=O.pin(context.dense.candidates[role]),compile_filename=filename,
            original_compile_defaults=mode,execution_attempted=True,execution_returned_normally=True)
        need(O.canonical(event)==O.canonical(wanted),"every full dense source execution event field")
        observed[role]+=1
    source=nested["dense_source_roles"]["dense-parser"]
    original_codes={name:O.pin((O.canonical(value)+"\n").encode())
                    for name,value in context.dense._original_trees.items()}
    derived_code=O.pin((O.canonical(context.dense._derived_trees["parse_source"])+"\n").encode())
    for event in installations:
        wanted=dict(path=str(context.dense.paths["dense-parser"]),source=O.pin(context.dense.bases["dense-parser"]),
            derived_whole_source=O.pin(context.dense.candidates["dense-parser"]),
            post_import_input_before_install=source,install_attempted=True,install_returned_normally=True,
            original_SourceFileLoader_call_retained_in_fixed_partition=True,
            original_module_initializer_precedes_explicit_function_derivation=True,
            original_code=original_codes,derived_parse_code=derived_code,
            explicit_audit_observations=["object.__getattr__:__code__","object.__setattr__:__code__"],
            post_import_input_after_install=source,original_function_objects_retained=True,
            original_defaults_and_globals_retained=True,one_complete_function_code_changed=True,
            other_complete_functions_unchanged=10,original_source_file_modified=False,fresh_module_not_shared=True)
        need(O.canonical(event)==O.canonical(wanted),"every original post-import function-code observation field")
    observed["dense-parser"]+=len(installations)
    need(dict(observed)==counts and len(installations)>0,
         "all actual dense events and installations account for every recorded execution")
    expected.update(execution_counts=counts,events=events,installations=installations,
                    regex_cache=checked_cache(O,current["regex_cache"],expected["regex_cache"]))
    need(O.canonical(current)==O.canonical(expected),"every complete dense derivation and execution field")
    return current

def checked_passthrough(O,events,context):
    need(type(events) is list and events,"complete original cold-loader passthrough observations")
    records={}
    for event in events:
        need(type(event) is dict and type(event.get("path")) is str,"ordinary full original load observation")
        path=O.Path(event["path"])
        need(context.dense.role(path) not in ("support-original","support-e891","support-factory","support-noalias",
                                            "dense-partition","dense-parser"),
             "only undelegated cold paths retain the original executable bytes")
        raw,row=O.read(path)
        need(type(event["original_compile_defaults"]) is bool and event["original_compile_defaults"] is False,
             "the original cold custody loader compilation policy")
        wanted=dict(path=str(path),source=O.pin(raw),compile_filename=str(path),
            original_compile_defaults=False,execution_attempted=True,execution_returned_normally=True)
        need(O.canonical(event)==O.canonical(wanted),"every original passthrough source and execution field")
        need(str(path) not in records or O.canonical(records[str(path)])==O.canonical(row),
             "one stable physical input for repeated original loads")
        records[str(path)]=row
    return events,records
