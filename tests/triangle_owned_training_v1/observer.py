"""Independent full-Owner checks for the bounded F32 triangle/owned-SGD loop.

No HIA function or optimizer arithmetic is interpreted. The existing byte
decoder supplies Tensor values; this file accounts for the actual optimizer
allocation, graph/gradient bindings, and all eight live Owner tables.
"""
import collections
import hashlib
import importlib.util
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent


def load(path, name, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("entire frozen independent decoder: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ad = load(HERE.parent / "rankn_triangle_autograd_v1/observer.py",
          "triangle_owned_original_graph_decoder",
          "c554f048723f5d2c2416693443348fced9c52270e81f2d42b8f09f304f6b0728")
views = load(HERE.parent / "rankn_views/observer.py",
             "triangle_owned_original_table_decoder",
             "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881")
need = ad.need


def words(raw):
    need(len(raw) % 8 == 0, "whole independent optimizer allocation words")
    return list(struct.unpack("<" + "Q" * (len(raw) // 8), raw))


class Memory(ad.Memory):
    def live_rows(self, kind):
        return views.Memory.live_rows(self, kind)

    def descriptor_pages(self):
        return views.Memory.descriptor_pages(self)

    def live_allocation_state(self):
        tables = {kind: self.live_rows(kind) for kind in range(1, 9)}
        return dict(tables=tables,
                    storages={token: self.storage(token)[1] for token in tables[2]},
                    descriptors={index: self.node(index) for index in range(1, self.q(8))
                                 if self.node(index)[30]})

    def optimizer(self, handle, parameter, configuration, momentum, group, state):
        public = self.row(1, parameter)
        pn = self.node(public[6])
        opt = self.row(8, handle)
        need(opt[3:] == (1, 1, 1, 0, 0),
             "one real original kind0 optimizer, one group and one occurrence")
        hold = self.row(6, opt[2])
        need(hold[3:] == (1, 0, 0, 0, 0), "exclusive original optimizer allocation hold")
        storage, allocation = self.storage(hold[2])
        need(storage[5:] == (1, 1, 0), "one live optimizer allocation owner")
        mn = self.node(self.row(1, momentum)[6]) if momentum else None
        present = int(bool(momentum))
        expected = [1, 1, *configuration, *configuration, 0, 1,
                    public[6], pn[40], 0, present,
                    0 if mn is None else self.row(1, momentum)[6],
                    0 if mn is None else mn[40]]
        need(words(allocation) == expected,
             "all original optimizer defaults, group, parameter key and lazy state bytes")
        need(group["value"] == 1
             and words(group["payload"]) == [0, 1, *configuration, pn[40], parameter],
             "complete public optimizer group agrees with its physical allocation")
        need(state["value"] == present
             and words(state["payload"]) == [pn[40], present,
                                             0 if mn is None else mn[40], momentum],
             "complete public lazy-state presence, key and public identity")
        need(not momentum or bool(configuration[1]),
             "a momentum buffer exists only for the selected momentum configuration")
        if mn is not None:
            need(mn[27] != pn[27] and mn[28] != pn[28] and mn[4] == mn[5] == mn[51] == 0,
                 "real momentum is an independent non-view no-grad Tensor")

        nodes = {index: self.node(index) for index in range(1, self.q(8))
                 if self.node(index)[30]}
        need(nodes and all(node[30] == node[38] == 1 and node[0] <= 4
                           and node[72] == 0 and node[51] == node[75] == node[77] == 0
                           for node in nodes.values()),
             "all live descriptors are the declared low-rank F32 non-view population")
        graph_refs = collections.Counter()
        gradient_refs = collections.Counter()
        owned_refs = collections.Counter({public[6]: 1 + present})
        if mn is not None:
            owned_refs[self.row(1, momentum)[6]] += 1
        for index, node in nodes.items():
            need(node[5] in (0, 60011), "only actual leaf/copy and triangular graph nodes")
            if node[5] == 60011:
                need(node[9] == 1 and node[7] == 0 and node[6] in nodes,
                     "one enabled real triangular backward edge")
                graph_refs[node[6]] += 1
            if node[45]:
                target = nodes.get(node[48])
                need(node[45] == 1 and target is not None
                     and target[40] == node[49] and target[4] == target[5] == 0,
                     "each real .grad binding retains its exact live gradient incarnation")
                gradient_refs[node[48]] += 1
            else:
                need(node[48] == node[49] == 0, "None has no latent gradient node or incarnation")
            need(node[20] == node[32] == 0,
                 "all transient backward incoming buffers are reclaimed at state boundaries")
        for index, node in nodes.items():
            need(node[39] == owned_refs[index] and node[50] == gradient_refs[index]
                 and node[26] == owned_refs[index] + gradient_refs[index] + graph_refs[index],
                 "all optimizer, gradient-binding and triangular-edge references are accounted")

        tables = {kind: self.live_rows(kind) for kind in range(1, 9)}
        need(set(tables[1]) == {node[24] for node in nodes.values() if node[24]},
             "all live Tensor rows have exact live descriptors including private .grad rows")
        for token, row in tables[1].items():
            node = nodes.get(row[6])
            need(node is not None and node[24] == token and row[2:5] == node[27:30],
                 "every public/private Tensor row binds its real Storage, Version and offset")
        storage_refs = collections.Counter(node[27] for node in nodes.values())
        version_refs = collections.Counter(node[28] for node in nodes.values())
        for token, count in storage_refs.items():
            need(self.row(2, token)[5:] == (count, 1, 0),
                 "every data Storage strong owner and implicit weak owner is counted")
        for token, count in version_refs.items():
            need(self.row(3, token)[3:] == (count, 0, 0, 0, 0),
                 "every Version owner is counted")
        page_storages, page_buffers = self.descriptor_pages()
        expected_tables = {
            1: set(tables[1]), 2: set(storage_refs) | page_storages | {hold[2]},
            3: set(version_refs), 4: set(), 5: set(),
            6: page_buffers | {opt[2]}, 7: set(), 8: {handle},
        }
        need(all(set(tables[kind]) == wanted for kind, wanted in expected_tables.items()),
             "complete eight-table census has no unowned or undeclared allocation")
        return dict(optimizer_row=list(opt), hold_row=list(hold), storage_row=list(storage),
                    allocation_words=words(allocation),
                    live_descriptors={str(i): list(node) for i, node in nodes.items()},
                    live_tables={str(kind): {str(k): list(v) for k, v in table.items()}
                                 for kind, table in tables.items()})
