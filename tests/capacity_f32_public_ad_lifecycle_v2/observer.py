"""Independent decoding of F32 graph Tensor/Storage/Version from full Owner bytes.

This module reads the actual arena; it does not interpret HIA or compute a VJP.
All 84 descriptor words are retained in each observation. Only the explicitly
checked relationships below are claimed, not a universal graph invariant audit.
"""
import hashlib
import importlib.util
import itertools
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / "tests/rankn_tensor/observer.py"
BASE_SHA = "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"
if hashlib.sha256(BASE.read_bytes()).hexdigest() != BASE_SHA:
    raise ValueError("exact unchanged independent Owner primitive decoder")
spec = importlib.util.spec_from_file_location("triangle_ad_owner_primitives", BASE)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
need = base.need


class Memory(base.Memory):
    def tensor(self, token, *, require_public=True, require_parent_tensor_row=True):
        public = self.row(1, token)
        index = public[6]
        node = self.node(index)
        need(type(require_public) is bool and type(require_parent_tensor_row) is bool,
             "explicit public/private access and parent Tensor-row lifetime domains")
        need(node[24] == token and node[30] == node[38] == 1,
             "real Tensor row owns its live graph descriptor")
        need(node[25] > 0 if require_public else node[25] == 0,
             "exact requested public permission or retained-private lifetime")
        rank, count, dtype = node[0], node[1], node[72]
        need(rank <= 4 and dtype == 0, "explicit low-rank F32 observer scope")
        shape, strides = list(node[12:12 + rank]), list(node[16:16 + rank])
        need(count == math.prod(shape) and node[29] % 4 == 0, "independent extent and aligned offset")
        storage, physical = self.storage(node[27])
        version = self.row(3, node[28])
        need(public[2] == node[27] and public[3] == node[28]
             and public[4] == node[29] and public[5] == len(physical) - node[29],
             "complete public row binds the exact underlying Storage, Version and geometry")
        need(node[2] == base.TAG + storage[2] + node[29], "data pointer addresses its real Storage extent")
        offset = node[29] // 4
        logical = bytearray()
        if count:
            for coordinate in itertools.product(*(range(size) for size in shape)):
                at = 4 * (offset + sum(i * step for i, step in zip(coordinate, strides)))
                need(0 <= at <= len(physical) - 4, "every logical address remains in full physical Storage")
                logical.extend(physical[at:at + 4])
        need(len(logical) == count * 4, "all logical element bytes decoded")
        need(node[4] in (0, 1) and node[51] in (0, 1), "literal requires-grad and view flags")
        if node[51]:
            parent = self.node(node[80])
            need(node[80] and node[81] == parent[40] and parent[30] == 1
                 and node[27:29] == parent[27:29], "view retains the live root Storage and Version")
        if node[5] == 60011:
            parent = self.node(node[6])
            need(node[4] == 1 and node[7] == 0 and node[9] == 1
                 and node[22] in (1, 2) and node[51] == 0,
                 "actual triangular graph code, enabled edge and immutable action")
            need(parent[38] == 1
                 and (parent[30] == 1 if require_parent_tensor_row else
                      parent[30] == 0 and parent[25] == 0)
                 and parent[0] == rank and parent[1] == count
                 and parent[72] == 0 and tuple(parent[12:12 + rank]) == tuple(shape),
                 "triangle edge points to the exact live matching F32 graph parent and declared row lifetime")
        return dict(dtype=0, rank=rank, shape=shape, strides=strides, offset=offset,
                    numel=count, width=4, storage_bytes=len(physical),
                    physical_hex=physical.hex(), logical_hex=logical.hex(), version=version[2],
                    identity=dict(tensor_handle=token, storage_handle=node[27],
                        version_handle=node[28], node=index, incarnation=node[40],
                        is_view=bool(node[51]), requires_grad=bool(node[4]),
                        is_leaf=not bool(node[4]) or node[5] == 0,
                        graph_code=node[5], parent_node=node[6], second_parent_node=node[7],
                        action=node[22], diagonal_bits=node[23],
                        root_node=node[80], root_incarnation=node[81]),
                    descriptor_words=list(node), public_row_words=list(public),
                    storage_row_words=list(storage), version_row_words=list(version))


def stable(value):
    """Public forward state unaffected by gradient buffers/refcounts/graph scratch."""
    keys = ("dtype", "rank", "shape", "strides", "offset", "numel", "width",
            "storage_bytes", "physical_hex", "logical_hex", "version", "identity")
    return {key: value[key] for key in keys}
