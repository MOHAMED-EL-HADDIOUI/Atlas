from services.anomaly.detectors import psi, volume_anomaly
def test_anom():
    assert psi([1,2,3],[1,2,3])<0.1
    assert volume_anomaly([10]*10, 50)["anomaly"]
