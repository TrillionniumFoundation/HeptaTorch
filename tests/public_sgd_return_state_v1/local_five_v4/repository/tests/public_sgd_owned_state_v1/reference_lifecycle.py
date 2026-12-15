"""Independent official observation of retained old/new SGD state lifetimes.

Uses real Torch views, SavedVariable unpack and weak Storage references. It
records Version/identity/exception outcomes; no native output is an input.
"""
import gc
import traceback


class ReferenceStateLifetime:
    def __init__(self, torch, info, parameter):
        self.torch, self.info = torch, info
        self.old = torch.zeros_like(parameter, requires_grad=False)
        self.old_alias = self.old.view_as(self.old)
        carrier = torch.ones_like(self.old, requires_grad=True) * self.old
        self.old_saved = carrier.grad_fn
        del carrier
        self.new = None
        self.new_alias = None
        self.new_saved = None
        self.initial = self.capture('initial', 0)

    def bind_first_return(self, state):
        assert self.new is None and self.new_alias is None and self.new_saved is None
        self.new = state
        self.new_alias = state.view_as(state)
        carrier = self.torch.ones_like(state, requires_grad=True) * state
        self.new_saved = carrier.grad_fn
        del carrier

    def unpack(self, node):
        try:
            value = node._saved_other
            return dict(status='UNPACKED', tensor=self.info(value))
        except BaseException as error:
            return dict(status='RAISED', error=dict(type=type(error).__name__, message=str(error),
                                                   traceback=traceback.format_exc()))

    def capture(self, label, step):
        old = self.info(self.old)
        alias = self.info(self.old_alias)
        current = None
        if self.new is not None:
            current = dict(tensor=self.info(self.new), alias=self.info(self.new_alias),
                           saved=self.unpack(self.new_saved))
        return dict(label=label, step=step, old=old, old_alias=alias,
                    old_saved=self.unpack(self.old_saved), new=current)

    def finish_after_optimizer_drop(self):
        """The caller has deleted the real optimizer; no hidden owner is passed."""
        gc.collect()
        owner_gone = self.capture('optimizer-gone-public-state-still-live', -1)
        old_weak = self.old.untyped_storage()._weak_ref()
        new_weak = self.new.untyped_storage()._weak_ref()
        try:
            self.old = None
            gc.collect()
            old_alias = self.info(self.old_alias)
            self.old_alias = None
            gc.collect()
            old_saved_only = dict(expired=bool(self.torch.UntypedStorage._expired(old_weak)),
                                  saved=self.unpack(self.old_saved))
            self.old_saved = None
            gc.collect()
            old_expired = bool(self.torch.UntypedStorage._expired(old_weak))
            new_before = self.info(self.new_alias)
            self.new = None
            gc.collect()
            new_after = self.info(self.new_alias)
            self.new_alias = None
            gc.collect()
            new_saved_only = dict(expired=bool(self.torch.UntypedStorage._expired(new_weak)),
                                  saved=self.unpack(self.new_saved))
            self.new_saved = None
            gc.collect()
            new_expired = bool(self.torch.UntypedStorage._expired(new_weak))
            return dict(optimizer_gone=owner_gone, old_alias_after_public_release=old_alias,
                        old_saved_only=old_saved_only, old_expired_after_saved_release=old_expired,
                        new_alias_before_public_release=new_before,
                        new_alias_after_public_release=new_after, new_saved_only=new_saved_only,
                        new_expired_after_saved_release=new_expired)
        finally:
            self.torch.UntypedStorage._free_weak_ref(old_weak)
            self.torch.UntypedStorage._free_weak_ref(new_weak)
