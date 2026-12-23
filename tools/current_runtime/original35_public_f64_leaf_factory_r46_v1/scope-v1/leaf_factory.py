def leaf_factory_observe(n, wire, payload, name, successor):
    """Exact signed-zero tracked F64 factory; every live word and owner is checked."""
    reference = successor.leaf_factory_reference
    n.check(name + '/literal-request-sha256', sha(wire.packet([(97, 4, payload)])),
            '3618ace0333a22bbad23a8103a32b6a45766eb11808341e916c64a1c407d4868')
    n.check(name + '/actual-Torch-population', reference['population'], 1)
    n.check(name + '/actual-Torch-inputs-stable', reference['all_inputs_unchanged'], True)
    n.check(name + '/actual-Torch-RNG-unchanged', reference['rng_unchanged'], True)
    n.check(name + '/actual-Torch-complete-RNG', len(bytes.fromhex(reference['rng_before_hex'])), 5056)
    n.check(name + '/actual-Torch-complete-RNG-equality', reference['rng_after_hex'], reference['rng_before_hex'])
    n.check(name + '/actual-Torch-lifetime-ended', reference['all_Torch_Tensors_released'], True)
    status, records, before, after = n.issue([(97, 4, payload)], name)
    n.check(name + '/status', status, 0)
    n.check(name + '/one-factory-result', [record['opcode'] for record in records], [97])
    token = records[0]['value']
    initial = view_native.Memory(before['bytes'])
    created = view_native.Memory(after['bytes'])
    index = initial.q(8)
    counter = initial.q(120)
    baseline = {kind: view_native.live_rows(initial, kind) for kind in range(1, 9)}
    tensor = created.row(1, token)
    node = created.node(token)
    storage, version = node[27:29]
    n.check(name + '/fresh-Tensor', token not in baseline[1], True)
    n.check(name + '/fresh-Storage', storage not in baseline[2], True)
    n.check(name + '/fresh-Version', version not in baseline[3], True)
    n.check(name + '/exact-new-descriptor-index', tensor[6], index)
    storage_row = created.row(2, storage)
    expected = [0] * 84
    expected[0:3] = [1, 2, (1 << 63) + storage_row[2]]
    expected[4] = 1
    expected[8] = index
    expected[12] = 2
    expected[16] = 1
    expected[24:31] = [token, 1, 0, storage, version, 0, 1]
    expected[38] = 1
    expected[40] = counter + 1
    expected[72] = 4
    inventory = {kind: dict(rows) for kind, rows in baseline.items()}
    inventory[1][token] = (token >> 32, 1, storage, version, 0, 16, index, 0)
    inventory[2][storage] = (storage >> 32, 1, storage_row[2], 16, 16, 1, 1, 0)
    inventory[3][version] = (version >> 32, 1, 0, 1, 0, 0, 0, 0)

    def old_nodes(memory, label):
        for old_index in range(1, initial.q(8)):
            old = view_native.indexed_node(initial, old_index)
            if old[38]:
                n.check(name + '/' + label + '/all84-original-node-%d' % old_index,
                        view_native.indexed_node(memory, old_index), old)

    def exact_live(memory, label):
        n.check(name + '/' + label + '/all84-new-tracked-leaf', list(memory.node(token)), expected)
        n.check(name + '/' + label + '/one-descriptor-consumed', memory.q(8), index + 1)
        n.check(name + '/' + label + '/one-incarnation-consumed', memory.q(120), counter + 1)
        for kind in range(1, 9):
            n.check(name + '/' + label + '/entire-live-owner-table%d' % kind,
                    view_native.live_rows(memory, kind), inventory[kind])
        old_nodes(memory, label)
        start = memory.start + storage_row[2]
        n.check(name + '/' + label + '/complete-actual-Torch-Storage',
                memory.raw[start:start + 16].hex(), reference['observation']['storage_hex'])

    exact_live(created, 'committed')
    n.check(name + '/native-audit-before-metadata', n.one(53)['value'], 1)
    actual, _ = n.tensor(token)
    n.check(name + '/complete-actual-Torch-public-observation', actual, reference['public_observation'])
    exact_live(view_native.Memory(n.s.owner()['bytes']), 'after-all-metadata')
    n.one(41, token)
    released = view_native.Memory(n.s.owner()['bytes'])
    n.check(name + '/descriptor-released', view_native.indexed_node(released, index)[38], 0)
    n.check(name + '/public-capability-released', token in view_native.live_rows(released, 1), False)
    for kind in range(1, 9):
        n.check(name + '/released-entire-original-owner-table%d' % kind,
                view_native.live_rows(released, kind), baseline[kind])
    old_nodes(released, 'released')
    n.check(name + '/native-audit-after-release', n.one(53)['value'], 1)
    return dict(name=name, status='PASS_EXPLICIT_F64_LEAF_FACTORY_SUCCESSOR',
                actual_status=status, predecessor_error_status=5,
                request_sha256='3618ace0333a22bbad23a8103a32b6a45766eb11808341e916c64a1c407d4868',
                reference_sha256=successor.leaf_factory_reference_sha256,
                all84_live_descriptor_words_checked=True, all8_live_owner_inventories_checked=True,
                original_live_nodes_unchanged=True, complete_Tensor_Storage_Version_release=True,
                fresh_Tensor_Storage_Version=True, exact_actual_Torch_public_dictionary=True,
                complete_owner_rollback=False, Torch_executed_by_observer=False,
                oracle_verification_scope=reference['oracle']['verification_scope'],
                strict_full_installation_census_reexecuted=False)


