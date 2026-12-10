"""입간판 배너 템플릿 생성기 (1080x1920)
- 모든 템플릿이 같은 글자 칸 위치(기수 띠, 정보 카드 3줄)를 쓰므로 관리 화면 기본값 그대로 사용 가능
- 각 템플릿: <이름>_템플릿.png (빈 칸) / <이름>_예시.png (예시 글자)
"""
import base64, math, random, subprocess

W, H = 1080, 1920
logo_b64 = base64.b64encode(open('logo_transparent.png', 'rb').read()).decode()
LOGO_W = 360; LOGO_H = round(LOGO_W * 389 / 1492); LOGO_Y = 1334
CARD_X, CARD_W, CARD_H, CARD_GAP, CARD_Y0 = 70, 940, 118, 30, 870
ICON_R = 59
CARDS = [CARD_Y0 + i * (CARD_H + CARD_GAP) for i in range(3)]
BADGE_W, BADGE_H, BADGE_Y = 330, 104, 682
INK = '#1A1F2B'
KR = 'Noto Sans CJK KR'

# ------------------------------------------------------------------ 공통 부품
def icon_calendar(cx, cy):
    dots = ''.join(f'<circle cx="{cx-26+x}" cy="{cy-26+y}" r="3.6"/>' for y in (31, 43) for x in (14, 26, 38))
    return f'''<g transform="translate({cx-26},{cy-26})" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">
      <rect x="2" y="8" width="48" height="44" rx="7"/><line x1="2" y1="20" x2="50" y2="20"/>
      <line x1="14" y1="2" x2="14" y2="13"/><line x1="38" y1="2" x2="38" y2="13"/></g><g fill="#fff">{dots}</g>'''

def icon_pin(cx, cy):
    return f'''<g transform="translate({cx-22},{cy-30})"><path d="M22 2C11 2 3 10.5 3 21c0 14 19 33 19 33s19-19 19-33C41 10.5 33 2 22 2z" fill="none" stroke="#fff" stroke-width="5" stroke-linejoin="round"/>
      <circle cx="22" cy="21" r="7" fill="#fff"/></g>'''

def icon_people(cx, cy):
    return f'''<g transform="translate({cx-32},{cy-24})" fill="#fff">
      <circle cx="32" cy="12" r="10"/><path d="M14 46c0-11 8-19 18-19s18 8 18 19z"/>
      <circle cx="11" cy="17" r="7.5" opacity=".8"/><path d="M0 44c0-8 5-14 12-15-3 4-5 9-5 15z" opacity=".8"/>
      <circle cx="53" cy="17" r="7.5" opacity=".8"/><path d="M64 44c0-8-5-14-12-15 3 4 5 9 5 15z" opacity=".8"/></g>'''

def card(y, color, icon):
    cy = y + CARD_H / 2
    return f'''<rect x="{CARD_X}" y="{y}" width="{CARD_W}" height="{CARD_H}" rx="{CARD_H/2}" fill="#fff" fill-opacity=".95" filter="url(#shadow)"/>
    <rect x="{CARD_X}" y="{y}" width="{CARD_W}" height="{CARD_H}" rx="{CARD_H/2}" fill="none" stroke="{color}" stroke-opacity=".2" stroke-width="2"/>
    <circle cx="{CARD_X + ICON_R}" cy="{cy}" r="{ICON_R}" fill="{color}"/>{icon(CARD_X + ICON_R, cy)}'''

def wave_lines(color, y0=96, n=9, op=.05):
    out = []
    for i in range(n):
        y = y0 + i * 34
        out.append(f'<path d="M-20 {y} C 200 {y-26}, 380 {y+26}, 560 {y} S 920 {y-26}, 1100 {y}" fill="none" stroke="{color}" stroke-opacity="{op + 0.006*i:.3f}" stroke-width="2"/>')
    return '\n'.join(out)

