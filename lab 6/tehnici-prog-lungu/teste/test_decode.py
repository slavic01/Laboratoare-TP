from arsenal.forensics.decode import (algoritm_hash, citibil, desfa, desfa_straturi,
                                      ghici_strat, sparge_hash, xor_brut)


def test_base64():
    strat, b = desfa("U2FsdXQ=")
    assert strat == "base64"
    assert b == b"Salut"


def test_ghici_strat():
    assert ghici_strat("%2Fetc") == "url"
    assert ghici_strat("48656c6c6f") == "hex"
    assert ghici_strat("U2FsdXQ=") == "base64"
    assert ghici_strat("FLAG{x}") == "necunoscut"


def test_hex_si_url():
    assert desfa("48656c6c6f") == ("hex", b"Hello")
    assert desfa("%2Fetc") == ("url", b"/etc")


def test_straturi_multiple():
    # url -> base64 -> hex, aceleasi straturi ca in probe/mesaj.txt
    import base64
    from urllib.parse import quote
    clar = "FLAG{test straturi}"
    s = base64.b64encode(quote(clar).encode()).decode().encode().hex()
    straturi, b = desfa_straturi(s)
    assert straturi == ["hex", "base64", "url"]
    assert b.decode() == clar


def test_xor_brut_gaseste_cheia():
    clar = b"mesaj secret de laborator"
    date = bytes(b ^ 0x5A for b in clar)
    cheie, text, _ = xor_brut(date)[0]
    assert cheie == 0x5A and text == clar.decode()


def test_hash(tmp_path):
    import hashlib
    wl = tmp_path / "wl.txt"
    wl.write_text("alfa\nbeta\ngama\n")
    h = hashlib.sha1(b"beta").hexdigest()
    assert algoritm_hash(h) == "sha1"
    assert sparge_hash(h, str(wl)) == ("sha1", "beta")
    assert sparge_hash(hashlib.md5(b"zzz").hexdigest(), str(wl)) == ("md5", None)


def test_citibil():
    assert citibil(b"abc") and not citibil(b"\x00abc")
