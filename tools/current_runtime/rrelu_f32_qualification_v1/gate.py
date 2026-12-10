#!/usr/bin/env python3
"""Exact RReLU numeric, physical Owner, Saved noise and Generator predicates."""
import math,struct,hashlib,json
SELECTOR=65560
GRAPH=81
MASK=(1<<64)-1

def command(handle,spec,generator):
 values=[spec['lower_word'],spec['upper_word'],spec.get('wire_training',int(spec['training'])),generator]
 assert all(type(v)is int and 0<=v<=MASK for v in values)
 return (3,SELECTOR,handle,*values,0)

def check_noise(state,native,handle,expected,training,counters):
 if training:return check_result(state,native,handle,expected['saved_noise'],'RReLU-complete-Saved-noise',counters)
 meta=state['ctx']['prod'].meta(state['ctx']['wire'],native,handle);wanted=expected['saved_noise_metadata'];rank=len(wanted['shape'])
 state['project'].need(meta['rank']==rank and meta['shape'][:rank]==wanted['shape']and meta['strides'][:rank]==wanted['strides']and all(meta[k]==wanted[k]for k in('numel','storage_offset','storage_bytes','requires_grad','version')),'all inference Saved-noise metadata, without asserting unused uninitialized words')
 physical,node=state['ctx']['prod'].physical(native,state['ctx']['Memory'],handle,meta)
 state['project'].need(node[72]==0 and len(physical)==wanted['storage_bytes'],'actual inference Saved-noise descriptor and entire storage extent')
 return dict(metadata=meta,unused_inference_noise_words_compared=False)

def counter():
    return dict(words=0, finite=0, NaN_bits=0, infinity_bits=0, zero_bits=0)

