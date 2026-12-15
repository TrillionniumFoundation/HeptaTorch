"""Observe old/new public state, aliases and actual Saved owners across reset.

No reference values are manufactured. All native data here comes from wire
queries and the original complete eight-table Owner observer.
"""
from state_binding import need, tensor_observation, words


class StateLifetime:
    def __init__(self, context, record, check, binding):
        self.context, self.record, self.check, self.binding = context, record, check, binding
        self.old_saved = check.make(46, binding.old_state)
        self.old_alias = check.make(56, self.old_saved)
        need(self.old_saved >> 24 & 255 == 5 and self.old_alias >> 24 & 255 == 1,
             'actual public Saved and alias typed identities')
        binding.protect('old_alias', self.old_alias)
        self.new_saved = None
        self.new_alias = None
        self.initial_old = tensor_observation(check, binding.old_state)
        self.initial_alias = tensor_observation(check, self.old_alias)
        need(self.initial_old['token'] != self.initial_alias['token']
             and self.initial_old['metadata'] == self.initial_alias['metadata']
             and self.initial_old['binary32_words'] == self.initial_alias['binary32_words'],
             'old alias is a distinct Tensor sharing complete Storage/Version/geometry')
        self.initial = self.capture('initial', 0)

    def bind_first_return(self):
        need(self.binding.current_state is not None and self.new_saved is None,
             'first actual new-state return is captured once')
        self.new_saved = self.check.make(46, self.binding.current_state)
        self.new_alias = self.check.make(56, self.new_saved)
        self.binding.protect('state_alias', self.new_alias)
        need(self.new_saved != self.old_saved and self.new_alias != self.old_alias,
             'old and new Saved/alias objects are distinct')

    def capture(self, label, step):
        old = tensor_observation(self.check, self.binding.old_state)
        alias = tensor_observation(self.check, self.old_alias)
        need(old == self.initial_old and alias == self.initial_alias,
             'old explicit state and its alias retain every original field')
        valid = self.check.one(47, self.old_saved, label='old Saved remains valid')
        need(valid['value'] == 1 and valid['payload'] == b'', 'actual old Saved validation response')
        payload = self.check.one(49, self.old_saved, 0, 3, label='old Saved complete values')
        need(payload['value'] == 3 and payload['payload'] == bytes(12), 'old Saved remains exact original zeros')
        current = None
        if self.new_saved is not None:
            new = tensor_observation(self.check, self.binding.current_state)
            new_alias = tensor_observation(self.check, self.new_alias)
            need(new['token'] != new_alias['token'] and new['metadata'] == new_alias['metadata']
                 and new['binary32_words'] == new_alias['binary32_words'],
                 'new state alias has the actual shared Version, geometry and full values')
            need(new['metadata'][11:13] != old['metadata'][11:13]
                 and new['metadata'][11] != old['metadata'][11]
                 and new['metadata'][12] != old['metadata'][12],
                 'new and old Storage/Version identities are genuinely distinct')
            expected_status = 0 if step == 1 else 6
            checked = self.check.one(47, self.new_saved, status=expected_status,
                                     label='first new-state Saved tracks actual later mutation')
            if expected_status == 0:
                need(checked['value'] == 1, 'fresh new-state Saved is valid')
            current = dict(tensor=new, alias=new_alias, saved=self.new_saved,
                           saved_validation_status=expected_status)
        owner = self.record.owner('state-lifecycle-'+label, True)
        memory = self.context.observer.Memory(owner['bytes'])
        tables = self.context.arena.live_tables(memory)
        saved = {'old': list(memory.row(5, self.old_saved))}
        if self.new_saved is not None:
            saved['new'] = list(memory.row(5, self.new_saved))
        return dict(label=label, step=step, old=old, old_alias=alias,
                    old_saved=self.old_saved, old_saved_validation_status=0, new=current,
                    actual_saved_rows=saved, whole_owner_sha256=self.context.native.sha(owner['bytes']),
                    live_counts={name: len(rows) for name, rows in tables.items()})

    def release_observations(self):
        """Keep Saved as the last real old/new storage owner, then release it."""
        c = self.check
        final_step = self.binding.step_number
        before = self.capture('before-final-destruction', final_step)
        old_weak = c.make(42, self.binding.old_state)
        new_weak = c.make(42, self.binding.current_state)
        dropped_optimizer = self.binding.drop_optimizer()
        owner_gone = self.capture('optimizer-gone-public-state-still-live', final_step)
        c.one(41, self.binding.old_state, label='release old public state while alias/Saved remain')
        old_alias = tensor_observation(c, self.old_alias)
        need(old_alias == self.initial_alias, 'old alias unchanged after old public Tensor release')
        c.one(41, self.old_alias, label='release old alias leaving real Saved owner')
        c.expiry(old_weak, False)
        saved_only = c.one(49, self.old_saved, 0, 3, label='old Saved-only full storage read')
        need(saved_only['value'] == 3 and saved_only['payload'] == bytes(12),
             'old Saved alone still owns the original values')
        c.one(48, self.old_saved, label='release final old Saved')
        c.expiry(old_weak, True)
        c.one(44, old_weak, label='release old Weak after actual expiry')
        new_before = tensor_observation(c, self.new_alias)
        c.one(41, self.binding.current_state, label='release returned state while its alias/Saved remain')
        need(tensor_observation(c, self.new_alias) == new_before,
             'new alias survives returned-state public release')
        c.one(41, self.new_alias, label='release state alias leaving actual stale Saved owner')
        c.expiry(new_weak, False)
        c.one(47, self.new_saved, status=6, label='stale Saved remains stale while sole strong owner')
        c.one(48, self.new_saved, label='release final stale new-state Saved')
        c.expiry(new_weak, True)
        c.one(44, new_weak, label='release new Weak after actual expiry')
        c.audit()
        final = self.record.owner('state-lifecycle-after-independent-releases', True)
        return dict(before=before, optimizer_destruction=dropped_optimizer,
                    optimizer_gone=owner_gone, old_alias_after_public_release=old_alias,
                    new_alias_before_public_release=new_before,
                    old_saved_only_raw_hex=saved_only['payload'].hex(),
                    both_storage_lifetimes_expired_only_after_actual_saved_release=True,
                    final_owner_sha256=self.context.native.sha(final['bytes']))
