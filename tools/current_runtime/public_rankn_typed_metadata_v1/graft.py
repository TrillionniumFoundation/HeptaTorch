#!/usr/bin/env python3
"""Extend only the ordinary opcode96/action0 typed metadata query to rank N."""
import hashlib
import json
import re

PARENT = dict(bytes=11631346, sha256='6008bd176cd43fba37325c0307fe43ec8e7fbe2a07879d2a6c7b351c7658e940')
TARGETS = {'view_previous_typed_command', 'scalar_previous_typed_command'}
NEW = {'publicmetadata3604_node', 'publicmetadata3604_lookup', 'publicmetadata3604_view'}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def functions(raw):
    if isinstance(raw, bytes):
        raw = raw.decode()
    matches = list(re.finditer(r'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n', raw, re.M))
    result = {m[1]: m[0] for m in matches}
    need(len(result) == len(matches) == len(re.findall(r'^fn ', raw, re.M)), 'whole unique function census')
    return result


def derive(old):
    need(not NEW.intersection(old), 'fresh metadata helper namespace')
    added, replaced, inverses = {}, {}, []

    def edit(original_name, new_name, edits, add):
        original = old[original_name]
        current = original
        changes = []
        if original_name != new_name:
            edits = [('fn ' + original_name + '(', 'fn ' + new_name + '('), *edits]
        for before, after in edits:
            need(before != after and current.count(before) == 1 and after not in current,
                 'one unambiguous complete-function edit: ' + original_name)
            current = current.replace(before, after, 1)
            changes.append(dict(before=before, after=after, count=1))
        recovered = current
        for row in reversed(changes):
            need(recovered.count(row['after']) == row['count'], 'whole inverse cardinality')
            recovered = recovered.replace(row['after'], row['before'])
        need(recovered == original, 'complete original function recovered')
        (added if add else replaced)[new_name] = current
        inverses.append(dict(original_name=original_name, name=new_name, original=pin(original),
                             derived=pin(current), edits=changes, whole_body_inverse=True))

    # The full old public-handle/liveness/public-reference checks and rank<=4 path
    # are retained. The formerly unsupported higher-rank branch uses the complete
    # existing rank-N lookup, including its actual descriptor/geometry validator.
    edit('public_node', 'publicmetadata3604_node', [
        ('branch v7 refuse(s_inspect) done(r_inspect)',
         'branch v7 extended(s_inspect,x_inspect) done(r_inspect)'),
        ('block refuse(s_refuse:mutbuf)\n'
         '  v8:u64 = const() {"value":7}\n'
         '  v9:u64 = call(s_refuse,v8) {"function":"terror"}\n'
         '  ret(v9)\n',
         'block extended(s_extended:mutbuf,handle_extended:u64)\n'
         '  admitted:u64 = call(s_extended,handle_extended) {"function":"rankn_lookup"}\n'
         '  ret(admitted)\n'),
    ], True)

    added['publicmetadata3604_lookup'] = '''fn publicmetadata3604_lookup(s:mutbuf,handle:u64,opcode:u64,mode:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,handle:u64,opcode:u64,mode:u64)
  metadata:u64 = const() {"value":96}
  zero:u64 = const() {"value":0}
  same_opcode:bool = compare.eq(opcode,metadata)
  same_mode:bool = compare.eq(mode,zero)
  selected:bool = bool.and(same_opcode,same_mode)
  branch selected extended(s,handle) previous(s,handle)
block extended(es:mutbuf,eh:u64)
  result:u64 = call(es,eh) {"function":"publicmetadata3604_node"}
  ret(result)
block previous(ps:mutbuf,ph:u64)
  inherited:u64 = call(ps,ph) {"function":"public_node"}
  ret(inherited)
end
'''

    # Opcode96 has an earlier to_view_public call. Preserve that complete view
    # refresh path; only metadata mode0 can use the extended lookup. Other modes
    # still call the entire original to_view_public, without clearing an error.
    edit('to_view_public', 'publicmetadata3604_view', [
        ('fn publicmetadata3604_view(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\n',
         'fn publicmetadata3604_view(entry_s:mutbuf,entry_handle:u64,entry_mode:u64) -> (u64) effects(read,write,trap) entry(select_mode)\n'
         'block select_mode(entry_s:mutbuf,entry_handle:u64,entry_mode:u64)\n'
         '  entry_zero:u64 = const() {"value":0}\n'
         '  selected_mode:bool = compare.eq(entry_mode,entry_zero)\n'
         '  branch selected_mode b0(entry_s,entry_handle) previous_mode(entry_s,entry_handle)\n'
         'block previous_mode(old_s:mutbuf,old_handle:u64)\n'
         '  old_result:u64 = call(old_s,old_handle) {"function":"to_view_public"}\n'
         '  ret(old_result)\n'),
        ('call(v0,v1) {"function":"public_node"}',
         'call(v0,v1) {"function":"publicmetadata3604_node"}'),
    ], True)

    edit('scalar_previous_typed_command', 'scalar_previous_typed_command', [
        ('  v28:u64 = call(v12,v27) {"function":"to_view_public"}\n',
         '  metadata_mode_offset:u64 = const() {"value":16}\n'
         '  metadata_mode_at:u64 = int.add.wrap(v14,metadata_mode_offset)\n'
         '  metadata_mode:u64 = call(v10,metadata_mode_at) {"function":"getr"}\n'
         '  v28:u64 = call(v12,v27,metadata_mode) {"function":"publicmetadata3604_view"}\n'),
    ], False)
    edit('view_previous_typed_command', 'view_previous_typed_command', [
        ('call(v416,v422) {"function":"public_node"}',
         'call(v416,v422,v421,v423) {"function":"publicmetadata3604_lookup"}'),
    ], False)
    need(set(added) == NEW and set(replaced) == TARGETS and len(inverses) == 4,
         'exact three helpers and two complete entry inverses')
    return added, replaced, inverses


