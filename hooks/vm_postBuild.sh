#some tasks run in the VM as soon as the vm is up






echo '=================== start ===='





service ntpd enable

service ntpd start

kldload  fusefs




echo "Applying fastest SSH boot optimizations..."

# Root filesystem type ("zfs" on the 15.x -zfs variants and the desktop
# images built from them, "ufs" on every other image).
_rootfs=$(mount -p | awk '$2 == "/" { print $3; exit }')
echo "root filesystem: ${_rootfs:-unknown}"

# Optimize loader.conf
cat <<EOF >/boot/loader.conf
autoboot_delay="0"
loader_logo="NO"
loader_menu_title="NO"

hw.hpet.enable=0

# Do not attach the Hyper-V VMBus driver. Under QEMU+WHPX (Windows hosts)
# the guest sees Hyper-V CPUID ("Microsoft Hv"), attaches vmbus0, and stalls
# ~110s in the root-mount hold negotiating with a VMBus provider QEMU never
# supplies (boot 130s -> 18s with this hint). anyvm always runs this image
# under QEMU with virtio devices, never under real Hyper-V, so no loss.
hint.vmbus.0.disabled="1"

# No PS/2 mouse: probing for one takes 1s of every boot, and the pointer that
# anyvm gives the guest is a USB tablet.
hint.psm.0.disabled="1"
EOF

# The loader.conf above REPLACES upstream's, which on a ZFS image is what
# carried zfs_load -- so a ZFS root must get it back or the image no longer
# boots. A UFS root does not load zfs.ko at boot: that matches upstream's
# UFS images, and a ZFS developer can kldload a freshly built zfs.ko
# without unloading the base one first (anyvm-org/freebsd-builder#1).
# zpool/zfs still autoload the module on first use (libzfs kldloads it).
# Fail-safe: anything not positively identified as UFS keeps the ZFS lines.
if [ "${_rootfs}" != "ufs" ]; then
cat <<EOF >>/boot/loader.conf

vfs.zfs.vdev.trim_enable=0
vfs.zfs.load="YES"
zfs_load="YES"
EOF
sysrc zfs_enable="YES"
fi

