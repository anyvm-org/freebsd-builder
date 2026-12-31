"""Where the install media come from when the FreeBSD hosts are down: the
hooks host_beforeBuild.py (VM image / ISO) and host_installOpts.py (the dist
sets of powerpc64, up to its first console step), run as build.py runs them,
against a web that exists only here.

    python3 -m unittest discover -s tests
"""

import hashlib
import io
import os
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request
from unittest import mock

HOOKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hooks")
DOWNLOAD = "https://download.freebsd.org/releases/"
ARCHIVE = "https://archive.freebsd.org/old-releases/"
MIRROR = "https://ftpmirror.your.org/pub/FreeBSD-Archive/old-releases/"
SUMS = ("https://www.freebsd.org/releases/%sR/checksums/"
        "CHECKSUM.SHA256-FreeBSD-%s-RELEASE-%s.asc")


class Response(io.BytesIO):
    status = 206


class HookTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(tmp.name)
        os.mkdir("build")
        self.web = {}       # url -> body
        self.up = set()     # hosts that answer; 404 for what is not in web
        self.asked = []
        self.downloads = []
        self.logged = []

    def serve(self, url, body=b""):
        self.up.add(url.split("/")[2])
        self.web[url] = body

    def urlopen(self, req, timeout=None):
        url = getattr(req, "full_url", req)
        self.asked.append(url)
        if url.split("/")[2] not in self.up:
            raise urllib.error.URLError("Network is unreachable")
        if url not in self.web:
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
        return Response(self.web[url])

    def download(self, url, target):
        self.downloads.append(url)
        if url not in self.web:
            sys.exit("download failed")
        with open(target, "wb") as f:
            f.write(self.web[url])

    def run_code(self, code, **conf):
        """Run a hook's code with the conf's variables in the environment;
        returns the environment it leaves behind."""
        names = {"env": lambda name: os.environ.get(name, ""), "os": os,
                 "sys": sys, "time": time, "log": self.logged.append,
                 "download": self.download,
                 "wf": lambda name: os.path.join("build", name)}
        with mock.patch.dict(os.environ, conf, clear=True), \
                mock.patch.object(time, "sleep"), \
                mock.patch.object(urllib.request, "urlopen", self.urlopen):
            exec(compile(code, "hook", "exec"), names)
            return dict(os.environ)

    def files(self):
        return sorted(os.listdir(".") + os.listdir("build"))


