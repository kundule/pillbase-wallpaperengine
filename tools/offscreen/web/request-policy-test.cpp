// g++ -std=c++20 -I dev/src tools/offscreen/web/request-policy-test.cpp dev/src/WallpaperEngine/WebBrowser/CEF/RequestPolicy.cpp -o /tmp/t && /tmp/t
#include "WallpaperEngine/WebBrowser/CEF/RequestPolicy.h"
#include <cstdio>
using P = WallpaperEngine::WebBrowser::CEF::RequestPolicy;
int main () {
    int bad = 0;
    for (const char* h : { "127.0.0.1", "127.9.9.9", "0.0.0.0", "10.1.2.3", "172.16.0.1", "172.31.255.255", "192.168.0.100", "169.254.1.1",
			   "100.64.0.1", "100.127.255.1", "224.0.0.251", "255.255.255.255", "[::1]", "[::]", "[fe80::1]", "[fd7a:115c:a1e0::1]",
			   "[::ffff:127.0.0.1]", "[::ffff:c0a8:1]", "[64:ff9b::7f00:1]", "[2002:7f00:1::]", "localhost", "localhost.", "a.localhost", "homeserver",
			   "nas.local", "router.lan", "pc.tail1234.ts.net", "x.home.arpa", "fritz.box.fritz.box", "" })
	if (!P::isPrivateHost (h)) { bad++; printf ("should be private: %s\n", h); }
    for (const char* h : { "example.com", "8.8.8.8", "172.15.0.1", "172.32.0.1", "100.63.0.1", "100.128.0.1", "192.167.1.1", "[2606:4700::1111]",
			   "[::ffff:8.8.8.8]", "local.example.com", "notlocal.com", "api.open-meteo.com" })
	if (P::isPrivateHost (h)) { bad++; printf ("should be public: %s\n", h); }
    if (P::isAllowed ("file", "", "wp1") || P::isAllowed ("chrome", "settings", "wp1") || P::isAllowed ("wp2", "root", "wp1") || !P::isAllowed ("wp1", "root", "wp1")
	|| !P::isAllowed ("https", "example.com", "wp1") || P::isAllowed ("http", "localhost", "wp1") || !P::isAllowed ("data", "", "wp1")) { bad++; puts ("schemes"); }
    puts (bad ? "FAIL" : "ok");
    return bad != 0;
}
