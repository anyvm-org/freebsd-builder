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

# Shell functions, so that the real commands cannot run: chflags, rm and pkg
# only report their call. Exit codes: PKG is pkg there, BOOTSTRAP can it be
# fetched, PKGBASE does it own /bin/sh. LATEST is a package of that catalogue.
# The real pkg is a program of its own and sees only what is exported, so a
# child process looks for IGNORE_OSVERSION.
STUBS = """
repo=quarterly
uname() { echo "$RELEASE"; }
chflags() { echo "chflags $*"; }
rm() { echo "rm $*"; }
sed() {
    case "$*" in
    "-i  s#/quarterly#/latest#g /etc/pkg/FreeBSD.conf") repo=latest ;;
    "-i  s#/latest#/quarterly#g /etc/pkg/FreeBSD.conf") repo=quarterly ;;
    *) echo "sed $*" ;;
    esac
}
pkg() {
    case "$1" in
    -N) return "$PKG" ;;
    bootstrap)
        echo "pkg $* ($repo)"
        [ -c /dev/stdin ] || echo "pkg reads the script"
        if sh -c '[ "$IGNORE_OSVERSION" = yes ]'; then PKG=$BOOTSTRAP; fi
        return "$PKG" ;;
    esac
    if [ "$PKG" != 0 ]; then echo "no pkg for $*"; return 1; fi
    case "$1" in
    which) return "$PKGBASE" ;;
    query)
        echo pkg
        [ "$PKGBASE" != 0 ] || printf 'FreeBSD-%s\\n' \\
            clibs clibs-dbg clibs-dbg-lib32 clibs-lib32 set-tests tests ;;
    rquery) echo "$LATEST" ;;
    delete) echo "pkg $*" ;;
    update) echo "pkg $* ($repo)" ;;
    upgrade) sh -c 'echo "$0 ignore=$IGNORE_OSVERSION"' "pkg $* ($repo)" ;;
    esac
}
"""
FETCH = ["pkg bootstrap -y (latest)"]


class PostBuildTrimTest(unittest.TestCase):
    def run_block(self, release, rootfs, filename, pkg, pkgbase, bootstrap=1, tail="", **env):
        """What the block did: the calls of chflags, rm and pkg, and "install"."""
        with open(HOOK) as f:
            hook = f.read()
        start = hook.index("\n_trim=\n")
        end = hook.index("\ncat <<'EOF' >/etc/rc.d/anyvm_ufstrim\n", start)
        env = dict(os.environ, RELEASE=release, PKG=str(pkg), PKGBASE=str(pkgbase),
                   BOOTSTRAP=str(bootstrap), **env)
        env.pop("IGNORE_OSVERSION", None)
        with tempfile.TemporaryDirectory() as tmp:
            # The distribution sets of every architecture hold the directories.
            for name in ("usr/lib/debug/bin", "usr/tests/sys/net"):
                os.makedirs(os.path.join(tmp, name))
            if filename:
                open(os.path.join(tmp, filename), "w").close()
            block = hook[start:end].replace("/usr/", tmp + "/usr/")
            # on stdin, as the build does it
            done = subprocess.run(
                ["sh"], input="%s_rootfs=%s%s\necho install\nfi\n%s" % (
                    STUBS, rootfs, block, tail),
                env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                universal_newlines=True, check=True)
            return done.stdout.replace(tmp, "").splitlines()

    def test_releases(self):
        debug, tests = "usr/lib/debug/bin/sh.debug", "usr/tests/sys/net/if_test"
        removed = ["chflags -R 0 /usr/lib/debug /usr/tests",
                   "rm -rf /usr/lib/debug/bin /usr/tests/sys"]
        for release, rootfs, filename, pkg, pkgbase, want in (
                # plain files as the base system
                ("13.5-RELEASE", "ufs", debug, 0, 1, removed + ["install"]),
                ("14.5-RELEASE-p2", "ufs", tests, 1, 1, removed + FETCH + ["install"]),
                # powerpc64: only the empty directories
                ("14.5-RELEASE", "ufs", None, 0, 1, []),
                ("14.5-RELEASE", "zfs", debug, 0, 1, removed),
                # older releases stay as they are
                ("12.4-RELEASE", "ufs", debug, 0, 1, []),
                ("10.4-RELEASE", "ufs", debug, 1, 1, FETCH),
                # a base system of packages
                ("15.2-RELEASE", "ufs", debug, 0, 0, ["install"]),
                ("15.2-RELEASE", "zfs", debug, 0, 0, []),
                # 15.0 riscv64: there is no pkg to fetch
                ("15.0-RELEASE", "ufs", debug, 1, 0, FETCH)):
            with self.subTest(release=release, rootfs=rootfs, file=filename, pkg=pkg):
                self.assertEqual(self.run_block(release, rootfs, filename, pkg, pkgbase,
                                                VM_RELEASE=release), want)

    def test_pkg_steps(self):
        with open(HOOK) as f:
            hook = f.read()
        # what follows the settings in rc.conf, up to the upgrade
        tail = hook[hook.index("\npkg update -f\n"):
                    hook.index("\nif [ -e /etc/rc.d/anyvm_ufstrim ]; then\n")]
        delete = ("pkg delete -y -f FreeBSD-clibs-dbg FreeBSD-clibs-dbg-lib32"
                  " FreeBSD-set-tests FreeBSD-tests")
        update, quarterly = "pkg update -f (latest)", "pkg update -f (quarterly)"
        for release, rootfs, pkg, pkgbase, latest, repo, want in (
                ("14.0", "ufs", 1, 1, "", "latest", FETCH + ["install", update]),
                ("15.0", "ufs", 1, 0, "", "latest", FETCH + ["install", update, delete]),
                ("15.0-xfce", "zfs", 1, 0, "", "latest", FETCH + [update, delete]),
                ("15.0-kde6", "zfs", 1, 0, "", "quarterly",
                 ["pkg bootstrap -y (quarterly)", quarterly, delete]),
                ("15.0-gnome", "zfs", 1, 0, "gnome-lite", "latest", FETCH + [update, delete]),
                ("15.0-gnome", "zfs", 1, 0, "", "quarterly",
                 FETCH + [update, quarterly, delete]),
                # comes with pkg
                ("15.1", "ufs", 0, 0, "", "latest", ["install", update, delete])):
            with self.subTest(release=release, latest=latest):
                done = self.run_block(
                    release[:4] + "-RELEASE", rootfs, "usr/lib/debug/bin/sh.debug", pkg,
                    pkgbase, bootstrap=0, tail=tail, VM_RELEASE=release, LATEST=latest)
                self.assertEqual(
                    [line for line in done
                     if not line.startswith(("chflags ", "rm ", "kde6: ", "gnome: "))],
                    want + ["pkg upgrade -y (%s) ignore=yes" % repo])


if __name__ == "__main__":
    unittest.main()