def sea(c1, c2, c3, top=1778):
    return f'''
<path d="M0 {top} C 120 {top-16}, 230 {top+14}, 360 {top+2} S 600 {top-18}, 740 {top-2} S 960 {top+18}, 1080 {top-6} L 1080 1920 L 0 1920 Z" fill="{c1}"/>
<path d="M0 {top+34} C 150 {top+18}, 260 {top+52}, 420 {top+40} S 690 {top+18}, 830 {top+36} S 1000 {top+54}, 1080 {top+32} L 1080 1920 L 0 1920 Z" fill="{c2}"/>
<path d="M0 {top+78} C 160 {top+62}, 300 {top+94}, 470 {top+82} S 760 {top+60}, 900 {top+80} S 1040 {top+92}, 1080 {top+74} L 1080 1920 L 0 1920 Z" fill="{c3}"/>
<g fill="none" stroke="#fff" stroke-linecap="round" opacity=".5" stroke-width="3">
  <path d="M60 {top+12} q40 -10 80 0"/><path d="M470 {top+6} q50 -12 100 0"/><path d="M880 {top+12} q40 -10 80 0"/>
  <path d="M220 {top+48} q50 -12 100 0" opacity=".7"/><path d="M700 {top+44} q46 -10 92 0" opacity=".7"/></g>'''

# ------------------------------------------------------------------ 템플릿 조립
def build(t, sample=None):
    s = [f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">{''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in t['bg'])}</linearGradient>
  <linearGradient id="g1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t['line1'][0]}"/><stop offset="1" stop-color="{t['line1'][1]}"/></linearGradient>
  <linearGradient id="badge" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t['badge'][0]}"/><stop offset="1" stop-color="{t['badge'][1]}"/></linearGradient>
  <radialGradient id="glow" cx="{t.get('glow_cx', .82)}" cy=".80" r=".55">
    <stop offset="0" stop-color="{t['glow']}" stop-opacity="1"/><stop offset=".3" stop-color="{t['glow']}" stop-opacity=".5"/><stop offset="1" stop-color="{t['glow']}" stop-opacity="0"/></radialGradient>
  <filter id="shadow" x="-10%" y="-40%" width="120%" height="180%"><feDropShadow dx="0" dy="8" stdDeviation="12" flood-color="{t['shadow']}" flood-opacity=".15"/></filter>
  {t.get('defs', '')}
</defs>
<rect width="{W}" height="{H}" fill="url(#bg)"/>''']
    s.append(t.get('deco', ''))
    # 제목 3줄
    l1, l2, l3 = t['title']
    s.append(f'<text x="{W/2}" y="300" text-anchor="middle" font-family="{l1["font"]}" font-style="{l1.get("style","normal")}" font-weight="{l1["weight"]}" font-size="{l1["size"]}" letter-spacing="{l1.get("ls",-4)}" fill="url(#g1)">{l1["text"]}</text>')
    s.append(f'<text x="{W/2}" y="482" text-anchor="middle" font-family="{KR}" font-weight="900" font-size="{l2.get("size",150)}" letter-spacing="-6" fill="{l2["color"]}">{l2["text"]}</text>')
    s.append(f'<text x="{W/2}" y="636" text-anchor="middle" font-family="{KR}" font-weight="900" font-size="{l3.get("size",122)}" letter-spacing="-3" fill="{l3["color"]}">{l3["text"]}</text>')
    # 기수 띠
    bx = (W - BADGE_W) / 2
    s.append(f'''<g filter="url(#shadow)"><rect x="{bx}" y="{BADGE_Y}" width="{BADGE_W}" height="{BADGE_H}" rx="{BADGE_H/2}" fill="url(#badge)"/></g>
