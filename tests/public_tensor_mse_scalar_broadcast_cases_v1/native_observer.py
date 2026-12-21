"""Actual same-Owner scalar-Tensor broadcast observations; no numeric fallback."""
COMPONENT = {"bytes": 175658, "sha256": "eecace3242c6bd6151c5665fc2ee543ed3193d5317cefa90c1d66810382f498b"}


def collect_native_scalar(api, runtime, population, provenance, helper, shared, scenario,
                          retained, profile_template):
    scenario.need(isinstance(runtime, api.Runtime), "the actual installed public Runtime")
    profile = runtime._spec.get("f64_mse_scalar_broadcast")
    scenario.need(type(runtime._proof.get("source")) is dict
        and type(runtime._proof.get("native")) is dict
        and profile_template["source"] is None
        and profile_template["function_component"] == COMPONENT
        and profile == dict(profile_template, source=runtime._proof["source"]),
        "exact newly admitted scalar-broadcast image; the pending profile cannot execute")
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

        def view(self, value, shape):
            return self.owned.keep(value.view(shape))

        def clone(self, value):
            return self.owned.keep(value.clone())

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
                            primary.add_note("scalar-broadcast cleanup also failed: " + repr(error))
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
                  complete_scalar_broadcast_profile=profile)
    retained["complete_result"] = result
    try:
        runtime._recheck()
    except BaseException as error:
        retained.update(status="FAILED_POST_OBSERVATION_RECHECK", primary_present=True,
                        complete_primary=scenario.error_record(error))
        raise
    return result
