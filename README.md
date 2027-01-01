

[![Build](https://github.com/anyvm-org/freebsd-builder/actions/workflows/build.yml/badge.svg)](https://github.com/anyvm-org/freebsd-builder/actions/workflows/build.yml)

Latest: v2.3.3


The image builder for `freebsd`


All the supported releases are here:



| Release | x86_64 | aarch64(arm64) | riscv64 | powerpc64 | ppc64le |
|---------|---------|---------|---------|---------|---------|
| 15.2 | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (nfs,scp,tar) | ✅ (nfs,scp,tar) |
| 15.2-zfs | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | — | — |
| 15.1 | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (nfs,scp,tar) | ✅ (nfs,scp,tar) |
| 15.1-zfs | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | —[^ppc-zfs] | —[^ppc-zfs] |
| 15.0 | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (nfs,scp,tar) | —[^ppc64le-slof] |
| 15.0-zfs | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | —[^ppc-zfs] | —[^ppc-zfs] |
| 14.5 | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (nfs,scp,tar) | ✅ (nfs,scp,tar) | ✅ (nfs,scp,tar) |
| 14.4 | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (nfs,scp,tar) | ✅ (nfs,scp,tar) | —[^ppc64le-slof] |
| 14.3 | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (nfs,scp,tar) | ✅ (nfs,scp,tar) | —[^ppc64le-slof] |
| 14.2 | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (nfs,scp,tar) | ✅ (nfs,scp,tar) | —[^ppc64le-slof] |
| 14.1 | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (nfs,scp,tar) | ✅ (nfs,scp,tar) | —[^ppc64le-slof] |
| 14.0 | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (nfs,scp,tar) | ✅ (nfs,scp,tar) | —[^ppc64le-slof] |
| 13.5 | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (nfs,scp,tar) | ✅ (nfs,scp,tar) | —[^ppc64le-slof] |
| 13.4 | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | —[^rv-stub] | ✅ (nfs,scp,tar) | —[^ppc64le-slof] |
| 13.3 | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (nfs,scp,tar) | ✅ (nfs,scp,tar) | —[^ppc64le-slof] |
| 13.2 | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (nfs,scp,tar) | ✅ (nfs,scp,tar) | —[^ppc64le-slof] |
| 12.4 | ✅ (rsync,scp,sshfs,nfs,tar) | ✅ (nfs,scp,tar) | —[^rv-none] | —[^ppc-panic] | —[^ppc64le-none] |
| 11.4 | ✅ (rsync,scp,sshfs,nfs,tar) | — | — | — | — |
| 10.4 | ✅ (rsync,scp,sshfs,nfs,tar) | — | — | — | — |

<!-- arch-label: aarch64 = aarch64(arm64) -->
<!-- absent: 13.4-riscv64 rv-stub -->
<!-- absent: 12.4-riscv64 rv-none -->
<!-- absent: 12.4-powerpc64 ppc-panic -->
<!-- absent: 15.0-zfs-powerpc64 ppc-zfs -->
<!-- absent: 15.1-zfs-powerpc64 ppc-zfs -->
<!-- absent: 12.4-ppc64le ppc64le-none -->
<!-- absent: 13.2-ppc64le ppc64le-slof -->
<!-- absent: 13.3-ppc64le ppc64le-slof -->
<!-- absent: 13.4-ppc64le ppc64le-slof -->
<!-- absent: 13.5-ppc64le ppc64le-slof -->
<!-- absent: 14.0-ppc64le ppc64le-slof -->
<!-- absent: 14.1-ppc64le ppc64le-slof -->
<!-- absent: 14.2-ppc64le ppc64le-slof -->
<!-- absent: 14.3-ppc64le ppc64le-slof -->
<!-- absent: 14.4-ppc64le ppc64le-slof -->
<!-- absent: 15.0-ppc64le ppc64le-slof -->
<!-- absent: 15.0-zfs-ppc64le ppc-zfs -->
<!-- absent: 15.1-zfs-ppc64le ppc-zfs -->
<!-- desktop-header: FreeBSD desktop images (x86_64): -->

<!-- shelved: 16.0 -->
<!-- shelved: 16.0-aarch64 -->
[^rv-none]: riscv64 first became a FreeBSD release architecture in 13.0, so there is no 12.4 riscv64 image to build.
[^rv-stub]: The upstream 13.4 riscv64 `qcow2.xz` on the FreeBSD archive mirror is a broken 32-byte stub rather than a real disk image, so this target cannot be built.
[^ppc-panic]: FreeBSD 12.x powerpc64 panics in early boot under QEMU pseries -- its PAPR hash-MMU backend hard-requires 16 MiB large pages, which QEMU advertises only when guest RAM is backed by host huge pages. Reworked in FreeBSD 13.0, so 13.2+ powerpc64 build fine; 12.4 (EOL) is dropped.
[^ppc-zfs]: FreeBSD publishes no powerpc64 or powerpc64le VM image, and the powerpc64 and ppc64le images here are installed from the ISO with bsdinstall's default UFS layout, so there is no ZFS-root image for either.
[^ppc64le-none]: powerpc64le first became a FreeBSD release architecture in 13.0, so there is no 12.4 ppc64le image to build.
[^ppc64le-slof]: SLOF before qemu-slof-20260627 (the version QEMU 11.1.0 bundles) byte-swaps the 32 bytes after the last program header of the FreeBSD powerpc64le loader. The loader is padded against it from 14.5 and 15.1 on (freebsd-src 424089a0fc), so earlier powerpc64le releases do not boot.

> **Note:** Every image in the table above has a UFS root, 15.x included
> (built from upstream's `-ufs` VM images), except the `-zfs` releases
> (`15.0-zfs`, `15.1-zfs`, ...): those are the same 15.x images built from
> upstream's `-zfs` VM images, for a ZFS root. The 15.x desktop images
> (`-xfce`, `-gnome`, `-kde6`) are built from the `-zfs` images too. No
> image with a UFS root loads `zfs.ko` at boot; `zpool` and `zfs` load it
> on first use.

> **Note:** The 15.x riscv64 images install their packages from
> [anyvm-org/freebsd-pkg-repo](https://github.com/anyvm-org/freebsd-pkg-repo),
> because pkg.FreeBSD.org publishes no riscv64 packages at all. That
> repository is the ports tree built with poudriere under qemu-user and
> published as signed GitHub release assets; the image carries its public
> key and one repository block per shard, so `pkg install` works out of the
> box and `rsync`/`sshfs` sync are available. Packages published into
> shards created after an image was built are not in that image's copy of
> the repository list -- refetch `anyvm.conf` from the index release to see
> them. 13.x and 14.x riscv64 have no such repository (it is built for
> `FreeBSD:15:riscv64`) and keep the package-less sync methods.

> **Note:** FreeBSD 16.0/16.0-aarch64 confs are kept on disk but not yet
> opted into the build matrix -- 16.0 is a CURRENT snapshot
> (`16.0-CURRENT`), not a stable release
> (`VM_VHD_LINK=".../snapshots/VM-IMAGES/16.0-CURRENT/..."`), and has never
> had a table row at HEAD (verified against
> `git show HEAD:.github/data/table.md`), so it is shelved rather than
> no-build. Delete the two `shelved:` lines above to enable it once 16.0
> stabilizes.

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



FreeBSD desktop images (x86_64):

| Release | x86_64 | aarch64(arm64) | riscv64 | powerpc64 | ppc64le |
|---------|---------|---------|---------|---------|---------|
| 15.2-xfce | ✅ (rsync,scp,sshfs,nfs,tar) | — | — | — | — |
| 15.2-kde6 | ✅ (rsync,scp,sshfs,nfs,tar) | — | — | — | — |
| 15.2-gnome | ✅ (rsync,scp,sshfs,nfs,tar) | — | — | — | — |
| 15.1-xfce | ✅ (rsync,scp,sshfs,nfs,tar) | — | — | — | — |
| 15.1-kde6 | ✅ (rsync,scp,sshfs,nfs,tar) | — | — | — | — |
| 15.1-gnome | ✅ (rsync,scp,sshfs,nfs,tar) | — | — | — | — |
| 15.0-xfce | ✅ (rsync,scp,sshfs,nfs,tar) | — | — | — | — |
| 15.0-kde6 | ✅ (rsync,scp,sshfs,nfs,tar) | — | — | — | — |
| 15.0-gnome | ✅ (rsync,scp,sshfs,nfs,tar) | — | — | — | — |

KDE6 images use the FreeBSD `quarterly` repository for `plasma6-plasma` and
`plasma6-kwin-x11`. SDDM logs in automatically to Plasma on X11 using the
Xorg `scfb` driver.

The FreeBSD 15.0 desktop images, KDE6 included, use the `release_0` repository
instead: the packages that were built on 15.0. FreeBSD 15.0 is out of support,
and the X server of the current packages does not start on it. The packages in
`release_0` are not updated any more; use 15.1 or later for current ones.

Builder releases v2.3.0 and v2.3.1 omitted KDE6. For FreeBSD 15.0 or 15.1
with those builder defaults, select v2.2.9 explicitly, for example
`anyvm --os freebsd --release 15.1-kde6 --builder 2.2.9`.


How to build:

1. Use the [manual.yml](.github/workflows/manual.yml) to build manually.
   
    Run the workflow manually, you will get a view-only webconsole from the output of the workflow, just open the link in your web browser.
   
    You will also get an interactive VNC connection port from the output, you can connect to the vm by any vnc client.

2. Run the builder locally on your Ubuntu machine.

    Just clone the repo. and run:
    ```bash
    python3 build.py conf/freebsd-16.0.conf
    ```
   