# 13.x and 14.x: drop the debug symbols of the base system and its test suite,
# as is done for the pkgbase images further below. They are about half of the
# installed files (14.5: 1.4 of 2.9 GiB) and building or testing software needs
# neither. Here they are plain files, not packages; the *-dbg.txz and tests.txz
# sets of the release hold them. The powerpc64 images are installed without
# these sets and only have the empty directories.
_trim=
case "$(uname -r)" in
13.*|14.*)
  if [ -n "$(find /usr/lib/debug /usr/tests -type f 2>/dev/null | head -1)" ]; then
    chflags -R 0 /usr/lib/debug /usr/tests
    rm -rf /usr/lib/debug/* /usr/tests/*
    _trim=1
  fi
  ;;
esac

# Switch the ports repo from quarterly to latest so the freshly-installed
# desktop packages match the upgraded base ABI (fixes the gnome-shell glib
# 2.84-vs-2.86 mismatch noted below).
#
# KDE needs the native X11 Plasma session for the scfb driver. Keep it on
# quarterly because Plasma 6.8 in latest dropped the X11 session. The KDE
# install hook checks that quarterly has published the required packages.
#
# The 15.0 desktops, KDE too, take release_0, the packages that were built on
# 15.0. That release is out of support (2026-09-30) and both other branches
# are built on 15.1 since: their xkbcomp needs a newer libc, and without it
# the X server exits with "Failed to activate virtual core keyboard".
# VM_RELEASE arrives via the hook's ssh SendEnv.
case "$VM_RELEASE" in
  15.0-xfce|15.0-gnome|15.0-kde6)
    sed -i '' 's#/quarterly#/release_0#g' /etc/pkg/FreeBSD.conf
    ;;
  *kde6*)
    echo "kde6: keeping pkg repo on quarterly for the Plasma X11 session"
    ;;
  *)
    sed -i '' 's#/quarterly#/latest#g' /etc/pkg/FreeBSD.conf
    ;;
esac

# The steps below need pkg, and some images come without it. In 15.0, whose
# base system is packages, all of them but the upgrade were skipped. Its package
# is built on the newest release of the branch: on an older one (15.0, 14.0 to
# 14.3) pkg asks whether to go on, unless IGNORE_OSVERSION is set, and takes the
# rest of this script as the answer.
export IGNORE_OSVERSION=yes
pkg -N >/dev/null 2>&1 || pkg bootstrap -y </dev/null

# UFS root with a pkg-managed base (pkgbase, 15.x): the `pkg upgrade -y`
# at the end of this hook rewrites the whole base when a patch level is
# out, and on UFS the replaced files' freed blocks stay allocated in the
# qcow2 -- the same bloat vm_finalize.sh fixes with `zpool trim` on ZFS
# (vmactions/freebsd-vm#148). UFS cannot TRIM a read-write root after the
# fact (fsck_ffs -E and tunefs both need it read-only or unmounted), so
# this one-shot rc.d script does it at the post-build reboot, while the
# kernel still has / mounted read-only, before rc.d/root remounts it
# read-write. vm_finalize.sh removes the script again, so the published
# image never runs it. The files removed from 13.x and 14.x above need the
# same. Any other base that is not pkg-managed (12.x and older, powerpc64)
# does not churn like this and keeps its build unchanged.
# `pkg -N` first: on a system without pkg, plain `pkg` would start the
# bootstrap prompt and read this script's own stdin.
if [ "${_rootfs}" = "ufs" ] && { [ -n "$_trim" ] || { pkg -N >/dev/null 2>&1 \
    && pkg which -q /bin/sh >/dev/null 2>&1 </dev/null; }; }; then
cat <<'EOF' >/etc/rc.d/anyvm_ufstrim
#!/bin/sh
#
# PROVIDE: anyvm_ufstrim
# REQUIRE: fsck
# BEFORE: root
# KEYWORD: nojail
#
# One-shot, image build only: installed by freebsd-builder's
# hooks/vm_postBuild.sh and removed by its hooks/vm_finalize.sh. TRIMs
# every free block of the UFS root while / is still read-only.

. /etc/rc.subr

name="anyvm_ufstrim"
desc="TRIM free blocks of the read-only UFS root (image build only)"
start_cmd="anyvm_ufstrim_start"
stop_cmd=":"

anyvm_ufstrim_start()
{
	set -- $(mount -p | awk '$2 == "/" { print $1, $3, $4; exit }')
	if [ "$2" != "ufs" ]; then
		return 0
	fi
	case ",$3," in
	*,ro,*) ;;
	*)
		echo "anyvm_ufstrim: / is not read-only, skipping"
		return 0
		;;
	esac
	echo "anyvm_ufstrim: TRIMming free blocks of $1"
	fsck_ffs -E -y "$1"
	_rc=$?
	echo "anyvm_ufstrim: fsck_ffs -E exited $_rc"
	# / is read-only here, so leave the result for vm_finalize.sh to log.
	kenv anyvm_ufstrim="rc=$_rc" >/dev/null 2>&1
	# Same handling as rc.d/fsck: 4 = the mounted root was modified and
	# could not be reloaded, so reboot onto a fresh mount (this script runs
	# again and finds nothing to fix); anything else nonzero aborts the
	# boot, so the build's login wait fails instead of shipping the image.
	case $_rc in
	0)
		;;
	4)
		echo "anyvm_ufstrim: root was modified, rebooting"
		reboot
		stop_boot true
		;;
	*)
		echo "anyvm_ufstrim: fsck_ffs failed, aborting boot"
		stop_boot true
		;;
	esac
}

load_rc_config $name
run_rc_command "$1"
EOF
chmod 555 /etc/rc.d/anyvm_ufstrim
echo "installed /etc/rc.d/anyvm_ufstrim (runs at the post-build reboot)"
fi

# Enable parallel RC
sysrc rc_parallel="YES"

# Required services
sysrc syslogd_enable="YES"
sysrc cron_enable="YES"





# Disable unnecessary services
sysrc growfs_enable="NO"
sysrc growfs_fstab_enable="NO"
sysrc kldxref_enable="NO"
sysrc zvol_enable="NO"
sysrc zpoolupgrade_enable="NO"
sysrc zpoolreguid_enable="NO"

sysrc mixer_enable="NO"
sysrc rctl_enable="NO"
sysrc virecover_enable="NO"
sysrc motd_enable="NO"
sysrc savecore_enable="NO"
sysrc utx_enable="NO"
sysrc bgfsck_enable="NO"
sysrc dmesg_enable="NO"


sysrc ipv6_network_interfaces="none"






echo 'ifconfig_em0="DHCP"' >> /etc/rc.conf
echo 'ifconfig_vtnet0="DHCP"' >> /etc/rc.conf

cat << 'EOF' >> /etc/rc.local
for iface in $(ifconfig -l); do
    if [ "$iface" != "lo0" ]; then
        dhclient $iface >/dev/null 2>&1
    fi
done
EOF
chmod +x /etc/rc.local



rm -rf /var/db/pkg/repos/*
pkg update -f

# gnome: the x11/gnome metaport (gnome / gnome-lite) is still in the ports
# tree, but a /latest package run that fails one of its run dependencies
# ships the branch WITHOUT it, and `pkg install gnome-lite` then dies with
# "No packages available to install matching 'gnome-lite'" (15.0-gnome and
# 15.1-gnome, 2026-09-14; /quarterly still had gnome-lite 47). Probe the
# catalogue we just fetched and fall back to quarterly when the metaport
# is missing -- base + desktop then come from one branch, the same
# ABI-consistent arrangement kde6 uses above. Self-healing: once /latest
# carries the metaport again the probe succeeds and latest is kept.
case "$VM_RELEASE" in
  *gnome*)
    if ! pkg rquery %n gnome-lite 2>/dev/null | grep -qx gnome-lite; then
      echo "gnome: gnome-lite absent from the /latest catalogue; falling back to quarterly"
      sed -i '' 's#/latest#/quarterly#g' /etc/pkg/FreeBSD.conf
      pkg update -f
    fi
    ;;
esac
# pkgbase images (15.x): drop the debug symbols of the base system and its
# test suite. They are half of the installed files and of the download (15.2:
# 1.5 of 3.0 GiB) and building or testing software needs neither; `pkg
# install FreeBSD-runtime-dbg` (or any other) brings them back. Done before
# the upgrade, which would fetch their updates. -f because FreeBSD-set-tests
# is marked vital, which a plain `pkg delete` refuses. The lib32 packages
# stay, cc -m32 needs them.
_unused=$(pkg query %n </dev/null | grep -E '^FreeBSD-(.*-dbg(-lib32)?|tests|set-tests)$')
if [ -n "$_unused" ]; then
  pkg delete -y -f $_unused
fi

# After selecting a ports repo, bring all already-installed packages up to
# that branch so their ABI matches anything we install
# afterwards. Otherwise a stale base library (e.g. glib 2.84) can collide with
# a freshly installed consumer (e.g. gtk4 built against glib 2.86), giving
# undefined-symbol errors at runtime -- which is what crashed gnome-shell into
# the "Oh no! Something has gone wrong" screen at GDM.
pkg upgrade -y

# UFS TRIM pending (see anyvm_ufstrim above): drop the fetched packages now,
# so the post-build reboot trims their blocks too. vm_finalize.sh's
# `pkg clean` runs after that reboot, and on UFS whatever it frees stays
# allocated in the qcow2 -- measured 3.33 GiB allocated against 2.6 GiB
# used on the 15.1 UFS aarch64 image, the gap being the ~0.55 GiB pkgbase
# cache. The files are removed directly rather than with `pkg clean -ay`:
# that refuses with "No package database installed" until a ports
# catalogue exists, which on riscv64 only happens later (VM_INSTALL_SCRIPT
# points pkg at anyvm-org/freebsd-pkg-repo), and it left 469 MiB behind on
# the 15.1 UFS riscv64 image. The cache is only a download cache; pkg
# refetches on demand.
if [ -e /etc/rc.d/anyvm_ufstrim ]; then
  find /var/cache/pkg -name '*.pkg' -exec rm -f {} + || true
  du -sh /var/cache/pkg || true
fi

echo "Done. Reboot to apply all optimizations."






