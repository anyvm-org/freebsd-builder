"""Which images lose the debug symbols and the test suite, and which get the
one-shot TRIM: the shell of hooks/vm_postBuild.sh up to the point where it
writes /etc/rc.d/anyvm_ufstrim, run with stand-ins for the guest's commands.

    python3 -m unittest discover -s tests
"""

import os
import subprocess
import tempfile
import unittest

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    "..", "hooks", "vm_postBuild.sh")

# Shell functions, so that the real commands cannot run: chflags and rm only
# report their call.
STUBS = """
uname() { echo "$RELEASE"; }
pkg() { case "$1" in -N) return "$PKG" ;; which) return "$PKGBASE" ;; esac; }
chflags() { echo "chflags $*"; }
rm() { echo "rm $*"; }
"""


class PostBuildTrimTest(unittest.TestCase):
    def run_block(self, release, rootfs, filename, pkg, pkgbase):
        """What the block did: the calls of chflags and rm, and "install"."""
        with open(HOOK) as f:
            hook = f.read()
        start = hook.index("\n_trim=\n")
        end = hook.index("\ncat <<'EOF' >/etc/rc.d/anyvm_ufstrim\n", start)
        with tempfile.TemporaryDirectory() as tmp:
            # The distribution sets of every architecture hold the directories.
            for name in ("usr/lib/debug/bin", "usr/tests/sys/net"):
                os.makedirs(os.path.join(tmp, name))
            if filename:
                open(os.path.join(tmp, filename), "w").close()
            block = hook[start:end].replace("/usr/", tmp + "/usr/")
            done = subprocess.run(
                ["sh", "-c", "%s_rootfs=%s%s\necho install\nfi\n" % (STUBS, rootfs, block)],
                env=dict(os.environ, RELEASE=release, PKG=str(pkg), PKGBASE=str(pkgbase)),
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True,
                check=True)
            return done.stdout.replace(tmp, "").splitlines()

    def test_releases(self):
        debug, tests = "usr/lib/debug/bin/sh.debug", "usr/tests/sys/net/if_test"
        removed = ["chflags -R 0 /usr/lib/debug /usr/tests",
                   "rm -rf /usr/lib/debug/bin /usr/tests/sys"]
        for release, rootfs, filename, pkg, pkgbase, want in (
                # plain files as the base system
                ("13.5-RELEASE", "ufs", debug, 0, 1, removed + ["install"]),
                ("14.5-RELEASE-p2", "ufs", tests, 1, 1, removed + ["install"]),
                # powerpc64: only the empty directories
                ("14.5-RELEASE", "ufs", None, 0, 1, []),
                ("14.5-RELEASE", "zfs", debug, 0, 1, removed),
                # older releases stay as they are
                ("12.4-RELEASE", "ufs", debug, 0, 1, []),
                ("10.4-RELEASE", "ufs", debug, 1, 1, []),
                # a base system of packages
                ("15.2-RELEASE", "ufs", debug, 0, 0, ["install"]),
                ("15.2-RELEASE", "ufs", debug, 1, 0, []),
                ("15.2-RELEASE", "zfs", debug, 0, 0, [])):
            with self.subTest(release=release, rootfs=rootfs, file=filename, pkg=pkg):
                self.assertEqual(
                    self.run_block(release, rootfs, filename, pkg, pkgbase), want)


if __name__ == "__main__":
    unittest.main()
