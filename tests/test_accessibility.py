from eventai.collectors.accessibility import haversine_m


def test_haversine_known_distance():
    # Taksim -> Kadikoy yaklasik 5-7 km
    d = haversine_m(41.0370, 28.9850, 40.9903, 29.0290)
    assert 5000 < d < 7500
