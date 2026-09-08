"""Synthetic demo data with intentional defects: nulls, dups, drift, bad emails, negatives, outliers."""
import argparse, random, csv, os
random.seed(7)
def main(out):
    os.makedirs(out, exist_ok=True)
    with open(f"{out}/orders.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["order_id","customer_id","email","amount","created_at"])
        for i in range(2000):
            email="bad-email" if random.random()<0.05 else f"user{i}@example.com"
            amt=round(random.gauss(80,30),2)
            if random.random()<0.01: amt=-5.0
            if random.random()<0.03: email=""
            w.writerow([i if random.random()>0.01 else 0, f"c{random.randint(1,1500)}", email, amt, "2026-09-0"+str(random.randint(1,5))])
    print("wrote", out)
if __name__=="__main__":
    ap=argparse.ArgumentParser(); ap.add_argument("--out",default="demo_data"); main(ap.parse_args().out)