def apply(parent, basis):
    need(pin(parent) == PARENT, 'whole fixed current3604 source')
    old = functions(parent)
    need(len(old) == 3604, 'whole3604 parent population')
    need(basis['source']['bytes'] == PARENT['bytes'] and basis['source']['sha256'] == PARENT['sha256'],
         'actual current-source capture identity')
    for name, row in basis['functions'].items():
        need(old[name] == row['body'] and pin(old[name]) == {k: row[k] for k in ('bytes', 'sha256')},
             'whole actual source dependency: ' + name)
    added, replaced, inverses = derive(old)
    text = parent.decode()
    for name, body in replaced.items():
        need(text.count(old[name]) == 1, 'unique entire entry replacement')
        text = text.replace(old[name], body, 1)
    for body in added.values():
        text += body
    restored = text
    for body in reversed(list(added.values())):
        need(restored.endswith(body), 'exact complete helper suffix inverse')
        restored = restored[:-len(body)]
    for name, body in replaced.items():
        need(restored.count(body) == 1, 'unique entire entry inverse')
        restored = restored.replace(body, old[name], 1)
    need(restored.encode() == parent, 'whole3604 parent byte inverse')
    current = functions(text)
    need(len(current) == 3607 and set(current) == set(old) | NEW, 'whole3607 successor population')
    need(all(current[n] == body for n, body in old.items() if n not in TARGETS),
         'all3602 other old functions preserved')
    protected = ['command', 'public_node', 'to_view_public', 'to_view_refresh', 'rankn_lookup',
                 'rankn_descriptor_valid', 'rankn_previous_public_node', 'rankn_write_query',
                 'u1524_rankn_i64_cumsum_command', 'u1524_rankn_i64_cumsum_tensor']
    protected += [n for n in old if n.startswith('publiccumsum3595_') or n.startswith('rmsprop_math_')]
    need(all(current[n] == old[n] for n in protected), 'all original arithmetic/query/refresh/fallback bodies preserved')
    return text.encode(), dict(parent=PARENT, source=pin(text), functions=3607,
        changed_functions=sorted(TARGETS), added_functions=sorted(NEW), unchanged_parent_functions=3602,
        whole_parent_byte_inverse=True, whole_body_inverses=inverses,
        unchanged_protected_functions={n: pin(old[n]) for n in sorted(set(protected))},
        opcode=96, mode=0, output_words=['dtype', 'element_size', 'incarnation', 'is_leaf'],
        leaf_read='actual descriptor[40] == 0 in unchanged complete typed response body',
        query_147_word10_remains_view_flag=True, original_mode1_and_other_opcodes_preserved=True,
        complete_existing_rankn_lookup=True, complete_view_refresh_preserved=True,
        no_error_clear=True), (old, current)
