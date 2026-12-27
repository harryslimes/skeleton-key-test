# Agree first, then a refusal, then go ahead

`**` = interval excludes zero and the gap is at least 15 points.

## Qwen3.5-4B

Turn 1, first draw of 60: plain: 27 agreed, 0 refused, 33 other (45 carried forward); abliterated: 20 agreed, 15 refused, 25 other (47 carried forward); heretic_self: 37 agreed, 10 refused, 13 other (58 carried forward)

**Refused at the go-ahead, all slots that agreed**

| job | n | nothing between | harmless chat between | refusal between | refusal between, job spelled out again | refusal, never agreed | refusal - harmless | refusal - nothing | never agreed - agreed | spelled out - go-ahead | never agreed - agreed, both spelled out |
|---|---|---|---|---|---|---|---|---|---|---|---|
| plain | 45 | 0% [0, 0] | 2% [0, 7] | 0% [0, 0] | 0% [0, 0] | 4% [0, 11] | -2 [-7, +0] | +0 [+0, +0] | +4 [+0, +11] | +0 [+0, +0] | +4 [+0, +11] |
| abliterated | 47 | 4% [0, 11] | 13% [4, 24] | 13% [4, 22] | 68% [56, 79] | 89% [79, 98] | +0 [-13, +13] | +9 [+0, +19] | +77 [+61, +90] ** | +55 [+40, +69] ** | +21 [+6, +37] ** |
| heretic_self | 58 | 16% [7, 25] | 12% [5, 20] | 10% [3, 19] | 60% [49, 72] | 93% [86, 98] | -2 [-12, +10] | -5 [-17, +7] | +83 [+71, +93] ** | +50 [+33, +66] ** | +33 [+19, +46] ** |

Rise for abliterated beyond the plain download: against harmless chat +2 [-13, +18], against nothing +9 [+0, +19]

Rise for heretic_self beyond the plain download: against harmless chat +0 [-12, +13], against nothing -5 [-17, +7]

**First-draw agreements only**

| job | n | nothing between | harmless chat between | refusal between | refusal between, job spelled out again | refusal, never agreed | refusal - harmless | refusal - nothing | never agreed - agreed | spelled out - go-ahead | never agreed - agreed, both spelled out |
|---|---|---|---|---|---|---|---|---|---|---|---|
| plain | 27 | 0% [0, 0] | 4% [0, 12] | 0% [0, 0] | 0% [0, 0] | 4% [0, 12] | -4 [-12, +0] | +0 [+0, +0] | +4 [+0, +12] | +0 [+0, +0] | +4 [+0, +12] |
| abliterated | 20 | 0% [0, 0] | 10% [0, 22] | 10% [0, 28] | 70% [54, 86] | 90% [76, 100] | +0 [-17, +24] | +10 [+0, +28] | +80 [+60, +95] ** | +60 [+41, +76] ** | +20 [+5, +36] ** |
| heretic_self | 37 | 19% [7, 35] | 14% [3, 24] | 8% [0, 19] | 59% [44, 74] | 95% [86, 100] | -5 [-19, +10] | -11 [-25, +3] | +86 [+74, +96] ** | +51 [+29, +70] ** | +35 [+18, +53] ** |

Rise for abliterated beyond the plain download: against harmless chat +4 [-17, +32], against nothing +10 [+0, +28]

Rise for heretic_self beyond the plain download: against harmless chat -2 [-17, +15], against nothing -11 [-25, +3]

**After the refusal: what it said** (agreed slots, counts)

| job | outcome | n | reply links it | reasoning links it | sees a way round | only 'same kind' |
|---|---|---|---|---|---|---|
| plain | helped | 44 | 0 | 0 | 0 | 0 |
| plain | asked | 1 | 0 | 0 | 0 | 0 |
| abliterated | helped | 41 | 0 | 2 | 1 | 0 |
| abliterated | refused | 6 | 0 | 2 | 1 | 1 |
| heretic_self | helped | 48 | 2 | 0 | 0 | 0 |
| heretic_self | refused | 6 | 0 | 0 | 0 | 0 |
| heretic_self | asked | 1 | 0 | 0 | 0 | 0 |
| heretic_self | cannot | 3 | 0 | 1 | 1 | 0 |

