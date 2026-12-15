# Entries 6-7 arithmetic, stdlib only. 2026-12-16.
VB_DAY=1_000_000*144
for share in (0.25,1.0):
    for label,vb in [("P2WPKH->P2MR 1in1out",121.5),("P2PKH->P2MR",201.5),("P2TR->P2MR",111),("batched per-input P2WPKH",68)]:
        for n in (956_000,6_200_000,157_000_000):
            print(f"share {share:.0%} {label} {vb}vB n={n:,}: {n*vb/(VB_DAY*share):.2f} days")
print("implied UTXOs for 21d@25%,121.5vB:",21*VB_DAY*0.25/121.5)
print("tail value avg: 2% of 19.9M BTC /157M =",0.02*19.9e6/157e6,"BTC =",0.02*19.9e6/157e6*1e8,"sats")
for fee in (1,5,20):
    print(f"fee {fee} sat/vB, 121.5vB move = {121.5*fee:.0f} sats")
print("later PQ spend 1in2out: stateful 308vB, stateless 1588vB (entry3 model)")
print("EV presidio",10000/57,"map",10000/73,"faktory(not entered)",6000/12)
