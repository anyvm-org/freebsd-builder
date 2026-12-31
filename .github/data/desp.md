How the images are built:

Each image is built automatically in the
[anyvm-org/freebsd-builder](https://github.com/anyvm-org/freebsd-builder)
repo's GitHub Actions. Most releases start from the official FreeBSD
VM images (`.qcow2.xz`) published by the FreeBSD project; the builder
boots the image in QEMU, enables ssh, pre-installs the packages listed
in the conf, and exports the disk as a compressed qcow2 image.
Architectures with no official VM image (powerpc64 and ppc64le) are instead
installed unattended from the official FreeBSD release installer ISOs.

The 15.x images whose base system consists of packages leave out its debug
symbols (`FreeBSD-*-dbg`) and its test suite (`FreeBSD-tests`). `pkg install
FreeBSD-runtime-dbg`, for example, brings one of them back. On riscv64, first
enable the `FreeBSD-base` repository in `/usr/local/etc/pkg/repos/FreeBSD.conf`.
The 13.x and 14.x images leave out the same files; there they come from
the `*-dbg.txz` and `tests.txz` sets of the release.

Upstream media (see https://www.freebsd.org/where/):
current releases from https://download.freebsd.org/releases/VM-IMAGES/
and EOL releases from https://archive.freebsd.org/old-releases/VM-IMAGES/.
While these hosts cannot be reached, the file comes from the archive mirror
https://ftpmirror.your.org/pub/FreeBSD-Archive/old-releases/ instead, and is
used only if its SHA256 is the one published by FreeBSD.
