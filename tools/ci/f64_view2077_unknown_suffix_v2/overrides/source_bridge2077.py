"""Complete ordered 800-to-2077 source ancestry; this grants no numerical qualification."""
import hashlib
import json
import re
from pathlib import Path

HEADER = b'hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n'

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def unique(pairs):
    result = {}
    for name, value in pairs:
        need(name not in result, 'duplicate source binding member: '+name)
        result[name] = value
    return result

def definitions(raw):
    need(type(raw) is bytes and raw.startswith(HEADER), 'exact complete HIA header')
    pieces = re.findall(rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n[\s\S]*?^end\n', raw[len(HEADER):], re.M)
    whole = re.findall(rb'^fn [A-Za-z_][A-Za-z_0-9]*\([^\n]*\n[\s\S]*?^end\n', raw[len(HEADER):], re.M)
    names = [name.decode('ascii') for name in pieces]
    need(len(names) == len(set(names)) == len(whole) and HEADER+b''.join(whole) == raw,
         'every complete source byte belongs to one unique ordered function')
    return names, dict(zip(names, whole))

def verify(repository, inputs, expected_lineage):
    repository = Path(repository).resolve(strict=True)
    lineage_path = repository/'tests/f64_view/source-lineage2077.json'
    raw = inputs.bind(lineage_path, expected_lineage['sha256'])
    need(identity(raw) == expected_lineage, 'full ancestry record identity')
    proof = json.loads(raw, object_pairs_hook=unique)
    need(proof['schema'] == 'heptatorch.f64-view2077.complete800-parent-inverse.v1'
         and (proof['historical_functions'],proof['current_functions'],
              proof['unchanged'],proof['changed'],proof['added']) == (800,2077,724,76,1277)
         and proof['whole_parent_inverse'] is True and proof['whole_current_roundtrip'] is True
         and proof['product_execution'] is None and proof['qualification_transfer'] is False,
         'complete ancestry counts and explicit historical-only boundary')
    historical = inputs.bind(repository/'tools/current_runtime/source/runtime.hepta',
                             proof['historical_source']['sha256'])
    current = inputs.bind(repository/'tools/current_runtime/typed_view_chain218_v1/add_layout2077_v1/generated/aggregate.hepta',
                          proof['current_source']['sha256'])
    need(identity(historical) == proof['historical_source'] and identity(current) == proof['current_source'],
         'both full source identities')
    old_order, old = definitions(historical)
    new_order, new = definitions(current)
    need(old_order == proof['historical_order'] and new_order == proof['current_order']
         and len(old) == 800 and len(new) == 2077 and set(old) <= set(new),
         'independent complete source orders and populations')
    changed = [name for name in old_order if old[name] != new[name]]
    unchanged = [name for name in old_order if old[name] == new[name]]
    added = [name for name in new_order if name not in old]
    need(changed == proof['changed_order'] and added == proof['added_order']
         and len(changed) == 76 and len(unchanged) == 724 and len(added) == 1277
         and set(proof['before_bodies']) == set(changed)
         and set(proof['unchanged_body_identities']) == set(unchanged)
         and set(proof['added_body_identities']) == set(added),
         'every changed, retained and added function appears exactly once')
    restored = dict(new)
    for name in changed:
        row = proof['before_bodies'][name]
        before = row['before_body'].encode('utf-8')
        need(before == old[name] and identity(before) == row['before']
             and identity(new[name]) == row['after'], 'complete before/after body: '+name)
        restored[name] = before
    for name in unchanged:
        need(identity(new[name]) == proof['unchanged_body_identities'][name], 'entire unchanged body: '+name)
    for name in added:
        need(identity(new[name]) == proof['added_body_identities'][name], 'entire added body: '+name)
        del restored[name]
    need(set(restored) == set(old) and HEADER+b''.join(restored[name] for name in old_order) == historical,
         'complete historical800 reconstructed using its own original definition order')
    rebuilt = dict(restored)
    for name in changed+added:
        rebuilt[name] = new[name]
    need(HEADER+b''.join(rebuilt[name] for name in new_order) == current,
         'complete current2077 reconstructed using its actual definition order')
    retained = [name for name in new_order if name in old]
    need(proof['retained_relative_order_preserved'] == (retained == old_order),
         'do not invent unchanged definition order across the complete ancestry')
    return dict(schema='heptatorch.f64-view2077.verified-source-ancestry.v1',
        historical_source=identity(historical), current_source=identity(current),
        historical_functions=800, current_functions=2077, unchanged=724, changed=76, added=1277,
        historical_order=old_order, current_order=new_order,
        retained_relative_order_preserved=(retained == old_order),
        changed_functions=changed, added_functions=added,
        complete_historical_inverse=True, complete_current_roundtrip=True,
        historical_qualification_transferred=False, product_executed=False)
