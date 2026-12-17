"""New two-case op17 model: all84 descriptor words and all8 live Owner tables."""
import hashlib
import types
import binding

ORIGINAL = binding.ROOT / "tests/common2699_f64_factory_successor_v1/model.py"
ORIGINAL_SHA = "d79fd3fe4fea78da37b314f3176a24ae3616f355f503f7c39e8c42bbc6dd076f"
raw = ORIGINAL.read_bytes()
binding.need(binding.sha(raw) == ORIGINAL_SHA, "complete original independent F64 Owner decoder")
before, after = "\nimport binding\n", "\nbinding = _CURRENT_BINDING\n"
text = raw.decode()
binding.need(text.count(before) == 1 and after not in text, "only original model import binding")
derived = text.replace(before, after, 1)
binding.need(derived.replace(after, before, 1).encode() == raw, "entire original model retained")
old = types.ModuleType("f64_clone_original_complete_model")
old.__dict__.update(__file__=str(ORIGINAL), _CURRENT_BINDING=binding)
exec(compile(derived, str(ORIGINAL) + ":clone-model-import-only", "exec", dont_inherit=True, optimize=0), old.__dict__)
binding.need(ORIGINAL.read_bytes() == raw, "original full model unchanged after import")
indexed, live_rows, page_rows = old.indexed, old.live_rows, old.page_rows
DERIVATION = dict(original_sha256=ORIGINAL_SHA, complete_original_file_inverse=True,
                 original_helper_functions_byte_identical=True,
                 new_op17_model_not_claimed_to_be_original_leaf_only_model=True)


def geometry(memory, node):
    storage, version = memory.row(2, node[27]), memory.row(3, node[28])
    rank, count = node[:2]
    binding.need(rank in (0,1) and node[72] == 4 and node[29] == 0,
                 "bounded scalar or vector F64 smoke geometry")
    shape, strides = list(node[12:12+rank]), list(node[16:16+rank])
    binding.need((shape,strides,count) in (([],[],1),([2],[1],2)), "complete two-case shape census")
    binding.need(list(node[12+rank:16]) == [0]*(4-rank)
                 and list(node[16+rank:20]) == [0]*(4-rank), "all unused inline geometry words")
    binding.need(storage[3] == count*8 and storage[4] == (count*8+15)&~15,
                 "logical data bytes and separately aligned allocator capacity")
    at = memory.start + storage[2]
    binding.need(0 <= at <= len(memory.raw)-storage[4], "whole data and allocator extent")
    data = memory.raw[at:at+storage[3]]
    return dict(dtype="torch.float64", width=8, shape=shape, strides=strides, offset=0,
                numel=count, storage_bytes=len(data), physical_hex=data.hex(), logical_hex=data.hex(),
                version=version[2], is_view=False)


def reference_value(value):
    binding.need(value is not None and set(value) == {"snapshot","identity"}, "whole actual reference value")
    s, i = value["snapshot"], value["identity"]
    binding.need((s["shape"],s["strides"],s["numel"]) in (([],[],1),([2],[1],2))
                 and s["dtype"] == "torch.float64" and s["width"] == 8 and s["offset"] == 0
                 and s["storage_bytes"] == s["numel"]*8 and not s["is_view"]
                 and s["logical_hex"] == s["physical_hex"]
                 and len(bytes.fromhex(s["physical_hex"])) == s["storage_bytes"], "every literal Torch storage byte")
    binding.need(i["device"] == "cpu" and i["layout"] == "torch.strided"
                 and not i["is_view"] and not i["is_conj"] and not i["is_neg"]
                 and i["version"] == s["version"], "complete actual public metadata domain")
    if i["grad_fn"] is None:
        binding.need(i["is_leaf"] and not i["retains_grad"], "actual independent leaf or gradient")
    else:
        binding.need(i["grad_fn"] == "CloneBackward0" and not i["is_leaf"] and i["requires_grad"],
                     "actual CloneBackward graph, never a detached copy")


