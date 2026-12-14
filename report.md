# Postfiatd AMM invariant and liquidity assessment

Pinned postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
[source]/[modelled] labels. Distinct from earlier pricing/LP pack:
creation, fee bounds, invariant, single-asset deposit, LP handling.

## Inventory [source]

| Element | Evidence |
|---|---|
| Same currency/issuer pair rejected at create | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/AMMCreate.cpp#L47-L52 |
| Invalid asset amounts rejected | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/AMMCreate.cpp#L54-L63 |
| Trading fee above threshold rejected (temBAD_FEE) | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/AMMCreate.cpp#L65-L69 |
| AMMCreate base fee = one owner reserve | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/AMMCreate.cpp#L75-L79 |
| Fee bound also enforced on deposit/vote | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/AMMDeposit.cpp#L158 |
| Single-asset deposit path | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/AMMDeposit.cpp#L414-L423 |

## Harness [modelled]

Constant-product pool, fee modelled at 0.3% with 1% bound:
swap grows k, zero-liquidity reject, fee-out-of-bounds reject,
LP round-trip conserves share, large swap cannot drain pool
(dy < reserve), manifest-tamper abort with full digests.

## Findings

1. **MEDIUM** [modelled] Constant-product pricing gives large
   swaps severe slippage but cannot drain the pool; MEV/sandwich
   risk remains for big trades.
2. **LOW** [source] Fee bound is enforced at create, deposit and
   vote, preventing fee-escalation attacks via governance vote
   (AMMCreate.cpp#L65, AMMDeposit.cpp#L158).
3. **LOW** [modelled] LP share accounting is proportional;
   rounding direction must favour the pool to prevent dust drain.

Remediation: slippage limits in clients, monitor pool depth and
fee votes, audit rounding in single-asset deposit/withdraw.

Claim index: inventory→permalinks, cases→evidence/harness.log,
digests→evidence/SHA256SUMS verified in CI before regeneration.
