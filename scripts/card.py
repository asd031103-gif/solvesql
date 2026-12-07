"""solvesql 풀이 기록을 프로필용 ERD 카드(sql.svg)로 그린다.
level*/ 아래 .sql 파일을 세고, 파일 머리의 '푼 날짜'로 오늘 푼 수·연속 일수를 계산한다.
사용: python scripts/card.py [출력경로]
"""
import datetime as dt, glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'sql.svg')
TODAY = dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).date()

O1, O2, O3, O4, O5, O6 = '#ffd08a', '#ffab2e', '#ff8c00', '#e06a00', '#a84a00', '#5c2a00'  # 형광 주황
LV = {1: O2, 2: O3, 3: O4, 4: O5, 5: O6}
GRAY, DARK = '#8b949e', '#57606a'
MONO = "ui-monospace,Consolas,monospace"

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

# ── 그리기 ──
el = []
def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def R(x, y, w, col, rx=0.6, h=None, cls=''):
    el.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h or w}" rx="{rx}" fill="{col}"' + (f' class="{cls}"' if cls else '') + '/>')
def T(x, y, s, col='#24292f', w='400', sz=12, a='start'):
    el.append(f'<text x="{x}" y="{y}" fill="{col}" style="font:{w} {sz}px {MONO}" text-anchor="{a}">{esc(s)}</text>')
def P(d, col, sw=2, dash='', cls=''):
    el.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else '') + (f' class="{cls}"' if cls else '') + '/>')

def icon(x, y):  # 픽셀 테이블 아이콘
    for i in range(3):
        for j in range(3): R(x + i * 4, y + j * 4, 3, '#fff', 0.3)
def pk(x, y):  # 픽셀 열쇠
    for px, py in [(0,0),(1,0),(0,1),(1,1),(2,1),(3,1),(4,1),(4,2)]: R(round(x + px * 2.2, 1), round(y + py * 2.2, 1), 2, '#d4a017', 0.2)
def fk(x, y):
    for px, py in [(0,1),(1,1),(2,1),(3,1),(2,0),(2,2)]: R(round(x + px * 2.2, 1), round(y + py * 2.2, 1), 2, GRAY, 0.2)

def table(x, y, w, name, rows, head):
    h = 26 + len(rows) * 20
    R(x + 4, y + 4, w, '#00000014', 4, h); R(x, y, w, '#fff', 4, h)
    el.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="none" stroke="{O4}" stroke-width="2"/>')
    R(x, y, w, head, 4, 24); R(x, y + 14, w, head, 0, 10); icon(x + 8, y + 6)
    T(x + 26, y + 16, name, '#fff', '700')
    for k, (kind, a, b, lv) in enumerate(rows):
        yy = y + 26 + k * 20
        if k: P(f'M{x + 1} {yy}H{x + w - 1}', '#f0e2cf', 1)
        if kind == 'PK': pk(x + 8, yy + 7)
        if kind == 'FK': fk(x + 8, yy + 7)
        T(x + 24, yy + 14, a); T(x + w - 10, yy + 14, b, GRAY, '400', 11, 'end')
        if lv:
            for i in range(min(by[lv], 15)): R(x + 84 + i * 8, yy + 6, 7, LV[lv], 1)

el.append(f'<text x="28" y="30" class="q">-- schema: solvesql_yubin</text>')
T(826, 30, f'{total} rows · {streak}d streak', O4, '600', 11, 'end')
table(40, 52, 230, 'solved', [('PK','id','INT',0),('','title','VARCHAR',0),('FK','level_id','INT',0),('','query','TEXT',0),('','solved_at','DATE',0)], O3)
table(360, 52, 250, 'levels', [('PK' if k == 1 else '', f'Lv.{k}', str(by[k]), k) for k in range(1, 6)], O4)
table(680, 52, 150, 'today', [('', 'solved', f'+{today_n}', 0), ('', 'streak', f'{streak}d', 0)], O2)

# 관계선: solved(N) ─< >─|| levels(1), 위로 데이터가 흐르는 점선 애니메이션
P('M270 138H315V100H360', O4); P('M270 130L280 138L270 146M282 130V146', O4); P('M350 92V108M354 92V108', O4)
P('M270 138H315V100H360', '#fff', 2, '3 12', 'flow')
P('M610 90H680', O2, 2, '4 3'); P('M610 90H680', O4, 2, '2 13', 'flow')
# 초록 동기화 표시등
R(692, 128, 8, '#3fb950', 4, cls='blink'); T(706, 136, 'auto-synced', GRAY, '400', 11)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="854" height="196" viewBox="0 0 854 196"><style>
.q{{font:700 15px {MONO};fill:{O3}}}
.flow{{animation:fl 1.2s linear infinite}}@keyframes fl{{to{{stroke-dashoffset:-15}}}}
.blink{{animation:bk 1.4s ease-in-out infinite}}@keyframes bk{{0%,100%{{opacity:.25}}50%{{opacity:1}}}}
</style>{''.join(el)}</svg>'''
open(OUT, 'w', encoding='utf-8').write(svg)
print(OUT, total, by, f'streak={streak}', f'today={today_n}')
