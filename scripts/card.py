"""solvesql 풀이 기록을 프로필용 ERD 카드(sql.svg)로 그린다.
level*/ 아래 .sql 파일을 세고, 파일 머리의 '푼 날짜'로 오늘 푼 수·연속 일수를 계산한다.
사용: python scripts/card.py [출력경로]
"""
import datetime as dt, glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'sql.svg')
TODAY = dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).date()

N1, N2, N3, N4 = '#ffb347', '#ff9a1f', '#ff7a00', '#e85d00'  # 형광 주황
LV = {1: N1, 2: N2, 3: N3, 4: N4, 5: '#b84500'}
GRN = '#2fe37a'
GRAY, DARK = '#8b949e', '#57606a'
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono','Apple SD Gothic Neo','Malgun Gothic','Noto Sans KR',monospace"  # 프로필 전체 공통 글꼴

# ── 데이터 ──
solved = []
for f in glob.glob(os.path.join(ROOT, 'level*', '*.sql')):
    lv = int(os.path.basename(os.path.dirname(f))[5:])
    m = re.search(r'푼 날짜:\s*(\d{4}-\d{2}-\d{2})', open(f, encoding='utf-8').read())
    solved.append((lv, dt.date.fromisoformat(m.group(1)) if m else TODAY))
total = len(solved)
by = {k: sum(1 for l, _ in solved if l == k) for k in range(1, 6)}
days = {d for _, d in solved}
streak, cur = 0, TODAY
if cur not in days: cur -= dt.timedelta(days=1)
while cur in days: streak += 1; cur -= dt.timedelta(days=1)
today_n = sum(1 for _, d in solved if d == TODAY)

