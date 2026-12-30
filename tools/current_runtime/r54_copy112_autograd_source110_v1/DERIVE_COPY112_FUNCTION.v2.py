"""Derive the complete input-bound materializer body with exact text inverses."""
from pathlib import Path
import ast, hashlib, json

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / 'numeric-recovery-v2/logical-not-source110-v1/prepared/MATERIALIZE_LOGICAL_NOT_SOURCE110.py'


def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def main():
    full = ORIGINAL.read_text()
    before = full[full.index('def derive('):full.index('\nclass Reader:')]
    source = before
    edits = []
    def edit(a, b):
        nonlocal source
        assert a != b and source.count(a) == 1, a[:120]
        at = source.index(a)
        changed = source[:at] + b + source[at + len(a):]
        edits.append(dict(offset=at, before=a, after=b, whole_before=pin(source), whole_after=pin(changed)))
        source = changed
    def block(start, end, replacement):
        a = source[source.index(start):source.index(end)]
        edit(a, replacement)
    edit('"complete logical-not source packet"', '"complete copy112-autograd source packet"')
    edit('"one immutable logical-not source request"', '"one immutable copy112-autograd source request"')
    edit('expected_functions={"rankn_logical_not_common_tensor","rankn_logical_not_value"}', 'expected_functions={"retained_enable","r45_leaf_view_route","scanad3845_basic","retainedlayout_leaf_valid","gradient_get_public","rankn_cast_ad_view_backward_r46_v1","normalization_cast_capture_r46_v1"}')
    block(' prefix="source82/', ' def apply_steps(', ''' prefix="source82/tools/current_runtime/source/";runtime=prefix+"runtime.hepta";mp=prefix+"manifest.json"
 changed_names=sorted(q["changed_members"])
 need(patch["schema"]=="r54.copy112-seven.complete-whole-functions.v1"and set(patch["functions"])==expected_functions
      and sorted(patch["files"])==changed_names and len(changed_names)==6,"exact seven original functions and six source files")
 need(prepared["schema"]=="r54.copy112-seven.complete110.v1"and prepared["SOURCE_qualified"]is False
      and prepared["native_qualified"]is False and prepared["unchanged_members"]==104 and prepared["changed_members"]==6
      and prepared["unchanged_functions"]==4463 and set(prepared["changed_functions"])==expected_functions,
      "prepared source proof carries no execution qualification")
''')
    block(' for n,e in patch["functions"].items():', ' seen={};reads=[]', ''' for n,e in patch["functions"].items():
  a,b=e["before_utf8"].encode(),e["after_utf8"].encode()
  need(pin(a)==e["before"]and pin(b)==e["after"]and a!=b
       and a.split(b"\\n",1)[0]==b.split(b"\\n",1)[0]
       and a.startswith(("fn "+n+"(").encode())and a.endswith(b"end\\n")and b.endswith(b"end\\n"),"complete seven function endpoints and ABI")
''')
    block(' need(parent["schema"]==', ' inputs={};groups={};input_rows={}', ''' need(parent["schema"]=="r54.logical-not.complete110-materialization-proof.v1"
      and parent["status"]=="PASS_COMPLETE110_SOURCE_PREPARATION_ONLY"and parent["all_outputs_whole_readback"]is True
      and parent["source_members"]==110 and parent["changed_members"]==3 and parent["unchanged_members"]==107
      and parent["original64_gate_executed"]is True and parent["original_limits"]==q["limits"]
      and parent["whole_reads"]==230 and len(parent["whole_input_rows"])==115 and len(parent["runtime_input_readback"])==345,
      "entire actual logical_not parent materialization")
 need(parent["source_index"]==q["source_index"]and parent["origin_index"]==q["origin_index"]
      and parent["member_path_map"]==q["member_map"]and parent["derivation"]==q["parent_source_relation"],"all four actual parent bindings")
 need(parent["models_executed"]is False and parent["source_compiler_linker_native_executed"]is False
      and all(parent[k]is None for k in("full_SOURCE_admission","full_PyTorch_qualification")),"no qualification inherited from parent materialization")
 need(composition["schema"]=="r54.logical-not.complete110-source-relation.v1"
      and composition["status"]=="PASS_COMPLETE110_SOURCE_RELATION_ONLY"and composition["members"]==mapping["members"]
      and composition["all110_reverse_equal"]is True and composition["all107_unchanged"]is True
      and composition["all28_client_bytes_unchanged"]is True and composition["unchanged_function_count"]==4468
      and set(composition["actual_changed_functions"])=={"rankn_logical_not_common_tensor","rankn_logical_not_value"}
      and composition["current_summary"]==prepared["baseline"]and composition["original_limits"]==q["limits"]
      and composition["native_executed"]is False and composition["full_SOURCE_admission"]is None,
      "complete actual logical_not source relation and original populations")
''')
    edit('sum(len(b)for b in inputs.values())==32994456', 'sum(len(b)for b in inputs.values())==q["before_member_bytes"]')
    edit('for n in (runtime,unit):', 'for n in sorted(set(changed_names)-{mp}):')
    edit('len(e["edits"])==2,"two complete function replacements in each physical source"', 'len(e["edits"])==q["source_file_edit_counts"][n],"exact complete source edit population"')
    edit('changed==changed_names and len(changed)==3,"only runtime/unit08/manifest change"', 'changed==changed_names and len(changed)==6,"only runtime/four fixed owners/manifest change"')
    edit('sum(len(b)for b in modified.values())==32997704', 'sum(len(b)for b in modified.values())==q["after_member_bytes"]')
    edit('types.ModuleType("logical_not_original_complete64")', 'types.ModuleType("copy112_original_complete64")')
    edit('virtual=Path("/complete-logical-not-source")', 'virtual=Path("/complete-copy112-source")')
    block(' signatures=[]', ' before_parsed=builder.parse_source', ''' signatures=[]
 for (bn,br,b),(an,ar,a)in zip(before_units,after_units):
  need(bn["name"]==an["name"]and bn["path"]==an["path"]and b["exports"]==a["exports"],"every original64 ordered provider unchanged")
  need(all(a["signatures"].get(n)==v for n,v in b["signatures"].items())
       and all(a["imports"].get(n)==v for n,v in b["imports"].items()),"every original64 ABI/import/effect remains identical")
  rel=prefix+"units/"+bn["name"]+".hepta"
  old_declarations=re.findall(rb"^fn [^\\n]+ external\\(\\)\\n",br,re.M)
  new_declarations=re.findall(rb"^fn [^\\n]+ external\\(\\)\\n",ar,re.M)
  extra=[x.encode()for x in prepared["added_declarations"].get(rel,[])]
  need(new_declarations==old_declarations+extra,"only fixed existing-callee declarations appended after all original declarations")
  signatures.append(dict(name=bn["name"],original_signatures=len(b["signatures"]),current_signatures=len(a["signatures"]),original_imports=len(b["imports"]),current_imports=len(a["imports"]),original_exports_equal=True,all_original_abi_equal=True,added_declarations=[x.decode()for x in extra]))
 need(signatures==prepared["complete64_signature_relations"],"complete independent all64 signature relation")
''')
    edit('"only two original function definitions change"', '"only seven original function definitions change"')
    edit('"complete physical two-function endpoints"', '"complete physical seven-function endpoints"')
    block(' need(patch["functions"]["rankn_logical_not_common_tensor"]', ' before_external=', ''' for name in ("rankn_logical_not_common_tensor","rankn_logical_not_value"):
  need(before_parsed["definitions"][name]==after_parsed["definitions"][name],"entire current logical_not implementation retained")
 need(set(patch["preserved_logical_not_functions"])=={"rankn_logical_not_common_tensor","rankn_logical_not_value"},"both complete logical_not functions preserved")
''')
    edit('before_external==old["external_calls"]==26477 and after_external==q["after_external_calls"]==26479', 'before_external==old["external_calls"]==q["counts"]["external_calls"]==prepared["before_external_calls"] and after_external==q["after_external_calls"]==prepared["after_external_calls"]')
    source_schemas = [
        ('r54.logical-not.complete110-source-relation.v1','r54.copy112-autograd.complete110-source-relation.v1'),
        ('r54.logical-not.complete110-origin.v1','r54.copy112-autograd.complete110-origin.v1'),
        ('r54.logical-not.complete110-input.v1','r54.copy112-autograd.complete110-input.v1'),
        ('r54.logical-not.complete110-member-relation.v1','r54.copy112-autograd.complete110-member-relation.v1'),
        ('r54.logical-not.complete-metadata-inverse.v1','r54.copy112-autograd.complete-metadata-inverse.v1'),
        ('r54.logical-not.complete-cold-continuation.unbound.v1','r54.copy112-autograd.complete-cold-continuation.unbound.v1'),
        ('r54.logical-not.complete110-materialization-proof.v1','r54.copy112-autograd.complete110-materialization-proof.v1'),
    ]
    # The parent relation must retain its original schema check. Only change
    # the source_relation constructor's schema, not the earlier parent gate.
    edit('source_relation=dict(schema="r54.logical-not.complete110-source-relation.v1"', 'source_relation=dict(schema="r54.copy112-autograd.complete110-source-relation.v1"')
    for a,b in source_schemas[1:-1]:
        edit(a,b)
    edit('proof=dict(schema="r54.logical-not.complete110-materialization-proof.v1"', 'proof=dict(schema="r54.copy112-autograd.complete110-materialization-proof.v1"')
    edit('all107_unchanged=True', 'all104_unchanged=True')
    edit('unchanged_function_count=4468,actual_changed_functions=actual_changed', 'unchanged_function_count=4463,actual_changed_functions=actual_changed,preserved_logical_not_functions=patch["preserved_logical_not_functions"]')
    edit('unchanged_members=107,changed_members=3,normalization_preserves', 'unchanged_members=104,changed_members=6,normalization_preserves')
    edit('original731=None,additional244=None,actual_comparison=None', 'original731=None,additional244=None,original_copy112=None,actual_comparison=None')
    edit('source_members=110,changed_members=3,unchanged_members=107,original64_gate_executed', 'source_members=110,changed_members=6,unchanged_members=104,original64_gate_executed')
    # The added full declaration comparison requires an explicit re import.
    edit('def derive(read,packet):\n', 'def derive(read,packet):\n import re\n')
    ast.parse(source)
    reverse = source
    for e in reversed(edits):
        at = e['offset']
        assert pin(reverse) == e['whole_after'] and reverse[at:at+len(e['after'])] == e['after']
        reverse = reverse[:at] + e['before'] + reverse[at+len(e['after']):]
        assert pin(reverse) == e['whole_before']
    assert reverse == before
    output = HERE / 'COPY112_DERIVE.py'
    with output.open('x') as f:
        f.write(source)
    inverse = dict(schema='r54.copy112-autograd.derive-body-whole-inverse.v1',before=dict(**pin(before),whole_utf8=before),after=dict(**pin(source),whole_utf8=source),edits=edits)
    with (HERE / 'COMPLETE_DERIVE_BODY_INVERSE.json').open('xb') as f:
        f.write(enc(inverse))
    print(json.dumps({'derive':pin(source),'edits':len(edits)}))


if __name__ == '__main__':
    main()
