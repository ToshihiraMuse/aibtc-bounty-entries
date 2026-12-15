"""Reproducible arithmetic for AIBTC entries 4-5. Run: python3 calculations-entries45.py"""
import math

print("== Entry 4: on-spend timing ==")
# WPA: 1.40M Toffoli at 15 us/Toffoli
print(f"WPA time = 1.40e6 * 15e-6 = {1.40e6*15e-6:.1f}s")
# P(no block within attack t), block interval Exp(mean T=600s)
for t in (21, 292, 2100):
    print(f"t={t}s T=600: exp(-t/T)={math.exp(-t/600)*100:.1f}%")
for p in (0.61, 0.96):
    print(f"t for P={p}: {-600*math.log(p):.0f}s")
# victim waits k blocks: P(attacker finishes before k-th block)=P(Poisson(t/T)<k)
for t in (21, 292):
    lam = t/600
    for k in (1, 2, 3, 6):
        p = math.exp(-lam) * sum(lam**i / math.factorial(i) for i in range(k))
        print(f"t={t}s wait {k} block(s): attacker-first {p*100:.2f}%")
# other chains, same formula (paper table check)
for name, T in [("Litecoin",150),("Zcash transparent",75),("Dogecoin",60),("Ethereum(formula, not paper metric)",12)]:
    print(name, {t: f"{math.exp(-t/T)*100:.1f}%" for t in (292,21)})

print("\n== Entry 4: exposure census arithmetic (block 979166, 2026-12-07) ==")
exposed = {"P2WPKH(reuse)":2144992.51,"P2PK":1696668.79,"P2PKH(reuse)":1167517.58,
           "P2SH(reuse)":906293.07,"P2WSH(reuse)":772945.91,"P2TR":197073.51}
tot = sum(exposed.values())
print(f"sum={tot:,.2f} BTC, share of 20,122,166.71 = {tot/20122166.71*100:.2f}%")
by_construction = exposed["P2PK"] + exposed["P2TR"]
print(f"P2PK+P2TR (exposed by construction) = {by_construction:,.2f} BTC "
      f"({by_construction/20122166.71*100:.2f}% of supply); reuse-exposed hashed = {tot-by_construction:,.2f}")

print("\n== Entry 5: Ali capacity claim at transaction level ==")
# 1-in/2-out P2MR leaf model from calculations.py: nonwitness 452 WU
def spend_vb(sigs, pks, depth=1):
    wit = 1
    for s in sigs:
        wit += (1 if s < 253 else 3) + s
    leaf = sum(1+p for p in pks) + len(pks)
    wit += (1 if leaf < 253 else 3) + leaf
    wit += 1 + (33 + 32*depth)
    return (452 + wit) / 4
cases = {
 "Schnorr P2MR leaf (64/32)": ([64],[32]),
 "ML-DSA-44 (2420/1312)": ([2420],[1312]),
 "SLH-DSA-SHA2-128s (7856/32)": ([7856],[32]),
 "SHRINCS stateful 660 (660/48)": ([660],[48]),
 "SHRINCS stateless (5777/48)": ([5777],[48]),
}
base = spend_vb(*cases["Schnorr P2MR leaf (64/32)"])
for name,(s,p) in cases.items():
    v = spend_vb(s,p)
    print(f"{name}: {v:.1f} vB, throughput vs Schnorr leaf {base/v*100:.1f}%, "
          f"capacity cut {(1-base/v)*100:.1f}%, tx/day@100% {1_000_000*144/v:,.0f}")
print(f"sig-only ML-DSA/Schnorr = {2420/64:.1f}x; 'slashed by 97%' => 3% remains; "
      f"'to roughly 10%' => 90% cut")
# migration: old-input spend sizes, 163M UTXOs (2026-12-05 count in cited analysis) vs value-weighted
for label, vb in [("P2WPKH input+1 P2MR out ~110vB",110),("P2TR keypath+1 out ~100vB",100)]:
    for n in (956_000, 10_000_000, 163_073_508):
        days25 = n*vb/(1_000_000*144*0.25)
        print(f"{label}: {n:,} UTXOs at 25% block space = {days25:.1f} days")
# Corallo Feb-activation 18M BTC by end-2027 sanity: value-weighted, not UTXO count
print("18M BTC is value, not UTXOs: at 956k UTXOs holding ~90% value, moving value != moving count")
