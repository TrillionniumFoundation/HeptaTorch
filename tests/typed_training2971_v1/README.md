# Partial-backward tests on the integrated 2971 image

These are the unchanged standalone partial/atomic/control test bodies, with
only exact source/native identities and function count adapted to the new image.
The complete-file inverses were independently checked before publication.
Use the same CLI as tests/f64_partial_matmul_v1 with the actual native directory
from typed_training2971. The sibling original 44-case inputs and the 20 new
error/retry cases remain byte-identical. The full compressed results and source
identity records are in reports/typed_training2971_v1.
