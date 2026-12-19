#!/usr/bin/env python3
"""Assemble the standalone binary64 payload component from exact whole bodies."""
import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(raw): return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
    parents=HERE/'parent-functions'
    manifest=json.loads((HERE/'parent-functions.json').read_text())
    originals={row['name']:(parents/(row['name']+'.hepta')).read_bytes() for row in manifest['functions']}
    for row in manifest['functions']: assert pin(originals[row['name']])=={k:row[k] for k in ('bytes','sha256')}
    before=originals['owned_adam_group_payload'].decode()
    assert before.count('fn owned_adam_group_payload(')==1
    assert before.count('"function":"owned_adam_word"')==1
    after=before.replace('fn owned_adam_group_payload(','fn adam_scalar64_group_payload(',1).replace('"function":"owned_adam_word"','"function":"adam_scalar64_word"',1)
    inverse=after.replace('fn adam_scalar64_group_payload(','fn owned_adam_group_payload(',1).replace('"function":"adam_scalar64_word"','"function":"owned_adam_word"',1)
    assert inverse==before
    (HERE/'group_payload.hepta').write_text(after)
    names=sorted(n for n in originals if not n.startswith('owned_adam_'))
    header='hia-asm.v1 hepta.hia.program.v8 adam_scalar64_payload_v1\nexports(getr,putw,adam_scalar64_defaults,adam_scalar64_group_payload,adam_scalar64_resolved_word)\n'
    joined=header+''.join(originals[n].decode() for n in names)+(HERE/'scalar_option.hepta').read_text()+(HERE/'payload_new.hepta').read_text()+after
    functions=re.findall(r'^fn ([^(]+)\(',joined,re.M)
    assert len(functions)==len(names)+5 and len(set(functions))==len(functions)
    raw=joined.encode();(HERE/'payload.hepta').write_bytes(raw)
    report=dict(status='WHOLE_PARENT_GATE_AND_GROUP_INVERSE_PASS',source=pin(raw),functions=functions,
      unchanged_parent_functions={n:pin(originals[n]) for n in names},
      group_payload_inverse_whole_bytes_equal=True,legacy_functions_replaced=False,
      scalar_option_source=pin((HERE/'scalar_option.hepta').read_bytes()),
      runtime_optimizer_transport_integrated=False)
    (HERE/'source-assembly.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
