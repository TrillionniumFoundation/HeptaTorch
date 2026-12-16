"""Complete retained F32/clone decoder and exact independent Bool output decoder."""
import hashlib
import json
from pathlib import Path
import struct
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCK = json.loads((HERE / "source-lock.json").read_bytes())


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(value, message):
    if not value:
        raise ValueError(message)


def original(name):
    path = HERE / "original" / name
    raw = path.read_bytes()
    pin = LOCK["fixed_sources"][name]
    require(len(raw) == pin["bytes"] and sha(raw) == pin["sha256"]
            and hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == pin["git_blob"],
            "entire fixed original common2662 decoder source: " + name)
    return raw


profile_raw = original("profile.py")
old_root = "ORIGINAL = Path('/data/heptatorch-26f138-recovery/native_gap/retained2478-gates-draft-v1/source/tests/rankn_strided_retain_grad_v1')"
new_root = "ORIGINAL = COMMON_TEST_ROOT / 'rankn_strided_retain_grad_v1'"
profile_source = profile_raw.decode()
require(profile_source.count(old_root) == 1 and new_root not in profile_source, "one exact original profile source-root relocation")
profile_source = profile_source.replace(old_root, new_root)
require(profile_source.replace(new_root, old_root).encode() == profile_raw, "every original profile byte restores")
profile_scope = dict(__name__="common2671_retained_original_profile", __file__=str(HERE / "original/profile.py"),
                     COMMON_TEST_ROOT=ROOT / "tests")
exec(compile(profile_source, str(HERE / "derived-observer-profile.py"), "exec"), profile_scope)

observer_raw = original("observer.py")
basis_raw = original("basis-owner.py")
observer_source = observer_raw.decode()
before, after = "import profile\n", "profile = FIXED_RELOCATED_PROFILE\n"
require(observer_source.count(before) == 1 and after not in observer_source, "one exact local profile import binding")
observer_source = observer_source.replace(before, after)
require(observer_source.replace(after, before).encode() == observer_raw, "entire original common observer inverse")
scope = dict(__name__="common2671_retained_original_owner", __file__=str(HERE / "original/observer.py"),
             FIXED_RELOCATED_PROFILE=SimpleNamespace(**profile_scope))
exec(compile(observer_source, str(HERE / "derived-original-owner.py"), "exec"), scope)
plain = scope["scope"]["original"]
need, VALUES, FLAGS = scope["need"], scope["VALUES"], scope["FLAGS"]
require(sha(Path(plain.__file__).read_bytes()) == LOCK["fixed_sources"]["tests/rankn_views/observer.py"]["sha256"],
        "complete original noAD primitive decoder")


class Memory(scope["Memory"]):
    def tensor(self, token, *, require_public=True, inspect_base=True):
        row = self.row(1, token)
        node = self.node(row[6])
        if node[72] != 1:
            # The original full F32 decoder rejects every other dtype and every
            # unaccounted retained/graph/gradient descriptor word.
            return super().tensor(token, require_public=require_public, inspect_base=inspect_base)
        value = plain.Memory.tensor(self, token, require_public=require_public, inspect_base=inspect_base)
        need(5 <= value["rank"] <= 64 and not value["requires_grad"] and not value["is_view"]
             and value["internal_references"] == value["view_children"] == 0,
             "only an exact fresh high-rank Bool result enters the joint retained population")
        # Every zero below has already been checked against all84 physical
        # descriptor words by the complete original Bool decoder above.
        need(row[7] == 0 and all(node[i] == 0 for i in (4, 5, 6, 7, 11, 45, 48, 49, 50, 51, 75, 80, 81, 82, 83)),
             "Bool output has no hidden retained, F32/F64 graph, gradient, view or base state")
        storage, unused = self.storage(value["storage"])
        version = self.row(3, value["version_handle"])
        geometry_row, geometry_raw = self.storage(value["geometry_storage"])
        need(len(geometry_raw) >= 64 and geometry_row[3] == value["geometry_bytes"], "whole Bool geometry header extent")
        value.update(is_clone=False, retains_grad=False, graph_references=node[11], gradient_references=node[50],
                     graph_parent_node=node[6], bound_gradient_node=node[48], bound_gradient_incarnation=node[49],
                     descriptor_words=list(node), tensor_row_words=list(row), storage_row_words=list(storage),
                     version_row_words=list(version), geometry_header_words=list(struct.unpack("<8Q", geometry_raw[:64])))
        return value

    def snapshot(self, token, leaf, *, require_public=True):
        need(self.node(self.row(1, token)[6])[72] == 0, "the original retained snapshot is explicitly F32")
        return super().snapshot(token, leaf, require_public=require_public)


DERIVATION = dict(schema="heptatorch.common2671.retained-and-bool-owner-derivation.v1",
                  original_observer_sha256=sha(observer_raw), original_basis_sha256=sha(basis_raw),
                  original_profile_sha256=sha(profile_raw), relocated_profile_sha256=sha(profile_source.encode()),
                  derived_original_observer_sha256=sha(observer_source.encode()),
                  complete_profile_and_observer_inverses=True, original_common_decoder=scope["DERIVATION"],
                  original_F32_retained_clone_tensor_and_entire_population_functions_unchanged=True,
                  Bool_tensor_function_is_complete_original_noAD_decoder=True,
                  all84_descriptor_words_and_all_table_rows_checked=True,
                  shared_population_counts_every_actual_graph_root_gradient_storage_version_and_geometry_edge=True,
                  raw_Owner_bytes_modified=False, fields_projected=False,
                  dtype_scope=["F32 retained views/direct-leaf clones/gradients", "independent high-rank Bool outputs"],
                  F64_autograd_qualification=False, previous_numerical_qualification_transferred=False)
