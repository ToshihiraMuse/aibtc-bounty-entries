"""Reproducible arithmetic for the three AIBTC/Pathways entries. Run: python3 calculations.py"""
import math

# --- common spend model: 1 input, 2 outputs (P2WPKH), P2MR leaf spend ---
# Non-witness: version4 + in-count1 + prevout36 + scriptlen1 + seq4 + out-count1
#              + 2*(value8+scriptlen1+22) + locktime4 = 113 bytes = 452 WU
NONWITNESS_WU = 452
# Witness: item-count1 + sig item(s) + leaf-script item + control-block item
# Leaf script model: <pubkey push> OP_CHECKSIG-style = 1+len(pk)+1; control block 33+32*depth, depth=1 here
def spend_vb(sig_bytes_list, pubkey_bytes_list, depth=1):
    wit = 1
    for s in sig_bytes_list: wit += len(s.to_bytes(1,'big')) if s < 253 else 3; wit += s
    leaf = sum(1 + p for p in pubkey_bytes_list) + len(pubkey_bytes_list)  # pushes + check opcodes
    wit += (1 if leaf < 253 else 3) + leaf
    cb = 33 + 32 * depth
    wit += 1 + cb
    return (NONWITNESS_WU + wit) / 4, wit

print("== Entry 2: signature sizes (1-in/2-out P2MR leaf, tree depth 1) ==")
cases = {
 "secp256k1 Schnorr (64B sig, 32B pk)": ([64],[32]),
 "P-521 ECDSA (~132B sig, 66B pk)": ([132],[66]),
 "P-521+secp256k1 hybrid": ([132,64],[66,32]),
 "SHRINCS stateful min (548B, 48B pk)": ([548],[48]),
 "SHRINCS stateful depth8 BXMSS (660B)": ([660],[48]),
 "SHRINCS stateless (5777B)": ([5777],[48]),
 "SHRINCS stateless + secp256k1 AND": ([5777,64],[48,32]),
}
vb = {}
for name,(sigs,pks) in cases.items():
    v,w = spend_vb(sigs,pks); vb[name]=v
    print(f"{name}: witness={w}B spend={v:.1f} vB")
base = vb["P-521 ECDSA (~132B sig, 66B pk)"]
print(f"stateless/P-521 vB ratio = {vb['SHRINCS stateless (5777B)']/base:.2f}x ; sig-only ratio = {5777/132:.1f}x")
print(f"stateless/hybrid vB ratio = {vb['SHRINCS stateless (5777B)']/vb['P-521+secp256k1 hybrid']:.2f}x ; sig-only = {5777/196:.1f}x")
print(f"P-521/Schnorr vB ratio = {base/vb['secp256k1 Schnorr (64B sig, 32B pk)']:.2f}x")
print(f"hybrid/Schnorr vB ratio = {vb['P-521+secp256k1 hybrid']/vb['secp256k1 Schnorr (64B sig, 32B pk)']:.2f}x")

print("\n== Entry 2: migration capacity (4 MWU blocks, 144/day) ==")
for share in (0.25, 0.5, 1.0):
    cap_vb_day = 1_000_000 * 144 * share  # 4MWU = 1M vB per block
    for label, v in [("stateless", vb['SHRINCS stateless (5777B)']), ("P-521", base),
                     ("hybrid", vb['P-521+secp256k1 hybrid']), ("stateful660", vb['SHRINCS stateful depth8 BXMSS (660B)'])]:
        per_day = cap_vb_day / v
        print(f"share={share:.0%} {label}: {per_day:,.0f} spends/day; 10M UTXOs in {10_000_000/per_day:.1f} days; 100M in {100_000_000/per_day:.0f} days")

print("\n== Entry 2: small-output fee thresholds (output < migration fee) ==")
for label, v in [("stateless", vb['SHRINCS stateless (5777B)']), ("P-521", base), ("hybrid", vb['P-521+secp256k1 hybrid'])]:
    print(label, {f"{r}sat/vB": f"{v*r:,.0f} sats" for r in (10,50,200)})

print("\n== Entry 1: seed-recovery structure search ==")
# keygen compressions from draft BIP table (stateful+stateless)
keygen = {("UXMSS",31):309054,("UXMSS",255):425982,("BXMSS",5):309054,("BXMSS",8):425982,
          ("BXMSS",10):826878,("BXMSS",12):2430462,("BXMSS",16):34502142,("BXMSS",20):547649022}
print("recommended shape/depth combos (BXMSS 1..64 + UXMSS 1..255):", 64+255)
for rate in (1e6, 1e7):  # SHA-256 compressions/sec, stated assumption
    total = sum(keygen.values())
    print(f"trying only the 8 tabled structures at {rate:.0e} comp/s: {total/rate:.0f}s total; BXMSS depth20 alone {keygen[('BXMSS',20)]/rate:.0f}s")

print("\n== Entry 3: blocks vs intervals ==")
# verification compressions from draft BIP: stateful max 509, stateless max 2792, Schnorr equiv 127
for label, comp, sig in [("Schnorr",127,64),("SHRINCS stateful max",509,4619),("SHRINCS stateless",2792,5777)]:
    print(f"{label}: {comp} comp, {comp/sig:.3f} comp/byte")
print(f"Schnorr/stateful-min(548B, ~255 comp est) per-byte ratio using max-depth: {1.98/(509/4619):.1f}x")
for weight in (4e6, 8e6, 42e6):
    for label, v in [("stateful660", vb['SHRINCS stateful depth8 BXMSS (660B)']), ("stateless", vb['SHRINCS stateless (5777B)'])]:
        tx_per_block = (weight/4)/v
        print(f"weight {weight/1e6:.0f}MWU {label}: {tx_per_block:,.0f} tx/block, {tx_per_block*144:,.0f}/day, chain {weight/4*144*365/1e9:.1f} GB/yr (witness-discounted bytes approx)")
# stale rate: P(another block found within propagation delay d) = 1-exp(-d/T)
for T_min in (10,5,2,1):
    for d in (2, 10):
        p = 1-math.exp(-d/(T_min*60))
        print(f"interval {T_min}min propagation {d}s: stale~{p*100:.2f}%")
# selfish mining threshold alpha > (1-gamma)/(3-2gamma)
for gamma in (0, 0.5, 1):
    print(f"gamma={gamma}: selfish-mining threshold alpha>{(1-gamma)/(3-2*gamma)*100:.1f}%")
# on-spend Poisson: P(attack of duration t finishes before next block) with exp block times mean T,
# spend broadcast at random time: P = t/(t+T)? For competing exponentials approx used in post: check 21s/292s at 60s
for t in (21, 292):
    for T in (600, 300, 120, 60):
        p_next = 1-math.exp(-t/T)  # P(block arrives after t) complement framing below
        print(f"attack {t}s interval {T}s: P(no block within attack window)=exp(-t/T)={math.exp(-t/T)*100:.1f}%  P(block within window)={p_next*100:.1f}%")
