KDE6 images use the FreeBSD `quarterly` repository for `plasma6-plasma` and
`plasma6-kwin-x11`. SDDM logs in automatically to Plasma on X11 using the
Xorg `scfb` driver.

Builder releases v2.3.0 and v2.3.1 omitted KDE6. For FreeBSD 15.0 or 15.1
with those builder defaults, select v2.2.9 explicitly, for example
`anyvm --os freebsd --release 15.1-kde6 --builder 2.2.9`.
