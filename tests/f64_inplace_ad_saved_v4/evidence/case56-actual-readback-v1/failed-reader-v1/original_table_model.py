"""Independent direct-F64-leaf contract: every descriptor word and all eight live tables."""
import hashlib
import struct
import binding

MASK = (1 << 64) - 1
BASE = 139264
PAGE_BYTES = 172032

def live_rows(memory, kind):
    result = {}
    for slot in range(memory.slots):
        row = struct.unpack_from("<8Q", memory.raw, BASE + 128 + ((kind-1)*memory.slots+slot)*64)
        binding.need(row[1] in (0,1), "complete live-table state domain")
        if row[1]:
            binding.need(row[0] > 0, "actual live generation")
            token = (row[0] << 32) | (kind << 24) | (slot+1)
            result[token] = row
    return result

def indexed(memory, index):
    binding.need(0 < index < memory.q(8), "whole private descriptor index")
    page = memory.q(4096 + (index >> 8)*8)
    binding.need(page >> 63 == 1, "relative descriptor page")
    at = memory.start + (page & (MASK >> 1)) + (index & 255)*672
    binding.need(at + 672 <= len(memory.raw), "whole84-word private descriptor extent")
    return struct.unpack_from("<84Q", memory.raw, at)

def page_rows(memory, expected):
    pages = (memory.q(8)+255)//256
    storages, buffers = set(), set()
    for page_index in range(pages):
        page = memory.q(4096+page_index*8)
        buffer = memory.q(6144+page_index*8)
        binding.need(page >> 63 == 1, "complete page table")
        row = memory.row(6, buffer)
        storage = row[2]
        sr = (storage >> 32,1,page & (MASK >> 1),PAGE_BYTES,PAGE_BYTES,1,1,0)
        br = (buffer >> 32,1,storage,1,0,0,0,0)
        binding.need(storage not in storages and buffer not in buffers, "distinct descriptor-page objects")
        if storage in expected[2]:
            binding.need(expected[2][storage] == sr, "original page Storage remains exact")
        if buffer in expected[6]:
            binding.need(expected[6][buffer] == br, "original page Buffer remains exact")
        expected[2][storage], expected[6][buffer] = sr, br
        storages.add(storage); buffers.add(buffer)
    return storages, buffers

def geometry(memory, node):
    storage = memory.row(2,node[27])
    version = memory.row(3,node[28])
    binding.need(node[0:2] == (1,2) and list(node[12:16]) == [2,0,0,0]
                 and list(node[16:20]) == [1,0,0,0] and node[29] == 0 and node[72] == 4,
                 "explicit rank1[2] direct F64 factory scope")
    binding.need(storage[3:5] == (16,16), "whole independent16-byte Storage")
    start = memory.start + storage[2]
    binding.need(0 <= start <= len(memory.raw)-16, "whole actual F64 storage extent")
    raw = memory.raw[start:start+16]
    return dict(dtype="torch.float64",width=8,shape=[2],strides=[1],offset=0,
                numel=2,storage_bytes=16,physical_hex=raw.hex(),logical_hex=raw.hex(),
                version=version[2],is_view=False)

def check_reference_value(observation):
    binding.need(observation is not None and set(observation) == {"snapshot","identity"}, "entire actual Torch value")
    s, i = observation["snapshot"], observation["identity"]
    binding.need(s["dtype"] == "torch.float64" and s["width"] == 8
                 and s["shape"] == [2] and s["strides"] == [1] and s["offset"] == 0
                 and s["numel"] == 2 and s["storage_bytes"] == 16 and not s["is_view"]
                 and s["logical_hex"] == s["physical_hex"] and len(bytes.fromhex(s["physical_hex"])) == 16,
                 "complete actual dense F64 value and geometry")
    binding.need(i["device"] == "cpu" and i["layout"] == "torch.strided"
                 and not i["is_view"] and not i["is_conj"] and not i["is_neg"]
                 and i["grad_fn"] is None and i["is_leaf"] and not i["retains_grad"]
                 and i["version"] == s["version"], "actual direct leaf/gradient metadata scope")

