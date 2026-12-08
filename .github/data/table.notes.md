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
