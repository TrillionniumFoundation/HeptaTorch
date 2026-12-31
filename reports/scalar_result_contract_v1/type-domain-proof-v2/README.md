# Complete encoded Scalar type-domain source proof

The actual v2 checker completed in 3.7254436920047738 seconds. It executed 864 closed-interval proofs: 18 disjoint regions under every one of the 48 native default states. The boxes partition all three u64 words (kind, low, high), exactly 2^192 inputs per default. Pairwise disjointness, containment and exact integer volume are checked without enumerating payload samples.

Nine legal regions represent eight Scalar tags with both UInt64-constructor branches. Nine other regions cover every invalid kind, every nonzero high word for non-complex types, and every noncanonical concrete Bool value. Arbitrary floating bits and symbolic tokens remain whole intervals; Complex retains both full u64 words.

The conservative interpreter executes the complete original purescalar_type_v1 and purescalar_complex_default_v1 bodies using the unchanged full HIA parser. Comparisons preserve every possible Boolean result, Boolean operations use Cartesian possibilities, and uncertain selects take the union interval. Ambiguous branches and non-singleton results refuse proof. All 11 blocks of this entire two-function closure were reached. Three negative controls reject missing regions, overlap and merging UInt64 branches.

The unchanged concrete VM executes the full original 16-function closure for every one of the 7,398 fixed C10 rows. Every 48 x 9 x 9 normalized class combination and all 3,510 boundary witnesses are retained. All 5,628 results and 1,770 complete exceptions match. Error counts remain 258=140, 259=140, 260=1,298, 261=96 and 262=96. This replay executes 1,752,873 HIA instructions, without promotion memory events, native execution or Torch execution.

The complete proof is 9,736,418 decoded bytes / SHA256 549997a79734b125c8d05f0fceee82e719100bde5e1dcce0354b059eaacf8e1c, losslessly held in a 169,820-byte gzip. It includes every abstract trace, every concrete reference join, all exact region volumes, all negative outcomes, both whole HIA function bodies and 15 full upstream function bodies from six pinned source files.

The target inventory commit 31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457 and oracle wheel commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e remain distinct. The existing full source relation and complete reference archive remain the authority for their relationship.

## Exact scope

This proves the entire encoded HIA classifier domain and joins the complete existing C10 observations. It does not qualify the full C++ frontend, wire decoder, live Owner state machine or entire declaration. Their composition, and the exact 1,500-second child / 1,800-second outer / 4 GiB runtime stage, remain separate. The production registry, R53 default, current110 ScalarType pair and 2,590 / 688 / 17 denominators are unchanged.

The v1 launch failed before reading inputs after an executor reset removed temporary paths. The v2 input carrier reads the exact original 97-member reference ZIP directly from persistent storage, checks all CRC/EOF and both full cases/observations pins. The complete source inverse retains the initial failure and shows that interval algorithms, partitions, negative controls and source/error joins did not change. Independent peer review was requested; the other source agent remains on root's higher-priority original SOURCE-memory task, so that peer review is not claimed complete.
