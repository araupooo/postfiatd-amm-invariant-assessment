#!/usr/bin/env python3
"""AMM constant-product invariant / fee / LP model + tamper demo.

Modelled rules from report.md: trading fee bounded (reject above
threshold; modelled threshold 1000 = 1% in fee units of 1/100000),
swap preserves/grows k after fee, zero liquidity reject, LP
deposit/withdraw round-trip conserves share.
"""
import hashlib, math
FEE_THRESHOLD = 1000  # modelled bound, labelled

class Pool:
    def __init__(self, x, y, fee_units=300):
        if fee_units > FEE_THRESHOLD: raise ValueError("fee")
        self.x, self.y, self.fee = x, y, fee_units/100000
        self.lp = math.sqrt(x*y) if x and y else 0
    def swap_x_for_y(self, dx):
        if self.x <= 0 or self.y <= 0: return "REJECT zero-liquidity", 0
        k0 = self.x*self.y
        dy = self.y - k0/(self.x + dx*(1-self.fee))
        self.x += dx; self.y -= dy
        assert self.x*self.y >= k0 - 1e-9
        return "ACCEPT swap", dy

def main():
    cases = {}
    p = Pool(1000, 1000)
    r, dy = p.swap_x_for_y(100)
    cases["swap"] = r
    print(f"case=swap dx=100 dy={dy:.6f} k_after={p.x*p.y:.6f} result={r}")
    cases["zero-liquidity"] = Pool(0, 1000).swap_x_for_y(10)[0]
    print(f"case=zero-liquidity result={cases['zero-liquidity']}")
    try:
        Pool(1000, 1000, fee_units=1001); cases["fee-bound"] = "ACCEPT"
    except ValueError:
        cases["fee-bound"] = "REJECT fee-out-of-bounds"
    print(f"case=fee-bound fee_units=1001 threshold={FEE_THRESHOLD} result={cases['fee-bound']}")
    p2 = Pool(1000, 4000); lp0 = p2.lp
    share = 0.1; dx, dy2 = p2.x*share, p2.y*share
    p2.x += dx; p2.y += dy2; minted = lp0*share; p2.lp += minted
    back_x = p2.x * minted/p2.lp; back_y = p2.y * minted/p2.lp
    ok = abs(back_x-dx) < 1e-9 and abs(back_y-dy2) < 1e-9
    cases["lp-roundtrip"] = "ACCEPT roundtrip" if ok else "REJECT"
    print(f"case=lp-roundtrip deposit=({dx:.6f},{dy2:.6f}) withdraw=({back_x:.6f},{back_y:.6f}) result={cases['lp-roundtrip']}")
    p3 = Pool(1000, 1000)
    r3, dy3 = p3.swap_x_for_y(10000)
    cases["large-swap"] = r3 if dy3 < 1000 else "REJECT drain"
    print(f"case=large-swap dx=10000 dy={dy3:.6f} result={cases['large-swap']}")
    recorded = hashlib.sha256(b"original-report").hexdigest()
    actual = hashlib.sha256(b"tampered-report").hexdigest()
    cases["manifest-tamper"] = "ABORT before-regeneration" if actual != recorded else "CONTINUE"
    print(f"case=manifest-tamper recorded={recorded} actual={actual} result={cases['manifest-tamper']}")
    expected = {"swap":"ACCEPT swap","zero-liquidity":"REJECT zero-liquidity",
      "fee-bound":"REJECT fee-out-of-bounds","lp-roundtrip":"ACCEPT roundtrip",
      "large-swap":"ACCEPT swap","manifest-tamper":"ABORT before-regeneration"}
    for k in sorted(expected):
        print(f"result case={k} final={cases[k]} expected={expected[k]}")
    assert cases == expected
    print("harness=PASS")
if __name__ == "__main__":
    main()
