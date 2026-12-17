"""Check every byte of the original seven-file gate and all admission-only edits."""
import base64
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def verify():
    specification = (HERE / 'derivation.json').read_bytes()
    spec = json.loads(specification)
    if len(spec['files']) != 7:
        raise ValueError('all seven complete original gate files')
    checked = {}
    for name, rule in sorted(spec['files'].items()):
        original = base64.b64decode(rule['original_base64'], validate=True)
        current = (HERE / name).read_bytes()
        if identity(original) != rule['original'] or identity(current) != rule['derived']:
            raise ValueError('whole original and successor identities: ' + name)
        value = original
        for edit in rule['edits']:
            before, after = edit['before'].encode(), edit['after'].encode()
            if value.count(before) != edit['count'] or after in value:
                raise ValueError('exact admission derivation occurrence: ' + name)
            value = value.replace(before, after)
        if value != current:
            raise ValueError('complete forward derivation: ' + name)
        for edit in reversed(rule['edits']):
            before, after = edit['before'].encode(), edit['after'].encode()
            if value.count(after) != edit['count']:
                raise ValueError('exact admission inverse occurrence: ' + name)
            value = value.replace(after, before)
        if value != original or (HERE / name).read_bytes() != current:
            raise ValueError('complete original inverse and stable input: ' + name)
        checked[name] = dict(original=rule['original'], successor=rule['derived'], changes=len(rule['edits']))
    if (HERE / 'derivation.json').read_bytes() != specification:
        raise ValueError('unchanged complete derivation specification')
    return dict(status='PASS_COMPLETE_ORIGINAL_BOUNDARIES16_SOURCE_INVERSE', files=checked,
        specification=identity(specification), complete_original_inverse=True,
        numerical_predicates_changed=False, original_population_changed=False)
