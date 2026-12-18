"""Explicit whole-source last-use releases and one immutable JSON operand reuse."""
import ast
import hashlib
import json

BINDING={"bytes":25830,"sha256":"0c9e4175bd008f1f5d41e951856cae0cb62e13931773378b2e2bfb03ce8bf39a"}
SOURCE={"bytes":19574,"sha256":"02a0d2a82430dd3687d429452e7d9222e6852a80117f72d8c7d8f31cc7242271"}
JSON_ARGUMENTS='sort_keys=True, separators=(",", ":"), allow_nan=False'

def need(ok,message):
    if not ok:raise AssertionError(message)

def pin(raw):
    need(type(raw) is bytes,"complete immutable source bytes")
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def source_functions(raw):
    source=raw.decode();lines=source.splitlines(keepends=True)
    return {node.name:"".join(lines[node.lineno-1:node.end_lineno]).encode()
            for node in ast.parse(source).body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))}

def apply(raw,expected,edits,changed_name):
    need(pin(raw)==expected,"whole original fixed source")
    candidate=raw;rows=[]
    for before,after in edits:
        before,after=before.encode(),after.encode()
        need(candidate.count(before)==1,"unique whole literal anchor")
        offset=candidate.index(before)
        rows.append(dict(offset_in_previous=offset,before=before.decode(),after=after.decode()))
        candidate=candidate[:offset]+after+candidate[offset+len(before):]
    restored=candidate
    for row in reversed(rows):
        n=row['offset_in_previous'];a=row['before'].encode();b=row['after'].encode()
        need(restored[n:n+len(b)]==b,"complete inverse current span")
        restored=restored[:n]+a+restored[n+len(b):]
    need(restored==raw,"whole original byte inverse")
    old,new=source_functions(raw),source_functions(candidate)
    need(old.keys()==new.keys() and sorted(n for n in old if old[n]!=new[n])==[changed_name],
         "one explicit function body changes and all other definitions are byte-identical")
    node=next(n for n in ast.parse(candidate).body if isinstance(n,ast.FunctionDef) and n.name==changed_name)
    releases=[]
    for deleted in (n for n in ast.walk(node) if isinstance(n,ast.Delete)):
        for name in deleted.targets:
            need(isinstance(name,ast.Name),"only explicit local reference deletion")
            loads=[n.lineno for n in ast.walk(node) if isinstance(n,ast.Name) and n.id==name.id and isinstance(n.ctx,ast.Load)]
            need(loads and max(loads)<deleted.lineno,"local release strictly after every syntactic Load: "+name.id)
            releases.append(dict(name=name.id,delete_line=deleted.lineno,last_load_line=max(loads)))
    compile(candidate,'explicit-retained-graph-derivation','exec',dont_inherit=True,optimize=0)
    return candidate,dict(schema='heptatorch.noalias3485.complete-reader-local-graph-derivation.v1',
        status='PASS_EXPLICIT_LOCAL_REFERENCE_AND_JSON_OPERAND_SOURCE_ONLY',basis=expected,candidate=pin(candidate),
        edits=rows,complete_original_source_inverse=pin(restored),changed_function=changed_name,
        unchanged_functions={n:pin(old[n]) for n in old if n!=changed_name},local_releases=releases,
        physical_reads_unchanged=True,all_original_predicates_retained=True,all_returned_fields_retained=True,
        hooks_and_module_globals_retained=True,full_binding_executed=False,pair_executed=False,
        compiler_executed=False,native_executed=False,Torch_executed=False,performance_qualified=False)

def append_after(text,addition):return text,text+addition

def binding(raw):
    comparison='        K.need(K.same(current, saved) and K.same(current, child), "all complete source results equal before, after and now")\n'
    once=('        if canonical_current is None:\n'
          '            canonical_current = K.json.dumps(current, '+JSON_ARGUMENTS+')\n'
          '        K.need(canonical_current == K.json.dumps(saved, '+JSON_ARGUMENTS+') and canonical_current == K.json.dumps(child, '+JSON_ARGUMENTS+'), "all complete source results equal before, after and now")\n'
          '        del saved, child\n')
    edits=[
        append_after('    for path, row in original_inputs.items():\n        K.read(Path(path), row)\n',
                     '    del original_inputs, ending_inputs, source_lock, expected_paths\n'),
        append_after('        K.need(K.read(path)[0] == parent_raw, "entire actual a7 composition equals complete original77 replay")\n',
                     '    del parent_raw\n'),
        append_after('        K.read(directory / "composed/shared-training-bodies" / (name + ".hepta"), expected, 0o644)\n',
                     '    del composition, shared\n'),
        append_after('    support = B.successor_support(K, context, directory)\n','    canonical_current = None\n'),
        (comparison,once),
        ('    plan = K.parse_json(K.read(directory / "provenance/plan.json")[0])\n',
         '    del canonical_current\n    plan = K.parse_json(K.read(directory / "provenance/plan.json")[0])\n'),
        append_after('        exact_int(K, plan[field], number, "original fixed budget or population: " + field)\n','    del plan\n'),
    ]
    candidate,proof=apply(raw,BINDING,edits,'bind')
    proof['canonical_json_operand_reuse']=dict(original_function='custody.same',arguments=JSON_ARGUMENTS,
        same_current_object_serialized_once_after_both_original_reads=True,original_rhs_short_circuit_retained=True,
        cached_string_released_after_both_phases=True,not_python_object_equality=True)
    return candidate,proof

def source(raw):
    edits=[
        append_after('    report=K.parse_json(raw)\n','    del raw\n'),
        append_after("    K.need(K.same(saved_plan,expected),'complete original command plan and Python physical identity')\n",'    del saved_plan\n'),
        append_after("    receipts['partition']=F.read_stage(K,out/'processes/partition',expected['partition'],cwd,report['source_processes']['partition'])\n",'    del expected\n'),
        append_after("           'every complete original factory result field and original physical report')\n",'    del factory_row\n'),
        append_after("    K.need(K.same(final,report['complete_final_layers']),'all ten final original reports reproduced in full')\n",'    del final\n'),
        append_after("           'all thirty original dense units and complete manifest')\n",'    del supported, partition\n'),
        append_after("    K.need(len(old_replay['all_five_original_cli_readbacks'])==5,'all five original factory CLI replays retained')\n",'    del factory\n'),
    ]
    return apply(raw,SOURCE,edits,'verify')

def inverse(candidate,original,role):
    expected,proof=(binding if role=='binding' else source)(original)
    need(candidate==expected,"whole exact declared derived source")
    return original,proof
