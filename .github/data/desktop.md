
FreeBSD desktop images (x86_64):

| Release | x86_64 | aarch64(arm64) | riscv64 | powerpc64 | ppc64le |
|---------|---------|---------|---------|---------|---------|
| 15.2-xfce | ✅ (rsync,scp,sshfs,nfs,tar) | — | — | — | — |
| 15.2-gnome | ✅ (rsync,scp,sshfs,nfs,tar) | — | — | — | — |
| 15.1-xfce | ✅ (rsync,scp,sshfs,nfs,tar) | — | — | — | — |
| 15.1-kde6 | ✅ (rsync,scp,sshfs,nfs,tar) | — | — | — | — |
| 15.1-gnome | ✅ (rsync,scp,sshfs,nfs,tar) | — | — | — | — |
| 15.0-xfce | ✅ (rsync,scp,sshfs,nfs,tar) | — | — | — | — |
| 15.0-kde6 | ✅ (rsync,scp,sshfs,nfs,tar) | — | — | — | — |
| 15.0-gnome | ✅ (rsync,scp,sshfs,nfs,tar) | — | — | — | — |

`15.0-kde6` and `15.1-kde6` are not rebuilt at the moment. The image runs
Plasma's X11 session (Xorg with the `scfb` driver, autologin through SDDM),
and no pkg.FreeBSD.org branch can install it today: the 2026Q4 quarterly
packages for amd64 are missing `plasma6-plasma`, `plasma6-plasma-workspace`
and `plasma6-plasma-desktop`, and `latest` carries Plasma 6.8, which has no
X11 session (no `plasma6-kwin-x11`). A Wayland image cannot be built either:
KWin's Wayland session needs a DRM/KMS device, and FreeBSD has no DRM driver
for QEMU's virtio-gpu yet (the driver is still under review in
https://github.com/freebsd/drm-kmod/pull/517). kde6 returns as a Wayland image
once that driver is packaged. The last kde6 images are the ones in release
v2.2.9 (`anyvm --os freebsd --release 15.1-kde6 --builder 2.2.9`).
