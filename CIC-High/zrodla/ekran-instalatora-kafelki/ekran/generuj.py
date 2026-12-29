#!/usr/bin/env python3
"""Robi grafika.h: czcionka Inter, ikony i zaokraglenia jako maski 4-bitowe. python3 generuj.py [folder z Inter-*.otf]"""
import sys
from PIL import Image, ImageDraw, ImageFont
KAT = sys.argv[1] if len(sys.argv) > 1 else '/usr/share/fonts/opentype/inter'
ZNAKI = ''.join(map(chr, range(33, 127))) + 'ĄĆĘŁŃÓŚŹŻąćęłńóśźż·–’„”'
FONTY = [('F_TYTUL', 34, 'SemiBold', ZNAKI), ('F_DUZY', 26, 'SemiBold', ZNAKI), ('F_SREDNI', 20, 'Medium', ZNAKI),
         ('F_MALY', 16, 'Medium', ZNAKI), ('F_NICK', 12, 'Regular', ZNAKI), ('F_PROC', 48, 'SemiBold', '0123456789%')]
dane = bytearray(); wyj = []

def maska(im):
    """4 bity na piksel, wiersze od pelnego bajtu."""
    start = len(dane); w, h = im.size; p = im.load()
    for y in range(h):
        for x in range(0, w, 2):
            a = (p[x, y] * 15 + 127) // 255; b = (p[x + 1, y] * 15 + 127) // 255 if x + 1 < w else 0
            dane.append(a << 4 | b)
    return start

fw = []
for nazwa, px, waga, znaki in FONTY:
    f = ImageFont.truetype(f'{KAT}/Inter-{waga}.otf', px); asc = f.getmetrics()[0]; gl = []
    for z in sorted(znaki):
        x0, y0, x1, y1 = f.getbbox(z, anchor='ls')
        im = Image.new('L', (max(1, x1 - x0), max(1, y1 - y0)), 0)
        ImageDraw.Draw(im).text((-x0, -y0), z, font=f, fill=255, anchor='ls')
        gl.append((ord(z), x0, y0, im.width, im.height, round(f.getlength(z) * 16), maska(im)))
    cap = -f.getbbox('H', anchor='ls')[1]
    wyj.append(f'static const znak k{nazwa}[] = {{\n' + '\n'.join('    {%d, %d, %d, %d, %d, %d, %d},' % g for g in gl) + '\n};')
    fw.append(f'    {{k{nazwa}, {len(gl)}, {cap}, {round(f.getlength(" ") * 16)}}},')

