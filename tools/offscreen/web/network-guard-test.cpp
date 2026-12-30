// g++ -std=c++20 -I dev/src tools/offscreen/web/network-guard-test.cpp dev/src/WallpaperEngine/WebBrowser/CEF/{NetworkGuard,RequestPolicy}.cpp -o /tmp/t && /tmp/t
// only talks to its own sockets on 127.0.0.1 and ::1
#include "WallpaperEngine/WebBrowser/CEF/NetworkGuard.h"
#include <arpa/inet.h>
#include <cerrno>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <netinet/in.h>
#include <string>
#include <sys/socket.h>
#include <sys/un.h>
#include <unistd.h>

static int bad = 0;
static void check (bool ok, const char* what) {
    if (!ok) { bad++; printf ("wrong: %s\n", what); }
}
static sockaddr_in at (int port) {
    sockaddr_in a {};
    a.sin_family = AF_INET; a.sin_port = htons (port); a.sin_addr.s_addr = htonl (INADDR_LOOPBACK);
    return a;
}
static int bound (int type, sockaddr_in& a) {
    const int fd = socket (AF_INET, type, 0);
    socklen_t size = sizeof (a);
    a = at (0);
    if (bind (fd, (sockaddr*)&a, size) || getsockname (fd, (sockaddr*)&a, &size) || (type == SOCK_STREAM && listen (fd, 8))) { perror ("socket"); exit (2); }
    return fd;
}
template <typename T> static bool reaches (int family, int type, const T& a) {
    const int fd = socket (family, type, 0);
    const bool ok = connect (fd, (const sockaddr*)&a, sizeof (a)) == 0;
    if (!ok && errno != ECONNREFUSED) { perror ("connect"); }
    close (fd);
    return ok;
}
static bool arrives (int to, const sockaddr_in& a, bool message) {
    const int fd = socket (AF_INET, SOCK_DGRAM, 0);
    char b[8] = "hello";
    iovec v { b, 5 };
    msghdr m {};
    m.msg_name = (void*)&a; m.msg_namelen = sizeof (a); m.msg_iov = &v; m.msg_iovlen = 1;
    check ((message ? sendmsg (fd, &m, 0) : sendto (fd, b, 5, 0, (const sockaddr*)&a, sizeof (a))) == 5, "a packet counts as sent");
    close (fd);
    return recv (to, b, sizeof (b), MSG_DONTWAIT) == 5;
}
int main () {
    sockaddr_in local, proxy, udp;
    bound (SOCK_STREAM, local); bound (SOCK_STREAM, proxy);
    const int u = bound (SOCK_DGRAM, udp);
    sockaddr_in6 mapped {};
    mapped.sin6_family = AF_INET6; mapped.sin6_port = local.sin_port; inet_pton (AF_INET6, "::ffff:127.0.0.1", &mapped.sin6_addr);

    check (reaches (AF_INET, SOCK_STREAM, local) && reaches (AF_INET6, SOCK_STREAM, mapped), "off: everything connects");
    check (arrives (u, udp, false) && arrives (u, udp, true), "off: packets arrive");

    setenv ("http_proxy", ("http://me:p@ss@127.0.0.1:" + std::to_string (ntohs (proxy.sin_port)) + "/").c_str (), 1);
    WallpaperEngine::WebBrowser::CEF::NetworkGuard::enable ();

    check (!reaches (AF_INET, SOCK_STREAM, local) && !reaches (AF_INET6, SOCK_STREAM, mapped), "on: a local address is refused");
    check (!arrives (u, udp, false) && !arrives (u, udp, true), "on: local packets are dropped");
    check (reaches (AF_INET, SOCK_STREAM, proxy), "on: the user's proxy connects");
    check (reaches (AF_INET, SOCK_DGRAM, at (53)) && !reaches (AF_INET, SOCK_DGRAM, udp), "on: UDP only to a name server");
    int pair[2];
    check (socketpair (AF_UNIX, SOCK_STREAM, 0, pair) == 0 && send (pair[0], "x", 1, 0) == 1, "on: sockets between processes");
    sockaddr_un gone {}; gone.sun_family = AF_UNIX; strcpy (gone.sun_path, "/nonexistent/x");
    check (connect (socket (AF_UNIX, SOCK_STREAM, 0), (sockaddr*)&gone, sizeof (gone)) == -1 && errno == ENOENT, "on: unix sockets go to the kernel");
    puts (bad ? "FAIL" : "ok");
    return bad != 0;
}