class Model:
    def __init__(self, raw, Memory):
        self.Memory = Memory
        m = Memory(raw)
        self.support = {kind:live_rows(m,kind) for kind in range(1,9)}
        binding.need(all(not self.support[k] for k in (1,3,4,5,8)) and len(self.support[7]) == 1,
                     "only one generator and descriptor support before test tensors")
        self.known, self.bindings, self.edges, self.observations = {}, {}, {}, []

    def register(self, raw, name, expected, *, token=None, index=None, parent=None):
        reference_value(expected)
        binding.need(name not in self.known and (parent is None or parent in self.known), "new explicit modeled object")
        m = self.Memory(raw)
        index = m.row(1,token)[6] if token is not None else index
        binding.need(index is not None, "real public or private object index")
        node = indexed(m,index)
        binding.need(node[38] == 1 and node[40] > 0 and node[30] == 1, "whole live owned descriptor")
        binding.need(all(index != v["index"] and node[40] != v["incarnation"]
                     and node[27] != v["storage"] and node[28] != v["version"] for v in self.known.values()),
                     "independent real Tensor, Storage, Version and descriptor incarnation")
        binding.need(node[25] == int(token is not None) and node[24] > 0
                     and (token is None or token == node[24])
                     and m.row(1,node[24])[6] == index, "actual retained Tensor row and public visibility")
        binding.need(geometry(m,node) == expected["snapshot"], "whole actual gradient bits and Version before any public refresh")
        self.known[name] = dict(index=index, incarnation=node[40], storage=node[27], version=node[28],
            storage_offset=m.row(2,node[27])[2], token=node[24], public=token is not None,
            expected=expected)
        if parent is not None:
            binding.need(expected["identity"]["grad_fn"] == "CloneBackward0", "declared identity graph edge")
            self.edges[name] = parent
        else:
            binding.need(expected["identity"]["grad_fn"] is None, "all other modeled tensors have no graph")

    def bind(self, owner, gradient):
        binding.need(owner in self.known and (gradient is None or gradient in self.known), "complete private gradient relation")
        self.bindings[owner] = gradient

    def update(self, name, expected):
        reference_value(expected)
        prior = self.known[name]["expected"]
        for field in ("tensor_impl","storage_impl","tensor_data_ptr","storage_data_ptr"):
            binding.need(prior["identity"][field] == expected["identity"][field], "actual accumulated gradient identity " + field)
        self.known[name]["expected"] = expected

    def publish(self, name, token):
        item = self.known[name]
        binding.need(not item["public"] and token != item["token"] and token != 0, "fresh public gradient capability")
        item["public"], item["token"] = True, token

    def drop(self, name):
        binding.need(self.known[name]["public"], "one actual public release")
        self.known[name]["public"] = False

    def observe(self, n, label):
        raw = n.s.owner()["bytes"]; m = self.Memory(raw)
        active = {name for name,item in self.known.items() if item["public"]}
        while True:
            after = active | {parent for child,parent in self.edges.items() if child in active}
            after |= {gradient for owner,gradient in self.bindings.items() if owner in active and gradient is not None}
            if after == active: break
            active = after
        graph = {name:0 for name in self.known}; gradients = dict(graph)
        for child,parent in self.edges.items():
            if child in active: graph[parent] += 1
        for owner,gradient in self.bindings.items():
            if owner in active and gradient is not None: gradients[gradient] += 1
        expected = {kind:dict(rows) for kind,rows in self.support.items()}
        page_storages,unused = page_rows(m,expected)
        descriptors = {}
        for name,item in self.known.items():
            node = indexed(m,item["index"])
            if name not in active:
                n.check("whole inactive descriptor: "+name,node[38],0)
                binding.need(item["storage"] not in live_rows(m,2) and item["version"] not in live_rows(m,3),
                             "released Storage and Version are absent")
                continue
            value = item["expected"]; s,i = value["snapshot"],value["identity"]; rank=len(s["shape"])
            n.check("all actual raw bytes and Version: "+name,geometry(m,node),s)
            binding.need(item["storage"] not in page_storages, "independent Tensor data and descriptor pages")
            words=[0]*84
            words[0:3]=[rank,s["numel"],(1<<63)+item["storage_offset"]]
            words[4]=int(i["requires_grad"]);words[8]=item["index"]
            words[11]=graph[name] if name not in self.edges and i["requires_grad"] else 0
            words[12:16]=s["shape"]+[0]*(4-rank);words[16:20]=s["strides"]+[0]*(4-rank)
            words[24:31]=[item["token"],int(item["public"]),graph[name]+gradients[name],
                          item["storage"],item["version"],0,1]
            words[38]=1;words[40]=item["incarnation"];words[50]=gradients[name];words[72]=4
            if name in self.edges:
                words[5],words[6],words[9]=17,self.known[self.edges[name]]["index"],1
            gradient=self.bindings.get(name)
            if gradient is not None:
                target=self.known[gradient];words[45],words[48],words[49]=1,target["index"],target["incarnation"]
            n.check("all84 op17/leaf/gradient descriptor words: "+label+"/"+name,list(node),words)
            size=s["storage_bytes"];capacity=(size+15)&~15;token=item["token"]
            expected[2][item["storage"]]=(item["storage"]>>32,1,item["storage_offset"],size,capacity,1,1,0)
            expected[3][item["version"]]=(item["version"]>>32,1,s["version"],1,0,0,0,0)
            expected[1][token]=(token>>32,1,item["storage"],item["version"],0,size,item["index"],int(i["retains_grad"]))
            descriptors[name]=words
        for kind in range(1,9):
            n.check("all live table%d rows: "%kind+label,live_rows(m,kind),expected[kind])
        n.check("complete native audit after independent full raw model: "+label,n.one(53)["value"],1)
        result=dict(label=label,owner_sha256=hashlib.sha256(raw).hexdigest(),descriptors=descriptors,
                    live_rows={str(k):{str(t):list(row) for t,row in rows.items()} for k,rows in expected.items()})
        self.observations.append(result)
        return result

    def finish(self,n):
        m=self.Memory(n.s.owner()["bytes"]);expected={k:{} for k in range(1,9)};page_rows(m,expected)
        for kind in range(1,9): n.check("only exact descriptor pages remain",live_rows(m,kind),expected[kind])
        for item in self.known.values():n.check("all declared descriptors inactive",indexed(m,item["index"])[38],0)
        return dict(all84_words_and_all8_live_tables_checked=True,
                    actual_op17_and_gradient_references_checked=True,
                    complete_objects_reclaimed=True,observations=self.observations)
