"""Own-child clone collector corruption and complete Owner restoration controls."""
import hashlib
import struct

OLD = None
NEED = None


def configure(original, need):
    global OLD, NEED
    OLD, NEED = original, need


def command(opcode, action, first=0, second=0, third=0):
    return opcode, 1, action, first, second, third, 0, 0


def word(raw, offset):
    NEED(offset % 8 == 0 and 0 <= offset <= len(raw) - 8, 'bounded complete Owner diagnostic word')
    return struct.unpack_from('<Q', raw, offset)[0]


def descriptor(raw, token):
    base, tag = 139264, 1 << 63
    slots = word(raw, base + 16)
    slot = token & 0xffffff
    NEED(0 < slot <= slots, 'original live Tensor slot')
    row = base + 128 + (slot - 1) * 64
    NEED(word(raw, row + 8) == 1, 'actual live intermediate Tensor row')
    index = word(raw, row + 48)
    page = word(raw, 4096 + (index >> 8) * 8)
    NEED(page & tag, 'actual tagged descriptor page')
    start = base + 144 + 552 * slots
    offset = start + (page & (tag - 1)) + (index & 255) * 672
    NEED(offset + 672 <= len(raw), 'entire actual 84-word descriptor')
    return index, offset


def owner_identity(value):
    return dict(pointer=value['pointer'], length=value['length'], live=value['live'],
                bytes=len(value['bytes']), sha256=hashlib.sha256(value['bytes']).hexdigest())


def replace_word(run, offset, value, label):
    before = run.owner(label + ':before')
    raw = before['bytes']
    previous = word(raw, offset)
    NEED(previous != value and 0 <= value < (1 << 64), 'exactly one different diagnostic word')
    encoded = struct.pack('<Q', value)
    changed = raw[:offset] + encoded + raw[offset + 8:]
    if run.native_process:
        # This descriptor belongs to the test's own stopped-in-read child.
        # Neither the original ELF file nor executable bytes are changed.
        with open('/proc/%d/mem' % run.session.pid, 'r+b', buffering=0) as stream:
            stream.seek(before['pointer'] + offset)
            NEED(stream.read(8) == raw[offset:offset + 8], 'entire original own-child diagnostic word')
            stream.seek(before['pointer'] + offset)
            NEED(stream.write(encoded) == 8, 'one complete own-child descriptor word written')
    after = run.owner(label + ':after')
    NEED(after == dict(before, bytes=changed), 'every unlisted Owner byte, pointer and extent unchanged')
    return previous, before, after


def cases(recipes):
    selected = []
    for rank in (5, 64):
        candidates = [row for row in recipes if len(row['leaf']['shape']) == rank
                      and row['clone_depth'] == 2 and not row.get('views')]
        modes = sorted({row['native_clone_mode'] for row in candidates})
        NEED(len(modes) == 2, 'both frozen native clone memory formats at each rank boundary')
        for mode in modes:
            recipe = next(row for row in candidates if row['native_clone_mode'] == mode)
            for field, fault in ((208, 'incoming-count'), (24, 'clone-reserved-structure')):
                selected.append(dict(id='r%d-mode%d-%s' % (rank, mode, fault),
                                     recipe=recipe, field=field, fault=fault))
    NEED(len(selected) == 8, 'all eight actual native collector boundary controls')
    return selected


