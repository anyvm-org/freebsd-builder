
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
