#!/usr/bin/env python3
import ast
import json
from pathlib import Path
import re
BASE=Path(__file__).resolve().parent
text=json.loads((BASE/'parent-formal-review.json').read_bytes())['files']['tools/ci/typed_saved_original2115_cold_v1/build.py']['text']
lines=text.splitlines(keepends=True);node=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name=='verify_source')
p=''.join(lines[node.lineno-1:node.end_lineno])
numbers={2090:2115,2115:2136,2083:2111,22845:23137,90104:91728,23137:23371,91728:92811}
p=re.sub(r'(?<![0-9A-Za-z_])('+'|'.join(map(str,numbers))+r')(?![0-9A-Za-z_])',lambda m:str(numbers[int(m.group())]),p)
p=p.replace('typed-saved-original2115','typed-saved-adleaf60001').replace('SavedOriginal2115','SavedADleaf60001')
for old,new in [("contract['changes'] == 7","contract['changes'] == 4"),("contract['added_functions'] == 25","contract['added_functions'] == 21"),("contract['wire'] == 220","contract['wire'] == 60001"),('len(set(declared)) == 7','len(set(declared)) == 4'),('len(set(added)) == 25','len(set(added)) == 21'),('seven exact replacements and twenty-five helpers','four exact replacements and twenty-one helpers'),('all thirty-two complete','all twenty-five complete'),('all2075 retained','all2111 retained'),('complete fixed immediate2077 parent','complete fixed immediate2115 parent')]:
    assert old in p,old;p=p.replace(old,new)
start=p.index('    actual_header_changes = {}\n');end=p.index("    need({name: pin(after[name])",start)
p=p[:start]+'''    actual_header_changes = {}
    for name in old_order:
        need(old['signatures'][name] == new['signatures'][name]
             and before[name].split(b'\\n', 1)[0] == after[name].split(b'\\n', 1)[0],
             ('every complete original declaration, parameter/order, return and effects unchanged', name))
        if name not in changed:
            need(before[name] == after[name], ('every complete unchanged parent function', name))
'''+p[end:]
start=p.index('    derivations = scope_inverse[');end=p.index("    need(contract['source_format']",start)
p=p[:start]+'''    retained_functions = []
    for name, retained_name in [('saved_release', 'saved_adleaf60001_previous_saved_release'),
                                ('command', 'saved_adleaf60001_previous_command')]:
        retained = after[retained_name]
        need(retained_name in added and retained.startswith(('fn '+retained_name+'(').encode())
             and retained.replace(('fn '+retained_name+'(').encode(), ('fn '+name+'(').encode(), 1) == before[name],
             ('entire original function retained under declaration-only delegate', name))
        retained_functions.append(dict(name=name, retained_as=retained_name, body=pin(retained)))
    repository = HERE.parents[2]
    registered_path = 'tools/current_runtime/typed_saved_adleaf60001_v1/compose-registered.py'
    registered = load_pinned(repository / registered_path, FIXED[registered_path],
                             'saved60001_formal_registered_source')
    registered_candidate, registered_inverse, registered_report_raw = registered.generate(repository)
    registered_report = json.loads(registered_report_raw, object_pairs_hook=parser.unique_object)
    wire_inverse_path = 'tools/current_runtime/typed_saved_adleaf60001_v1/generated-v1/whole-inverse.json'
    wire_inverse_raw, _ = read(repository / wire_inverse_path, FIXED[wire_inverse_path])
    need(registered_candidate == candidate and registered_inverse == wire_inverse_raw,
         'complete original228-to60001 inverse and generated candidate reproduced')
    need(registered_report['main'] == contract['registered_main'] == 'fa111912acc9165225b956e16284feefad056a53'
         and registered_report['source'] == CANDIDATE_PIN
         and registered_report['exact_registration']['present_opcodes'] == [60001]
         and registered_report['exact_registration']['registered_dispatcher_aliases'] == {'60001':['command']}
         and registered_report['current_main_numerical_qualification'] is False
         and registered_report['qualification_transferred_from_saved228'] is False
         and all(registered_report[k] is None for k in ('formal_parser','formal_cold_first','formal_cold_second','formal_native','formal_official_reference')),
         'complete fixed-main census/registration, exclusive wire and no transferred actual qualification')
    wire_inverse = json.loads(wire_inverse_raw, object_pairs_hook=parser.unique_object)
    old228_path = 'tools/current_runtime/typed_saved_adleaf228_v1/aggregate.hepta'
    old228_raw, _ = read(repository / old228_path, FIXED[old228_path])
    parsed228 = parser.parse_source(old228_raw);bodies228=parsed228['definitions']
    need(wire_inverse['parent'] == pin(old228_raw) and wire_inverse['candidate'] == CANDIDATE_PIN
         and wire_inverse['old_order'] == list(bodies228) and wire_inverse['new_order'] == new_order
         and len(wire_inverse['whole_functions']) == 25, 'complete same-size function-population wire inverse')
    restored=dict(after)
    for row in wire_inverse['whole_functions']:
        need(row['before'].encode() == bodies228[row['before_name']]
             and row['after'].encode() == after[row['after_name']], 'complete25 wire/namespace function inverse')
        del restored[row['after_name']]
    for row in wire_inverse['whole_functions']: restored[row['before_name']]=row['before'].encode()
    need(header + b''.join(restored[name] for name in wire_inverse['old_order']) == old228_raw,
         'whole exact original228 source recovered without inheriting its execution')
'''+p[end:]
p=p.replace('all seven replacements and25 additions','all four replacements and21 additions').replace('published220','published60001').replace('wire220','wire60001')
p=p.replace('unchanged_original_declaration_lines=2089','unchanged_original_declaration_lines=2115')
p=p.replace('published_full_derivations=18, retained_original_functions=retained_functions','published_wire_whole_derivations=25, retained_original_functions=retained_functions,\n        fixed_main_registration=registered_report, wire_inverse=pin(wire_inverse_raw),')
# Remove only the resulting duplicate comma, not any source predicate.
p=p.replace('wire_inverse=pin(wire_inverse_raw),,','wire_inverse=pin(wire_inverse_raw),')
ast.parse(p)
with (BASE/'verify-source-template.py').open('x') as f:f.write(p)
print(len(p.encode()))
