"""Actual observations of the two original Half/BF16 packet-control literals."""
import gc
import traceback


def need(value, message):
    if not value:
        raise AssertionError(message)


def full_error(error):
    return {"type": type(error).__module__ + "." + type(error).__qualname__,
            "message": str(error), "repr": repr(error),
            "traceback": traceback.format_exception(type(error), error,
                                                     error.__traceback__)}


def observe_case(b, case):
    parent = b.literal(case["input_hex"], case["torch_dtype"], case["shape"])
    parent_before = b.describe(parent)
    view = b.as_strided(parent, case["shape"], case["strides"], case["offset"])
    view_before = b.describe(view)
    shared_storage = b.storage_key(parent) == b.storage_key(view)
    details = {"parent": b.snapshot(parent), "view_before": b.snapshot(view),
               "parent_reference_release": b.release_parent(parent)}
    del parent
    gc.collect()
    details["parent_weak_reference_while_view_is_live"] = b.parent_release_observation()
    view_after = b.describe(view)
    observation = {
        "original_native_dtype": case["native_dtype"],
        "input": parent_before,
        "view_before_parent_reference_drop": view_before,
        "view_after_parent_reference_drop": view_after,
        "shares_parent_storage": shared_storage,
        "same_observed_version_as_parent":
            parent_before["version"] == view_before["version"],
        "view_values_and_metadata_unchanged_after_parent_reference_drop":
            view_after == view_before,
        "view_storage_identity_unchanged_after_parent_reference_drop":
            b.storage_key(view) == details["view_before"]["storage_key"]}
    details["view_after_parent_reference_drop"] = b.snapshot(view)
    return observation, details
