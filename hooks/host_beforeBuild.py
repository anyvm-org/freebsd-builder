# host_beforeBuild.py -- pick the FreeBSD mirror for the install media at
# build time instead of trusting the one written into the conf.
#
# Host-side hook, exec()'d into build.py's globals (env/log are build.py
# functions). run_hook("beforeBuild") is the first hook main() calls, well
# before the VM_ISO_LINK / VM_VHD_LINK branch reads its URL from the
# environment, so rewriting os.environ here is enough: no engine change.
#
# Why: FreeBSD serves CURRENT releases from download.freebsd.org/releases
# and moves a release to archive.freebsd.org/old-releases the moment it
# goes EOL. The two are NOT kept in sync, and nothing tells us when the
# move happens -- a conf pinned to download just starts 404ing. That is
# what turned all four 14.3 jobs red on 2026-10-03 (run 37132477737:
# 14.3 left download after 14.5 shipped; every asset was already on
# archive). hooks/host_installOpts.py already probes both mirrors for the
# powerpc64 dist sets for the same reason; this extends the idea to the
# qcow2 / ISO the build starts from, so the NEXT EOL (14.4, then 14.5)
# does not need a hand edit of its confs.
#
# Rules, mirroring _fbsd_url_ok in host_installOpts.py:
#   * only a URL on one of the two known hosts is touched; anything else
#     (a conf already on archive, a non-FreeBSD mirror) is left alone;
#   * only a DECISIVE 404 on the conf's URL triggers the swap, and only if
#     the swapped URL probes 2xx;
#   * when neither host serves the file, it comes from a mirror of the
#     archive (see _FBSD_MIRROR), and only with the SHA256 that
#     www.freebsd.org publishes for it. Without that the original URL is
#     kept, so download() surfaces the real failure;
#   * the probe is a 1-byte ranged GET, retried 3 times on non-404
#     errors, same as the dist-set probe.

import hashlib
import os
import re
import sys
import time
import urllib.error
import urllib.request

_FBSD_HOST_PAIRS = (
    ("https://download.freebsd.org/releases/",
     "https://archive.freebsd.org/old-releases/"),
    ("https://archive.freebsd.org/old-releases/",
     "https://download.freebsd.org/releases/"),
)

# archive.freebsd.org was unreachable for days from 2026-12-27 on (and before
# in October), and every EOL release failed to build. This mirror has the same
# tree; it is not run by the FreeBSD project, hence the checksum.
_FBSD_MIRROR = "https://ftpmirror.your.org/pub/FreeBSD-Archive/old-releases/"


def _fbsd_probe(url):
    """'ok' (2xx), 'missing' (a definitive 404), or 'error' (anything else
    after 3 attempts)."""
    for _attempt in range(3):
        req = urllib.request.Request(url, headers={"Range": "bytes=0-0"})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return "ok" if resp.status < 400 else "error"
        except urllib.error.HTTPError as _e:
            if _e.code == 404:
                return "missing"
            log("freebsd beforeBuild: probe %s HTTP %s (attempt %d)"
                % (url, _e.code, _attempt + 1))
        except Exception as _e:
            log("freebsd beforeBuild: probe %s err %s (attempt %d)"
                % (url, _e, _attempt + 1))
        time.sleep(3)
    return "error"


def _fbsd_official_sha256(name):
    """The SHA256 www.freebsd.org publishes for a VM image or ISO, or None."""
    m = re.match(r"FreeBSD-([0-9.]+)-RELEASE-(amd64|arm64-aarch64|"
                 r"riscv-riscv64|powerpc-powerpc64(?:le)?)[-.]", name)
    if not m:
        return None
    url = ("https://www.freebsd.org/releases/%sR/checksums/"
           "CHECKSUM.SHA256-FreeBSD-%s-RELEASE-%s%s.asc"
           % (m.group(1), m.group(1), m.group(2),
              "-vm" if ".qcow2" in name else ""))
    for _attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=60) as resp:
                text = resp.read().decode("ascii", "replace")
            m = re.search(r"^SHA256 \(%s\) = ([0-9a-f]{64})\s*$"
                          % re.escape(name), text, re.M)
            return m.group(1) if m else None
        except Exception as _e:
            log("freebsd beforeBuild: %s err %s (attempt %d)"
                % (url, _e, _attempt + 1))
        time.sleep(3)
    return None


def _fbsd_from_mirror(path, target):
    """Download old-releases/<path> from the mirror to the place where build.py
    looks before it downloads. False when the mirror or the checksum is not
    available; a file with another checksum ends the build."""
    want = _fbsd_official_sha256(path.rsplit("/", 1)[1])
    if want is None or _fbsd_probe(_FBSD_MIRROR + path) != "ok":
        return False
    log("freebsd beforeBuild: using %s" % (_FBSD_MIRROR + path))
    download(_FBSD_MIRROR + path, target + ".part")
    sha = hashlib.sha256()
    with open(target + ".part", "rb") as f:
        for buf in iter(lambda: f.read(1 << 20), b""):
            sha.update(buf)
    if sha.hexdigest() != want:
        log("FATAL: %s has SHA256 %s, www.freebsd.org says %s"
            % (_FBSD_MIRROR + path, sha.hexdigest(), want))
        sys.exit(1)
    log("freebsd beforeBuild: SHA256 %s matches www.freebsd.org" % want)
    os.replace(target + ".part", target)
    return True


for _var, _suffix in (("VM_ISO_LINK", "iso"), ("VM_VHD_LINK", "qcow2.xz")):
    _url = env(_var)
    if not _url:
        continue
    _alt = None
    for _from, _to in _FBSD_HOST_PAIRS:
        if _url.startswith(_from):
            _path = _url[len(_from):]
            _alt = _to + _path
            break
    if _alt is None:
        continue
    _state = _fbsd_probe(_url)
    if _state == "ok":
        log("freebsd beforeBuild: %s is live on its configured mirror" % _var)
        continue
    if _state == "missing" and _fbsd_probe(_alt) == "ok":
        log("freebsd beforeBuild: %s moved mirrors; using %s" % (_var, _alt))
        os.environ[_var] = _alt
    elif not _fbsd_from_mirror(_path, wf("%s.%s" % (env("VM_OS_NAME"),
                                                    _suffix))):
        log("freebsd beforeBuild: %s not available (%s: %s, %s, %s); leaving "
            "the conf URL so download() reports it"
            % (_var, _url, _state, _alt, _FBSD_MIRROR + _path))
