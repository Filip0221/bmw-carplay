#!/usr/bin/env python3
"""Czy instmenu.c (aa_zna) ukrywa Android Auto dokladnie tam, gdzie wtyczka nie zna HmiMain, a CarPlay zna.
python3 profile.py CARPLAY/iba_profiles.h ANDROID_AUTO/iba_profiles.h"""
import pathlib, re, sys
D = pathlib.Path(__file__).resolve().parents[2]
def lista(p): t = open(p, encoding='utf-8').read(); return {x.split(' ')[0] if not x.startswith('L5') else x for x in re.findall(r'\{"([^"]+)"', t[t.index('kIbaProfiles[] ='):])}
brak = lista(sys.argv[1]) - lista(sys.argv[2]); ukryte = set(re.findall(r'aa_zna.*?"([^"]+)"', (D / 'ekran-instalatora-kafelki/silnik/instmenu.c').read_text()))
print('Android Auto nie zna:', brak, 'ukryte:', ukryte); sys.exit(brak != ukryte)
