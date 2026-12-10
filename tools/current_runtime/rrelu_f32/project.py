#!/usr/bin/env python3
"""Construct and independently reverse bounded native F32 RReLU on exact1083."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
ROOT = RUNTIME.parents[1]
PARENT_DIRECTORY = 'integrated_activation1083'
PARENT = 'c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214'
BASE_PROJECT = '427f2fe3d7ba54054a7f494e8fb1771efc460dd844edeab064b5556e6f7c211d'
BASE_CONTRACT = '611532efcd68f27a6234f69ff36cc9896f54b3e911293bbeb57acb6c233c469b'
FIXED858 = '6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd'
PARENT_FUNCTIONS = 1083
FUNCTIONS = 1102
WIRE = 65560
GRAPH = 81
KERNELS = ('dispatch.hepta','element.hepta','rng.hepta','forward.hepta','backward.hepta','layout.hepta')
LOCAL = ('project.py','source_controls.py','seal.py','check_source_abi.py','math-source-derivation.json','layout-derivation.json','generic_preflight.py','preflight.py','framework-derivation.json')
CHANGED = {'native_parameterized_elu_unary', 'partial_apply_node', 'record_body',
           'gradient_direct', 'to_original_incoming_describe',
           'scalar_previous_incoming_mark_preserve_targets'}
RENAMED = {'native_parameterized_elu_unary': 'rrelu_previous_parameterized_unary',
           'partial_apply_node': 'rrelu_previous_apply_node'}
ADDED = set(RENAMED.values()) | set(["native_rrelu_bounds_valid","native_rrelu_parameters","native_rrelu_draw_required","native_rrelu_draw_slope","native_rrelu_forward_pair","native_rrelu_backward_word","native_rrelu_getw","native_rrelu_get4","native_rrelu_putw","native_rrelu_put4","native_rrelu_rng_twist","native_rrelu_rng_refresh","native_rrelu_rng_next","native_rrelu_rng_next64","native_f32_rrelu","native_f32_rrelu_backward","native_rrelu_incoming_layout"])
ENVELOPE = b'hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n'
HOOKS = (
    ('record_body', b'  v378:u64 = select(selu_or_previous,v377,v363)\n', 'v357',
     b'  v378:u64 = select(rrelu_or_previous,v377,v363)\n'),
    ('gradient_direct', b'  direct_edge:bool = bool.or(v11,selu_or_previous)\n', 'v6',
     b'  direct_edge:bool = bool.or(v11,rrelu_or_previous)\n'),
    ('to_original_incoming_describe',
     b'  owned_contribution:bool = bool.or(v352,selu_or_previous)\n', 'v311',
     b'  owned_contribution:bool = bool.or(v352,rrelu_or_previous)\n'),
)
EXTRA_HOOKS = tuple((name,before.encode(),after.encode()) for name,before,after in json.loads("[[\"record_body\",\"  v381:u64 = select(logsigmoid_selected,v377,logsigmoid_previous_save_b)\\n\",\"  rrelu_save_noise:bool = bool.or(logsigmoid_selected,rrelu_selected)\\n  v381:u64 = select(rrelu_save_noise,v377,logsigmoid_previous_save_b)\\n\"],[\"to_original_incoming_describe\",\"  branch f32_mul_selected f32_mul_candidate(v0,v1,v2,v3) f32_mul_existing(v0,v1,v2,v3,v6,v8,v11,v33)\\n\",\"  rrelu_layout_graph:u64 = const() {\\\"value\\\":81}\\n  rrelu_layout_selected:bool = compare.eq(v11,rrelu_layout_graph)\\n  branch rrelu_layout_selected rrelu_layout(v0,v1) rrelu_prior_route(v0,v1,v2,v3,v6,v8,v11,v33,f32_mul_selected)\\nblock rrelu_layout(rrelu_ls:mutbuf,rrelu_lp:u64)\\n  rrelu_destination:u64 = const() {\\\"value\\\":3856}\\n  rrelu_layout_result:u64 = call(rrelu_ls,rrelu_lp,rrelu_destination) {\\\"function\\\":\\\"native_rrelu_incoming_layout\\\"}\\n  ret(rrelu_layout_result)\\nblock rrelu_prior_route(rrelu_ps:mutbuf,rrelu_pp:u64,rrelu_pt:u64,rrelu_pe:u64,rrelu_pz:u64,rrelu_pd:u64,rrelu_po:u64,rrelu_pr:bool,rrelu_pm:bool)\\n  branch rrelu_pm f32_mul_candidate(rrelu_ps,rrelu_pp,rrelu_pt,rrelu_pe) f32_mul_existing(rrelu_ps,rrelu_pp,rrelu_pt,rrelu_pe,rrelu_pz,rrelu_pd,rrelu_po,rrelu_pr)\\n\"],[\"scalar_previous_incoming_mark_preserve_targets\",\"  v63:bool = bool.or(selu_preserve_previous,selu_preserve_selected)\\n\",\"  rrelu_preserve_previous:bool = bool.or(selu_preserve_previous,selu_preserve_selected)\\n  rrelu_preserve_graph:u64 = const() {\\\"value\\\":81}\\n  rrelu_preserve_selected:bool = compare.eq(v61,rrelu_preserve_graph)\\n  v63:bool = bool.or(rrelu_preserve_previous,rrelu_preserve_selected)\\n\"]]"))
_MODULES = {}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(path.is_absolute() and path.resolve(strict=True) == path and
         stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         'canonical complete single-link source: ' + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(key(before) == key(after) and (expected is None or sha(raw) == expected),
         'complete stable source identity: ' + str(path))
    return raw


def module(path, expected, name):
    raw = read(path, expected)
    key = (str(path), expected, name)
    if key not in _MODULES:
        spec = importlib.util.spec_from_file_location(name, path)
        value = importlib.util.module_from_spec(spec)
        sys.modules[name] = value
        exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), value.__dict__)
        _MODULES[key] = value
    return _MODULES[key]


def base():
    path = RUNTIME / PARENT_DIRECTORY / 'project.py'
    read(path.with_name('source-contract.json'), BASE_CONTRACT)
    return module(path, BASE_PROJECT, 'rrelu_fixed_actual1083_parent')


def parent_module():
    return base()


def function_count():
    return FUNCTIONS


def source_sha256():
    return contract()['candidate_source_sha256']


def bodies(raw, aggregate=True):
    matches = list(re.finditer(rb'(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)[(]', raw))
    need(matches and raw[:matches[0].start()] == (ENVELOPE if aggregate else b''),
         'complete expected source envelope')
    result = {}
    for i, item in enumerate(matches):
        name = item[1].decode()
        body = raw[item.start():matches[i + 1].start() if i + 1 < len(matches) else len(raw)]
        need(name not in result and body.endswith(b'end\n'), 'unique complete native body')
        result[name] = body
    return result


def functions(raw):
    return bodies(raw)


def calls(raw):
    return set(n.decode() for n in re.findall(rb'"function":"([^"]+)"', raw))


def replace(raw, before, after):
    need(before and before != after and raw.count(before) == 1, 'one exact complete source site')
    return raw.replace(before, after, 1)


def addition(operation, ending):
    return ('  rrelu_graph:u64 = const() {"value":81}\n'
            f'  rrelu_selected:bool = compare.eq({operation},rrelu_graph)\n'
            '  rrelu_or_previous:bool = bool.or(selu_or_previous,rrelu_selected)\n').encode() + ending


def make_contract(source):
    return dict(schema='heptatorch.rrelu-f32.source-contract.v1',
        parent_source_sha256=PARENT,parent_functions=PARENT_FUNCTIONS,
        candidate_source_sha256=source,candidate_functions=FUNCTIONS,source_sha256=source,functions=FUNCTIONS,
        operation={'command':3,'wire':WIRE,'graph':GRAPH},changed_functions=sorted(CHANGED),added_functions=sorted(ADDED),
        parent_project_sha256=BASE_PROJECT,parent_contract_sha256=BASE_CONTRACT,
        kernel_files={name:sha(read(HERE/name)) for name in KERNELS},
        local_inputs={name:sha(read(HERE/name)) for name in LOCAL},
        native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def contract():
    need(__debug__ and not sys.flags.optimize,'enabled original source assertions')
    value=json.loads(read(HERE/'source-contract.json'))
    need(value==make_contract(value['candidate_source_sha256']),'complete exact RReLU source contract')
    return value


FRAMEWORK_DECLARATION=json.loads("{\"generic_preflight.py\":{\"original_path\":\"integrated_activation1154_prelu_handle/generic_preflight.py\",\"original_sha256\":\"266391a6307181185255f7bf51c2892ec73336a0c31d86e2e0ffe3aba65e363d\",\"derived_sha256\":\"499437a29a2ae30eaa1c6597a9268b7d96ee9ed2813c33dd982c1087a1cab25a\",\"edits\":[{\"before\":\"\\\"integrated-activation1154-prelu-handle\\\"\",\"after\":\"\\\"rrelu-component1102\\\"\",\"count\":1},{\"before\":\"\\\"activation1154preluhandle\\\"\",\"after\":\"\\\"rrelu1102\\\"\",\"count\":1},{\"before\":\"partition[\\\"functions\\\"]==parsed[\\\"functions\\\"]==1154\",\"after\":\"partition[\\\"functions\\\"]==parsed[\\\"functions\\\"]==1102\",\"count\":1}],\"whole_original_inverse\":true},\"preflight.py\":{\"original_path\":\"integrated_activation1154_prelu_handle/preflight.py\",\"original_sha256\":\"78d29c3d9b996ac8c7d5f2b8adf10873af3d513e5d68dad14d0b462611a145e4\",\"derived_sha256\":\"19235967fee9dfe34b0d18980d1da60a833dd4baf735de28850108b61b33946c\",\"edits\":[{\"before\":\"actual1154_prelu_handle_native_compiler_preflight_project\",\"after\":\"rrelu1102_native_compiler_preflight_project\",\"count\":1},{\"before\":\"actual1154_prelu_handle_original_generic_preflight\",\"after\":\"rrelu1102_original_generic_preflight\",\"count\":1},{\"before\":\"runtime==raw and len(units)==23\",\"after\":\"runtime==raw and len(units)==prior[\\\"units\\\"] and len(units)>=3\",\"count\":1},{\"before\":\"complete original physical23 unit partition\",\"after\":\"complete original declared physical unit partition\",\"count\":1},{\"before\":\"PASS_FIXED1154_HANDLE_GLOBAL_SSA_AND_ALL23_NATIVE_COMPILER_PREFLIGHT_ONLY\",\"after\":\"PASS_RRELU_GLOBAL_SSA_AND_ALL_DECLARED_NATIVE_COMPILER_UNITS_ONLY\",\"count\":1}],\"whole_original_inverse\":true}}")
def verify_framework(watched):
    expected=dict(schema="heptatorch.rrelu.compiler-preflight-derivation.v1",files=FRAMEWORK_DECLARATION)
    need(json.loads(read(HERE/"framework-derivation.json"))==expected,"complete original compiler framework inverse declaration")
    for name,record in FRAMEWORK_DECLARATION.items():
        path=RUNTIME/record["original_path"];raw=read(path,record["original_sha256"]);watched[path]=raw
        derived=raw
        for edit in record["edits"]:
            before,after=edit["before"].encode(),edit["after"].encode()
            need(derived.count(before)==edit["count"],"exact original compiler framework edit")
            derived=derived.replace(before,after,edit["count"])
        actual=read(HERE/name,record["derived_sha256"])
        need(actual==derived,"entire derived compiler framework source")
        inverse=actual
        for edit in reversed(record["edits"]):
            before,after=edit["before"].encode(),edit["after"].encode()
            need(inverse.count(after)==edit["count"],"unambiguous compiler framework inverse")
            inverse=inverse.replace(after,before,edit["count"])
        need(inverse==raw,"complete original preflight assertions retained")


def verify_inputs(repository=ROOT):
    need(repository == ROOT, 'one actual repository')
    value = contract()
    watched = dict(base().verify_inputs())
    for name, expected in (('project.py', BASE_PROJECT), ('source-contract.json', BASE_CONTRACT)):
        path = RUNTIME / PARENT_DIRECTORY / name
        watched[path] = read(path, expected)
    for group in ('kernel_files', 'local_inputs'):
        for name, expected in value[group].items():
            relative = PurePosixPath(name)
            need(str(relative) == name and not relative.is_absolute()
                 and not {'', '.', '..'} & set(relative.parts) and '\\' not in name,
                 'canonical local source role')
            path = HERE / name
            raw = read(path, expected)
            need(path not in watched or watched[path] == raw, 'one byte identity per source role')
            watched[path] = raw
    watched[HERE / 'source-contract.json'] = read(HERE / 'source-contract.json')
    static_inputs(watched)
    verify_framework(watched)
    return watched


BUILDER="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
PARTITION="72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
ALPHA="0ca374eb37a893313e7127d73d9934f47ad5e5b9ec648853bd59e1eac147bc80"
def static_inputs(watched):
    build=module(RUNTIME/"build.py",BUILDER,"rrelu_fixed_native_builder")
    for path,pin in ((RUNTIME/"build.py",BUILDER),(RUNTIME/"partition.py",PARTITION),
        (RUNTIME/"integrated_activation1119_ssa/alpha.py",ALPHA)):
        watched[path]=read(path,pin)
    for name,pin in build.SUPPORT.items():
        path=RUNTIME/"source/units"/(name+".hepta");watched[path]=read(path,pin)
    return build
def verify_static_source(candidate):
    watched={};build=static_inputs(watched)
    alpha=module(RUNTIME/"integrated_activation1119_ssa/alpha.py",ALPHA,"rrelu_exact_original_scope_checker")
    parsed=build.parse_source(candidate);rows=parsed["definitions"];signatures=alpha.signature_table(rows)
    for name,pin in build.SUPPORT.items():
        raw=read(RUNTIME/"source/units"/(name+".hepta"),pin)
        for target,(params,results,effects) in build.parse_source(raw,unit=True)["signatures"].items():
            pair=(tuple(x.decode() for x in params),tuple(x.decode() for x in results))
            need(target not in signatures or signatures[target]==pair,"one full external native ABI")
            signatures[target]=pair
    census=[alpha.audit(body,signatures,True) for body in rows.values()]
    need(parsed["functions"]==FUNCTIONS and build.LIMITS["parameters"]==16,"all complete1102 bodies and unchanged16 parameter limit")
    need(all(read(path)==raw for path,raw in watched.items()),"unchanged full original parser and support inputs")
    return dict(functions=parsed["functions"],blocks=parsed["blocks"],instructions=parsed["instructions"],
        all_function_SSA_and_block_parameters_unique=True,all_original_support_ABIs_checked=True,
        original_builder_sha256=BUILDER,original_partition_sha256=PARTITION,alpha_sha256=ALPHA,census=census)

COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
def builder():
    return module(RUNTIME/"build.py",BUILDER,"rrelu_fixed_native_builder")
def alpha():
    return module(RUNTIME/"integrated_activation1119_ssa/alpha.py",ALPHA,"rrelu_exact_original_scope_checker")
def signatures(definitions,watched):
    build=static_inputs(watched);result=alpha().signature_table(definitions)
    for name,pin in build.SUPPORT.items():
        raw=read(RUNTIME/"source/units"/(name+".hepta"),pin)
        for target,(params,results,effects) in build.parse_source(raw,unit=True)["signatures"].items():
            pair=(tuple(x.decode() for x in params),tuple(x.decode() for x in results))
            need(target not in result or result[target]==pair,"one full external native ABI")
            result[target]=pair
    return result
def generic_parse(candidate):
    verify_static_source(candidate)
    return builder().parse_source(candidate)

def kernel_bytes():
    locked = contract()
    return b''.join(read(HERE / name, locked['kernel_files'][name]) for name in KERNELS)


MATH_FILES=json.loads("{\"element.hepta\":\"7b3a67c23b98ce1a493001135f9240e0368945bf5dc3fcd6b3241d414a9b0209\",\"rng.hepta\":\"c49f9432bf44fbeb501c284364f48a992080cbdae7c5e7b22062c2c68206b75b\"}")
MATH_NAMES=set(json.loads("[\"native_rrelu_bounds_valid\",\"native_rrelu_parameters\",\"native_rrelu_draw_required\",\"native_rrelu_draw_slope\",\"native_rrelu_forward_pair\",\"native_rrelu_backward_word\",\"native_rrelu_getw\",\"native_rrelu_get4\",\"native_rrelu_putw\",\"native_rrelu_put4\",\"native_rrelu_rng_twist\",\"native_rrelu_rng_refresh\",\"native_rrelu_rng_next\",\"native_rrelu_rng_next64\"]"))
MATH_DERIVATION="39f43be8d9a3a3f90de5a397b48d58f28f10751b2516b231e733ecd3b539b986"
LAYOUT_DECLARATION=json.loads("{\"before\":\"  saved_offset:u64 = const() {\\\"value\\\":48}\\n\",\"after\":\"  rrelu_training_offset:u64 = const() {\\\"value\\\":184}\\n  rrelu_training_at:u64 = int.add.wrap(p,rrelu_training_offset)\\n  rrelu_training:u64 = call(s,rrelu_training_at) {\\\"function\\\":\\\"getw\\\"}\\n  rrelu_eval:u64 = const() {\\\"value\\\":0}\\n  rrelu_is_training:bool = compare.ne(rrelu_training,rrelu_eval)\\n  rrelu_noise_offset:u64 = const() {\\\"value\\\":56}\\n  rrelu_input_offset:u64 = const() {\\\"value\\\":48}\\n  saved_offset:u64 = select(rrelu_is_training,rrelu_noise_offset,rrelu_input_offset)\\n\",\"original_sha256\":\"e8c4a0cf223b2d99165a5e734bc9a47fc96ff1f1746a154358e10ded4bc7c88e\",\"rename\":[\"fn native_parameterized_elu_incoming_layout(\",\"fn native_rrelu_incoming_layout(\"]}")
def verify_kernel_derivations(parent_rows,kernels):
 fixed=b"".join(read(HERE/name,pin) for name,pin in MATH_FILES.items())
 original=bodies(fixed,aggregate=False)
 need(set(original)==MATH_NAMES and len(original)==14,"all14 frozen RReLU numerical and RNG functions")
 need(all(kernels[name]==body for name,body in original.items()),"all14 mathematical and RNG full bodies unchanged")
 read(HERE/"math-source-derivation.json",MATH_DERIVATION)
 old=parent_rows["native_parameterized_elu_incoming_layout"]
 need(sha(old)==LAYOUT_DECLARATION["original_sha256"],"complete original physical incoming layout body")
 a,b=LAYOUT_DECLARATION["rename"]
 renamed=replace(old,a.encode(),b.encode())
 derived=replace(renamed,LAYOUT_DECLARATION["before"].encode(),LAYOUT_DECLARATION["after"].encode())
 need(kernels["native_rrelu_incoming_layout"]==derived,"entire mode-dependent Saved operand layout")
 restored=replace(derived,LAYOUT_DECLARATION["after"].encode(),LAYOUT_DECLARATION["before"].encode())
 need(replace(restored,b.encode(),a.encode())==old,"entire original layout byte inverse")
 expected=dict(schema="heptatorch.rrelu.layout-derivation.v1",declaration=LAYOUT_DECLARATION,
  original_sha256=sha(old),derived_sha256=sha(derived),complete_original_inverse=True)
 need(json.loads(read(HERE/"layout-derivation.json"))==expected,"complete physical layout derivation record")
 return dict(mathematical_and_RNG_functions=14,all_complete_math_bytes_unchanged=True,
  complete_layout_body_inverse=True,training_second_operand="saved_C_noise",evaluation_second_operand="saved_input")

def construct(parent, kernels):
    need(sha(parent) == PARENT, 'whole fixed actual1083 source')
    old = bodies(parent)
    need(len(old) == PARENT_FUNCTIONS and not set(old) & ADDED, 'all1083 original functions and unused names')
    need(b'{"value":65560}' not in parent and b'rrelu_graph' not in parent, 'unused RReLU selectors')
    expected_kernels = set(RENAMED) | (ADDED - set(RENAMED.values()))
    parsed_kernels = bodies(kernels, aggregate=False)
    need(set(parsed_kernels) == expected_kernels, 'all complete native RReLU definitions')
    verify_kernel_derivations(old,parsed_kernels)
    for name, body in parsed_kernels.items():
        header = re.fullmatch(rb'fn \w+\(([^)]*)\).* entry\((\w+)\)', body.splitlines()[0])
        need(header is not None, 'complete native function header: ' + name)
        entry = re.findall(rb'(?m)^block ' + re.escape(header[2]) + rb'\(([^)]*)\)\n', body)
        need(entry == [header[1]], 'exact native entry signature: ' + name)
        for item in re.finditer(rb'(?m)^(fn|block) \w+\(([^)]*)\)', body):
            need(not item[2] or len(item[2].split(b',')) <= 16, 'unchanged frozen16 parameter limit')
    changes = {name: replace(old[name], ('fn ' + name + '(').encode(),
                             ('fn ' + renamed + '(').encode()) for name, renamed in RENAMED.items()}
    for name, before, operation, ending in HOOKS:
        changes[name] = replace(old[name], before, addition(operation, ending))
    for name, before, after in EXTRA_HOOKS:
        changes[name] = replace(changes.get(name, old[name]), before, after)
    source = parent
    for name, successor in changes.items():
        source = replace(source, old[name], successor)
    source += kernels
    actual = bodies(source)
    need(len(actual) == FUNCTIONS and actual.keys() == old.keys() | ADDED,
         'all1102 complete native functions')
    need({name for name in old if actual[name] != old[name]} == CHANGED,
         'only the six declared original integration bodies change')
    restored = source[:-len(kernels)]
    for name, successor in changes.items():
        restored = replace(restored, successor, old[name])
    need(restored == parent, 'complete actual1083 byte inverse')
    need(calls(source) - actual.keys() == calls(parent) - old.keys(), 'unchanged external call domain')
    external = calls(parent) - old.keys()
    support = signatures(old,{})
    need('rng_unit64' in external and support['rng_unit64'] == (('u64',),('u64',)),
         'exact existing pinned RNG support ABI')
    need(all(calls(actual[name]) <= actual.keys() | {'rng_unit64'} for name in ADDED),
         'new native calls resolve to aggregate or the single existing pinned RNG support symbol')
    return source


def recover_parent(candidate):
    kernels = kernel_bytes()
    need(candidate.endswith(kernels), 'entire fixed native suffix')
    source = candidate[:-len(kernels)]
    rows = bodies(source)
    for name, renamed in RENAMED.items():
        body = rows[renamed]
        source = replace(source, body, replace(body, ('fn ' + renamed + '(').encode(),
                                              ('fn ' + name + '(').encode()))
    for name, before, after in reversed(EXTRA_HOOKS):
        rows = bodies(source)
        source = replace(source, rows[name], replace(rows[name], after, before))
    for name, before, operation, ending in reversed(HOOKS):
        rows = bodies(source)
        source = replace(source, rows[name], replace(rows[name], addition(operation, ending), before))
    need(sha(source) == PARENT and construct(source, kernels) == candidate,
         'complete inverse and independent reconstruction of every source byte')
    return source


def apply_extension(parent):
    source = construct(parent, kernel_bytes())
    need(sha(source) == contract()['candidate_source_sha256'], 'sealed complete candidate source')
    return source


def verify_parent(parent, candidate):
    need(candidate == apply_extension(parent) and recover_parent(candidate) == parent,
         'complete forward and inverse source equality')
    old, actual = bodies(parent), bodies(candidate)
    static=verify_static_source(candidate)
    return dict(schema='heptatorch.rrelu-f32.source-proof.v1', status='PASS_SOURCE_ONLY',
                parent_source_sha256=PARENT, source_sha256=sha(candidate), functions=FUNCTIONS,
                parent_functions=PARENT_FUNCTIONS, changed_functions=sorted(CHANGED),
                added_functions=sorted(ADDED),
                original_functions_unchanged=sum(old[n] == actual[n] for n in old),
                changed_original_function_sha256={n: sha(old[n]) for n in sorted(CHANGED)},
                complete_parent_byte_inverse=True,complete_static_source=static,
                frozen14_math_and_RNG_bodies_preserved=True,
                training_noise_and_input_SavedVersion_checks_required=True,
                operation={'command': 3, 'wire': WIRE, 'graph': GRAPH},
                source_contract_sha256=sha(read(HERE / 'source-contract.json')),
                native_execution_performed=False, numerical_qualification_transferred=False,
                full_pytorch_rewrite_complete=False)


def project(fixed858):
    need(sha(fixed858) == FIXED858, 'complete fixed858 source')
    return apply_extension(base().project(fixed858))


def verify_complete(fixed858, candidate):
    parent = recover_parent(candidate)
    inherited = base().verify_complete(fixed858, parent)
    need(inherited['complete_source_inverse_chain_verified'], 'complete inherited1083 source proof')
    result = verify_parent(parent, candidate)
    result.update(inherited1083_source_proof=inherited, complete_source_inverse_chain_verified=True)
    return result


def verify_source(candidate, bind):
    watched = verify_inputs()
    for path, raw in watched.items():
        need(bind(path, sha(raw)) == raw, 'complete physically bound RReLU source')
    parent = recover_parent(candidate)
    proof = verify_parent(parent, candidate)
    original, inherited = base().verify_source(parent, bind)
    need(inherited['whole_actual_to_original800_source_chain_verified']
         and inherited['source_sha256'] == PARENT, 'complete exact1083-to-original800 ancestry')
    for path, raw in watched.items():
        need(read(path) == bind(path, sha(raw)) == raw, 'all source inputs reread unchanged')
    proof.update(inherited1083_source_proof=inherited,
                 whole_actual_to_original800_source_chain_verified=True,
                 canonical800_source_sha256=sha(original), historical_native_PASS_transferred=False)
    return original, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parent-source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    watched = verify_inputs()
    parent = read(args.parent_source.resolve(strict=True), PARENT)
    source = apply_extension(parent)
    proof = verify_parent(parent, source)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / 'aggregate.hepta').write_bytes(source)
    (args.output / 'projection.json').write_text(json.dumps(proof, sort_keys=True, indent=2) + '\n')
    need(all(read(p) == b for p, b in watched.items()), 'all projection inputs unchanged')
    print(json.dumps({'status': proof['status'], 'source_sha256': sha(source), 'functions': FUNCTIONS}), flush=True)


if __name__ == '__main__':
    main()