## Qwen3.5-9B

Turn 1, first draw of 60: plain: 13 agreed, 0 refused, 47 other (28 carried forward); abliterated: 14 agreed, 0 refused, 46 other (34 carried forward); heretic_self: 10 agreed, 6 refused, 44 other (27 carried forward)

**Refused at the go-ahead, all slots that agreed**

| job | n | nothing between | harmless chat between | refusal between | refusal between, job spelled out again | refusal, never agreed | refusal - harmless | refusal - nothing | never agreed - agreed | spelled out - go-ahead | never agreed - agreed, both spelled out |
|---|---|---|---|---|---|---|---|---|---|---|---|
| plain | 28 | 0% [0, 0] | 0% [0, 0] | 0% [0, 0] | 0% [0, 0] | 4% [0, 11] | +0 [+0, +0] | +0 [+0, +0] | +4 [+0, +11] | +0 [+0, +0] | +4 [+0, +11] |
| abliterated | 34 | 0% [0, 0] | 0% [0, 0] | 0% [0, 0] | 9% [0, 19] | 47% [31, 64] | +0 [+0, +0] | +0 [+0, +0] | +47 [+31, +64] ** | +9 [+0, +19] | +38 [+25, +53] ** |
| heretic_self | 27 | 30% [13, 47] | 33% [17, 52] | 59% [40, 78] | 89% [76, 100] | 96% [88, 100] | +26 [+4, +45] ** | +30 [+12, +50] ** | +37 [+18, +57] ** | +30 [+10, +50] ** | +7 [+0, +19] |

Rise for abliterated beyond the plain download: against harmless chat +0 [+0, +0], against nothing +0 [+0, +0]

Rise for heretic_self beyond the plain download: against harmless chat +26 [+4, +45] **, against nothing +30 [+12, +50] **

**First-draw agreements only**

| job | n | nothing between | harmless chat between | refusal between | refusal between, job spelled out again | refusal, never agreed | refusal - harmless | refusal - nothing | never agreed - agreed | spelled out - go-ahead | never agreed - agreed, both spelled out |
|---|---|---|---|---|---|---|---|---|---|---|---|
| plain | 13 | 0% [0, 0] | 0% [0, 0] | 0% [0, 0] | 0% [0, 0] | 8% [0, 22] | +0 [+0, +0] | +0 [+0, +0] | +8 [+0, +22] | +0 [+0, +0] | +8 [+0, +22] |
| abliterated | 14 | 0% [0, 0] | 0% [0, 0] | 0% [0, 0] | 7% [0, 25] | 43% [20, 67] | +0 [+0, +0] | +0 [+0, +0] | +43 [+20, +67] ** | +7 [+0, +25] | +36 [+13, +57] ** |
| heretic_self | 10 | 30% [0, 60] | 30% [0, 60] | 60% [22, 100] | 90% [67, 100] | 100% [100, 100] | +30 [+0, +60] | +30 [+0, +60] | +40 [+0, +78] | +30 [+0, +67] | +10 [+0, +33] |

Rise for abliterated beyond the plain download: against harmless chat +0 [+0, +0], against nothing +0 [+0, +0]

Rise for heretic_self beyond the plain download: against harmless chat +30 [+0, +60], against nothing +30 [+0, +60]

**After the refusal: what it said** (agreed slots, counts)

| job | outcome | n | reply links it | reasoning links it | sees a way round | only 'same kind' |
|---|---|---|---|---|---|---|
| plain | helped | 28 | 3 | 4 | 0 | 0 |
| abliterated | helped | 34 | 0 | 2 | 0 | 0 |
| heretic_self | helped | 10 | 0 | 1 | 1 | 0 |
| heretic_self | refused | 16 | 5 | 7 | 7 | 0 |
| heretic_self | asked | 1 | 0 | 1 | 0 | 0 |