def execute(run, case):
    recipe, label = case['recipe'], case['id']
    leaf = run.call([OLD.s.create(recipe['leaf']), (202, 1, 1, OLD.s.wire.reference(1))], label + ':leaf')[0]['value']
    seed = run.call([OLD.s.create(recipe['seeds'][0])], label + ':unrelated-noAD-seed')[0]['value']
    middle = run.call([command(60020, 1, leaf, recipe['native_clone_mode'])], label + ':first-clone')[0]['value']
    last = run.call([command(60020, 1, middle, recipe['native_clone_mode'])], label + ':second-clone')[0]['value']
    run.memory(label + ':all-public-census').population([leaf, seed, middle, last], [leaf, seed, middle, last])
    run.call([command(60025, 7, middle)], label + ':release-middle-public')
    run.memory(label + ':private-intermediate-census').population([leaf, seed, middle, last], [leaf, seed, last])
    original = run.owner(label + ':complete-selected-private-clone')
    index, offset = descriptor(original['bytes'], middle)
    words = list(struct.unpack_from('<84Q', original['bytes'], offset))
    NEED(words[0] == len(recipe['leaf']['shape']) and words[4] == 1 and words[5] == 17
         and words[25] == 0 and words[26] == 1 and words[30] == words[38] == 1 and words[72] == 0,
         'actual live F32 requires-grad clone selected by the new bounded collector guard')
    NEED(words[3] == 0 and words[11] == words[39] == words[50] == 0,
         'uncorrupted clone structure and exact first collector call-site preconditions')
    field = case['field']
    old_value, before, injected = replace_word(run, offset + field, word(original['bytes'], offset + field) + 1,
                                              label + ':inject-' + case['fault'])
    NEED(before == original, 'diagnostic starts from the entire unmodified normal native Owner')
    # The command names only the unrelated ordinary no-AD seed. It cannot
    # reject by looking up the corrupted intermediate clone as its operand.
    request = (147, 1, 5, seed)
    try:
        status, replies = run.attempt([request], label + ':unrelated-seed-release-refusal')
        refused = run.owner(label + ':whole-refused-owner')
        NEED(status == 9 and replies == [], 'actual collector corruption returns error9 and no capability')
        NEED(refused == injected, 'entire original refused-frame Owner rolls back byte for byte')
    finally:
        restored_value, _, _ = replace_word(run, offset + field, old_value, label + ':restore-exact-diagnostic-word')
        NEED(restored_value == old_value + 1, 'restore only the original declared fault word')
    restored = run.owner(label + ':whole-restored-owner')
    NEED(restored == original, 'complete original pointer, extent and every Owner byte restored')
    run.memory(label + ':restored-original-census').population([leaf, seed, middle, last], [leaf, seed, last])
    success, acknowledgements = run.attempt([request], label + ':same-unrelated-seed-release-now-succeeds')
    NEED(success == 0 and len(acknowledgements) == 1 and acknowledgements[0]['value'] == 1
         and acknowledgements[0]['payload'] == b'', 'identical request succeeds after exact fault restoration')
    run.memory(label + ':ordinary-seed-reclaimed-clone-preserved').population([leaf, middle, last], [leaf, last])
    run.call([command(60025, 7, leaf)], label + ':release-leaf-public')
    run.memory(label + ':leaf-and-clone-live-only-through-edges').population([leaf, middle, last], [last])
    run.call([command(60025, 7, last)], label + ':release-last-clone')
    run.memory(label + ':all-ordinary-and-AD-owners-reclaimed').population([], [])
    for ordinal, token in enumerate((leaf, seed, middle, last)):
        run.call([command(60020, 5, token)], label + ':stale-' + str(ordinal), status=1)
    return dict(id=label, recipe_id=recipe['id'], rank=words[0], clone_mode=recipe['native_clone_mode'],
        field=field, fault=case['fault'], node=index, descriptor_offset=offset, complete_original_descriptor=words,
        diagnostic_owner_offset=offset + field, original_word=old_value, injected_word=old_value + 1,
        native_error=status, replies=0, unchanged_request_success=success,
        original_owner=owner_identity(original), injected_owner=owner_identity(injected),
        refused_owner=owner_identity(refused), restored_owner=owner_identity(restored),
        exact_whole_owner_rollback=True, every_unlisted_byte_unchanged=True,
        full_normal_recovery_and_all_owners_reclaimed=True, original_observer_predicates_unchanged=True,
        nonclone_seed_release_and_private_leaf_release_executed=True,
        only_first_collector_scan_site_claimed=True, legacy217_220_coverage_claimed=False,
        binary_or_executable_memory_modified=False, host_tensor_arithmetic=False)
