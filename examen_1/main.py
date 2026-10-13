from checker import build_url, is_https, show_response, check_site, scan_sites, check_headers, retry_check

# Partea a 1 apeluri pentru build_url și is_https
print("Partea 1, build_url:", build_url("example.com", "login"))
print("Partea 1, build_url cu /:", build_url("example.com", "/login"))
print("Partea 1, is_https https:", is_https("https://example.com"))
print("Partea 1, is_https http:", is_https("http://example.com"))

# Partea a 2 apeluri pentru show_response
print("Partea 2, site care merge:")
show_response("https://example.com")
print("Partea 2, site inexistent:")
show_response("http://this-site-does-not-exist.invalid")

# Partea a 3 apeluri pentru check_site
print("Partea 3, example.com:", check_site("https://example.com"))
print("Partea 3, 404:", check_site("https://httpbin.org/status/404"))
print("Partea 3, inexistent:", check_site("http://this-site-does-not-exist.invalid"))
print("Partea 3, prea lent:", check_site("https://httpbin.org/delay/10"))

# Partea a 4 apelul scan_sites()
print("Partea 4, scan_sites:")
scan_sites()

# Partea a 5 apeluri pentru check_headers
print("Partea 5, ambele anteturi:",
      check_headers("https://httpbin.org/response-headers?X-Frame-Options=DENY&X-Content-Type-Options=nosniff"))
print("Partea 5, litere mici:",
      check_headers("https://httpbin.org/response-headers?x-frame-options=DENY"))
print("Partea 5, fără anteturi:", check_headers("https://httpbin.org/html"))
print("Partea 5, inexistent:", check_headers("http://this-site-does-not-exist.invalid"))

# Partea a 6 apeluri pentru retry_check
print("Partea 6, 200:", retry_check("https://httpbin.org/status/200"))
print("Partea 6, 404:", retry_check("https://httpbin.org/status/404"))
print("Partea 6, 500:", retry_check("https://httpbin.org/status/500"))
print("Partea 6, 500 cu 2 încercări:", retry_check("https://httpbin.org/status/500", attempts=2))
print("Partea 6, inexistent:", retry_check("http://this-site-does-not-exist.invalid"))
