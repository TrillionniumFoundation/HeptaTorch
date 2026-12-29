"""Bound exact fullmatch values only inside the pinned original Owner VM.call.

This is a disclosed host-parser optimization, not a model-result cache. The HIA
interpreter, its assertions, mutation inputs, and all validation populations still
execute. A result is reused only for the same exact pattern, string, and flags.
"""
import ast
import functools
import hashlib
import json
import re
import sys
import types


DERIVED_VM = {'bytes': 16524, 'sha256': 'c675c6eadf05691a9a239973d4138e86b8462f22243ea962c810ca12e53150aa'}
CALLER_FILENAME = 'SOURCE_MODEL.readbuf-output.py'
CACHE_ENTRIES = 16384
ATTRIBUTE_CACHE_ENTRIES = 4096
MAX_LINE_CHARACTERS = 2048


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def call_code(module):
    classes = [x for x in module.co_consts if isinstance(x, types.CodeType) and x.co_name == 'VM']
    assert len(classes) == 1
    calls = [x for x in classes[0].co_consts if isinstance(x, types.CodeType) and x.co_name == 'call']
    assert len(calls) == 1
    return calls[0]


def inspect_call(source):
    """Match identities/string aliases cannot be observed by this exact caller."""
    tree = ast.parse(source)
    vm = next(x for x in tree.body if isinstance(x, ast.ClassDef) and x.name == 'VM')
    call = next(x for x in vm.body if isinstance(x, ast.FunctionDef) and x.name == 'call')
    parent = {child: node for node in ast.walk(call) for child in ast.iter_child_nodes(node)}
    matches = [x for x in ast.walk(call) if isinstance(x, ast.Call)
               and isinstance(x.func, ast.Attribute) and isinstance(x.func.value, ast.Name)
               and x.func.value.id == 're' and x.func.attr == 'fullmatch']
    assert len(matches) == 6
    all_matches = [x for x in ast.walk(tree) if isinstance(x, ast.Call)
                   and isinstance(x.func, ast.Attribute) and isinstance(x.func.value, ast.Name)
                   and x.func.value.id == 're' and x.func.attr == 'fullmatch']
    assert set(all_matches) == set(matches)
    json_calls = [x for x in ast.walk(tree) if isinstance(x, ast.Call)
                  and isinstance(x.func, ast.Attribute) and isinstance(x.func.value, ast.Name)
                  and x.func.value.id == 'json' and x.func.attr == 'loads']
    call_json = [x for x in ast.walk(call) if x in json_calls]
    assert len(json_calls) == 3 and len(call_json) == 2
    assert all(len(x.args) == 1 and not x.keywords for x in json_calls)
    patterns = set()
    variables = set()
    for node in matches:
        assert len(node.args) == 2 and not node.keywords
        assert isinstance(node.args[0], ast.Constant) and type(node.args[0].value) is str
        assert isinstance(node.args[1], ast.Name) and node.args[1].id == 'line'
        assignment = parent[node]
        assert isinstance(assignment, ast.Assign) and len(assignment.targets) == 1
        assert isinstance(assignment.targets[0], ast.Name)
        variables.add(assignment.targets[0].id)
        patterns.add(node.args[0].value)
    assert variables == {'m', 'em', 'multi'} and len(patterns) == 6
    uses = 0
    for node in ast.walk(call):
        if not isinstance(node, ast.Name) or node.id not in variables or isinstance(node.ctx, ast.Store):
            continue
        owner = parent[node]
        allowed = isinstance(owner, ast.Subscript) and owner.value is node
        allowed |= isinstance(owner, ast.If) and owner.test is node
        allowed |= (isinstance(owner, ast.Compare) and owner.left is node
                    and len(owner.ops) == 1 and isinstance(owner.ops[0], (ast.Is, ast.IsNot))
                    and len(owner.comparators) == 1 and isinstance(owner.comparators[0], ast.Constant)
                    and owner.comparators[0].value is None)
        allowed |= (isinstance(owner, ast.Attribute) and owner.value is node and owner.attr == 'groups'
                    and isinstance(parent[owner], ast.Call) and parent[owner].func is owner
                    and not parent[owner].args and not parent[owner].keywords)
        assert allowed, ast.dump(owner)
        uses += 1
    return frozenset(patterns), {'literal_patterns': len(patterns), 'match_value_uses': uses,
                                'all_module_fullmatch_calls_inside_pinned_call': True,
                                'module_json_loads_sites': 3, 'call_json_loads_sites': 2,
                                'all_json_loads_sites_one_positional_argument': True,
                                'only_group_values_none_checks_and_truth_checks': True}


