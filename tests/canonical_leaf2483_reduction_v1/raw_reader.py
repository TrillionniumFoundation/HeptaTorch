"""Independent complete wire replay for 60016; no native or HIA execution."""
import copy
import importlib.util
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent


def module(name):
    spec = importlib.util.spec_from_file_location("reduction_wire_" + name, HERE / (name + ".py"))
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


wire, inputs, arithmetic = (module(name) for name in ("wire", "cases", "arithmetic"))
need = wire.need
MASK = (1 << 64) - 1


def parsed(raw, command, count):
    code, version, action, handle, dtype, dimensions, offset, keep = command
    if code != 60016 or version != 1 or action not in (1, 2, 3, 4):
        raise arithmetic.Refusal(7, "version/action")
    if dtype not in (0, 2, 7) or action in (3, 4) and dtype or keep not in (0, 1):
        raise arithmetic.Refusal(7, "dtype/keepdim")
    if dimensions != MASK and dimensions > 64:
        raise arithmetic.Refusal(2, "dimension count")
    if action == 2 and ((dimensions == MASK and keep) or dimensions not in (MASK, 1)):
        raise arithmetic.Refusal(7, "prod overload")
    if dimensions in (0, MASK):
        if offset:
            raise arithmetic.Refusal(7, "unused dimensions offset")
        dims = None if dimensions == MASK else []
    else:
        if offset % 8 or offset < 32 + 64 * count or offset > len(raw) or dimensions * 8 > len(raw) - offset:
            raise arithmetic.Refusal(7, "dimension payload extent")
        dims = list(struct.unpack_from("<" + "q" * dimensions, raw, offset))
    return dict(action=action, name=inputs.ACTIONS[action], dtype=dtype, dims=dims, keepdim=bool(keep))


def physical_recipe(desc):
    return dict(dtype=desc["dtype"], width=wire.WIDTH[desc["dtype"]], shape=desc["shape"],
                strides=desc["strides"], offset=desc["offset"], storage_elements=desc["storage_elements"],
                physical_hex=desc["physical"].hex())


def output_descriptor(expected):
    return dict(dtype={"torch.int64": 2, "torch.int32": 7}[expected["dtype"]],
                shape=expected["shape"], strides=expected["strides"], offset=0,
                storage_elements=expected["numel"], physical=bytes.fromhex(expected["physical_hex"]))


def old_status(command, live, previous):
    code, version, action = command[:3]
    if version != 1:
        return 7
    if code == 148:
        if action not in (1, 2, 3, 4) or any(command[4:]):
            return 7
    elif code == 151:
        if action not in (1, 2, 3, 4) or command[5] not in (0, 1) or any(command[6:]):
            return 7
    elif code == 152:
        if action not in (1, 3, 4) or command[6] not in (0, 1) or command[7]:
            return 7
    else:
        raise AssertionError("only unchanged old reduction entry points")
    handle = wire.resolve(command[3], previous)
    return 1 if handle not in live else 7 if live[handle]["dtype"] != 2 else None


