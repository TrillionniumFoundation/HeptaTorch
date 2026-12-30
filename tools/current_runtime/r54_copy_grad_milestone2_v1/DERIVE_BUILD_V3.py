from pathlib import Path
import json,hashlib
H=Path(__file__).resolve().parent
before=(H/'BUILD_CAPTURED_FIXES.v2.py').read_text();s=before;steps=[]
def pin(s):
 b=s.encode();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def edit(a,b):
 global s
 assert s.count(a)==1,a[:120]
 p=s.index(a);out=s[:p]+b+s[p+len(a):]
 steps.append({'before':a,'after':b,'offset':p,'input':pin(s),'output':pin(out)});s=out
edit('captured-fixes-v2/candidate','captured-fixes-v3/candidate')
edit("    'retainedlayout_leaf_valid': 'low-f32-workspace-candidate-v1/retainedlayout_leaf_valid.inverse.json',\n", "    'retainedlayout_leaf_valid': 'low-f32-workspace-candidate-v1/retainedlayout_leaf_valid.inverse.json',\n    'rankn_cast_ad_view_backward_r46_v1': 'high-view-capture-candidate-v1/rankn_cast_ad_view_backward_r46_v1.inverse.json',\n    'normalization_cast_capture_r46_v1': 'high-view-capture-candidate-v1/normalization_cast_capture_r46_v1.inverse.json',\n")
edit("        'source82/tools/current_runtime/source/units/alpha_f64_partition_r39_v1.hepta'}, 'fixed original owners')", "        'source82/tools/current_runtime/source/units/alpha_f64_partition_r39_v1.hepta',\n        'source82/tools/current_runtime/source/units/normalization_cast_high_r46_v1.hepta'}, 'fixed original owners')")
edit("    changed_files = {}\n", "    changed_files = {}\n    added_declarations = {}\n")
edit("        need(undo(after, edits) == before, 'complete source inverse')",'''        if rel != RUNTIME:
            declared = set(re.findall(rb'^fn ([A-Za-z0-9_]+)\\(', after, re.M))
            called = set(re.findall(rb'"function":"([A-Za-z0-9_]+)"', after))
            missing = sorted(called - declared)
            declarations = []
            for target in missing:
                header = original_functions[target.decode()].split(b'\\n', 1)[0]
                declaration = re.sub(rb'entry\\([^)]*\\)$', b'external()', header) + b'\\n'
                need(declaration != header + b'\\n', 'fixed whole production ABI declaration')
                declarations.append(declaration)
            if declarations:
                first = re.search(rb'^fn [^\\n]+ entry\\([^)]*\\)\\n', after, re.M)
                need(first is not None, 'first full physical function')
                prefix = after[:first.start()]
                after = replace(after, prefix, prefix + b''.join(declarations), edits)
            added_declarations[rel] = [x.decode() for x in declarations]
        need(undo(after, edits) == before, 'complete source inverse')''')
edit("    need(summary['module_dependencies'] == old_summary['module_dependencies'], 'whole module dependency DAG')\n    for (_, _, old), (_, _, new) in zip(old_units, new_units):\n        need(old['signatures'] == new['signatures'], 'all64 ABI and effects')\n        need(old['imports'] == new['imports'] and old['exports'] == new['exports'], 'all64 exact declarations')",'''    dependency_changes = {n: {'before': old_summary['module_dependencies'][n], 'after': v}
                          for n, v in summary['module_dependencies'].items()
                          if old_summary['module_dependencies'][n] != v}
    for (old_entry, old_raw, old), (new_entry, new_raw, new) in zip(old_units, new_units):
        need(all(new['signatures'].get(n) == v for n, v in old['signatures'].items()), 'all original64 ABI and effects')
        need(all(new['imports'].get(n) == v for n, v in old['imports'].items()) and old['exports'] == new['exports'], 'all original64 exact declarations')
        old_import_lines = re.findall(rb'^fn [^\\n]+ external\\(\\)\\n', old_raw, re.M)
        new_import_lines = re.findall(rb'^fn [^\\n]+ external\\(\\)\\n', new_raw, re.M)
        need(new_import_lines[:len(old_import_lines)] == old_import_lines, 'all original import source bytes and order')
        name = new_entry['name']
        rel = 'source82/tools/current_runtime/source/units/' + name + '.hepta'
        additions = [x.encode() for x in added_declarations.get(rel, [])]
        need(new_import_lines[len(old_import_lines):] == additions, 'only explicitly derived new whole declarations')''')
edit("'exactly four changed functions'", "'exactly six changed functions'")
edit("sum(x['changed'] for x in member_rows) == 5, 'five changed files only'", "sum(x['changed'] for x in member_rows) == 6, 'six changed files only'")
edit("'r54.copy112.captured-fixes.complete64-source.v2'", "'r54.copy112.captured-fixes.complete64-source.v3'")
edit("'unchanged_functions': 4466", "'unchanged_functions': 4464")
edit("'changed_files': 5, 'unchanged_files': 105", "'changed_files': 6, 'unchanged_files': 104")
edit("'source_file_inverses': changed_files, 'whole_gate_reads': reads", "'source_file_inverses': changed_files, 'whole_gate_reads': reads,\n              'added_declarations': added_declarations, 'dependency_changes': dependency_changes")
edit("'build-v2/COMPLETE_SOURCE_CHECK.json'", "'build-v3/COMPLETE_SOURCE_CHECK.json'")
with (H/'BUILD_CAPTURED_FIXES.v3.py').open('x')as f:f.write(s)
with (H/'BUILD_CAPTURED_FIXES_V3_INVERSE.json').open('x')as f:json.dump({'before':{**pin(before),'whole_utf8':before},'after':{**pin(s),'whole_utf8':s},'steps':steps},f,sort_keys=True,indent=2);f.write('\n')
