# MSE leading-axis rank correction: complete original public192 PASS

The rank-corrected HIA image completed the unchanged original 192-case public observer and its fixed-reference replay. Native job `1a28ba32fd7-774e-6947` and pure job `1a28bb3c678-774e-69a2` both exited zero with complete durable stdout and empty stderr.

| Observed population | Actual result |
| --- | --- |
| Cases / backward cycles | 192 / 288 |
| Snapshots / public fields | 1,680 / 20,160 |
| Protocol frames | 6,624, with complete original replay |
| Floating-point words | 6,146 exact; 0 tolerated |
| Differences | 0 |

The source is 11,677,464 bytes, SHA256 `5b59a4533856cb19be23f712406b87d8c45028aec45e3ae0cf0962bd15ca36ae`. The native image is 13,201,408 bytes, SHA256 `a2141e495b2f597e30d77a7fb70045fae51114ffa8a92926d7622ef7973b2796`. The unchanged reference is 1,114,498 bytes, SHA256 `ca4cdf54838a44e8717e51ab585a886443f119dad526eb9ed3385256d60f7819`. Its complete historical reference job ID has not been independently recovered and is not invented here.

The HIA direct-gradient shortcut now requires equal parent and incoming ranks in addition to the original element-count and non-overlap conditions. Removing a leading singleton axis therefore follows the original reduction path. This resolves the six signed-zero differences retained in the [previous full failure report](../../../mse_native_node3619_public192_v1/evidence/complete-strict-six-report-v1/strict-report.json). All other 3,618 standalone function bodies remain unchanged.

The original comparer still requires exact metadata, zero, infinity and NaN bits. Its finite-value policy remains absolute tolerance 1e-6 and relative tolerance 1e-5; this execution used zero tolerated comparisons because every observed float word matched exactly. Whole-file inverses restore the entire 14,817-byte original comparer and 5,290-byte original controller. Original inner and outer timeouts remain 1,800 and 2,100 seconds.

`original/native-report.json` and `original/strict-report.json` are the complete original files, transferred under one version per file and checked for chunk SHA256, whole SHA256 and EOF. The root independently checked all 192 native rows, their terminal streams, counts, image identities and the complete strict join. The original comparer read 1,407 inputs; its full raw traffic files remain at their recorded H locations and are not all duplicated by this report package.

This PASS qualifies the original public192 population on this exact standalone image. The same-parent63 supplement, a fresh common3692 image and its own regressions, original fourteen-field Owner/lifetime and full35 gates remain separate. Full PyTorch API and system completion remains HOLD.