class Reader(wire.Reader):
    def __init__(self, oracle, address_limit=None):
        super().__init__()
        self.oracle = oracle
        self.address_limit = address_limit
        self.refusals = 0

    def calculate(self, desc, request):
        need(desc["dtype"] == 7 and not desc.get("requires_grad", False), "Int32 noAD arithmetic input")
        row = physical_recipe(desc)
        expected = arithmetic.reduce(row, request)
        key = inputs.oracle_key(row, request)
        need(key in self.oracle and self.oracle[key] == expected,
             "every successful native reduction has actual pinned Torch bytes and independent arithmetic")
        return expected

    def failure_status(self, raw, commands):
        live, previous = copy.deepcopy(self.live), []
        for index, command in enumerate(commands):
            code = command[0]
            if code == 60016:
                try:
                    request = parsed(raw, command, len(commands))
                    handle = wire.resolve(command[3], previous)
                    if handle not in live:
                        return 1
                    desc = live[handle]
                    if desc["dtype"] != 7 or desc.get("requires_grad", False):
                        return 7
                    shape = arithmetic.plan(desc["shape"], request)
                    if self.address_limit is not None and shape["numel"] * shape["width"] > self.address_limit:
                        return 3
                    expected = self.calculate(desc, request)
                except arithmetic.Refusal as error:
                    return error.status
                temporary = -(index + 1)
                live[temporary] = output_descriptor(expected)
                previous.append(temporary)
            elif code in (148, 151, 152):
                status = old_status(command, live, previous)
                need(status is not None, "old-domain controls use an Int32 operand")
                return status
            elif code == 147 and command[2] in (1, 6):
                desc = wire.geometry(raw, command, len(commands), alias=command[2] == 6)
                if command[2] == 1:
                    desc["physical"] = wire.payload(raw, command[5], command[6], len(commands))
                else:
                    handle = wire.resolve(command[3], previous)
                    need(handle in live, "valid alias prefix before a later refusal")
                    desc["physical"] = live[handle]["physical"]
                temporary = -(index + 1)
                live[temporary] = desc
                previous.append(temporary)
            elif code == 147 and command[2] == 5:
                handle = wire.resolve(command[3], previous)
                need(handle in live, "valid release prefix before a later refusal")
                del live[handle]
                previous.append(1)
            elif code == 12:
                handle = wire.resolve(command[1], previous)
                need(handle in live and live[handle]["dtype"] == 0, "valid legacy mutation before rollback")
                previous.append(handle)
            else:
                raise AssertionError(("unrecognized failed-frame prefix", command))
        raise AssertionError("independent reader must identify a failing command")

    def success(self, raw, commands, results):
        need(len(commands) == len(results), "one result for every successful command")
        previous = []
        for command, result in zip(commands, results):
            code, value, data = result
            need(code == command[0], "complete opcode order")
            if code == 60016:
                request = parsed(raw, command, len(commands))
                handle = wire.resolve(command[3], previous)
                need(handle in self.live, "live reduction input")
                expected = self.calculate(self.live[handle], request)
                need(not data and value not in self.live and value >> 24 & 255 == 1,
                     "fresh native tensor result without response payload")
                self.live[value] = self.fresh(output_descriptor(expected))
                self.reductions += 1
            else:
                actual = list(command)
                if code == 147 and command[2] in (1, 6):
                    wire.geometry(raw, command, len(commands), alias=command[2] == 6)
                    if command[2] == 1:
                        wire.payload(raw, command[5], command[6], len(commands))
                if code == 147 and command[2] in (2, 3, 5, 6):
                    actual[3] = wire.resolve(command[3], previous)
                # The complete original Reader remains intact; the complete
                # frame payload bounds above precede per-command delegation.
                if code == 147 and command[2] == 2:
                    q = struct.unpack("<" + "Q" * (len(data) // 8), data)
                    need((value >> 24 & 255) == 1 and (q[6] >> 24 & 255) == 2
                         and (q[7] >> 24 & 255) == 3, "typed actual Tensor/Storage/Version handles")
                inherited_identity = None
                if code == 147 and command[2] == 6:
                    old = self.live[actual[3]]
                    inherited_identity = {key: old[key] for key in ("storage", "version") if key in old}
                super().success(raw, [tuple(actual)], [result])
                if inherited_identity is not None:
                    self.live[value].update(inherited_identity)
            previous.append(value)

    def transaction(self, request, response):
        commands = wire.request(request)
        status, results = wire.response(response)
        if status:
            need(self.failure_status(request, commands) == status, "independent refusal status and precedence")
            self.refusals += 1
        else:
            self.success(request, commands, results)
        return status, results


def physical(memory, token):
    """Decode every descriptor/Storage/geometry field without expanding a broadcast."""
    public = memory.row(1, token)
    index = public[6]
    node = memory.node(index)
    need(node[24] == token and node[25] != 0 and node[30] == node[38] == 1,
         "real live public descriptor ownership")
    rank, count, dtype = node[0], node[1], node[72]
    need(rank <= 64 and dtype in wire.WIDTH, "declared geometry and dtype")
    if rank <= 4:
        shape, strides = list(node[12:12 + rank]), list(node[16:16 + rank])
    else:
        need(node[12] == 5931051888428469041 and node[15:20] == (index, node[40], rank, 0, 0),
             "complete descriptor geometry union")
        length = 64 + 16 * rank
        need(node[14] == length, "exact complete geometry allocation")
        hold = memory.row(6, node[13])
        need(hold[3:] == (1, 4, index, node[40], length), "complete private geometry hold")
        geometry_storage, raw = memory.storage(hold[2])
        need(geometry_storage[3] == length and geometry_storage[5] == geometry_storage[6] == 1
             and geometry_storage[7] == 0, "owned unexpired geometry Storage")
        q = struct.unpack("<" + "Q" * (length // 8), raw)
        need(q[:8] == (5931051888428470065, 1, rank, index, node[40], count, length, 0),
             "complete geometry header and incarnation")
        shape, strides = list(q[8:8 + rank]), list(q[8 + rank:])
    import math
    need(math.prod(shape) == count, "independent full logical element count")
    storage, data = memory.storage(node[27])
    version = memory.row(3, node[28])
    width = wire.WIDTH[dtype]
    need(node[29] % width == 0 and len(data) % width == 0, "complete aligned physical Storage")
    need(node[3] == node[4] == node[5] == node[51] == node[83] == 0,
         "noAD object has no history, view or base edge")
    offset = node[29] // width
    if count:
        high = offset + sum((n - 1) * stride for n, stride in zip(shape, strides))
        need(0 <= offset <= high < len(data) // width, "entire broadcast address range inside Storage")
    return dict(dtype=dtype, shape=shape, strides=strides, offset=offset,
                storage_elements=len(data) // width, physical_hex=data.hex(), version=version[2],
                storage=node[27], version_handle=node[28], numel=count)
