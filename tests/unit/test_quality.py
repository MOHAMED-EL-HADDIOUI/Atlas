from services.quality.rules import eval_rule, quality_score
import polars as pl
def test_not_null():
    df=pl.DataFrame({"customer_id":["a",None]})
    r=eval_rule(df,{"type":"NOT_NULL","column":"customer_id","threshold":0.5})
    assert r["rate"]==0.5 and r["ok"]
def test_score():
    s=quality_score([{"rule":{"type":"NOT_NULL"},"rate":1.0},{"rule":{"type":"UNIQUE"},"rate":0.9}])
    assert 0<s["overall_score"]<=1
