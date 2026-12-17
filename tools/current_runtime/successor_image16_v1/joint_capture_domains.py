"""Route original Session observations into two explicitly frozen domains.

This module selects an observation directory. It never creates a process,
changes an original transport, computes Tensor values, or grants qualification.
The mandatory F64 domain remains closed while all35 writes its separate domain.
"""
import hashlib
import json
from pathlib import Path
import stat

SOURCE = 'b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963'
IMAGE = 'adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15'
ROLES = ('f64', 'full35')


def need(value, message):
    if not value:
        raise ValueError('joint original capture domains: ' + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def strict(raw):
    def pairs(rows):
        need(len(rows) == len(dict(rows)), 'no duplicate policy field')
        return dict(rows)
    return json.loads(raw, object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def canonical(spelling):
    need(type(spelling) is str and spelling and '\\' not in spelling,
         'one explicit absolute POSIX path')
    path = Path(spelling)
    need(path.is_absolute() and str(path) == spelling and '..' not in path.parts
         and path.resolve() == path and not path.is_symlink(),
         'canonical path with no physical or lexical alias')
    return path


def validate(value):
    need(type(value) is dict and set(value) == {
        'schema', 'candidate', 'source_sha256', 'native_sha256',
        'original_groups', 'original_cases', 'mandatory_f64_cases',
        'mandatory_f64_sessions', 'domains'}, 'complete policy field population')
    need(value['schema'] == 'heptatorch.full35.joint-capture-domains.v1'
         and value['source_sha256'] == SOURCE and value['native_sha256'] == IMAGE,
         'one fixed actual source and executable')
    for name, expected in (('original_groups', 35), ('original_cases', 16365),
                           ('mandatory_f64_cases', 1124), ('mandatory_f64_sessions', 1175)):
        need(type(value[name]) is int and value[name] == expected,
             'complete original gate denominator: ' + name)
    source = canonical(value['candidate'])
    need(type(value['domains']) is dict and set(value['domains']) == set(ROLES),
         'both and only F64/all35 observation domains')
    paths = []
    for role in ROLES:
        row = value['domains'][role]
        need(type(row) is dict and set(row) == {'transport_root', 'capture_root'},
             'two complete roots for each domain')
        for field in ('transport_root', 'capture_root'):
            path = canonical(row[field])
            need(not path.is_relative_to(source) and not source.is_relative_to(path),
                 'no observation can modify or contain candidate inputs')
            paths.append((role, field, path))
    for i, (_, _, left) in enumerate(paths):
        for _, _, right in paths[i + 1:]:
            need(not left.is_relative_to(right) and not right.is_relative_to(left),
                 'all transport and capture roots are disjoint')
    return value


def make_policy(candidate, *, f64_transport, f64_capture, full35_transport, full35_capture):
    return validate(dict(schema='heptatorch.full35.joint-capture-domains.v1',
        candidate=str(Path(candidate).absolute()), source_sha256=SOURCE, native_sha256=IMAGE,
        original_groups=35, original_cases=16365, mandatory_f64_cases=1124, mandatory_f64_sessions=1175,
        domains=dict(f64=dict(transport_root=str(Path(f64_transport).absolute()),
                              capture_root=str(Path(f64_capture).absolute())),
                     full35=dict(transport_root=str(Path(full35_transport).absolute()),
                                 capture_root=str(Path(full35_capture).absolute())))))


def read_policy(path, expected_sha256, bind=None):
    path = canonical(str(path))
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         'one independent complete policy file')
    raw = path.read_bytes() if bind is None else bind(path, expected_sha256)
    after = path.lstat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(type(raw) is bytes and len(raw) == before.st_size
         and sha(raw) == expected_sha256
         and all(getattr(before, key) == getattr(after, key) for key in fields),
         'whole fixed policy and physical identity remain unchanged')
    value = validate(strict(raw))
    need(path.is_relative_to(canonical(value['candidate'])),
         'policy is an explicit candidate input')
    return value


def selection(value, original_transport):
    value = validate(value)
    transport = canonical(str(Path(original_transport).absolute()))
    matches = [role for role in ROLES
               if transport != Path(value['domains'][role]['transport_root'])
               and transport.is_relative_to(Path(value['domains'][role]['transport_root']))]
    need(len(matches) == 1, 'each original transport belongs to exactly one declared domain')
    role = matches[0]
    root = Path(value['domains'][role]['capture_root'])
    return role, root / sha(str(transport).encode())


def capture_path(policy_path, expected_sha256, original_transport, bind=None):
    value = read_policy(policy_path, expected_sha256, bind)
    role, capture = selection(value, original_transport)
    transport_root = Path(value['domains'][role]['transport_root'])
    capture_root = Path(value['domains'][role]['capture_root'])
    need(transport_root.resolve(strict=True) == transport_root and transport_root.is_dir()
         and capture_root.resolve(strict=True) == capture_root and capture_root.is_dir(),
         'the selected original execution and explicit capture root already exist')
    return capture


def verify_population(policy_path, expected_sha256, role, transports, population, bind):
    value = read_policy(policy_path, expected_sha256, bind)
    need(type(role) is str and role in ROLES and type(transports) is list and transports,
         'one explicit nonempty original-reader population')
    need(all(type(path) is str for path in transports) and len(transports) == len(set(transports)),
         'all original transport paths independently declared exactly once')
    captures = []
    for path in transports:
        actual_role, capture = selection(value, path)
        need(actual_role == role, 'every original reader transport is in the selected domain')
        captures.append(str(capture))
    need(population['status'] == 'PASS_COMPLETE_STANDARD_CLIENT_PROCESS_POPULATION_ONLY'
         and population['process_capture_root'] == value['domains'][role]['capture_root']
         and encoded(population['original_transports']) == encoded(transports),
         'the full unchanged standard-client reader consumed this exact domain')
    return dict(schema='heptatorch.full35.complete-capture-domain-population.v1',
        status='PASS_EXACT_ORIGINAL_TRANSPORT_DOMAIN_ONLY', role=role,
        policy_sha256=expected_sha256, policy=value, transports=transports, captures=captures,
        complete_population_sha256=sha(encoded(population)),
        numerical_qualification_transferred=False, family_qualification_granted=False)