class MediaTest(HookTest):
    PATH = "VM-IMAGES/13.5-RELEASE/amd64/Latest/FreeBSD-13.5-RELEASE-amd64.qcow2.xz"

    def hook(self, url, var="VM_VHD_LINK"):
        with open(os.path.join(HOOKS, "host_beforeBuild.py")) as f:
            env = self.run_code(f.read(), VM_OS_NAME="freebsd", **{var: url})
        return env[var]

    def publish(self, path, body, release, arch):
        """The file on the mirror and its checksum on www.freebsd.org."""
        name = path.rsplit("/", 1)[1]
        self.serve(MIRROR + path, body)
        self.serve(SUMS % (release, release, arch), (
            "-----BEGIN PGP SIGNED MESSAGE-----\n"
            "SHA256 (%s.old) = %s\nSHA256 (%s) = %s\n" % (
                name, "0" * 64, name,
                hashlib.sha256(body).hexdigest())).encode())

    def test_configured_host_serves_it(self):
        self.publish(self.PATH, b"image", "13.5", "amd64-vm")
        self.serve(ARCHIVE + self.PATH)
        self.assertEqual(self.hook(ARCHIVE + self.PATH), ARCHIVE + self.PATH)
        self.assertEqual(self.asked, [ARCHIVE + self.PATH])
        self.assertEqual(self.downloads, [])

    def test_release_moved_to_the_archive(self):
        self.publish(self.PATH, b"image", "13.5", "amd64-vm")
        self.up.add("download.freebsd.org")
        self.serve(ARCHIVE + self.PATH)
        self.assertEqual(self.hook(DOWNLOAD + self.PATH), ARCHIVE + self.PATH)
        self.assertEqual(self.downloads, [])

    def test_archive_down(self):
        for path, var, release, arch, target in (
                (self.PATH, "VM_VHD_LINK", "13.5", "amd64-vm", "qcow2.xz"),
                ("VM-IMAGES/15.0-RELEASE/aarch64/Latest/"
                 "FreeBSD-15.0-RELEASE-arm64-aarch64-zfs.qcow2.xz",
                 "VM_VHD_LINK", "15.0", "arm64-aarch64-vm", "qcow2.xz"),
                ("VM-IMAGES/14.0-RELEASE/riscv64/Latest/"
                 "FreeBSD-14.0-RELEASE-riscv-riscv64.qcow2.xz",
                 "VM_VHD_LINK", "14.0", "riscv-riscv64-vm", "qcow2.xz"),
                ("powerpc/powerpc64/ISO-IMAGES/14.3/"
                 "FreeBSD-14.3-RELEASE-powerpc-powerpc64-disc1.iso",
                 "VM_ISO_LINK", "14.3", "powerpc-powerpc64", "iso"),
                ("powerpc/powerpc64le/ISO-IMAGES/14.3/"
                 "FreeBSD-14.3-RELEASE-powerpc-powerpc64le-disc1.iso",
                 "VM_ISO_LINK", "14.3", "powerpc-powerpc64le", "iso")):
            with self.subTest(path=path):
                self.setUp()
                self.publish(path, b"medium", release, arch)
                self.assertEqual(self.hook(ARCHIVE + path, var), ARCHIVE + path)
                self.assertEqual(self.downloads, [MIRROR + path])
                self.assertEqual(self.files(), ["build", "freebsd." + target])
                with open("build/freebsd." + target, "rb") as f:
                    self.assertEqual(f.read(), b"medium")

    def test_gone_from_download_while_the_archive_is_down(self):
        self.publish(self.PATH, b"image", "13.5", "amd64-vm")
        self.up.add("download.freebsd.org")
        self.hook(DOWNLOAD + self.PATH)
        self.assertEqual(self.files(), ["build", "freebsd.qcow2.xz"])

    def test_configured_host_down_and_the_other_one_has_it(self):
        self.publish(self.PATH, b"image", "13.5", "amd64-vm")
        self.serve(DOWNLOAD + self.PATH)
        self.assertEqual(self.hook(ARCHIVE + self.PATH), DOWNLOAD + self.PATH)
        self.assertEqual(self.downloads, [])

    def test_wrong_file_on_the_mirror_ends_the_build(self):
        self.publish(self.PATH, b"image", "13.5", "amd64-vm")
        self.web[MIRROR + self.PATH] = b"another image"
        with self.assertRaises(SystemExit) as caught:
            self.hook(ARCHIVE + self.PATH)
        self.assertEqual(caught.exception.code, 1)
        self.assertNotIn("freebsd.qcow2.xz", self.files())
        self.assertIn("FATAL", self.logged[-1])

    def test_no_checksum_no_mirror(self):
        sums = SUMS % ("13.5", "13.5", "amd64-vm")
        for case, change in (
                ("file not listed", lambda: self.serve(sums, b"SHA256 (x) = 0")),
                ("no list", lambda: self.web.pop(sums)),
                ("site down", lambda: self.up.remove("www.freebsd.org"))):
            with self.subTest(case=case):
                self.setUp()
                self.publish(self.PATH, b"image", "13.5", "amd64-vm")
                change()
                self.assertEqual(self.hook(ARCHIVE + self.PATH),
                                 ARCHIVE + self.PATH)
                self.assertEqual(self.downloads, [])

    def test_name_without_a_published_checksum(self):
        path = "VM-IMAGES/13.5-RELEASE/i386/Latest/FreeBSD-13.5-RELEASE-i386.qcow2.xz"
        self.serve(MIRROR + path)
        self.assertEqual(self.hook(ARCHIVE + path), ARCHIVE + path)
        self.assertEqual(self.downloads, [])

    def test_mirror_does_not_have_it(self):
        self.publish(self.PATH, b"image", "13.5", "amd64-vm")
        self.web.pop(MIRROR + self.PATH)
        self.assertEqual(self.hook(ARCHIVE + self.PATH), ARCHIVE + self.PATH)
        self.assertEqual(self.downloads, [])

    def test_other_urls_are_left_alone(self):
        url = "https://download.freebsd.org/snapshots/VM-IMAGES/x.qcow2.xz"
        self.assertEqual(self.hook(url), url)
        self.assertEqual(self.asked, [])


