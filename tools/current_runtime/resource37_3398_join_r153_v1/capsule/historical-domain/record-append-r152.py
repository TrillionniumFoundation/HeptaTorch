

# Explicit actual3397 Half/BFloat outer-wrapper admission; entire parent above remains unchanged.
_R152_original_source_paths = source_paths
_R152_original_typed_paths = typed_paths
PINS = dict(PINS)
PINS['typed_descriptor'] = ('95efe6a0948606c84fb22b5a4da6a30b029715b48d79ae46ed18dadf06e65807', PINS['typed_descriptor'][1])

def source_paths():
    return [*_R152_original_source_paths(), HERE / 'typed_descriptor_successor.py']

def typed_paths(actual, old, g):
    path = HERE / 'typed_descriptor_successor.py'
    raw = path.read_bytes()
    need(sha(raw) == '5817f78f1b63faa5570f3404f4f00ba03f6b9e8672ae42c7cce297f31968e47d', 'whole actual typed descriptor successor source')
    module = types.ModuleType('resource_record_actual3397_typed_successor_r152')
    module.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    result = module.prove(actual, old, g, _R152_original_typed_paths)
    need(path.read_bytes() == raw, 'whole typed descriptor successor remained unchanged')
    return result
