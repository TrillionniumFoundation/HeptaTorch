    def _copy_same_owner_locked(self, destination, source, destination_fact, source_fact):
        self._require_tensor(destination)
        self._require_tensor(source)
        if destination_fact["dtype_code"] == source_fact["dtype_code"]:
            records = self._exchange_locked([
                (60200, 1, 1, destination._handle, source._handle, 1)])
            copied = records[0]
        else:
            # Detach, native cast, copy and temporary releases form one complete
            # original Owner transaction. No cast or value arithmetic runs here.
            ref = self._wire.reference
            records = self._exchange_locked([(19, source._handle),
                (60018, 1, 1, ref(1), destination_fact["dtype_code"], 1),
                (60200, 1, 1, destination._handle, ref(2), 1),
                (41, ref(2)), (41, ref(1))])
            copied = records[2]
            self._postcondition(all(row["value"] == 1 and not row["payload"] for row in records[3:]),
                  "exact native conversion temporary capability releases",
                  stage="state-copy-temporary-release-ack", committed=True)
        self._postcondition(copied["value"] == destination._handle and not copied["payload"],
              "60200 returns the existing destination public capability, not its Version",
              stage="state-copy-commit-ack", committed=True)

    def _copy_other_owner_locked(self, destination, source, destination_fact, source_fact):
        origin = source._runtime
        stage = None
        primary = None
        try:
            stage = self._allocate_stage_locked(source_fact["shape"], source_fact["dtype_code"])
            width = source_fact["dtype_width"]
            # 32-byte header, five64-byte records,64-byte literal config,
            #80-byte view config and up to seven alignment bytes remain within
            #the unchanged original one-MiB body.
            step = min(262144, (self._wire.MIB - 504) // width)
            count = source_fact["numel"]
            starts = range(0, count, step) if count else (0,)
            for start in starts:
                amount = min(step, count - start)
                record, = origin._exchange_locked([(98, source._handle, start, amount)])
                origin._postcondition(record["value"] == amount and len(record["payload"]) == amount * width,
                      "complete source-Owner logical raw bytes",
                      stage="cross-owner-source-read-reply", committed=False)
                self._write_stage_chunk_locked(stage, source_fact["dtype_code"],
                                               start, amount, record["payload"])
            origin._postcondition(origin._metadata_locked(source) == source_fact,
                  "source Owner capability, Storage, Version and metadata remain unchanged",
                  stage="cross-owner-source-stability", committed=False)
            staged = self._metadata_locked(stage)
            self._copy_same_owner_locked(destination, stage, destination_fact, staged)
        except BaseException as error:
            primary = error
            raise
        finally:
            if stage is not None:
                try:
                    stage.close()
                except BaseException as cleanup:
                    if primary is not None:
                        primary.add_note("private cross-Owner staging cleanup also failed: " + repr(cleanup))
                    else:
                        # The final native copy has already committed; do not
                        #label this subsequent cleanup error a destination rollback.
                        self._record_postcondition_failure(cleanup,
                            stage="cross-owner-staging-release-after-copy", committed=True)
                        raise

    def _copy_state(self, destination, source, *, no_grad=False):
        if no_grad is not True:
            raise RuntimeError("state copy requires explicit no_grad=True")
        if not isinstance(source, Tensor):
            raise TypeError("copy_ source must be a native Tensor")
        self._require_tensor(destination)
        origin = source._live()
        runtimes = sorted({self, origin}, key=id)
        with ExitStack() as stack:
            for runtime in runtimes:
                stack.enter_context(runtime._lock)
            for runtime in runtimes:
                runtime._check_open()
                runtime._drain_locked()
            self._require_tensor(destination)
            origin._require_tensor(source)
            before = self._metadata_locked(destination)
            source_fact = origin._metadata_locked(source)
            if before["shape"] != source_fact["shape"]:
                raise RuntimeError("state loading requires equal source and destination shapes")
            if origin is self:
                self._copy_same_owner_locked(destination, source, before, source_fact)
            else:
                self._copy_other_owner_locked(destination, source, before, source_fact)
            try:
                after = self._metadata_locked(destination)
                unchanged = ("dtype_code", "dtype_width", "shape", "strides", "numel",
                             "storage_offset", "storage_numel", "storage", "version_handle",
                             "requires_grad", "incarnation", "is_leaf")
                self._postcondition(all(after[key] == before[key] for key in unchanged)
                      and after["version"] == before["version"] + 1,
                      "copy preserves destination ownership/layout/AD flags and bumps shared Version once",
                      stage="state-copy-complete-readback", committed=True)
            except BaseException as primary:
                primary.add_note("state copy committed before the failed complete readback")
                self._record_postcondition_failure(primary,
                    stage="state-copy-readback-after-commit", committed=True)
                raise
            return destination