# ── 그리기 (미니멀 라이트: 얇은 테두리, 곡선 관계선 위로 점이 흐름) ──
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,'Apple SD Gothic Neo','Malgun Gothic','Noto Sans KR',sans-serif"
def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def t(x, y, s, col, w=400, sz=12, an='start', f=MONO): return f'<text x="{x}" y="{y}" fill="{col}" style="font:{w} {sz}px {f}" text-anchor="{an}">{esc(s)}</text>'
def r(x, y, w, h, col, rx=0, ex=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{col}"{ex}/>'
def blocks(x, y, lv, n): return ''.join(r(x + i * 9.5, y, 7, 7, LV[lv], 1.8) for i in range(min(n, 12)))
def curve(x1, y1, x2, y2): mx = (x1 + x2) / 2; return f"M{x1} {y1}H{mx}V{y2}H{x2}"  # 꺾인 직선 (픽셀 느낌)
def flowdot(path, dur): return f'<circle r="3" fill="{N3}"><animateMotion dur="{dur}s" repeatCount="indefinite" path="{path}"/></circle>'
def table(x, y, w, name, rows, accent, meta=''):
    # 줄마다 같은 칸에 맞춤: (키 칩) 이름 ........ 오른쪽 값
    h = 36 + len(rows) * 22
    keyed = any(kind for kind, *_ in rows)          # PK/FK 칸이 있는 표만 이름을 한 칸 띄움
    s = r(x, y, w, h, '#fff', 10, ' stroke="#f2dcc2" stroke-width="1"') + r(x, y, w, 3, accent, 1.5)
    s += f'<path d="M{x} {y + 34}H{x + w}" stroke="#f6e8d8"/>'
    s += r(x + 14, y + 12, 10, 10, accent, 3) + t(x + 32, y + 22, name, '#6e6259', 600, 13, f=SANS)
    if meta: s += t(x + w - 14, y + 22, meta, '#c0b3a3', 400, 10.5, 'end')
    for k, (kind, a, b, lv) in enumerate(rows):
        cy = y + 34 + k * 22 + 12
        if kind: s += r(x + 14, cy - 7, 24, 14, '#fff0dc' if kind == 'PK' else '#f1f3f5', 4) + t(x + 26, cy + 3.5, kind, N4 if kind == 'PK' else '#6e7781', 700, 9, 'middle')
        s += t(x + (46 if keyed else 16), cy + 4, a, '#1f2328', 400, 12)
        if lv: s += ''.join(r(x + 62 + i * 9.5, cy - 3.5, 7, 7, LV[lv], 1.8) for i in range(min(by[lv], 12)))
        s += t(x + w - 14, cy + 4, b, '#a0a8b0', 400, 11, 'end')
    return s
body = t(28, 30, '-- schema: solvesql_yubin', N3, 700, 14) + t(826, 30, f'{total} rows · {streak}d streak', '#8b949e', 400, 11, 'end')
body += table(40, 50, 220, 'solved', [('PK', 'id', 'int', 0), ('', 'title', 'varchar', 0), ('FK', 'level_id', 'int', 0), ('', 'query', 'text', 0), ('', 'solved_at', 'date', 0)], N3, '5 cols')
body += table(350, 50, 260, 'levels', [('', f'Lv.{k}', str(by[k]), k) for k in range(1, 6)], N4, f'{total} solved')
body += table(690, 50, 140, 'today', [('', 'solved', f'+{today_n}', 0), ('', 'streak', f'{streak}d', 0)], N1, 'live')
p1 = curve(260, 151, 350, 104); p2 = curve(610, 104, 690, 104)
body += f'<path d="{p1}" fill="none" stroke="{N2}" stroke-width="1.5"/><path d="{p2}" fill="none" stroke="{N1}" stroke-width="1.5" stroke-dasharray="3 4"/>'
body += flowdot(p1, 2.4) + flowdot(p2, 1.6)
body += f'<path d="M262 145l8 6l-8 6M272 145v12" stroke="{N2}" stroke-width="1.5" fill="none"/><path d="M342 98v12M346 98v12" stroke="{N2}" stroke-width="1.5"/>'
body += r(694, 138, 8, 8, GRN, 4, ' class="blink"') + t(708, 146, 'auto-synced', '#8b949e', 400, 11)
# ── 눈 (푸터와 같은 눈송이·쌓인 눈, 불규칙하게) ──
import random as _rnd
SNOW = ('#f2f8ff', '#dcecff', '#a9cdf0')
def snow_caps(x0, x1, y, seed):
    r = _rnd.Random(seed); o = ''; x = x0 + r.uniform(0, 6)
    while x < x1 - 6:
        if r.random() < .12: x += r.choice([14, 18, 24]); continue  # 군데군데 비움
        w = r.choice([6, 8, 9, 11, 13, 16, 20]); h = r.choice([3.5, 4, 4.5, 5, 5.5]); w = min(w, x1 - x)
        o += f'<rect x="{x:.1f}" y="{y - h + 1:.1f}" width="{w:.1f}" height="{h}" rx="2" fill="{SNOW[r.randint(0, 1)]}" stroke="{SNOW[2]}" stroke-width=".9"/>'
        x += w + r.choice([0, 0, 1, 3, 6, 10, 16])
    return o
def snow_flakes(W, H, n, seed):
    r = _rnd.Random(seed); o = ''
    for i in range(n):
        x = r.uniform(10, W - 10); s = r.choice([4, 5, 6]); dur = r.uniform(7, 12); dl = -r.uniform(0, dur)
        o += (f'<rect x="{x:.0f}" y="-8" width="{s}" height="{s}" rx="1.5" fill="{SNOW[i % 2]}" stroke="{SNOW[2]}" stroke-width=".9">'
              f'<animateTransform attributeName="transform" type="translate" values="0 0;{r.uniform(-20, 20):.0f} {H + 12}" dur="{dur:.1f}s" begin="{dl:.1f}s" repeatCount="indefinite"/></rect>')
    return o
body += ''.join(snow_caps(X0 + 4, X0 + Wd - 4, 50, X0) for X0, Wd in ((40, 220), (350, 260), (690, 140))) + snow_flakes(854, 206, 8, 5)

svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="854" height="206" viewBox="0 0 854 206"><style>'
       '.blink{animation:bk 1.4s ease-in-out infinite}@keyframes bk{0%,100%{opacity:.3}50%{opacity:1}}</style>' + body + '</svg>')
open(OUT, 'w', encoding='utf-8').write(svg)
print(OUT, total, by, f'streak={streak}', f'today={today_n}')
