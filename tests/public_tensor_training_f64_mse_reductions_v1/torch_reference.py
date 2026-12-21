"""Actual fixed-wheel observations for the separately fixed nineteen-case population."""
import sys


def collect_torch_reductions(torch, population, provenance, helper, shared, scenario, retained):
    scenario.need(sys.byteorder == "little", "fixed little-endian observation")
    scenario.need(torch.version.git_version == scenario.FIXED_GIT, "the original fixed Torch source")
    scenario.need(torch.get_num_threads() == 1 and torch.get_default_dtype() is torch.float32,
                  "the unchanged AVX2 serial profile establishes the reference defaults")

    class Torch(shared.Torch):
        def __init__(self):
            super().__init__(torch, helper)
            self.cleanup_errors = []

        def detach_leaf(self, source):
            return source.detach().requires_grad_(True)

        def same_storage(self, left, right):
            # Storage identity rather than data_ptr: distinct empty storages both have address zero.
            return left.untyped_storage()._cdata == right.untyped_storage()._cdata

        def mse(self, left, right, reduction, entry, row):
            if entry == "runtime":
                return torch.nn.functional.mse_loss(left, right, reduction=reduction)
            scenario.need(entry == "module", "exact reference module entry")
            return torch.nn.MSELoss(reduction=reduction)(left, right)

        def copy(self, destination, replacement, row):
            with torch.no_grad():
                result = destination.copy_(replacement)
            scenario.need(result is destination, "actual copy preserves Tensor identity")

        def cumsum(self, value, dim):
            return value.cumsum(dim)

        def sum(self, value):
            return value.sum()

        def backward(self, root, seed, row):
            root.backward(seed)

        def backward_error(self, error, row):
            return scenario.error_record(error)

        def saved_error(self, error):
            return isinstance(error, RuntimeError) and "modified by an inplace operation" in str(error)

    result = scenario.collect(Torch, population, provenance, retained, "reference")
    result.update(torch_git_version=torch.version.git_version, torch_version=str(torch.__version__),
                  CPU_capability=torch.backends.cpu.get_cpu_capability(),
                  num_threads=torch.get_num_threads(),
                  complete_Torch_configuration=torch.__config__.show())
    retained["complete_result"] = result
    return result


def collect_profiled_torch_reductions(torch, population, provenance, helper, shared, scenario, profile, retained):
    scenario.need(type(retained) is dict and not retained, "fresh whole profile and observer retention")
    retained.update(observer={}, profile={})
    def collect(t, p, v):
        return collect_torch_reductions(t, p, v, helper, shared, scenario, retained["observer"])
    return profile.collect_profiled_reductions(
        torch, population, provenance, collect, retained["profile"])
