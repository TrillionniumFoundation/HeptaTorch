#!/usr/bin/env python3
"""Apply a reversible Scalar/Scalar extension to the complete pinned source110.

This prepares a candidate only. It does not run Torch, confer qualification,
modify the two installed ScalarType profiles, or relax any original limit.
"""
import argparse
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys

BASE_PROFILE_SHA256 = 'f7066be330237dbb7270c1acfca4f1d15fed6d295e01c46bbba353532d986431'
BASE_RUNTIME_SHA256 = '38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6'
SOURCE = Path('source82/tools/current_runtime/source')
HIGH = 'scan3920v1_24'
LOW = 'f32_f64_fill_joint_partition_r40_v1_extra_1'
MOVED = 'scalartypereply3323_valid_size'
MAX_FINAL_BYTES = 64 * 1024 * 1024
MAX_TOTAL_WRITTEN_BYTES = 96 * 1024 * 1024
FREE_SPACE_RESERVE = 16 * 1024 * 1024

def need(condition, message):
    if not condition:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def dump(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def read_exact_input(path, expected):
    need(stat.S_ISREG(path.lstat().st_mode), 'regular declared input: '+str(path))
    with path.open('rb') as stream:
        raw = stream.read(expected['bytes'] + 1)
    need(pin(raw) == expected, 'whole declared input: '+str(path))
    return raw

class OutputBudget:
    """Bound every candidate write, including replacement writes and reports."""
    def __init__(self, root):
        need(not root.exists(), 'fresh output budget root')
        need(root.parent.is_dir(), 'existing isolated output parent')
        need(shutil.disk_usage(root.parent).free >= MAX_FINAL_BYTES + FREE_SPACE_RESERVE,
             '64 MiB candidate allowance plus16 MiB free-space reserve')
        root.mkdir()
        self.root = root
        self.sizes = {}
        self.total_written = 0

    def write(self, path, raw):
        relative = path.relative_to(self.root)
        need(relative.parts and '..' not in relative.parts, 'bounded output relative path')
        old = self.sizes.get(str(relative), 0)
        final = sum(self.sizes.values()) - old + len(raw)
        need(final <= MAX_FINAL_BYTES, '64 MiB final candidate byte bound')
        need(self.total_written + len(raw) <= MAX_TOTAL_WRITTEN_BYTES,
             '96 MiB cumulative candidate write bound')
        need(shutil.disk_usage(self.root).free >= len(raw) + FREE_SPACE_RESERVE,
             'per-write free-space reserve')
        path.parent.mkdir(parents=True, exist_ok=True)
        need(not path.is_symlink(), 'no output symlink')
        flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW
        with os.fdopen(os.open(path, flags, 0o644), 'wb') as stream:
            count = stream.write(raw)
        need(count == len(raw), 'complete bounded output write')
        self.sizes[str(relative)] = len(raw)
        self.total_written += len(raw)

    def snapshot(self):
        return dict(max_final_bytes=MAX_FINAL_BYTES,
            max_total_written_bytes=MAX_TOTAL_WRITTEN_BYTES,
            free_space_reserve=FREE_SPACE_RESERVE,
            current_final_bytes=sum(self.sizes.values()),
            current_total_written_bytes=self.total_written,
            current_files=len(self.sizes), undeclared_source_files_copied=0)

def replace_once(raw, old, new):
    need(raw.count(old) == 1, 'one complete exact source occurrence')
    return raw.replace(old, new, 1)

def command_extension(old):
    head = old.split(b'\n', 1)[0]
    need(head.endswith(b'entry(start)'), 'original complete ScalarType dispatch entry')
    new_head = head[:-len(b'entry(start)')] + b'entry(purescalar_route)'
    new_head = re.sub(rb'\([^)]*\)(?= ->)',
        b'(psr_r:readbuf,psr_o:mutbuf,psr_s:mutbuf,psr_c:u64,psr_a:u64,psr_f:u64)',new_head,count=1)
    blocks = b'''block purescalar_route(psr_r:readbuf,psr_o:mutbuf,psr_s:mutbuf,psr_c:u64,psr_a:u64,psr_f:u64)
  psr_opcode:u64 = call(psr_r,psr_c) {"function":"getr"}
  psr_lower:u64 = const() {"value":61102}
  psr_upper:u64 = const() {"value":61104}
  psr_above:bool = compare.ge(psr_opcode,psr_lower)
  psr_below:bool = compare.le(psr_opcode,psr_upper)
  psr_selected:bool = bool.and(psr_above,psr_below)
  branch psr_selected purescalar_selected(psr_r,psr_o,psr_s,psr_c,psr_a,psr_opcode) start(psr_r,psr_o,psr_s,psr_c,psr_a,psr_f)
block purescalar_selected(psq_r:readbuf,psq_o:mutbuf,psq_s:mutbuf,psq_c:u64,psq_a:u64,psq_op:u64)
  psq_response:u64 = call(psq_r,psq_o,psq_s,psq_c,psq_a,psq_op) {"function":"purescalar_command_v1"}
  ret(psq_response)
'''
    new = new_head + b'\n' + blocks + old[len(head)+1:]
    need(new[len(new_head)+1+len(blocks):] == old[len(head)+1:],
         'all original ScalarType dispatch blocks byte identical')
    return new, dict(old_header=head.decode(), new_header=new_head.decode(),
                    added_blocks=blocks.decode())

def reply_extension(old):
    old_kind = b'  is_type:bool = bool.or(is_cast,is_promote)\n'
    new_kind = b'''  old_type:bool = bool.or(is_cast,is_promote)
  scalar_min:u64 = const() {"value":61102}
  scalar_max:u64 = const() {"value":61104}
  scalar_above:bool = compare.ge(opcode,scalar_min)
  scalar_below:bool = compare.le(opcode,scalar_max)
  new_scalar:bool = bool.and(scalar_above,scalar_below)
  is_type:bool = bool.or(old_type,new_scalar)
'''
    old_branch = b'  branch qmatches format_check(qs,qn,qpos,qop,qvalue) zero()\n'
    new_branch = b'''  branch qmatches scalar_or_previous(qs,qn,qpos,qop,qvalue) zero()
block scalar_or_previous(ns:readbuf,nn:u64,np:u64,no:u64,nv:u64)
  first_new:u64 = const() {"value":61102}
  new_selected:bool = compare.ge(no,first_new)
  branch new_selected scalar_check(ns,nn,np,no,nv) format_check(ns,nn,np,no,nv)
block scalar_check(xs:readbuf,xn:u64,xp:u64,xo:u64,xv:u64)
  matched:u64 = call(xs,xp,xo,xv) {"function":"purescalar_reply_matches_v1"}
  one_match:u64 = const() {"value":1}
  exact:bool = compare.eq(matched,one_match)
  branch exact done(xn) zero()
'''
    new = replace_once(replace_once(old, old_kind, new_kind), old_branch, new_branch)
    need(replace_once(replace_once(new, new_kind, old_kind), new_branch, old_branch) == old,
         'whole original reply-validator inverse')
    return new, dict(edits=[dict(old=old_kind.decode(), new=new_kind.decode()),
                            dict(old=old_branch.decode(), new=new_branch.decode())])

def prepare(args):
    sys.dont_write_bytecode = True
    base = args.canonical.absolute()
    output = args.output.absolute()
    need(not output.exists(), 'fresh isolated candidate output')
    profile_raw = read_exact_input(base/'PROFILE.json',
        dict(bytes=21724, sha256=BASE_PROFILE_SHA256))
    profile = json.loads(profile_raw)
    need(len(profile['files']) == 110, 'all original110 input roles')
    sources = dict(profile['files'])
    for kind in ('builder', 'stack_inspector'):
        row = profile[kind]
        sources[row['path']] = {k:row[k] for k in ('bytes','sha256')}
    for name, expected in sources.items():
        need(not Path(name).is_absolute() and '..' not in Path(name).parts,
             'declared input relative path')
        read_exact_input(base/name, expected)
    need(sum(row['bytes'] for row in sources.values()) <= MAX_FINAL_BYTES,
         'declared complete input byte allowance')
    need(args.extension.stat().st_size <= 65536, 'bounded reviewed HIA extension')
    extension_raw = args.extension.read_bytes()
    need(pin(extension_raw)['sha256'] == args.extension_sha256, 'whole reviewed HIA extension')
    spec = importlib.util.spec_from_file_location('scalar_result_pinned_builder', base/profile['builder']['path'])
    builder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(builder)
    original_manifest_raw = (base/SOURCE/'manifest.json').read_bytes()
    original_manifest = json.loads(original_manifest_raw)
    original_runtime, original_units, original_summary = builder.check_sources(
        original_manifest, base/SOURCE, lambda p,e:builder.read_file(p,e))
    need(pin(original_runtime)['sha256'] == BASE_RUNTIME_SHA256
         and original_summary['complete_core_bodies_matched'] == 4470,
         'original full4470 body and64-unit graph')
    aggregate = builder.parse_source(original_runtime)
    extension = builder.parse_source(extension_raw)
    new_defs = extension['definitions']
    need(len(new_defs) == 12
         and not new_defs.keys() & aggregate['definitions'].keys(), 'all12 unique added functions')
    for opcode in (61102,61103,61104):
        need(b'"value":'+str(opcode).encode()+b'}' not in original_runtime,
             'previously unassigned opcode')
    changed = {}
    command, command_relation = command_extension(aggregate['definitions']['classnll3410_previous_command'])
    changed['classnll3410_previous_command'] = command
    old_header = aggregate['definitions']['state_header']
    old_call = b'"function":"runtime_default_scalar_dtype_valid"'
    new_call = b'"function":"purescalar_default_header_valid_v1"'
    changed['state_header'] = replace_once(old_header, old_call, new_call)
    need(replace_once(changed['state_header'],new_call,old_call) == old_header,
         'whole original state-header inverse')
    changed['scalartypereply3323_valid_size'], reply_relation = reply_extension(
        aggregate['definitions']['scalartypereply3323_valid_size'])
    runtime = original_runtime
    for name, value in changed.items():
        runtime = replace_once(runtime, aggregate['definitions'][name], value)
    runtime += b''.join(new_defs.values())
    actual = builder.parse_source(runtime)
    need(actual['functions'] == 4482, 'complete4482 candidate functions')
    for name, body in aggregate['definitions'].items():
        if name not in changed:
            need(actual['definitions'][name] == body, 'unchanged whole original body: '+name)
    inverse = runtime[:-sum(map(len,new_defs.values()))]
    for name, value in changed.items():
        inverse = replace_once(inverse, value, aggregate['definitions'][name])
    need(inverse == original_runtime, 'byte-exact complete15MB aggregate inverse')
    budget = OutputBudget(output)
    package = output/'package'
    for name, expected in sources.items():
        budget.write(package/name, read_exact_input(base/name, expected))
    source = package/SOURCE
    budget.write(source/'runtime.hepta', runtime)
    unit_relations = []
    manifest = copy.deepcopy(original_manifest)
    manifest['name'] = 'scalar-result-scalar-scalar-full-current110-candidate-v1'
    manifest['runtime'].update(sha256=pin(runtime)['sha256'],
        **{k:actual[k] for k in ('functions','blocks','instructions')})
    added_providers = {name:HIGH for name in new_defs}
    for row, raw, parsed in original_units:
        body = raw
        edits = []
        def edit(at, before, after):
            nonlocal body
            need(body[at:at+len(before)] == before, 'exact complete unit edit preimage')
            edits.append(dict(offset=at,old=before.decode(),new=after.decode()))
            body = body[:at]+after+body[at+len(before):]
        def change(before, after):
            need(body.count(before) == 1, 'one complete exact unit occurrence')
            edit(body.index(before),before,after)
        moved_out = [MOVED] if row['name'] == LOW else []
        moved_in = [MOVED] if row['name'] == HIGH else []
        local_changes = [name for name in changed if name in parsed['definitions'] and name not in moved_out]
        for name in local_changes:
            change(parsed['definitions'][name], changed[name])
        for name in moved_out:
            change(parsed['definitions'][name],b'')
        additions = [name for name in new_defs if added_providers[name] == row['name']]
        if additions or moved_in or moved_out:
            export_begin = body.index(b'exports(')
            export_end = body.index(b')\n',export_begin)+2
            exports = [n for n in parsed['exports'] if n not in moved_out]+additions+moved_in
            new_exports = ('exports('+','.join(exports)+')\n').encode()
            edit(export_begin,body[export_begin:export_end],new_exports)
            suffix = b''.join(new_defs[name] for name in additions)+b''.join(changed[name] for name in moved_in)
            if suffix:
                edit(len(body),b'',suffix)
        local_defs = dict(parsed['definitions'])
        for name in moved_out:
            del local_defs[name]
        local_defs.update({name:changed[name] for name in local_changes})
        local_defs.update({name:changed[name] for name in moved_in})
        local_defs.update({name:new_defs[name] for name in additions})
        calls = {x.decode() for value in local_defs.values() for x in builder.CALL.findall(value)}
        old_calls = set().union(*parsed['calls'].values())
        obsolete = sorted((set(parsed['imports'])-calls) - (set(parsed['imports'])-old_calls))
        need(not obsolete or (row['name']=='scan3920v1_28'
             and obsolete==['runtime_default_scalar_dtype_valid']) or row['name']==LOW,
             'only newly unused declarations may be removed: '+row['name']+' '+str(obsolete))
        for name in obsolete:
            declaration = next(m[0] for m in builder.HEADER.finditer(body) if m[1].decode()==name)
            need(declaration.endswith(b'external()\n'),'unused declaration is external')
            change(declaration,b'')
        available = (set(parsed['signatures'])-set(obsolete)-set(moved_out)) | set(local_defs)
        needed = sorted(calls-available)
        imports = b''
        for name in needed:
            value = actual['definitions'][name]
            head = value.split(b'\n',1)[0]
            imports += re.sub(rb'entry\([^)]*\)$',b'external()',head)+b'\n'
        if imports:
            first_local = next(m.start() for m in builder.HEADER.finditer(body) if m[5]!=b'external()')
            edit(first_local,b'',imports)
        builder.parse_source(body,unit=True)
        if body != raw:
            restored = body
            for operation in reversed(edits):
                at = operation['offset'];after = operation['new'].encode();before = operation['old'].encode()
                need(restored[at:at+len(after)]==after,'entire exact reverse unit edit')
                restored = restored[:at]+before+restored[at+len(after):]
            need(restored == raw, 'whole original unit inverse: '+row['name'])
            budget.write(source/row['path'], body)
            unit_relations.append(dict(name=row['name'],path=row['path'],before=pin(raw),after=pin(body),
                changed_functions=local_changes,added_functions=additions,
                moved_in=moved_in,moved_out=moved_out,removed_unused_external_declarations=obsolete,
                added_external_declarations=imports.decode(),complete_byte_edits=edits,
                complete_inverse_equal=True))
        for target in manifest['units']:
            if target['name'] == row['name']:
                target['sha256'] = pin(body)['sha256']
    budget.write(source/'manifest.json', dump(manifest))
    _, _, checked = builder.check_sources(manifest,source,lambda p,e:builder.read_file(p,e))
    need(checked['units_planned'] == 64 and checked['complete_core_bodies_matched'] == 4482,
         'all original64 units with complete added bodies and acyclic imports')
    for name, before in sources.items():
        after = pin((package/name).read_bytes())
        changed_path = name in {str(SOURCE/'runtime.hepta'),str(SOURCE/'manifest.json')} | {
            str(SOURCE/row['path']) for row in unit_relations}
        need(changed_path or before == after, 'every other original source/client/control unchanged')
    candidate_profile = copy.deepcopy(profile)
    candidate_profile.update(schema='heptatorch.scalar-result.full-current-source-candidate.v1',
        name=manifest['name'],source_counts={k:checked[k] for k in ('functions','blocks','instructions','units_planned')},
        baseline_profile=pin(profile_raw),source_origin_index=None)
    candidate_profile['files'] = {name:pin((package/name).read_bytes()) for name in profile['files']}
    budget.write(package/'PROFILE.json', dump(candidate_profile))
    relation = dict(schema='heptatorch.scalar-result.complete-source-inverse.v1',
        status='PASS_FULL_SOURCE_INVERSES_CANDIDATE_ONLY',baseline_profile=pin(profile_raw),
        baseline_manifest=pin(original_manifest_raw),baseline_runtime=pin(original_runtime),
        candidate_runtime=pin(runtime),extension=pin(extension_raw),original_summary=original_summary,
        candidate_summary=checked,all_original_limits_preserved=builder.LIMITS == profile['original14_limits'],
        unchanged_original_functions=4467,changed_original_functions={name:dict(
            before=pin(aggregate['definitions'][name]),after=pin(value),
            original_body=aggregate['definitions'][name].decode(),new_body=value.decode()) for name,value in changed.items()},
        command_relation=command_relation,reply_relation=reply_relation,
        state_header_relation=dict(old=old_call.decode(),new=new_call.decode()),
        added_functions={name:dict(provider=added_providers[name],**pin(value)) for name,value in new_defs.items()},
        units=unit_relations,complete_aggregate_inverse_equal=True,
        owners_bytes_unchanged=True,optimizer_default_validator_unchanged=True,
        disk_budget_before_final_reports=budget.snapshot(),
        native_executed=False,Torch_executed=False,runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    need(relation['all_original_limits_preserved'], 'all14 original limits')
    budget.write(output/'SOURCE_RELATION.json', dump(relation))
    budget.write(output/'BASELINE_PROFILE.json', profile_raw)
    print(json.dumps(dict(status=relation['status'],functions=4482,unchanged_original=4467,
        added=12,changed_units=len(unit_relations),source_sha256=pin(runtime)['sha256'],
        source_relation=pin(dump(relation)),disk_budget=budget.snapshot(),
        native_executed=False,Torch_executed=False)),flush=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--canonical',type=Path,required=True)
    parser.add_argument('--extension',type=Path,required=True)
    parser.add_argument('--extension-sha256',required=True)
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    prepare(args)

if __name__ == '__main__':
    main()
