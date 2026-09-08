"""LIVE quality (§18): 10k rows with known defects -> exact measurable rates persisted in PG."""
from .conftest import requires_live, cfg
import psycopg, polars as pl
from services.profiler.profiler import profile_frame
from services.quality.rules import eval_rule, quality_score
@requires_live
def test_quality_numbers():
    c = cfg()
    n, nulls, dups, negs = 10000, 500, 100, 20
    import random
    random.seed(42)
    emails = [None if i < nulls else f"u{i}@x.io" for i in range(n)]
    cids = [f"c{i}" for i in range(n)]
    for i in range(dups): cids[n - 1 - i] = cids[i]  # 100 dup pairs
    amounts = [(-1.0 if i < negs else 10.0) for i in range(n)]
    df = pl.DataFrame({"customer_id": cids, "email": emails, "amount": amounts})
    prof = profile_frame(df)
    email_col = next(x for x in prof["columns"] if x["name"] == "email")
    assert abs(email_col["null_ratio"] - 0.05) < 0.001, email_col
    r_null = eval_rule(df, {"type": "NOT_NULL", "column": "email"})
    assert abs(r_null["rate"] - 0.95) < 0.001
    r_range = eval_rule(df, {"type": "RANGE", "column": "amount", "min": 0})
    assert abs(r_range["rate"] - (1 - negs / n)) < 0.001, r_range
    r_uniq = eval_rule(df, {"type": "UNIQUE", "column": "customer_id"})
    assert r_uniq["rate"] < 1.0 and r_uniq["rate"] > 0.97
    score = quality_score([r_null, r_range, r_uniq])
    with psycopg.connect(c["DATABASE_URL"]) as conn:
        conn.execute("INSERT INTO quality_results(dataset_id, score, details) VALUES(NULL,%s,%s)",
                     (score["overall_score"], __import__("json").dumps({"null_rate": email_col["null_ratio"], "score": score})))
        conn.commit()
        got = conn.execute("SELECT score FROM quality_results ORDER BY created_at DESC LIMIT 1").fetchone()[0]
        assert abs(got - score["overall_score"]) < 1e-6
    print("QUALITY_NUMBERS_LIVE_OK", score)
