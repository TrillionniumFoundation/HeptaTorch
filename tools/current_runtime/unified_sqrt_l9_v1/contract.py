"""Whole source contract for projecting explicit L9 sqrt after the shared parent."""
import hashlib
import re

CALL = re.compile(rb'\"function\":\"([^\"]+)\"')

def need(value, message):
    if not value:
        raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def once(raw, before, after, message):
    need(before != after and raw.count(before) == 1 and after not in raw, message)
    result = raw.replace(before, after, 1)
    need(result.count(after) == 1 and result.replace(after, before, 1) == raw,
         'whole substitution inverse: ' + message)
    return result

def closure(functions, roots):
    found = set()
    external = set()
    pending = list(roots)
    while pending:
        name = pending.pop()
        if name in found:
            continue
        need(name in functions, 'complete native dependency: ' + name)
        found.add(name)
        for encoded in CALL.findall(functions[name]):
            callee = encoded.decode()
            if callee in functions:
                if callee not in found:
                    pending.append(callee)
            else:
                external.add(callee)
    return dict(functions=sorted(found), external=sorted(external))

def project(parent, sqrt_parent, donor, original, parser):
    before = parser.functions(parent)
    old = parser.functions(sqrt_parent)
    native = parser.functions(donor)
    added = original['added_functions']
    need(len(before) == 2632 and len(old) == 2475 and len(native) == 2505,
         'whole parent and original donor populations')
    need(len(added) == len(set(added)) == 30 and set(native) == set(old) | set(added),
         'every original L9 function and no hidden addition')
    need(set(added).isdisjoint(before), 'new explicit L9 function namespace')
    need(before['native_f64_sqrt'] == old['native_f64_sqrt'],
         'whole existing public sqrt wrapper equals the exact donor parent')
    kernels = b''.join(native[name] for name in added)
    need(donor.endswith(kernels), 'all original L9 functions form the whole donor suffix')
    need(donor[:-len(kernels)].replace(native['native_f64_sqrt'], old['native_f64_sqrt'], 1) == sqrt_parent,
         'entire donor parent recovered, including all unrelated bytes')
    need(native['native_f64_sqrt'].replace(b'"function":"l9_f64_sqrt_word"',
         b'"function":"exha_amd_f64_sqrt_word"', 1) == old['native_f64_sqrt'] and
         native['native_f64_sqrt'].count(b'"function":"l9_f64_sqrt_word"') == 1,
         'only one public sqrt word-kernel target changes')
    source = once(parent, before['native_f64_sqrt'], native['native_f64_sqrt'],
                  'whole public sqrt wrapper') + kernels
    return source, kernels

def admit(parent, source, sqrt_parent, donor, original, parser):
    expected, kernels = project(parent, sqrt_parent, donor, original, parser)
    need(source == expected, 'every complete projected source byte')
    before, after, native = [parser.functions(raw) for raw in (parent, source, donor)]
    added = original['added_functions']
    need(len(after) == 2662 and set(after) == set(before) | set(added),
         'complete final 2662 function census')
    changed = [name for name in before if before[name] != after[name]]
    need(changed == ['native_f64_sqrt'], 'only the admitted public sqrt wrapper changes')
    need(source[:-len(kernels)].replace(after['native_f64_sqrt'], before['native_f64_sqrt'], 1) == parent,
         'every byte of the complete 2632 parent recovered')
    for name in added:
        need(after[name] == native[name], 'entire original L9 function: ' + name)
    dependencies = closure(native, added)
    inherited = sorted(set(dependencies['functions']) - set(added))
    need(len(dependencies['functions']) == 43 and len(inherited) == 13 and not dependencies['external'],
         'complete original 43-function integer dependency closure')
    for name in inherited:
        need(after[name] == before[name] == native[name],
             'every inherited arithmetic dependency is byte-identical: ' + name)
    amd_names = [name for name in before if name.startswith('exha_amd_')]
    need(amd_names and all(after[name] == before[name] for name in amd_names) and
         after['native_f64_sqrt_word'] == before['native_f64_sqrt_word'],
         'all AMD profile functions and exact-RNE helper are untouched')
    need(parser.external(before) == parser.external(after), 'no new host dependency')
    return dict(complete_parent_inverse=True, complete_sqrt_donor_inverse=True,
                all_thirty_original_sqrt_functions_exact=True,
                only_one_public_word_kernel_call_changed=True,
                changed_functions=changed, added_functions=list(added),
                unchanged_parent_functions=len(before)-1,
                whole_parent_inverse=identity(parent), whole_donor_parent_inverse=identity(sqrt_parent),
                complete_sqrt_dependency_closure=dependencies,
                complete_inherited_arithmetic_dependencies={name:identity(after[name]) for name in inherited},
                amd_profile_function_identities={name:identity(after[name]) for name in amd_names},
                original_amd_profile_functions_unchanged=True, exact_RNE_helper_unchanged=True,
                all_non_sqrt_parent_functions_unchanged=True, no_new_externals=True)
