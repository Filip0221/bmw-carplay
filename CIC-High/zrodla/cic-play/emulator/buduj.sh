#!/bin/bash
# bash buduj.sh KOD_CIC_MMI WYJSCIE: udawane radio dla qemu-sh4 (pakiety: qemu-user gcc-sh4-linux-gnu gcc python3-pil)
set -e; E=$(cd "$(dirname "$0")" && pwd); K=$1 O=$2 L=/usr/sh4-linux-gnu/lib; mkdir -p "$O/sys/usr/lib" "$O/sys/lib"
cp -L $L/ld-linux.so.2 "$O/sys/usr/lib/ldqnx.so.2"; cp -L $L/{libc.so.6,libdl.so.2,libpthread.so.0,libm.so.6,libgcc_s.so.1} "$O/sys/lib/"
G="sh4-linux-gnu-gcc -U_FILE_OFFSET_BITS -U_TIME_BITS -U_FORTIFY_SOURCE -O1 -w -shared -fPIC -fno-builtin"; $G -Wl,-soname,libc.so.2 "$E/libc_qnx.c" -o "$O/sys/lib/libc.so.2" -ldl -lpthread
for n in libgf.so.1 libproject_qnxapp_collect_srvlayermanager_client.so; do $G -Wl,-soname,$n "$E/ekran_radia.c" -o "$O/sys/lib/$n"; done
gcc -w -I "$E/../../ekran-instalatora-kafelki/silnik" -I "$K/cpl/src/plugin" "$E/pamiec_hmi.c" -o "$O/pamiec"