class Model:
    def __init__(self, raw, Memory):
        self.Memory = Memory
        memory = Memory(raw)
        self.support = {kind:live_rows(memory,kind) for kind in range(1,9)}
        binding.need(not self.support[1] and not self.support[3] and not self.support[4]
                     and not self.support[5] and not self.support[8] and len(self.support[7]) == 1,
                     "single generator and no prior Tensor/Version/Saved/Module/Optimizer")
        self.known = {}
        self.bindings = {}
        self.observations = []

    def register(self, raw, name, expected, *, token=None, index=None):
        binding.need(name not in self.known, "new independently modeled TensorImpl")
        check_reference_value(expected)
        memory = self.Memory(raw)
        if token is not None:
            index = memory.row(1,token)[6]
        binding.need(index is not None, "explicit real public or private object identity")
        node = indexed(memory,index)
        binding.need(node[40] > 0 and node[38] == 1, "actual live complete descriptor incarnation")
        binding.need(all(index != old["index"] and node[40] != old["incarnation"]
                         and node[27] != old["storage"] and node[28] != old["version"]
                         for old in self.known.values()), "fresh Tensor/Storage/Version and incarnation identities")
        binding.need(node[25] == int(token is not None) and node[24] > 0
                     and node[24] >> 24 & 255 == 1
                     and (token is None or node[24] == token),
                     "complete retained Tensor row and explicit public visibility")
        retained = memory.row(1,node[24])
        binding.need(retained[6] == index, "private or public Tensor row binds the exact descriptor")
        binding.need(geometry(memory,node) == expected["snapshot"], "whole actual reference bytes before public refresh")
        storage = memory.row(2,node[27])
        self.known[name] = dict(index=index,incarnation=node[40],storage=node[27],version=node[28],
            storage_offset=storage[2],token=node[24],public=token is not None,
            expected=expected)
        return self.known[name]

    def update(self, name, expected):
        check_reference_value(expected)
        old = self.known[name]["expected"]
        for field in ("tensor_impl","storage_impl","tensor_data_ptr","storage_data_ptr"):
            binding.need(expected["identity"][field] == old["identity"][field],
                         "actual existing Torch object retains " + field)
        self.known[name]["expected"] = expected

    def bind_gradient(self, leaf, gradient):
        binding.need(leaf in self.known and (gradient is None or gradient in self.known),
                     "modeled complete current gradient relation")
        self.bindings[leaf] = gradient

    def hide(self, name):
        binding.need(self.known[name]["public"], "one live public capability before hide")
        self.known[name]["public"] = False

    def publish(self, name, token):
        item = self.known[name]
        binding.need(not item["public"] and token != 0 and token != item["token"],
                     "a fresh public capability for the same private TensorImpl")
        item["public"], item["token"] = True, token

    def drop(self, name):
        self.hide(name)
        if name in self.bindings:
            self.bindings[name] = None

    def observe(self, n, label):
        # Full raw-state model runs before command53 or metadata can refresh state.
        raw = n.s.owner()["bytes"]
        memory = self.Memory(raw)
        incoming = {name:0 for name in self.known}
        for leaf, gradient in self.bindings.items():
            if gradient is not None:
                binding.need(self.known[leaf]["public"], "live direct leaf owns each gradient relation")
                incoming[gradient] += 1
        active = {name:item for name,item in self.known.items() if item["public"] or incoming[name]}
        expected = {kind:dict(rows) for kind,rows in self.support.items()}
        page_storages, page_buffers = page_rows(memory,expected)
        descriptors = {}
        for name,item in self.known.items():
            node = indexed(memory,item["index"])
            if name not in active:
                binding.need(node[38] == 0, "released complete descriptor is inactive: " + name)
                binding.need(item["storage"] not in live_rows(memory,2) and item["version"] not in live_rows(memory,3),
                             "released independent Storage/Version reclaimed: " + name)
                continue
            value = item["expected"]
            binding.need(item["storage"] not in page_storages, "Tensor data cannot alias descriptor pages")
            binding.need(geometry(memory,node) == value["snapshot"], "every actual raw F64 element/version: " + name)
            words = [0]*84
            words[0:3] = [1,2,(1<<63)+item["storage_offset"]]
            words[4] = int(value["identity"]["requires_grad"])
            words[8] = item["index"]
            words[12] = 2; words[16] = 1
            words[24:31] = [item["token"],int(item["public"]),incoming[name],
                           item["storage"],item["version"],0,1]
            words[38] = 1; words[40] = item["incarnation"]; words[50] = incoming[name]; words[72] = 4
            gradient = self.bindings.get(name)
            if gradient is not None:
                target = self.known[gradient]
                words[45],words[48],words[49] = 1,target["index"],target["incarnation"]
            n.check("all84 independently derived F64 leaf/gradient words: "+label+"/"+name,list(node),words)
            expected[2][item["storage"]] = (item["storage"]>>32,1,item["storage_offset"],16,16,1,1,0)
            expected[3][item["version"]] = (item["version"]>>32,1,value["snapshot"]["version"],1,0,0,0,0)
            # Private gradient holds preserve a real Tensor row. Publication
            # replaces its capability generation; no row is omitted or projected.
            token=item["token"]
            expected[1][token]=(token>>32,1,item["storage"],item["version"],0,16,item["index"],0)
            descriptors[name] = words
        for kind in range(1,9):
            n.check("entire live inventory of table%d: "%kind+label,live_rows(memory,kind),expected[kind])
        n.check("complete native audit after raw contract: "+label,n.one(53)["value"],1)
        record=dict(label=label,owner_sha256=hashlib.sha256(raw).hexdigest(),
                    descriptors=descriptors,complete_live_rows={str(k):{str(t):list(v) for t,v in rows.items()}
                                                              for k,rows in expected.items()})
        self.observations.append(record)
        return record

    def finish(self, n):
        raw=n.s.owner()["bytes"];memory=self.Memory(raw)
        expected={kind:{} for kind in range(1,9)}
        page_rows(memory,expected)
        for kind in range(1,9):
            n.check("only exact descriptor pages remain in table%d"%kind,live_rows(memory,kind),expected[kind])
        for name,item in self.known.items():
            n.check("every declared TensorImpl released: "+name,indexed(memory,item["index"])[38],0)
        return dict(all_eight_tables_and_all84_words_checked=True,
                    no_saved_graph_view_or_nonleaf_state_projected=True,
                    all_Tensor_Storage_Version_Generator_objects_reclaimed=True,
                    remaining_descriptor_pages=len(expected[6]),observations=self.observations)

