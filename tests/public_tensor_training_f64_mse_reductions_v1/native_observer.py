"""Nineteen actual same-Owner F64 none/sum cases; no installation or numeric fallback."""
COMPONENT = {"bytes": 190322, "sha256": "16e36a344b04e536e30e1634767669c7a55e803863446177b72cff875613b039"}


def collect_native_reductions(api, runtime, population, provenance, helper, shared, scenario, retained):
    scenario.need(isinstance(runtime, api.Runtime), "the actual installed public Runtime")
    profile = runtime._spec.get("f64_mse_reductions")
    scenario.need(isinstance(profile, dict) and profile.get("function_component") == COMPONENT
        and profile.get("effective_sum_lanes") == 4 and profile.get("reference_threads") == 1
        and profile.get("source") == runtime._proof["source"]
        and profile.get("profile_id") == "x86-avx2-f64-mse-none-sum-ilp4-serial-v1"
        and profile.get("opcode") == 60121
        and profile.get("reductions") == {"none": 0, "sum": 2},
        "the exact new-image none/sum source profile, not the previous mean-only image")
    runtime._recheck()

    class Native(shared.Native):
        def __init__(self):
            super().__init__(api, runtime, helper)
            self.cleanup_errors = []
            self.closed = False

        def detach_leaf(self, source):
            result = self.owned.keep(source.detach())
            result.requires_grad_(True)
            return result

        def same_storage(self, left, right):
            return runtime._metadata(left)["storage"] == runtime._metadata(right)["storage"]

        def mse(self, left, right, reduction, entry, row):
            first = runtime._session.frames + 1
            try:
                if entry == "runtime":
                    result = runtime.mse_loss(left, right, reduction=reduction)
                else:
                    scenario.need(entry == "module", "exact native public entry")
                    result = api.nn.MSELoss(reduction=reduction)(left, right)
                result = self.owned.keep(result)
                row["complete_native_mse_result_identity"] = str(result._handle)
                return result
            finally:
                row["complete_native_mse_window"] = dict(
                    owner_root=str(runtime._journal), first_frame=first,
                    last_frame=runtime._session.frames)

        def copy(self, destination, replacement, row):
            first = runtime._session.frames + 1
            try:
                result = destination.copy_(replacement, no_grad=True)
                scenario.need(result is destination, "copy preserves the existing public Tensor")
            finally:
                row["complete_native_mutation_window"] = dict(
                    owner_root=str(runtime._journal), first_frame=first,
                    last_frame=runtime._session.frames)

        def cumsum(self, value, dim):
            return self.owned.keep(value.cumsum(dim))

        def sum(self, value):
            return self.owned.keep(value.sum())

        def backward(self, root, seed, row):
            first = runtime._session.frames + 1
            try:
                root.backward(seed)
            except BaseException as error:
                row["complete_native_backward_error"] = helper._error(error)
                raise
            finally:
                row["complete_native_backward_window"] = dict(
                    owner_root=str(runtime._journal), first_frame=first,
                    last_frame=runtime._session.frames)

        def backward_error(self, error, row):
            result = helper._error(error)
            result["complete_native_failure_window"] = row["complete_native_backward_window"]
            return result

        def saved_error(self, error):
            return (isinstance(error, api.NativeError) and error.status == 6
                    and tuple(error.opcodes) == (57,))

        def close(self, primary):
            # Same optimizer/Tensor close order as the original Owned.close.
            # Capture each original failure before continuing cleanup, never retry.
            scenario.need(not self.closed, "each case cleanup is attempted exactly once")
            self.closed = True
            first = None
            values = list(reversed(self.owned.optimizers)) + list(reversed(list(self.owned.values.values())))
            for value in values:
                try:
                    value.close()
                except BaseException as error:
                    self.cleanup_errors.append(scenario.error_record(error))
                    if primary is not None:
                        try:
                            primary.add_note("MSE reductions cleanup also failed: " + repr(error))
                        except BaseException as note_error:
                            self.cleanup_errors.append(scenario.error_record(note_error))
                    elif first is None:
                        first = error
            if first is not None:
                raise first.with_traceback(first.__traceback__)
            return self.cleanup_errors

    result = scenario.collect(Native, population, provenance, retained, "native")
    # Save the original complete result before any final image/source recheck.
    result.update(native_source=runtime._proof["source"], native_image=runtime._proof["native"],
                  complete_reductions_profile=profile)
    retained["complete_result"] = result
    try:
        runtime._recheck()
    except BaseException as error:
        retained.update(status="FAILED_POST_OBSERVATION_RECHECK", primary_present=True,
                        complete_primary=scenario.error_record(error))
        raise
    return result
