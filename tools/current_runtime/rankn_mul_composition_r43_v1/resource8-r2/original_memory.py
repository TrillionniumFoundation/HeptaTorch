class Memory:
    """Decode the complete 84-word Tensor and actual Storage/Version objects."""
    def __init__(self, raw):
        self.raw = raw
        require(len(raw) >= BASE + 144 and raw[64:72] == b'HTSINT02'
                and raw[BASE:BASE + 8] == b'HTOSIN02', 'actual current complete owner format')
        self.slots, self.pool = self.q(BASE + 16), self.q(BASE + 24)
        require(self.q(BASE + 8) == 2 and self.q(BASE + 48) == 1
                and 4 <= self.slots <= 65536 and self.slots & (self.slots - 1) == 0
                and 16 <= self.pool <= 1 << 30 and self.pool % 16 == 0,
                'current so_state_header and so_state_size constraints')
        self.start = BASE + 144 + 552 * self.slots
        require(self.start + self.pool == len(raw), 'actual complete owner extent')

    def q(self, offset):
        require(0 <= offset <= len(self.raw) - 8, 'owner word bounds')
        return struct.unpack_from('<Q', self.raw, offset)[0]

    def row(self, kind, token):
        slot = token & 0xffffff
        require(1 <= kind <= 8 and token >> 24 & 255 == kind and 0 < slot <= self.slots,
                'typed live handle extent')
        row = struct.unpack_from('<8Q', self.raw, BASE + 128 + ((kind - 1) * self.slots + slot - 1) * 64)
        require(row[0] == token >> 32 > 0 and row[1] == 1, 'typed live handle generation')
        return row

    def node(self, token):
        index = self.row(1, token)[6]
        require(0 < index < self.q(8), 'public_node descriptor index extent')
        address = self.q(4096 + (index >> 8) * 8)
        require(address >> 63 == 1, 'relative descriptor page address')
        at = self.start + (address & (MASK >> 1)) + (index & 255) * 672
        require(at <= len(self.raw) - 672, 'complete 84-word descriptor')
        values = struct.unpack_from('<84Q', self.raw, at)
        require(values[24] == token and values[25] == 1 and values[30] == 1 and values[38] > 0,
                'public Tensor descriptor bound to live owner handle')
        return values

    def live_counts(self):
        return [sum(self.q(BASE + 128 + ((kind - 1) * self.slots + slot) * 64 + 8)
                    for slot in range(self.slots)) for kind in range(1, 9)]
