#!/usr/bin/env python3
"""Buduje instmenu dla radia. QNX6_SH4=/opt/qnx6-sh4 python3 buduj.py KOD_CIC_MMI WYJSCIE [WERSJA]"""
import os, pathlib, subprocess, sys
D = pathlib.Path(__file__).resolve().parent; kod, out = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
wer = sys.argv[3] if len(sys.argv) > 3 else '2026.12.19'
T = os.environ.get('QNX6_SH4', '/opt/qnx6-sh4') + '/bin/qnx6-sh4-'; out.mkdir(parents=True, exist_ok=True)
def run(*a): subprocess.run([str(x) for x in a], check=True, cwd=D)
def stub(so, names):
    c = out / (so + '.c'); c.write_text(''.join(f'int {n}(void) {{ return 0; }}\n' for n in names))
    run(T + 'gcc', '-m4', '-ml', '-shared', '-fPIC', '-nostdlib', f'-Wl,-soname,{so}', c, '-o', out / so); return out / so
LM = stub('libproject_qnxapp_collect_srvlayermanager_client.so', ('lmgr' + n for n in 'ComponentConnect ComponentDisconnect RegisterDisplayable UnregisterDisplayable GetVfb UpdateVfb ShowDisplayables'.split()))
GF = stub('libgf.so.1', ('gf_' + n for n in 'dev_attach display_attach surface_attach_by_sid surface_free surface_get_info context_create context_set_surface context_set_fgcolor draw_begin draw_end draw_rect draw_flush'.split()))
run(T + 'gcc', '-m4', '-ml', '-std=gnu99', '-D_QNX_SOURCE', '-O2', '-Wall', '-fno-strict-aliasing', f'-DIM_VERSION="{wer}"',
    '-I', kod / 'cpl/src/plugin', 'silnik/instmenu.c', LM, GF, '-o', out / 'instmenu')
run(T + 'strip', out / 'instmenu'); print((out / 'instmenu').stat().st_size, 'bajtow')