class DistSetsTest(HookTest):
    DIR = "powerpc/powerpc64/14.3-RELEASE/"
    SETS = {"kernel.txz": b"kernel set", "base.txz": b"base set"}

    def setUp(self):
        super().setUp()
        self.manifest = "".join(
            "%s\t%s\t1\t%s\t\"x\"\ton\n" % (
                name, hashlib.sha256(body).hexdigest(), name[:-4])
            for name, body in sorted(self.SETS.items())).encode()
        with open("build/freebsd.iso", "wb") as f:
            f.write(b"\0" * 5000 + self.manifest + b"\0" * 5000)

    def publish(self, base):
        self.serve(base + self.DIR + "MANIFEST", self.manifest)
        for name, body in self.SETS.items():
            self.serve(base + self.DIR + name, body)

    def hook(self):
        with open(os.path.join(HOOKS, "host_installOpts.py")) as f:
            hook = f.read()
        self.run_code(hook[hook.index("\n_FBSD_REL = "):
                           hook.index("\n# Step 1: ")],
                      VM_OS_NAME="freebsd", VM_ARCH="powerpc64",
                      VM_RELEASE="14.3")

    def test_official_hosts_first(self):
        self.publish(ARCHIVE)
        self.publish(MIRROR)
        self.hook()
        self.assertEqual(self.downloads, [ARCHIVE + self.DIR + name for name in
                                          ("MANIFEST", "kernel.txz", "base.txz")])

    def test_archive_down(self):
        self.publish(MIRROR)
        self.hook()
        self.assertEqual(self.files(), ["MANIFEST", "base.txz", "build",
                                        "freebsd.iso", "kernel.txz"])
        with open("base.txz", "rb") as f:
            self.assertEqual(f.read(), b"base set")

    def test_wrong_file_ends_the_build(self):
        other = self.manifest.replace(b"\t1\t", b"\t2\t")
        for base in (DOWNLOAD, ARCHIVE, MIRROR):
            for name, body in (("MANIFEST", other), ("MANIFEST", b""),
                               ("kernel.txz", b"base set"),
                               ("base.txz", b"other")):
                with self.subTest(base=base, name=name, body=body):
                    self.setUp()
                    self.publish(base)
                    self.web[base + self.DIR + name] = body
                    with self.assertRaises(SystemExit) as caught:
                        self.hook()
                    self.assertEqual(caught.exception.code, 1)
                    self.assertEqual(self.downloads[-1], base + self.DIR + name)
                    self.assertIn("FATAL", self.logged[-1])

    def test_files_of_an_earlier_run(self):
        line = self.manifest.splitlines(True)
        other = self.manifest.replace(b"\t1\t", b"\t2\t")
        for name, body in (("MANIFEST", other),
                           ("MANIFEST", b""), ("MANIFEST", line[0]),
                           ("MANIFEST", line[1]),
                           ("kernel.txz", b"of another release"),
                           ("base.txz", b"of another release")):
            with self.subTest(name=name, body=body):
                self.setUp()
                self.publish(ARCHIVE)
                self.hook()
                with open(name, "wb") as f:
                    f.write(body)
                self.downloads.clear()
                self.hook()
                self.assertEqual(self.downloads, [ARCHIVE + self.DIR + name])

    def test_no_host_has_it(self):
        with self.assertRaises(SystemExit):
            self.hook()
        self.assertEqual(self.downloads, [DOWNLOAD + self.DIR + "MANIFEST"])


if __name__ == "__main__":
    unittest.main()