def compare(raw, expected, label, counters):
    if len(raw) != len(expected) or len(raw) % 4:
        raise AssertionError((label, 'complete F32 word count', len(raw), len(expected)))
    for offset in range(0, len(raw), 4):
        actual = struct.unpack_from('<I', raw, offset)[0]
        wanted = struct.unpack_from('<I', expected, offset)[0]
        if actual != wanted:
            raise AssertionError((label, offset // 4, 'exact raw F32 word', hex(actual), hex(wanted)))
        counters['words'] += 1
        magnitude = actual & 0x7fffffff
        if magnitude > 0x7f800000:
            counters['NaN_bits'] += 1
        elif magnitude == 0x7f800000:
            counters['infinity_bits'] += 1
        elif magnitude == 0:
            counters['zero_bits'] += 1
        else:
            counters['finite'] += 1

def audit(state, native, label):
    state['project'].need(native.run([(53,)])[0]['value'] == 1,
                          'complete live Owner/Storage/Version/descriptor audit: ' + label)

def check_result(state, native, handle, expected, label, counters, fresh_from=()):
    ctx, project = state["ctx"], state["project"]
    meta = ctx["prod"].meta(ctx["wire"], native, handle)
    rank = len(expected["shape"])
    project.need(meta["rank"] == rank and meta["numel"] == expected["numel"]
        and meta["shape"][:rank] == expected["shape"] and meta["strides"][:rank] == expected["strides"]
        and all(meta[key] == expected[key] for key in
                ("storage_offset","storage_bytes","version","requires_grad")),
        "complete dtype/shape/stride/offset/storage/version/gradient metadata: " + label)
    physical, node = ctx["prod"].physical(native, ctx["Memory"], handle, meta)
    project.need(node[72] == 0, "actual F32 result descriptor")
    logical = native.run([(98,handle,0,expected["numel"])])[0]
    project.need(logical["value"] == expected["numel"], "complete actual result length")
    compare(physical,bytes.fromhex(expected["physical_hex"]),label+"-physical",counters)
    compare(logical["payload"],bytes.fromhex(expected["logical_hex"]),label+"-logical",counters)
    for old in fresh_from:
        project.need(meta["storage_id"] != old["storage_id"] and meta["version_id"] != old["version_id"],
                     "fresh independent native Storage and Version")
    return dict(metadata=meta,physical_hex=physical.hex(),logical_hex=logical["payload"].hex(),
                graph_operation=node[5], graph_parents=list(node[6:8]))

def create_refusal_input(state, native, dtype, shape, raw):
    """Use the actual public factory or the canonical private scalar114/107 path."""
    ctx, need = state['ctx'], state['project'].need
    wire, prod, memory = (ctx[key] for key in ('wire', 'prod', 'Memory'))
    if dtype == 3:
        need(shape == [] and len(raw) == 8, 'private scalar3 has one rank-zero F64 word')
        parent = prod.create(wire, native, 0, [1], struct.pack('<I', 0x3f800000), 1)
        product = native.run([(114, parent, struct.unpack('<Q', raw)[0])])[0]['value']
        value = native.run([(107, product, 1)])[0]['value']
        releases = [value, product, parent]
    else:
        value = prod.create(wire, native, dtype, shape, raw, 0)
        releases = [value]
    meta = prod.meta(wire, native, value)
    physical, node = prod.physical(native, memory, value, meta)
    need(node[72] == dtype and meta['rank'] == len(shape)
         and meta['shape'][:len(shape)] == list(shape)
         and meta['numel'] == math.prod(shape) and meta['storage_bytes'] == len(raw)
         and meta['storage_offset'] == meta['version'] == meta['requires_grad'] == 0
         and physical == raw, 'constructed refusal input has exact dtype, shape, bytes and Version')
    return value, releases


def execute(state, native, spec, expected, counters):
    ctx, strict, project = state['ctx'], state['strict'], state['project']
    rng = state['generator']
    wire, prod, life, memory, old = (ctx[k] for k in ('wire', 'prod', 'life', 'Memory', 'old'))
    need = project.need
    baseline = life.counts(native.owner(), memory)
    first_frame = native.frames + 1
    native.phase = 'rrelu-%04d-generator' % spec['index']
    generator = rng.create(state, native, expected['rng_before'], 'RReLU initial imported state')
    native.phase = 'rrelu-%04d-create' % spec['index']
    root_raw = bytes.fromhex(spec['root_hex'])
    root = prod.create(wire, native, 0, spec['root_shape'], root_raw, 0)
    value = native.run([old.view_packet(wire, root, spec['shape'], spec['input_strides'], spec['input_offset'])])[0]['value']
    need(native.run([(90, value, 1)])[0]['value'] == value, 'real RReLU strided leaf requires_grad')
    root_meta = strict.check_tensor(ctx, native, root, expected['root'])
    input_meta = strict.check_tensor(ctx, native, value, expected['input'])
    need(native.run([(93, value)])[0]['value'] == 1, 'retain real RReLU leaf gradient')
    audit(state, native, 'RReLU input leaf and complete storage')
    initial_rng = rng.check(state, native, generator, expected['rng_before'], 'RReLU state after tensor allocations')
    native.phase = 'rrelu-%04d-forward' % spec['index']
    target = native.run([command(value, spec, generator)])[0]['value']
    actual = dict(index=spec['index'], original_index=spec['original_index'], rng_before=initial_rng,
                  output=check_result(state, native, target, expected['output'],
                                      'RReLU-forward', counters, (root_meta, input_meta)))
    need(actual['output']['graph_operation'] == GRAPH and
         actual['output']['graph_parents'][0] != 0 and actual['output']['graph_parents'][1] != 0,
         'two actual RReLU saved input and noise graph parents')
    actual['rng_after_forward'] = rng.check(state, native, generator, expected['rng_after_forward'], 'RReLU full forward state')
    noise = native.run([(107, target, 1)])[0]['value']
    actual['saved_noise'] = check_noise(state, native, noise, expected, spec['training'], counters)
    audit(state, native, 'RReLU forward and both saved tensors')
    seed_root_raw = bytes.fromhex(spec['seed_root_hex'])
    seed_root = prod.create(wire, native, 0, [spec['seed_extent']], seed_root_raw, 0)
    seed = native.run([old.view_packet(wire, seed_root, spec['output_shape'], spec['seed_strides'], spec['seed_offset'])])[0]['value']
    seed_meta = strict.check_tensor(ctx, native, seed, expected['seed'])
    strict.check_tensor(ctx, native, seed_root, expected['seed_root'])
    native.phase = 'rrelu-%04d-first-backward' % spec['index']
    need(native.run([(29, target, seed)])[0]['value'] == 1, 'first actual RReLU seeded backward')
    audit(state, native, 'RReLU first backward')
    actual['rng_after_first_backward'] = rng.check(state, native, generator, expected['rng_after_all_backwards'], 'RReLU first backward preserves all state and caches')
    need(native.run([(91, root)])[0]['value'] == 0, 'detached strided leaf does not accumulate on physical base')
    gradient = native.run([(91, value)])[0]['value']
    actual['leaf_first'] = check_result(state, native, gradient, expected['leaf_first'],
                                        'RReLU-first-leaf-gradient', counters, (input_meta, seed_meta))
    compare(bytes.fromhex(actual['leaf_first']['logical_hex']), bytes.fromhex(expected['contribution']['logical_hex']),
            'RReLU-independent-direct-gradient-words', counters)
    first_meta = actual['leaf_first']['metadata']
    first_raw = native.run([(11, value)])[0]
    need(first_raw['value'] == expected['leaf_first']['numel'], 'complete first leaf gradient length')
    compare(first_raw['payload'], bytes.fromhex(expected['leaf_first']['logical_hex']), 'RReLU-public-first-gradient', counters)
    native.phase = 'rrelu-%04d-repeat-backward' % spec['index']
    need(native.run([(29, target, seed)])[0]['value'] == 1, 'second actual RReLU seeded backward')
    audit(state, native, 'RReLU repeated backward and retained publication')
    actual['rng_after_all_backwards'] = rng.check(state, native, generator, expected['rng_after_all_backwards'], 'RReLU repeat backward preserves all state and caches')
    second_handle = native.run([(91, value)])[0]['value']
    actual['leaf_second'] = check_result(state, native, second_handle, expected['leaf_second'],
                                         'RReLU-second-leaf-gradient', counters, (input_meta, seed_meta))
    need(expected['same_leaf_gradient_object'] and second_handle == gradient and
         all(actual['leaf_second']['metadata'][key] == first_meta[key] for key in ('storage_id', 'version_id')),
         'repeated RReLU backward updates the same leaf gradient Storage and Version')
    actual['first_gradient_after_repeat'] = check_result(state, native, gradient,
        expected['first_gradient_after_repeat'], 'RReLU-first-gradient-alias-after-repeat', counters)
    second_raw = native.run([(11, value)])[0]
    need(second_raw['value'] == expected['leaf_second']['numel'], 'complete repeated leaf gradient length')
    compare(second_raw['payload'], bytes.fromhex(expected['leaf_second']['logical_hex']), 'RReLU-public-repeated-gradient', counters)
    need(native.run([(91, root)])[0]['value'] == 0, 'repeat backward keeps detached physical base without gradient')
    for handle, snapshot in ((root, expected['root']), (value, expected['input']),
                             (seed_root, expected['seed_root']), (seed, expected['seed'])):
        strict.check_tensor(ctx, native, handle, snapshot)
    need(prod.meta(wire, native, root) == root_meta and prod.physical(native, memory, root, root_meta)[0] == root_raw,
         'all source storage bytes, gaps and metadata unchanged')
    audit(state, native, 'RReLU complete publications and unchanged inputs')
    native.phase = 'rrelu-%04d-release' % spec['index']
    strict.release(native, *dict.fromkeys([gradient, second_handle, noise, target, seed, seed_root, value, root]))
    rng.release(state, native, generator)
    terminal = life.counts(native.owner(), memory)
    life.assert_results(baseline, terminal, 0)
    audit(state, native, 'RReLU complete matrix case release')
    actual.update(first_frame=first_frame, last_frame=native.frames, terminal_counts=terminal)
    return actual

def execute_rejections(state,native,expected,specifications):
    ctx,strict,project=state['ctx'],state['strict'],state['project']
    wire,prod,life,memory,old=(ctx[k]for k in('wire','prod','life','Memory','old'))
    rng=state['generator'];need=project.need
    need([row['spec']for row in expected]==specifications,'all100 original parameter and bounded dtype/mode refusals')
    fallback=state['fixed_reference']['complete']['expected-main.jsonl'][0]['rng_before']
    results=[]
    for row in expected:
        spec=row['spec'];first=native.frames+1;baseline=life.counts(native.owner(),memory)
        native.phase='rrelu-refusal-%03d'%spec['index']
        original=row.get('original_reference');expected_rng=original['rng_before']if original else fallback
        generator=rng.create(state,native,expected_rng,'RReLU refusal initial state')
        if spec['dtype']:
            value,releases=create_refusal_input(state,native,spec['dtype'],spec['shape'],bytes.fromhex(spec['root_hex']))
        else:
            root=prod.create(wire,native,0,spec['root_shape'],bytes.fromhex(spec['root_hex']),0)
            value=native.run([old.view_packet(wire,root,spec['shape'],spec['input_strides'],spec['input_offset'])])[0]['value']
            need(native.run([(90,value,1)])[0]['value']==value,'real refusal input leaf')
            releases=[value,root]
            if original:
                strict.check_tensor(ctx,native,root,row['root']);strict.check_tensor(ctx,native,value,row['input'])
        initial=[]
        for h in releases:
            meta=prod.meta(wire,native,h);physical,node=prod.physical(native,memory,h,meta)
            initial.append((h,meta,physical,node))
        before=native.owner();native.error([command(value,spec,generator)],spec['expected_status'])
        need(native.owner()==before,'RReLU refusal restores every Owner byte including Generator')
        after_rng=rng.check(state,native,generator,expected_rng,'RReLU refusal preserves complete state and caches')
        if original:need(after_rng==original['rng_after_refusal'],'whole original reference refusal state')
        for h,meta,physical,node in initial:
            current=prod.meta(wire,native,h);got,got_node=prod.physical(native,memory,h,current)
            need(current==meta and got==physical and got_node==node,'complete refusal input descriptor, physical storage and Version unchanged')
        audit(state,native,'RReLU actual parameter or dtype refusal')
        strict.release(native,*dict.fromkeys(releases));rng.release(state,native,generator)
        terminal=life.counts(native.owner(),memory);life.assert_results(baseline,terminal,0)
        results.append(dict(index=spec['index'],status=spec['expected_status'],rng_after_refusal=after_rng,first_frame=first,last_frame=native.frames,terminal_counts=terminal))
    return results
