# Independent integer oracle for the bounded general-rank map

The proposed native fallback uses a complete sorted address map for nonempty positive-stride typed leaves with rank at most64 and element count at most262144. This independent host model checks the mathematical map and its boundaries. It does not implement HIA heapsort, execute Torch, allocate a native Hold, or qualify any numerical operator or Owner rollback.

## Exact map

For shape `n`, let the complete coordinate set be the Cartesian product of `0 <= c[i] < n[i]`. The source relative element offset is `a(c) = sum(c[i] * source_stride[i])`. The output offset is separately `b(c) = sum(c[i] * output_stride[i])`. The table contains every pair `(a(c), b(c) + 1)`. The added1 reserves0 for holes and invalid queries; it must not substitute the input element's ordinal for the output offset.

Sorting by the first component detects injectivity exactly: two distinct coordinates share an address if and only if two equal first components occur, and any equal components are adjacent after sorting. With strictly increasing keys, lower-bound search returns the unique encoded output offset for a present key and0 for a missing key. A layout with holes may have a valid physical key greater than or equal to the element count; the physical bound is `available`, not `count`.

The output profiles exercised here are complete dense axis permutations. Their output offsets are a permutation of `0..count-1`. A native caller must independently establish its actual output geometry and bounds. The model does not assert that arbitrary output strides satisfy this property.

The complete header is eight little-endian64-bit words:

| Word | Meaning |
| --- | --- |
| 0 | Marker69 |
| 1 | Complete element count |
| 2 | Available physical element window |
| 3 | Maximum relative physical offset |
| 4 | Rank |
| 5 | Entry size16 bytes |
| 6 | Complete uniqueness flag1 |
| 7 | Reserved0 |

It is followed by `count` pairs of64-bit words. The total bound is `64 + 16 * 262144 = 4194368` bytes. With positive nonempty dimensions, the maximum physical relative offset is the full sum of `(size-1)*stride`. The model uses arbitrary-precision integers to reject an out-of-window span without arithmetic wraparound. The native implementation still has to prove its checked arithmetic and resource behavior.

## Actual model execution

The recorded host run checked60,147 geometries:689 injective layouts and59,458 colliding layouts, totaling4,419,162 logical points and324,032 decoded key/hole queries. It includes complete stride Cartesian products at ranks1–6, mixed dimensions, every padded rank1–64, singleton strides of0 or the largest signed64-bit integer, and the complete rank64/count262144 map. Ten explicit new-route boundary refusals and two wrong-map mutants are retained.

The six-axis witness has shape`(2,2,2,2,2,2)`, source strides`(2,3,4,8,16,32)`,64 distinct keys in a66-element window, holes at1 and64, and final key65. With reversed dense output order, key2 maps to encoded output offset2; the input logical ordinal would incorrectly produce33. Both the complete JSON table and its original little-endian binary are preserved with the actual report.

The final native acceptance must additionally check actual fixed-Torch results, complete source/build binding, all previous qualified populations on the same executable, and whole-Owner allocation/recovery effects. Temporary allocation followed by restoring a counter alone is not an Owner rollback proof.