<rect x="{bx+6}" y="{BADGE_Y+6}" width="{BADGE_W-12}" height="{BADGE_H-12}" rx="{(BADGE_H-12)/2}" fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="2"/>''')
    # 정보 카드
    c1, c2, c3 = t['cards']
    s += [card(CARDS[0], c1, icon_calendar), card(CARDS[1], c2, icon_pin), card(CARDS[2], c3, icon_people)]
    # 아래 그림 + 로고
    s.append(f'<rect x="0" y="1400" width="{W}" height="520" fill="url(#glow)"/>')
    s.append(t['bottom'])
    s.append(f'<image x="{(W-LOGO_W)/2}" y="{LOGO_Y}" width="{LOGO_W}" height="{LOGO_H}" xlink:href="data:image/png;base64,{logo_b64}"/>')
    if sample:
        tx = CARD_X + ICON_R * 2 + 30
        s.append(f'<text x="{W/2}" y="{BADGE_Y + BADGE_H/2 + 23}" text-anchor="middle" font-family="{KR}" font-weight="900" font-size="64" fill="#fff">{sample["cohort"]}</text>')
        for i, k in enumerate(['when', 'place', 'who']):
            s.append(f'<text x="{tx}" y="{CARDS[i] + CARD_H/2 + 17}" font-family="{KR}" font-weight="700" font-size="48" letter-spacing="-1" fill="{INK}">{sample[k]}</text>')
    s.append('</svg>')
    return '\n'.join(s)

# ------------------------------------------------------------------ 1) 충무 활쏘기
def archery_bottom():
    rnd = random.Random(4)
    # 수묵 산 능선 3겹
    def ridge(y, amp, seed, color, op):
        r = random.Random(seed); pts = []; x = -20
        while x <= 1100:
            pts.append((x, y - amp * (0.5 + 0.5 * math.sin(x / 140 + seed)) - r.uniform(0, amp * .35))); x += 40
        d = 'M-20 1920 L' + ' L'.join(f'{a:.0f} {b:.0f}' for a, b in pts) + ' L1100 1920 Z'
        return f'<path d="{d}" fill="{color}" opacity="{op}"/>'
    out = [ridge(1640, 120, 1, '#B9A98F', .45), ridge(1720, 110, 2, '#7E6A52', .55), ridge(1800, 90, 3, '#3F3328', .85)]
    # 활터 과녁 (오른쪽 아래, 단순한 나무판)
    out.append('''<g transform="translate(838,1650)"><rect x="0" y="0" width="120" height="170" rx="4" fill="#F6EEDD" stroke="#5B4632" stroke-width="6"/>
      <rect x="32" y="50" width="56" height="70" fill="#8E1B2B"/><rect x="-6" y="168" width="12" height="60" fill="#5B4632"/><rect x="114" y="168" width="12" height="60" fill="#5B4632"/></g>''')
    # 날아가는 화살 3개
    for (x, y, a) in [(120, 1560, -6), (260, 1620, -3), (60, 1680, -1)]:
        out.append(f'''<g transform="translate({x},{y}) rotate({a})">
          <line x1="0" y1="0" x2="300" y2="0" stroke="#3F3328" stroke-width="5" stroke-linecap="round"/>
          <path d="M300 -9 L328 0 L300 9 Z" fill="#3F3328"/>
          <path d="M0 0 L-26 -14 L16 -2 Z M0 0 L-26 14 L16 2 Z" fill="#8E1B2B"/>
          <path d="M310 0 m40 0" stroke="none"/></g>''')
    # 바람 선
    out.append('<g stroke="#8E1B2B" stroke-opacity=".25" stroke-width="3" stroke-linecap="round" fill="none"><path d="M40 1600 h90"/><path d="M180 1660 h70"/><path d="M20 1720 h60"/></g>')
    return '\n'.join(out)

def archery_deco():
    # 은은한 각궁 곡선 (오른쪽 위)
    return '''<g fill="none" stroke="#8E1B2B" stroke-opacity=".07" stroke-width="22" stroke-linecap="round">
      <path d="M980 60 C 1120 200, 1120 420, 980 560 C 940 600, 900 610, 870 600"/></g>
      <circle cx="140" cy="200" r="150" fill="#B88A2B" opacity=".06"/>'''

ARCHERY = dict(
    name='2027_충무활쏘기', bg=[(0, '#FFFDF7'), (.6, '#F7F0E2'), (1, '#E9DCC3')],
    line1=('#B52A3A', '#7A1422'), badge=('#7A1422', '#B52A3A'), glow='#F3D9A4', shadow='#5B1A20',
    title=[dict(text='2027', font='Montserrat', style='italic', weight=800, size=176),
           dict(text='충무 활쏘기', color='#2B211A'), dict(text='과정', color='#8E1B2B')],
    cards=('#8E1B2B', '#A27A2A', '#3F3328'),
    deco=archery_deco() + wave_lines('#8E1B2B', op=.035), bottom=archery_bottom())

# ------------------------------------------------------------------ 2,3) 이순신 리더십 (거북선)
def turtle_ship(x, y, s, hull, roof, accent):
    """단순화한 거북선 실루엣 (x,y = 배 아래 중앙, s = 배율)"""
    g = [f'<g transform="translate({x},{y}) scale({s})">']
    # 노
    for i in range(9):
        ox = -200 + i * 48
        g.append(f'<line x1="{ox}" y1="-30" x2="{ox-26}" y2="40" stroke="{hull}" stroke-width="6" stroke-linecap="round"/>')
    # 선체
    g.append(f'<path d="M-290 -70 C -250 -20, 230 -20, 280 -80 L 300 -110 L 250 -100 C 200 -60, -220 -60, -270 -100 Z" fill="{hull}"/>')
    g.append(f'<path d="M-270 -100 C -220 -60, 200 -60, 250 -100 L 240 -130 L -255 -130 Z" fill="{hull}"/>')
    g.append(f'<rect x="-250" y="-128" width="490" height="12" fill="{accent}" opacity=".9"/>')
    # 등딱지 지붕
    g.append(f'<path d="M-245 -128 C -200 -230, 190 -235, 235 -128 Z" fill="{roof}"/>')
    # 지붕 육각 무늬 + 쇠못
    for row, yy in enumerate((-150, -175, -198)):
        span = 200 - row * 45
        for i in range(-4, 5):
            px = i * span / 4.5
            g.append(f'<path d="M{px:.0f} {yy-9} l8 5 v9 l-8 5 l-8 -5 v-9 z" fill="none" stroke="{accent}" stroke-opacity=".55" stroke-width="2"/>')
            g.append(f'<path d="M{px:.0f} {yy-16} l3 -10 l3 10 z" fill="{accent}" opacity=".8"/>')
    # 용머리
    g.append(f'<path d="M232 -150 C 260 -175, 300 -185, 320 -168 C 335 -156, 330 -140, 312 -136 L 290 -132 L 300 -122 L 270 -126 L 238 -128 Z" fill="{roof}"/>')
    g.append(f'<circle cx="305" cy="-160" r="4" fill="{accent}"/>')
    g.append(f'<path d="M318 -150 q14 4 20 -6" stroke="{accent}" stroke-width="3" fill="none"/>')
    # 깃발
    g.append(f'<line x1="-210" y1="-150" x2="-210" y2="-270" stroke="{hull}" stroke-width="5"/>')
    g.append(f'<path d="M-210 -268 L -150 -252 L -210 -232 Z" fill="{accent}"/>')
    g.append('</g>')
    return '\n'.join(g)

def yi_bottom(p):
    out = [f'<circle cx="{p["sun_x"]}" cy="1600" r="120" fill="{p["sun"]}" opacity=".9"/>',
           f'<circle cx="{p["sun_x"]}" cy="1600" r="170" fill="{p["sun"]}" opacity=".25"/>']
    # 먼 섬 실루엣
    out.append(f'<path d="M-20 1790 C 60 1740, 140 1730, 230 1760 C 280 1776, 320 1786, 360 1790 Z" fill="{p["island"]}" opacity=".55"/>')
    out.append(f'<path d="M760 1790 C 820 1748, 900 1736, 980 1752 C 1030 1762, 1070 1780, 1100 1790 Z" fill="{p["island"]}" opacity=".45"/>')
    out.append(turtle_ship(560, 1800, .92, p['hull'], p['roof'], p['accent']))
    out.append(sea(*p['sea'], top=1782))
    # 갈매기
    out.append(f'<g fill="none" stroke="{p["bird"]}" stroke-width="4" stroke-linecap="round" opacity=".6"><path d="M190 1520 q14 -14 28 0 q14 -14 28 0"/><path d="M270 1488 q10 -10 20 0 q10 -10 20 0"/></g>')
    return '\n'.join(out)

def yi_deco(color):
    # 학익진 느낌의 V자 점선 + 물결선
    dots = []
    for i in range(7):
        for sx in (-1, 1):
            dots.append(f'<circle cx="{540 + sx * (60 + i * 62)}" cy="{80 + i * 26}" r="7" fill="{color}" opacity=".08"/>')
    return '\n'.join(dots) + wave_lines(color, y0=120, op=.035)

YI_ELEM = dict(
    name='이순신리더십_초등', bg=[(0, '#FFFFFF'), (.55, '#EEF7FF'), (.85, '#D6ECFB'), (1, '#BFE0F6')],
    line1=('#E0533D', '#B8322B'), badge=('#E0533D', '#F08A3C'), glow='#FFE39A', shadow='#1E4F8F',
    title=[dict(text='이순신', font=KR, weight=900, size=150, ls=-4),
           dict(text='리더십 함양', color='#123E7C'), dict(text='초등 과정', color='#1E8F6E')],
    cards=('#2F6FD0', '#1E8F6E', '#E0533D'),
    deco=yi_deco('#2F6FD0'),
    bottom=yi_bottom(dict(sun='#FFD166', sun_x=860, island='#7FB7D9', hull='#7A4A2A', roof='#2F5D8A', accent='#F2C14E',
                          sea=('#5BB3EA', '#2F88D0', '#1C5FA8'), bird='#2F5D8A')))

YI_MID = dict(
    name='이순신리더십_중등', bg=[(0, '#FFFFFF'), (.55, '#EEF1F7'), (.85, '#D9DFEC'), (1, '#C4CCE0')],
    line1=('#B22234', '#7D1424'), badge=('#0F2A55', '#1F4E8F'), glow='#F7C98B', shadow='#0F2A55',
    title=[dict(text='이순신', font=KR, weight=900, size=150, ls=-4),
           dict(text='리더십 함양', color='#0F2A55'), dict(text='중등 과정', color='#B22234')],
    cards=('#1F4E8F', '#B22234', '#0F2A55'),
    deco=yi_deco('#0F2A55'),
    bottom=yi_bottom(dict(sun='#F2A65A', sun_x=860, island='#6E7FA3', hull='#3A2A20', roof='#1C2F52', accent='#D9A441',
                          sea=('#3A6EA5', '#22508A', '#112F5E'), bird='#1C2F52')))

SAMPLES = {
    '2027_충무활쏘기': dict(cohort='(1기)', when='2027. 4. 15.(목) 9:50 ~ 14:00', place='충무교육원 활터', who='○○초등학교 5·6학년 학생 25명'),
    '이순신리더십_초등': dict(cohort='(1기)', when='2027. 4. 15.(목) 9:50 ~ 14:00', place='충무교육원 강당', who='○○초등학교 5학년 학생 25명'),
    '이순신리더십_중등': dict(cohort='(1기)', when='2027. 4. 15.(목) 9:50 ~ 14:00', place='충무교육원 강당', who='○○중학교 2학년 학생 30명'),
}

if __name__ == '__main__':
    for t in (ARCHERY, YI_ELEM, YI_MID):
        for kind, sample in (('템플릿', None), ('예시', SAMPLES[t['name']])):
            svg = f"{t['name']}_{kind}.svg"; open(svg, 'w').write(build(t, sample))
            subprocess.run(['rsvg-convert', '-w', str(W), '-h', str(H), svg, '-o', svg.replace('.svg', '.png')], check=True)
    print('ok')