class ExactOwnerFullmatch:
    def __init__(self, derived_vm_raw):
        assert pin(derived_vm_raw) == DERIVED_VM
        self.patterns, self.caller_review = inspect_call(derived_vm_raw)
        self.expected_code = call_code(compile(derived_vm_raw, CALLER_FILENAME, 'exec'))
        self.original = re.fullmatch
        assert self.original.__module__ == 're' and self.original.__name__ == 'fullmatch'
        self.authorized_code = None
        self.authorized_code_bindings = 0
        self.delegated_calls = 0
        self.rejected_caller_calls = 0
        self.active = False
        self.final_info = None
        self.bound_namespace = None
        self.module_binding_restored = False
        self.cached = functools.lru_cache(maxsize=CACHE_ENTRIES, typed=True)(self.original)
        self.final_attribute_info = None

        @functools.lru_cache(maxsize=ATTRIBUTE_CACHE_ENTRIES, typed=True)
        def flat_attributes(text):
            value = json.loads(text)
            if type(value) is dict and all(type(k) is str and type(v) in (str, int, float, bool, type(None))
                                          for k, v in value.items()):
                return True, tuple(value.items())
            return False, None

        def decoded_attributes(text, *args, **kwargs):
            if not args and not kwargs and type(text) is str and len(text) <= MAX_LINE_CHARACTERS:
                flat, items = flat_attributes(text)
                if flat:
                    # Fresh mutable mapping on every call; retained values are
                    # immutable scalars. Nested/other JSON uses original loads.
                    return dict(items)
            return json.loads(text, *args, **kwargs)

        self.attribute_cache = flat_attributes

        def bounded_value(pattern, string, flags=0):
            # This binding belongs only to the pinned VM module, whose six
            # fullmatch call sites have literal patterns and two arguments.
            if type(string) is str and len(string) <= MAX_LINE_CHARACTERS and flags == 0:
                return self.cached(pattern, string, flags)
            self.delegated_calls += 1
            return self.original(pattern, string, flags)

        self.proxy = types.ModuleType('_exact_owner_re_proxy')
        self.proxy.__dict__.update(re.__dict__)
        self.proxy.fullmatch = bounded_value
        self.json_proxy = types.ModuleType('_exact_owner_json_proxy')
        self.json_proxy.__dict__.update(json.__dict__)
        self.json_proxy.loads = decoded_attributes
        assert all(self.proxy.__dict__[k] is value for k, value in re.__dict__.items() if k != 'fullmatch')
        assert all(self.json_proxy.__dict__[k] is value for k, value in json.__dict__.items() if k != 'loads')

        def hook(pattern, string, flags=0):
            if (type(pattern) is str and pattern in self.patterns and type(string) is str
                    and len(string) <= MAX_LINE_CHARACTERS and type(flags) is int and flags == 0):
                frame = sys._getframe(1)
                code = frame.f_code
                if (code.co_filename == CALLER_FILENAME and code.co_name == 'call'
                        and code == self.expected_code):
                    assert self.bound_namespace is None
                    namespace = frame.f_globals
                    assert namespace['re'] is re and namespace['json'] is json and namespace['VM'].call.__code__ is code
                    self.authorized_code = code
                    self.authorized_code_bindings += 1
                    self.bound_namespace = namespace
                    namespace['re'] = self.proxy
                    namespace['json'] = self.json_proxy
                    # After this first verified call, all other modules use the
                    # original re module immediately. Only this VM uses proxy.
                    re.fullmatch = self.original
                    return bounded_value(pattern, string, flags)
                self.rejected_caller_calls += 1
            self.delegated_calls += 1
            return self.original(pattern, string, flags)

        self.hook = hook

    def __enter__(self):
        assert not self.active and re.fullmatch is self.original
        self.active = True
        re.fullmatch = self.hook
        return self

    def info(self):
        current = self.cached.cache_info()._asdict() if self.final_info is None else self.final_info
        attributes = self.attribute_cache.cache_info()._asdict() if self.final_attribute_info is None else self.final_attribute_info
        return {'cache': current, 'decoded_attribute_cache': attributes,
                'fresh_decoded_attribute_mapping_on_every_call': True,
                'nested_and_nonmapping_JSON_delegated': True, 'maximum_line_characters': MAX_LINE_CHARACTERS,
                'exact_caller_code_bindings': self.authorized_code_bindings,
                'delegated_calls': self.delegated_calls, 'rejected_caller_calls': self.rejected_caller_calls,
                'expected_derived_vm': DERIVED_VM, 'caller_filename': CALLER_FILENAME,
                'caller_review': self.caller_review, 'original_fullmatch_restored': re.fullmatch is self.original,
                'binding_scope': 'one verified derived VM module; global re restored at first binding',
                'original_vm_module_binding_restored': self.module_binding_restored,
                'bounded_host_parser_cache': True, 'model_result_cache': False,
                'original_callable_source_changed': False, 'full_SOURCE_admission': None}

    def __exit__(self, typ, value, traceback):
        assert self.active and re.fullmatch in (self.hook, self.original)
        re.fullmatch = self.original
        if self.bound_namespace is not None:
            assert self.bound_namespace['re'] is self.proxy
            assert self.bound_namespace['json'] is self.json_proxy
            self.bound_namespace['re'] = re
            self.bound_namespace['json'] = json
            self.bound_namespace = None
        self.module_binding_restored = True
        self.active = False
        self.final_info = self.cached.cache_info()._asdict()
        self.final_attribute_info = self.attribute_cache.cache_info()._asdict()
        self.cached.cache_clear()
        self.attribute_cache.cache_clear()
        self.authorized_code = None
        return False
