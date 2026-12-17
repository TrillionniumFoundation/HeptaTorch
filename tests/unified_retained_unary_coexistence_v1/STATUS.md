# Actual common2671 coexistence attempt

The fresh, pinned actual Torch capture completed all eight cases and all forty
`logical_not` calls, including the retained-gradient and backward observations.
Its full input population and collector remain unchanged.

The first native attempt **failed** on `rank6-transposed-view:construct`.
The runtime returned transaction status 7 where the successful Torch recipe
requires construction. The first two rank5 cases completed; the remaining
six cases are not qualified. The outer process exited 1 with complete captured
streams and no resource-guard violation. This is not a resource timeout.

The exact failing image is source
`86b3f0c46811e6d310c669276334eb8c5b7090202ab9bef7e44a59cadb46fdc8`,
ELF `94f77adff46fb74192f3754e0195b6f0bdb68d50be1e8ad8a7fc6589b414eeb8`.
The complete actual attempt report, request/response streams, partial case
records, source capture and every Owner object remain preserved. Their
identities are recorded in `evidence/attempt-v1.json`.

The original eight-case gate, source freeze and expected success are retained.
A successor must resolve the constructor/protocol or implementation defect
and rerun all eight cases, followed by the complete independent physical
replay. The partial first two cases do not supply successor qualification.
The gate currently remains open.
