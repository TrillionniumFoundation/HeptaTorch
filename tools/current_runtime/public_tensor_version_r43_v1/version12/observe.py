"""Observe public version counters and alias values without prescribing Torch results."""
import traceback
def full_error(error):
    return {"type":type(error).__module__+"."+type(error).__qualname__,"message":str(error),"repr":repr(error),"traceback":traceback.format_exception(type(error),error,error.__traceback__)}
def observe_case(backend,case):
    root=backend.tensor(case["values"],case["shape"],case["dtype"],case["tracked"])
    view=backend.as_strided(root,case["shape"],case["strides"],0)
    detached=backend.detach(root)
    objects=[root,view,detached]
    observation={"id":case["id"],"snapshots":[]}
    details={"python_object_ids":[id(x)for x in objects],"native_public_handle_release_is_not_a_Torch_API":True}
    for ordinal in range(3):
        if ordinal:
            with backend.no_grad():
                returned=backend.fill(detached,case["fill_values"][ordinal-1])
            same_fill_identity=returned is detached
        else:same_fill_identity=None
        before=[backend.describe(x)for x in objects]
        reads=[[backend.version(x)for _ in range(case["reads_per_tensor"])]for x in objects]
        after=[backend.describe(x)for x in objects]
        observation["snapshots"].append({"ordinal":ordinal,"before":before,"versions":reads,
            "after":after,"reads_preserved_all_observed_tensor_bytes_and_metadata":before==after,
            "fill_returns_same_object":same_fill_identity,
            "shared_storage":len({backend.storage_key(x)for x in objects})==1})
    return observation,details