def rysuj(n, S):
    im = Image.new('L', (100 * S, 100 * S), 0); d = ImageDraw.Draw(im); s = lambda *a: [v * S for v in a]
    L = lambda w, *a: (d.line(s(*a), fill=255, width=w * S), [d.ellipse(s(a[i] - w / 2, a[i + 1] - w / 2, a[i] + w / 2, a[i + 1] + w / 2), fill=255) for i in (0, 2)])
    if n == 'POBIERZ': L(8, 50, 18, 50, 58); L(8, 32, 44, 50, 62); L(8, 68, 44, 50, 62); L(8, 22, 82, 78, 82)
    if n == 'KOSZ':
        d.rounded_rectangle(s(28, 32, 72, 88), 7 * S, outline=255, width=7 * S); L(7, 20, 28, 80, 28); L(7, 42, 16, 58, 16)
        L(5, 43, 48, 43, 74); L(5, 57, 48, 57, 74)
    if n == 'SUWAKI':
        for y, x in ((26, 64), (50, 36), (74, 58)): L(6, 18, y, 82, y); d.ellipse(s(x - 11, y - 11, x + 11, y + 11), fill=255)
    if n == 'X': L(9, 27, 27, 73, 73); L(9, 73, 27, 27, 73)
    if n == 'WSTECZ': L(9, 24, 50, 78, 50); L(9, 24, 50, 46, 28); L(9, 24, 50, 46, 72)
    if n == 'RESTART':
        d.arc(s(20, 22, 80, 82), 0, 285, fill=255, width=8 * S); d.polygon(s(56, 8, 56, 44, 82, 26), fill=255)
    if n == 'ZEGAR': d.ellipse(s(18, 18, 82, 82), outline=255, width=8 * S); L(7, 50, 50, 50, 32); L(7, 50, 50, 63, 58)
    if n == 'KIEROWNICA':
        d.ellipse(s(16, 16, 84, 84), outline=255, width=9 * S); d.ellipse(s(40, 40, 60, 60), fill=255)
        L(7, 22, 50, 78, 50); L(7, 50, 50, 50, 78)
    if n == 'TELEFON':
        d.rounded_rectangle(s(30, 12, 70, 88), 9 * S, outline=255, width=7 * S); L(5, 45, 77, 55, 77)
    if n == 'START': d.polygon(s(34, 20, 34, 80, 82, 50), fill=255)
    if n == 'KARTA':
        d.rounded_rectangle(s(24, 14, 76, 86), 8 * S, outline=255, width=7 * S)
        for x in (40, 50, 60): L(5, x, 27, x, 40)
    if n == 'NAWI': d.polygon(s(50, 12, 80, 84, 50, 68, 20, 84), fill=255)
    if n == 'OK': L(10, 24, 52, 43, 71); L(10, 43, 71, 77, 31)
    if n == 'UWAGA': L(10, 50, 22, 50, 56); d.ellipse(s(43, 70, 57, 84), fill=255)
    if n == 'INFO': L(10, 50, 46, 50, 80); d.ellipse(s(43, 18, 57, 32), fill=255)
    return im

IK = ['POBIERZ', 'KOSZ', 'SUWAKI', 'X', 'WSTECZ', 'RESTART', 'ZEGAR', 'KIEROWNICA', 'TELEFON', 'START', 'KARTA', 'NAWI', 'OK', 'UWAGA', 'INFO']
R = lambda n: Image.LANCZOS
ik = []
for n in IK:
    g = rysuj(n, 8); ik.append([maska(g.resize((r, r), Image.LANCZOS)) for r in (88, 60)])
ROGI = [28, 24, 20, 16, 8]
rogi = []
for r in ROGI:
    im = Image.new('L', (r * 16, r * 16), 0); ImageDraw.Draw(im).ellipse((0, 0, r * 32 - 1, r * 32 - 1), fill=255)
    rogi.append((r, maska(im.resize((r, r), Image.BOX))))

with open(sys.path[0] + '/grafika.h', 'w') as o:
    o.write('/* Zrobione przez generuj.py, nie edytowac. Czcionka: Inter, SIL OFL 1.1 (CZCIONKA-OFL.txt). */\n#ifndef GRAFIKA_H\n#define GRAFIKA_H\n')
    o.write('typedef struct { unsigned short kod; signed char dx, dy; unsigned char w, h; unsigned short krok; unsigned adres; } znak;\n')
    o.write('typedef struct { const znak *z; int n, wys, odstep; } font;\n')
    o.write('\n'.join(wyj) + '\nenum { ' + ', '.join(f[0] for f in FONTY) + ' };\nstatic const font kFont[] = {\n' + '\n'.join(fw) + '\n};\n')
    o.write('enum { ' + ', '.join('I_' + n for n in IK) + ' };\n/* bok 88 i 60 */\nstatic const unsigned kIkona[][2] = {' + ', '.join('{%d, %d}' % tuple(a) for a in ik) + '};\n')
    o.write('/* cwiartki kola: promien, adres */\nstatic const unsigned kRog[][2] = {' + ', '.join('{%d, %d}' % a for a in rogi) + '};\n')
    o.write('static const unsigned char kMaska[] = {\n' + '\n'.join('    ' + ','.join(map(str, dane[i:i + 32])) + ',' for i in range(0, len(dane), 32)) + '\n};\n#endif\n')
print(len(dane), 'bajtow masek')
