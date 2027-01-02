class ConstantLR(LRScheduler):
    """Constant factors and restoration evaluated by the native HIA path."""
    def __init__(self, optimizer, factor=0.3333333333333333,
                 total_iters=5, last_epoch=-1):
        if factor > 1.0 or factor < 0:
            raise ValueError("Constant multiplicative factor expected to be between 0 and 1.")
        self.factor = factor
        self.total_iters = total_iters
        super().__init__(optimizer, last_epoch)

    def _native_constant(self, mode, pairs):
        epoch_word = _integer_word(self.last_epoch, "epoch")
        if type(self._step_count) is not int or not 0 <= self._step_count <= 0xffffffffffffffff:
            raise OverflowError("native ConstantLR step count exceeds unsigned64 scope")
        start_kind, start_word = _scalar_word(self.factor)
        end_kind, end_word = _scalar_word(1)
        iter_kind, iter_word = _scalar_word(self.total_iters)
        words = [len(pairs), start_kind, start_word, end_kind, end_word, iter_kind]
        for current, base in pairs:
            ck, cw = _scalar_word(current)
            bk, bw = _scalar_word(base)
            words.extend((ck, cw, bk, bw))
        payload = Payload(struct.pack("<" + "Q" * len(words), *words), 8)
        session = self.optimizer._session
        if session is None:
            raise RuntimeError("ConstantLR requires its optimizer's native session")
        with session._gate:
            rows = session.native.request([(61131, 3, mode, epoch_word, self._step_count,
                                            iter_word, int(bool(self._is_initial)), payload)])
        if len(rows) != 1 or rows[0].opcode != 61131 or rows[0].value != 3:
            raise ProtocolError("native ConstantLR returned the wrong command or protocol version")
        raw = rows[0].payload
        if len(raw) < 32:
            raise ProtocolError("native ConstantLR returned a truncated state")
        result_epoch, count, error, n = struct.unpack_from("<q3Q", raw)
        if error:
            if len(raw) != 32 or n != 0:
                raise ProtocolError("failed native ConstantLR returned partial group results")
            if error == 7:
                raise ZeroDivisionError("float division by zero")
            if error == 8:
                raise ZeroDivisionError("division by zero")
            _semantic_error(error, mode)
        if n != len(pairs) or len(raw) != 32 + 16 * n:
            raise ProtocolError("native ConstantLR returned an incomplete group population")
        if count != self._step_count or result_epoch != self.last_epoch:
            raise ProtocolError("native ConstantLR unexpectedly changed scheduler counters")
        return [_decode_scalar(*struct.unpack_from("<2Q", raw, 32 + 16 * i)) for i in range(n)]

    def get_lr(self):
        if not self._get_lr_called_within_step:
            warnings.warn("To get the last learning rate computed by the scheduler, "
                          "please use `get_last_lr()`.", UserWarning, stacklevel=2)
        pairs = [(group["lr"], group["lr"]) for group in self.optimizer.param_groups]
        return self._native_constant(2, pairs)

    def _get_closed_form_lr(self):
        pairs = [(value, value) for value in self.base_lrs]
        return self._native_constant(3, pairs)
