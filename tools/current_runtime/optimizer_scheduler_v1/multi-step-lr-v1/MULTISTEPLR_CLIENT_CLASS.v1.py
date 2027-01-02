class MultiStepLR(LRScheduler):
    """Use milestone multiplicities to select native HIA power updates."""
    def __init__(self, optimizer, milestones, gamma=0.1, last_epoch=-1):
        self.milestones = Counter(milestones)
        self.gamma = gamma
        super().__init__(optimizer, last_epoch)

    def get_lr(self):
        if not self._get_lr_called_within_step:
            warnings.warn("To get the last learning rate computed by the scheduler, "
                          "please use `get_last_lr()`.", UserWarning, stacklevel=2)
        pairs = [(group["lr"], group["lr"]) for group in self.optimizer.param_groups]
        if self.last_epoch not in self.milestones:
            # The compatibility container selects the event. HIA preserves all
            # rate types and bits; no multiplication is evaluated in Python.
            return self._native(0, 0, 1, 1.0, pairs)[2]
        count = self.milestones[self.last_epoch]
        return self._native(1, count, 1, self.gamma, pairs)[2]

    def _get_closed_form_lr(self):
        milestones = sorted(self.milestones.elements())
        count = bisect_right(milestones, self.last_epoch)
        pairs = [(value, value) for value in self.base_lrs]
        return self._native(1, count, 1, self.gamma, pairs)[2]
