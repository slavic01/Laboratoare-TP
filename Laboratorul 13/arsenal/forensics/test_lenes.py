import os
from arsenal.forensics.amprente import scaneaza, amprente_lenes

PROBE = os.path.join(os.path.dirname(__file__), "probe")


def test_generator_ca_lista():
    assert list(amprente_lenes(PROBE)) == scaneaza(PROBE)
