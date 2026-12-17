from base.block_markers import classify


def test_vendor_cookie_is_not_a_block():
    headers = [("Set-Cookie", "bm_sz=demo"), ("Set-Cookie", "locale=en")]
    assert classify(200, headers, b"record") == ("akamai", False)
    assert classify(200, headers, b"<title>CAPTCHA</title>") == ("akamai", True)
    assert classify(202, [("X-Amzn-Waf-Action", "challenge")], b"") == ("aws", True)
