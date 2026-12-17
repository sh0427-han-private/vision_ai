"""Data, verification arithmetic and responsive SVGs for one introductory note."""
from collections import Counter
from html import escape
from math import sqrt
from statistics import mean, stdev, variance


def fixtures():
    """Independent synthetic trials; paired rows preserve true wafer IDs."""
    return {
        'paired': (
            (3.6, 3.1), (3.7, 2.6), (4.2, 3.5), (4.1, 3.1),
            (4.1, 3.2), (4.3, 3.0), (4.9, 4.1), (4.3, 3.2),
        ),
        'welch': ((2.8, 3.1, 3.3, 4.1, 4.8, 5.9), (3.1, 3.2, 3.2, 3.4, 3.5, 3.6, 3.8)),
        'anova': (
            (4.0, 4.2, 4.4, 4.6, 4.8, 5.0),
            (3.1, 3.3, 3.5, 3.7, 3.9, 4.1),
            (3.8, 4.0, 4.2, 4.4, 4.6, 4.8),
        ),
    }


# Distribution values from SciPy 1.17.0; no runtime or build dependency.
# If the fixed teaching data change, regenerate these using
# ttest_rel, ttest_ind(equal_var=False), f_oneway, and t.ppf(.975, df).
PAIRED_P = 1.803658314183056e-5
PAIRED_Q = 2.364624251592784
WELCH_P = 0.2736033205930951
WELCH_Q = 2.515822616270515
ANOVA_P = 0.002093801400279705
GROUP_Q = 2.5705818356363146


def interval(estimate, se, critical):
    half_width = critical * se
    return estimate - half_width, estimate + half_width


def evaluate():
    data = fixtures()
    differences = tuple(a - b for a, b in data['paired'])
    n = len(differences)
    d, sd = mean(differences), stdev(differences)
    paired_se = sd / sqrt(n)

    a, b = data['welch']
    na, nb = len(a), len(b)
    va, vb = variance(a) / na, variance(b) / nb
    w = mean(a) - mean(b)
    welch_se = sqrt(va + vb)
    welch_df = (va + vb)**2 / (va**2 / (na-1) + vb**2 / (nb-1))

    groups = data['anova']
    means = tuple(map(mean, groups))
    n_total, k = sum(map(len, groups)), len(groups)
    grand = mean(x for g in groups for x in g)
    between = sum(len(g) * (mu-grand)**2 for g, mu in zip(groups, means))
    within = sum((x-mu)**2 for g, mu in zip(groups, means) for x in g)
    df_between, df_within = k-1, n_total-k
    ms_between, ms_within = between / df_between, within / df_within
    group_ci = tuple(interval(mu, stdev(g) / sqrt(len(g)), GROUP_Q)
                     for g, mu in zip(groups, means))
    return {
        'paired': dict(estimate=d, differences=differences, sd=sd, se=paired_se,
                       t=d / paired_se, df=n-1, p=PAIRED_P, ci=interval(d, paired_se, PAIRED_Q)),
        'welch': dict(estimate=w, mean_a=mean(a), mean_b=mean(b), sd_a=stdev(a), sd_b=stdev(b),
                      se=welch_se, t=w / welch_se, df=welch_df, p=WELCH_P,
                      ci=interval(w, welch_se, WELCH_Q)),
        'anova': dict(means=means, grand=grand, ss_between=between, ss_within=within,
                      ms_between=ms_between, ms_within=ms_within, df=(df_between, df_within),
                      f=ms_between / ms_within, p=ANOVA_P, group_ci=group_ci),
    }


BLUE, TEAL, GOLD = '#2454a6', '#11796c', '#965817'
INK, SOFT, LINE = '#203455', '#54647a', '#d4dfec'


def label(x, y, value, size=12, *, anchor='start', color=INK, bold=False):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
            f'text-anchor="{anchor}" font-weight="{700 if bold else 450}">{escape(str(value))}</text>')


def line(x1, y1, x2, y2, color=LINE, width=1, dash=''):
    dash_pattern = f' stroke-dasharray="{dash}"' if dash else ''
    return (f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{color}" stroke-width="{width}"{dash_pattern}/>')


def dot(x, y, color, r=4):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{color}"/>'


def diamond(x, y, color):
    corners = f'{x:.2f},{y-6} {x+6:.2f},{y} {x:.2f},{y+6} {x-6:.2f},{y}'
    return f'<polygon points="{corners}" fill="{color}" stroke="white" stroke-width="1"/>'


def figure(key, height, body, alt, caption):
    return (
        f'<figure class="study-diagram">'
        f'<svg data-plot="{key}" viewBox="0 0 360 {height}" role="img" aria-label="{escape(alt)}" '
        'style="display:block;width:100%;height:auto" font-family="Inter,Malgun Gothic,Noto Sans CJK KR,sans-serif">'
        f'{body}</svg><figcaption>{escape(caption)}</figcaption></figure>'
    )


def sampling_plot():
    boxes = ''
    for left, color, title in ((12, BLUE, '웨이퍼 W01'), (191, TEAL, '웨이퍼 W02')):
        boxes += f'<rect x="{left}" y="13" width="158" height="95" rx="8" fill="#eef4fa"/>'
        boxes += label(left+79, 32, title, 13, anchor='middle', bold=True)
        for i in range(50):
            boxes += dot(left+27+i % 10 * 11.4, 46+i // 10 * 8, color, 2.1)
        boxes += label(left+79, 96, '프레임 50장 → 웨이퍼 값 1개', 9.7, anchor='middle')
    return figure('sampling', 147, boxes + label(180, 130, '프레임 100장 ≠ 독립 웨이퍼 100개', 13,
                  anchor='middle', bold=True),
                  '서로 다른 두 웨이퍼에 각각 프레임 50장씩 묶여 있지만 웨이퍼는 두 개',
                  '원자료 100장을 한 웨이퍼당 값 하나로 요약하면 관측 단위는 웨이퍼 2개입니다. 두 웨이퍼도 채취 설계가 독립적이라는 전제에서만 n=2로 셉니다.')


def axis_map(low, high, start=100, end=342):
    return lambda v: start + (v-low) / (high-low) * (end-start)


def x_axis(x, y, ticks, title):
    return (line(x(ticks[0]), y, x(ticks[-1]), y, SOFT)
            + ''.join(line(x(tick), y, x(tick), y+5, SOFT) +
                      label(x(tick), y+18, f'{tick:g}', 10.5, anchor='middle', color=SOFT)
                      for tick in ticks)
            + label(220, y+35, title, 10.5, anchor='middle', color=SOFT))


def strip_plot(key, rows, ticks, guide, alt, caption):
    x = axis_map(ticks[0], ticks[-1])
    base = 37 + len(rows) * 29
    body = ''
    if guide is not None:
        body += line(x(guide), 20, x(guide), base, LINE, 1.7, '4 3')
        body += label(x(guide), 14, f'전체 평균 {guide:.2f}' if key == 'anova' else '같은 평균 4.0',
                      10.5, anchor='middle', color=SOFT)
    for i, (name, values, color) in enumerate(rows):
        y = 40 + i*29
        body += label(7, y+4, name, 11.5, bold=True)
        body += line(x(ticks[0]), y, x(ticks[-1]), y)
        counts = Counter(values)
        seen = Counter()
        for value in values:
            # Same horizontal value, separate wafers. This makes the
            # repeated 3.2 μm observations on the Welch strip countable.
            offset = (seen[value] - (counts[value] - 1) / 2) * 9
            body += dot(x(value), y + offset, color)
            seen[value] += 1
        body += diamond(x(mean(values)), y-7, color)
    body += x_axis(x, base, ticks, '웨이퍼별 평균 절대 오차 (μm)')
    return figure(key, base+40, body, alt, caption)


def spread_plot():
    return strip_plot('spread', (('좁은 표본', (3.8, 4.0, 4.2), BLUE),
                                 ('넓은 표본', (2.8, 4.0, 5.2), TEAL)),
                      (2.5, 3, 3.5, 4, 4.5, 5, 5.5), 4,
                      '두 표본은 평균이 4.0으로 같지만 한 표본이 더 넓게 퍼져 있다',
                      '같은 표본평균 4.0 μm, 서로 다른 표본표준편차 0.2 μm와 1.2 μm. 원은 서로 다른 웨이퍼, 마름모는 평균입니다.')


def paired_plot(pairs):
    scale = lambda value: 25 + (5.1-value) * 57
    xs = (92, 272)
    body = label(5, 12, '오차 (μm)', 10, color=SOFT)
    for value in (3, 4, 5):
        y = scale(value)
        body += line(52, y, 309, y) + label(44, y+4, value, 10, anchor='end', color=SOFT)
    for a, b in pairs:
        body += line(xs[0], scale(a), xs[1], scale(b), '#7d93ad', 1.2)
    for a, b in pairs:
        body += dot(xs[0], scale(a), BLUE, 3.6) + dot(xs[1], scale(b), TEAL, 3.6)
    body += label(xs[0], 187, '기존 A', 12, anchor='middle', color=BLUE, bold=True)
    body += label(xs[1], 187, '변경 B', 12, anchor='middle', color=TEAL, bold=True)
    return figure('paired', 199, body, '같은 웨이퍼의 A와 B 오차 8쌍을 연결했으며 모두 B가 낮다',
                  '한 선이 같은 웨이퍼입니다. 값이 같은 점은 겹칠 수 있습니다. 두 집단의 점을 임의로 이어 붙인 그림이 아닙니다.')


def interval_plot(results):
    x = axis_map(-1, 2, start=92)
    body = line(x(0), 25, x(0), 117, SOFT, 1.5, '3 3')
    body += line(x(1), 25, x(1), 117, GOLD, 1.5, '3 3')
    body += label(x(0), 16, '차이 없음', 10.5, anchor='middle', color=SOFT)
    body += label(x(1), 16, '최소 목표 +1', 10.5, anchor='middle', color=GOLD, bold=True)
    for i, (name, key, color) in enumerate((('대응', 'paired', BLUE), ('독립 Welch', 'welch', TEAL))):
        y = 49+i*39
        estimate = results[key]['estimate']
        lo, hi = results[key]['ci']
        body += label(5, y+4, name, 11.5, bold=True)
        body += line(x(lo), y, x(hi), y, color, 3)
        body += line(x(lo), y-6, x(lo), y+6, color, 1.6) + line(x(hi), y-6, x(hi), y+6, color, 1.6)
        body += diamond(x(estimate), y, color)
    body += x_axis(x, 118, (-1, 0, 1, 2), '평균 오차 개선 A − B (μm)')
    return figure('intervals', 160, body,
                  '대응 신뢰구간 0.712에서 1.138은 목표 1을 걸치고, Welch 신뢰구간 음의 0.639에서 1.839는 0을 걸침',
                  '마름모는 추정 효과, 가로선은 95% 신뢰구간입니다. 대응과 Welch 표시는 서로 별개의 가상 실험입니다.')


def formula(tex, mathml, spoken):
    # Native MathML remains legible if the shared site's MathJax CDN is down.
    # Keep the TeX alongside it as a source annotation.
    return (
        f'<div class="equation"><math display="block" aria-label="{escape(spoken)}">'
        f'<semantics><mrow>{mathml}</mrow><annotation encoding="application/x-tex">'
        f'{escape(tex)}</annotation></semantics></math></div>'
    )


def display_ci(bounds, digits=3):
    return '[' + ', '.join(f'{v:+.{digits}f}'.replace('-', '−') for v in bounds) + ']'


def make_statistics_note(section, table, callout):
    source = fixtures()
    results = evaluate()
    pairs, (a, b), groups = source['paired'], source['welch'], source['anova']
    paired, welch, anova = results['paired'], results['welch'], results['anova']
    m = ('낮음', '중간', '높음')
    def data_table(name, headings, rows):
        return table(headings, rows).replace(
            '<div class="table-wrap">',
            f'<div class="table-wrap" role="region" aria-label="{escape(name)}" tabindex="0">', 1)
    sections = [
        section('sampling', '무엇을 한 개로 셀까요? 모집단과 표본', '''
<p>웨이퍼 검사에 새 경계 측정 방식을 쓰면 오차가 얼마나 줄어들까요? 이 장에서는 기준 위치와 예측 위치의 차이에서 부호를 떼고, 프레임별 절대 오차의 평균을 <strong>웨이퍼당 한 값(μm)</strong>으로 기록합니다. 작을수록 기준에 가깝습니다. 아래 세 비교는 모두 같은 지표를 쓰는 <strong>서로 별개의 가상 실험</strong>이며, 실제 생산 데이터나 장비 성능을 뜻하지 않습니다.</p>
<p><strong>모집단(Population)</strong>은 우리가 결과를 적용하려는 전체입니다. 예를 들어 특정 제품과 카메라 조건에서 앞으로 검사할 웨이퍼들입니다. <strong>표본(Sample)</strong>은 그중 평가를 위해 고른 웨이퍼입니다. 특정 장비나 한 로트에서만 뽑았다면 그 표본으로 다른 장비나 제품까지 대표한다고 말할 수 없습니다.</p>



<p>같은 웨이퍼의 영상은 소재·촬영 위치·조명을 공유합니다. 서로 닮은 프레임을 독립 표본처럼 세면 표준오차가 지나치게 작아질 수 있습니다. 예를 들어 한 웨이퍼에서 100장을 얻어도 <strong>웨이퍼가 하나</strong>라는 사실은 바뀌지 않습니다.</p>
''' + callout('관측 단위와 실험 단위는 다를 수 있습니다',
              '표에서는 웨이퍼별로 한 값을 읽지만, 조명 설정을 로트 전체에 한 번 배정했다면 처치를 받은 실험 단위는 로트입니다. 웨이퍼도 같은 로트·설비·시간대 안에서 닮을 수 있습니다. 이런 설계에서는 독립 단위를 다시 정의하거나 군집을 반영한 분석을 해야 합니다.')),
        section('describe', '같은 평균도 다릅니다: 표준편차와 표준오차', '''
<p><strong>표본평균</strong>은 가운데 수준을 요약합니다. <strong>표본표준편차(SD, Standard Deviation)</strong>는 개별 웨이퍼 값이 평균 주변에서 얼마나 퍼지는지 보여 줍니다. 위 그림처럼 평균이 같아도 오차가 흔들리는 정도는 다를 수 있어, 평균과 함께 원자료 점을 봅니다.</p>


<p><strong>표준오차(SE, Standard Error)</strong>는 한 웨이퍼의 퍼짐이 아니라, 같은 방식으로 표본을 다시 뽑아 <em>평균을 낼 때</em> 그 평균치가 얼마나 달라질지 나타냅니다. 독립 표본의 한 평균을 구할 때 추정한 표준오차는 표본표준편차를 표본 수의 제곱근으로 나눈 값입니다. 프레임 수를 독립 웨이퍼 수 대신 넣으면 안 되는 이유입니다.</p>
''' + formula(r'\mathrm{SE}(\bar x)=s/\sqrt n',
                '<mi>SE</mi><mo>(</mo><mover><mi>x</mi><mo>¯</mo></mover><mo>)</mo><mo>=</mo>'
                '<mfrac><mi>s</mi><msqrt><mi>n</mi></msqrt></mfrac>',
                '평균의 표준오차는 표본표준편차를 독립 표본 수의 제곱근으로 나눈 값') +
        callout('보고할 것', '평균과 퍼짐에 더해 웨이퍼 수, 어떤 로트·설비에서 뽑았는지, 측정 지표와 단위, 분석에서 제외한 기준을 같이 남깁니다.')),
        section('paired', '같은 웨이퍼에 A·B를 적용했다면: 대응 t 검정', '''
<p>동일한 웨이퍼와 프레임에 기존 방식 A와 변경 방식 B를 적용했다고 가정합니다. 웨이퍼마다 난이도가 다르므로 <strong>같은 웨이퍼 안에서</strong> A에서 B를 뺍니다. 양수는 B의 오차가 더 작다는 뜻입니다. 짝은 결과를 보기 전에 웨이퍼 ID로 고정하며, 크기순으로 정렬해 짝을 만들지 않습니다.</p>
''' +
        '<p class="small">표의 모든 오차와 차이 단위: μm</p>' +
        data_table('같은 웨이퍼에서 잰 A와 B 오차', ['웨이퍼', 'A', 'B', 'A − B'],
              [(f'W{i:02}', f'{before:.1f}', f'{after:.1f}', f'{d:+.1f}')
               for i, ((before, after), d) in enumerate(zip(pairs, paired['differences']), 1)]) +
        f'''
<p>첫 행은 3.6 − 3.1 = +0.5 μm입니다. 8개의 차이 평균은 <strong>+{paired['estimate']:.3f} μm</strong>, 차이의 표준편차는 {paired['sd']:.3f} μm, 표준오차는 {paired['se']:.3f} μm입니다. 대응 t 검정(Paired t-test)은 이 <strong>차이 8개</strong>의 모집단 평균이 0이라는 귀무가설을 검정합니다.</p>
''' + formula(r't=\frac{\bar d-0}{s_d/\sqrt{n}},\quad \mathrm{df}=n-1',
                '<mi>t</mi><mo>=</mo><mfrac><mrow><mover><mi>d</mi><mo>¯</mo></mover><mo>−</mo><mn>0</mn></mrow>'
                '<mrow><msub><mi>s</mi><mi>d</mi></msub><mo>/</mo><msqrt><mi>n</mi></msqrt></mrow></mfrac>'
                '<mo>,</mo><mspace width="1em"/><mi>df</mi><mo>=</mo><mi>n</mi><mo>−</mo><mn>1</mn>',
                't는 평균 차이를 차이의 표준오차로 나눈 값이고 자유도는 짝 수 빼기 1') +
        f'''<p>이 가상 표본은 t({paired['df']}) = {paired['t']:.3f}, 양측 p = {paired['p']:.8f}, 평균 개선의 95% 신뢰구간은 <strong>{display_ci(paired['ci'])} μm</strong>입니다. 검정의 p값은 차이 0이라는 가정과 검정 조건 아래, 관측한 통계량만큼 또는 그보다 극단적인 값이 나올 확률입니다. 가정이 참일 확률은 아닙니다.</p>
<p><strong>조건:</strong> 짝과 짝은 서로 독립이어야 합니다. 이처럼 표본이 적으면 A와 B 각각보다 <strong>차이의 분포</strong>가 대략 정규형에 가까운지, 한쪽으로 심하게 치우치거나 극단값이 없는지 확인합니다.</p>
'''),
        section('welch', '서로 다른 웨이퍼라면: 독립 Welch t 검정', '''
<p>이번에는 A를 평가한 웨이퍼 6개와 B를 평가한 별도 웨이퍼 7개를 비교합니다. 서로 다른 개체이므로 대응 차이는 만들지 않습니다. <strong>Welch t 검정(Welch’s t-test)</strong>은 두 독립 집단의 모집단 평균을 비교하되, 집단마다 분산이 같다고 가정하지 않습니다.</p>
''' + data_table('독립 두 집단의 오차 관측값', ['집단 · n', '원자료 (μm)', '평균 · SD (μm)'], [
            (f'기존 A · {len(a)}', ' · '.join(f'{v:.1f}' for v in a), f'{welch["mean_a"]:.2f} · {welch["sd_a"]:.2f}'),
            (f'변경 B · {len(b)}', ' · '.join(f'{v:.1f}' for v in b), f'{welch["mean_b"]:.2f} · {welch["sd_b"]:.2f}'),
        ]) +
        formula(r'\mathrm{SE}=\sqrt{s_A^2/n_A+s_B^2/n_B},\quad t=\frac{\bar x_A-\bar x_B}{\mathrm{SE}}',
                '<mi>SE</mi><mo>=</mo><msqrt><mrow>'
                '<mfrac><msubsup><mi>s</mi><mi>A</mi><mn>2</mn></msubsup><msub><mi>n</mi><mi>A</mi></msub></mfrac><mo>+</mo>'
                '<mfrac><msubsup><mi>s</mi><mi>B</mi><mn>2</mn></msubsup><msub><mi>n</mi><mi>B</mi></msub></mfrac></mrow></msqrt>'
                '<mo>,</mo><mspace width=".6em"/><mi>t</mi><mo>=</mo><mfrac><mrow>'
                '<msub><mover><mi>x</mi><mo>¯</mo></mover><mi>A</mi></msub><mo>−</mo>'
                '<msub><mover><mi>x</mi><mo>¯</mo></mover><mi>B</mi></msub></mrow><mi>SE</mi></mfrac>',
                'Welch 표준오차는 두 집단의 분산을 각 크기로 나눈 값을 더해 제곱근을 취하고, t는 평균 차이를 이 표준오차로 나눈 값') +
        f'''
<p>두 평균의 차이 A − B는 <strong>+{welch['estimate']:.2f} μm</strong>입니다. 표준오차는 {welch['se']:.3f} μm이고, Welch가 두 집단의 퍼짐과 크기를 반영한 근사 자유도는 {welch['df']:.3f}입니다. t = {welch['t']:.3f}, 양측 p = {welch['p']:.4f}, 95% 신뢰구간은 <strong>{display_ci(welch['ci'])} μm</strong>입니다.</p>
<p><strong>조건:</strong> 집단 사이와 집단 내부에서 관측 단위가 독립이어야 합니다. 분산이 달라도 괜찮지만, 소표본에서 심한 비대칭·극단값 또는 설비와 처리 방식이 얽힌 설계까지 해결하지는 않습니다. 예를 들어 A를 설비 1, B를 설비 2에서만 측정했다면 방식과 설비의 효과를 떼어 설명할 수 없습니다.</p>
'''),
        section('intervals', '유의하다고 바로 변경할까요? 효과 크기와 95% 신뢰구간', '''
<p><strong>효과 크기(Effect Size)</strong>는 얼마나 바뀌었는지를 말합니다. 여기서는 평균 오차가 몇 μm 줄었는지, 원래 단위로 봅니다. <strong>신뢰구간</strong>은 그 추정에 얼마나 불확실성이 있는지 보여 줍니다. 같은 절차로 독립 표본을 반복해 95% 구간을 만들면, 가정이 맞을 때 장기적으로 그 구간의 약 95%가 고정된 참 평균 차이를 포함합니다. 이미 계산한 구간에 참값이 들어 있을 확률이 95%라는 뜻은 아닙니다.</p>


<dl>
<dt><strong>대응 비교: 개선은 보이지만 실무 최소 목표는 아직 불확실합니다.</strong></dt>
<dd>이 실험에서 0은 구간 밖이지만, 실험 전에 정했다고 가정한 <strong>+1.00 μm</strong> 목표선은 구간 안에 있습니다. 개선이 없다는 가정과 맞지 않는다는 것과, 개선 폭이 최소 1.00 μm 이상이라는 근거를 얻었다는 것은 다릅니다.</dd>
<dt><strong>독립 비교: 개선과 악화 양쪽이 모두 가능합니다.</strong></dt>
<dd>0을 포함하는 넓은 구간은 차이가 없다는 증명이 아닙니다. 동등함을 판단하려면 먼저 의미 없는 차이의 범위를 정하고, 별도 동등성 설계·분석을 해야 합니다.</dd>
</dl>
''' + callout('검정 전에 정하세요', '평가 지표, 실무에서 의미 있는 최소 개선폭, 독립 단위, 배정과 비교 방법을 먼저 결정합니다. 실제 도입은 별도 로트 검증과 처리 속도, 미검·과검 비용도 함께 봅니다.')),
        section('anova', '세 조건 비교: 일원 분산분석', '''
<p>새 가상 실험에서 조명 세기만 낮음·중간·높음으로 바꾸고, <strong>각 웨이퍼를 조건 하나에만 배정</strong>합니다. 조건별 독립 웨이퍼는 각각 6개입니다. <strong>일원 ANOVA</strong>는 한 요인의 여러 수준에서 모집단 평균이 모두 같다는 가정을 검사합니다.</p>
''' +
        data_table('조명별 오차 관측값', ['조명', '오차 (μm)', '평균과 95% 구간 (μm)'],
              [(f'<span style="white-space:nowrap">{name}</span>',
                ' · '.join(f'{v:.1f}' for v in group[:3]) + '<br>' +
                ' · '.join(f'{v:.1f}' for v in group[3:]),
                f'<strong>{mu:.2f}</strong><br>{display_ci(ci).replace("+", "")}')
               for name, group, mu, ci in zip(m, groups, anova['means'], anova['group_ci'])]) +
        '''
<p>집단 사이는 조건별 평균이 전체 평균에서 얼마나 떨어졌는지, 집단 안은 각 웨이퍼가 자기 집단 평균에서 얼마나 떨어졌는지 나타냅니다. 거리의 제곱을 더한 다음 자유도로 나눕니다. 조건 수는 3이고 웨이퍼는 18개이므로, 집단 사이 자유도는 3 − 1 = 2, 집단 안 자유도는 18 − 3 = 15입니다. 이 두 평균제곱을 나눈 값이 F입니다.</p>
''' + data_table('분산분석표', ['변동', '제곱합 (μm²)', '자유도', '평균제곱 (μm²)'],
              [('집단 사이', f'{anova["ss_between"]:.2f}', anova['df'][0], f'{anova["ms_between"]:.2f}'),
               ('집단 안', f'{anova["ss_within"]:.2f}', anova['df'][1], f'{anova["ms_within"]:.2f}')]) +
        f'''
<p><strong>F(2, 15) = 1.34 ÷ 0.14 = {anova['f']:.3f}, p = {anova['p']:.6f}</strong>입니다. 세 모집단 평균이 모두 같다는 가정과 맞지 않습니다. <strong>어느 쌍이 다른지, 얼마나 다른지는 이 결과만으로 알 수 없습니다.</strong> 위 표의 개별 평균 구간은 기술용이며 서로 빼거나 겹침을 보아 사후 쌍 비교를 판정하는 도구가 아닙니다.</p>
<p>낮음–중간, 낮음–높음, 중간–높음을 각각 보정 없이 5%로 검정하면 여러 번 기회를 주므로 하나라도 잘못 차이가 난다고 결론낼 위험이 커집니다. 모든 쌍을 비교하려면 고전 ANOVA 가정에 맞는 <strong>Tukey 사후 비교</strong>나, 세 비교에서 각 기준을 0.05/3으로 나누는 <strong>Bonferroni 보정</strong>처럼 묶음의 오류율을 다루는 방법을 씁니다. 보정한 구간 및 차이의 크기도 확인합니다.</p>
<p><strong>조건:</strong> 관측 단위는 독립이고, 고전 일원 ANOVA는 각 조건에서 잔차가 대체로 정규형이며 분산이 비슷하다고 가정합니다. 같은 웨이퍼에 세 조건을 모두 적용했다면 이 독립군 방법을 그대로 쓰지 않습니다. 조건 배정·실제 표본 수집 설계 없이 조명 변화가 오차의 원인이라고 단정하지 않습니다.</p>
'''),
        section('choose', '어떤 방법으로 시작할지 30초 점검', data_table('실험 설계와 검정 방법',
            ['설계에서 보이는 것', '입문 방법', '먼저 확인할 것'], [
            ('같은 웨이퍼에 A와 B', '대응 t 검정', '같은 ID의 차이, 독립적인 짝'),
            ('서로 다른 웨이퍼를 A와 B로 나눔', 'Welch 독립 t 검정', '그룹·설비·시간이 뒤섞이지 않았는지'),
            ('서로 다른 웨이퍼를 3개 이상 조건에 배정', '일원 ANOVA', '유사한 잔차 분산과 사후 비교 계획'),
            ('한 로트에서 여러 웨이퍼 또는 같은 웨이퍼에 3회 이상', '이 장의 독립군 검정을 바로 쓰지 않음', '실제 배정 단위, 군집·반복 측정 구조'),
        ]) + '''
<p>심한 비대칭, 서로 다른 분산의 다집단, 로트·설비 군집, 시간 의존성, 이진 불량률은 이 입문 장의 세 검정이 그대로 맞지 않을 수 있습니다. 질문에 따라 강건한 추정, 군집 단위 재표본, 반복 측정·혼합효과 모형, 비율 분석을 별도로 공부합니다.</p>
<p>이어서 <a href="training.html#split">학습·평가: 독립성을 지키는 분할</a>과 <a href="prml.html#ch1">PRML: 확률·불확실성의 다른 관점</a>을 읽어 보세요. 이 장의 95% 구간은 빈도주의 절차이며, PRML에서 다루는 베이즈 사후 신용구간과 해석이 다릅니다.</p>
''' + f'''
<h4>가상 수치 재현 · SciPy가 있는 Python 환경</h4>
<pre><code>from scipy import stats
pairs = {list(pairs)}
a, b = zip(*pairs)
paired = stats.ttest_rel(a, b)
welch = stats.ttest_ind({list(a)}, {list(b)}, equal_var=False)
anova = stats.f_oneway({list(groups[0])}, {list(groups[1])}, {list(groups[2])})
print(paired, paired.confidence_interval())
print(welch, welch.confidence_interval())
print(anova)</code></pre>
<p>본문 표와 도형은 고정된 가상 수치로 만들었습니다. p값과 t분포 임계값은 SciPy 1.17.0에서 검산했으며, 사이트를 읽거나 빌드할 때 SciPy는 필요하지 않습니다.</p>
'''),
    ]
    first_a, first_b = pairs[0]
    first_difference = first_a - first_b
    anova_plot = strip_plot(
        'anova', tuple((f'{name} · n={len(group)}', group, color)
                       for name, group, color in zip(m, groups, (BLUE, TEAL, GOLD))),
        (3, 3.5, 4, 4.5, 5, 5.5), anova['grand'],
        '조명 낮음 중간 높음에서 웨이퍼 점 각각 6개와 그룹 평균 4.5, 3.6, 4.3',
        '점은 서로 다른 웨이퍼, 마름모는 조건 평균, 점선은 전체 평균 4.13 μm입니다. 한 조건 안의 퍼짐과 세 조건 평균의 벌어짐을 비교합니다.')
    quick = {
        'sampling': ('무엇을 한 개로 세는지', f'''
<p class="eyebrow">먼저 쉽게 → 자세한 계산</p>
<p><strong>질문: 새 검사 방법을 쓰면 웨이퍼의 경계를 더 정확히 찾을까요?</strong> 웨이퍼는 반도체를 만드는 얇은 원판입니다. 사진에서 새 방법이 찾은 경계가 기준 위치에 가까울수록 오차가 작아요. 한 가상 예에서 같은 웨이퍼의 오차가 기존 방법 A에서 <strong>{first_a:.1f} μm</strong>, 새 방법 B에서 <strong>{first_b:.1f} μm</strong>였습니다. μm는 아주 작은 길이를 재는 단위예요.</p>
<p><strong>사진을 더 찍어도 웨이퍼가 늘지는 않아요.</strong> 같은 웨이퍼를 100장 찍으면 그 웨이퍼의 값을 더 안정적으로 잴 수는 있지만, 서로 다른 웨이퍼 100개를 본 건 아니에요. 아래처럼 웨이퍼 두 개를 각각 50장 찍었다면 사진은 100장, 웨이퍼는 두 개예요.</p>
{sampling_plot()}
<h4>조건이 달라지면 비교 방법도 달라져요</h4>
<ul>
<li><strong>같은 웨이퍼</strong>에 A·B를 둘 다 썼나요? 웨이퍼마다 A에서 B를 빼요. <a href="#paired">대응 비교 보기</a></li>
<li><strong>서로 다른 웨이퍼</strong>를 A군·B군으로 나눴나요? 두 무리의 평균을 봐요. <a href="#welch">독립 비교 보기</a></li>
<li><strong>세 가지 이상 조건</strong>에 서로 다른 웨이퍼를 나눴나요? 전체에서 평균이 다른 조건이 있는지 먼저 봐요. <a href="#anova">세 조명 조건 비교 보기</a></li>
</ul>
<p>어느 구역이든 <strong>쉽게 보기</strong>만 읽어도 흐름이 이어져요. 그 아래 <strong>자세히 보기</strong>를 열면 계산과 전제가 나옵니다. <a href="#describe">평균과 퍼짐</a> · <a href="#intervals">개선 폭과 목표</a></p>
'''),
        'describe': ('표준편차와 표준오차의 차이, 계산식', '''
<p><strong>질문: 평균이 같으면 두 무리도 같을까요?</strong> 두 무리 모두 평균 오차는 4.0 μm예요. 그래도 점들이 4.0 근처에 모인 무리와 멀리까지 퍼진 무리는 달라요.</p>
''' + spread_plot() + '''
<p><strong>표준편차</strong>는 점 하나하나가 얼마나 퍼졌는지, <strong>표준오차</strong>는 웨이퍼를 다시 골라 평균을 냈을 때 그 평균이 얼마나 흔들릴지 보여 줘요. 같은 사진을 여러 번 세는 것과 서로 다른 웨이퍼를 더 조사하는 건 다릅니다.</p>
'''),
        'paired': ('차이 8개로 t·p·신뢰구간을 구하는 법', f'''
<p><strong>질문: 같은 웨이퍼에서는 새 방법이 얼마나 나았을까요?</strong> 웨이퍼마다 원래 난이도가 다를 수 있으니, 같은 웨이퍼에 두 방법을 써 보고 짝 안에서 비교해요. 그래프에서 선 하나가 웨이퍼 하나예요.</p>
{paired_plot(pairs)}
<ol>
<li>첫 웨이퍼에서 A는 {first_a:.1f} μm, B는 {first_b:.1f} μm입니다.</li>
<li><strong>{first_a:.1f} − {first_b:.1f} = +{first_difference:.1f} μm.</strong> 양수이므로 이 웨이퍼에서 B의 오차가 더 작았어요.</li>
<li>나머지도 같은 방법으로 빼면 <strong>8쌍에서 차이 8개</strong>가 나와요. 평균 개선 폭은 <strong>{paired['estimate']:.3f} μm</strong>입니다.</li>
</ol>
<p>그러고 나서 <strong>이런 정도의 차이가 우연한 흔들림만으로도 흔한가?</strong>를 물어요. 같은 웨이퍼를 먼저 묶는 방법이라고 해서 <strong>대응 t 검정</strong>이라 부릅니다.</p>
'''),
        'welch': ('두 평균, 서로 다른 퍼짐, Welch의 계산 조건', f'''
<p><strong>질문: 아예 다른 웨이퍼들을 검사했다면?</strong> A에 쓴 6개와 B에 쓴 7개가 서로 달라요. 같은 웨이퍼끼리 이어 줄 수 없으니, 두 무리의 평균을 비교해요.</p>
''' + strip_plot('welch', ((f'A · {len(a)}개', a, BLUE), (f'B · {len(b)}개', b, TEAL)),
                 (2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6), None,
                 '서로 다른 A 웨이퍼 6개와 B 웨이퍼 7개; A 점은 더 넓게 퍼지고 두 무리 평균은 각각 4.00과 3.40',
                 '원은 웨이퍼 하나, 마름모는 무리의 평균입니다. 같은 값은 x 위치를 그대로 두고 위아래로 나눠 그렸습니다. 다른 웨이퍼를 선으로 잇지 않습니다.') + f'''
<p>평균은 <strong>A {welch['mean_a']:.2f} μm, B {welch['mean_b']:.2f} μm</strong>로, 표본에서는 B가 {welch['estimate']:.2f} μm 낮았어요. 하지만 A 점이 더 넓게 퍼져 있어 평균 차이만 보고 결론을 내리진 않아요. 두 무리가 똑같이 퍼졌다고 가정하지 않는 방법이 <strong>Welch t 검정</strong>입니다.</p>
'''),
        'intervals': ('효과 크기·95%의 뜻과 두 구간 읽기', '''
<p><strong>질문: 오차가 조금 줄었다면 바로 새 방법을 쓸까요?</strong> 양수는 새 방법이 오차를 줄인 쪽이에요. 먼저 <strong>0 μm</strong>는 차이가 없는 기준, <strong>+1 μm</strong>는 바꾸기 전에 정했다고 가정한 최소 개선 목표예요.</p>
''' + interval_plot(results) + '''
<p>대응 비교의 가로선은 <strong>+0.71~1.14 μm</strong>예요. 실험과 계산의 조건이 맞다면 <strong>0을 넘는 개선의 근거</strong>는 있어요. 하지만 선이 <strong>+1 μm 경계에 걸쳐</strong> 최소 목표를 채웠는지는 아직 확인할 수 없어요.</p>
<p>독립 비교의 가로선은 <strong>0에 걸쳐요.</strong> 이 실험만으로 좋아졌는지 나빠졌는지 가르기 어렵다는 뜻이에요. 두 방법이 같다고 증명한 건 아닙니다.</p>
'''),
        'anova': ('집단 사이·집단 안 변동, F와 사후 비교', '''
<p><strong>질문: 조명을 낮게·중간·높게 했을 때 오차가 다를까요?</strong> 이번엔 서로 다른 웨이퍼를 조명 하나씩에만 배정했어요. 각 줄에 웨이퍼 6개가 있습니다.</p>
''' + anova_plot + '''
<p>마름모 세 개는 조명별 평균이에요. <strong>조명끼리 평균이 얼마나 떨어지는지</strong>와 <strong>같은 조명 안에서 점끼리 얼마나 퍼지는지</strong>를 함께 봐요. 이렇게 여러 무리의 평균을 한꺼번에 살피는 방법이 <strong>일원 ANOVA(분산분석)</strong>예요.</p>
<p>이 실험 결과는 <strong>세 평균이 전부 같다는 설명과 맞지 않는다</strong>는 근거예요. <strong>어느 쌍이 다른지는</strong> 여러 비교의 실수 가능성을 고려해서 따로 확인해야 해요.</p>
'''),
        'choose': ('조건 점검, 예외와 수치 재현', '''
<p><strong>질문: 이제 내 실험에서는 무엇을 먼저 확인할까요?</strong> ‘어떤 검정을 쓸까?’보다 먼저 <strong>어떤 웨이퍼를 어느 조건에서 봤는지</strong>를 확인해요.</p>
<ol>
<li><strong>같은 웨이퍼 10개에서 방법마다 프레임을 50장 읽었다면?</strong> 사진 500장이 아니라, 방법 A와 B를 뺀 <strong>차이 10개</strong>를 살펴요. 웨이퍼 간 독립이 맞는지도 확인해요.</li>
<li><strong>서로 다른 웨이퍼를 세 조명에 나눴는데 조명 간 차이가 보이면?</strong> 평균이 모두 같다는 설명이 맞지 않는지 먼저 보고, 어떤 조명끼리 다른지는 따로 확인해요.</li>
</ol>
<p>최종 도입 전에 <strong>얼마나 좋아져야 바꿀 만한지</strong>를 정하고, 다른 로트에서도 그만큼 좋아지는지 확인해요.</p>
'''),
    }
    sections = [
        section(anchor, title, '<h3>쉽게 보기</h3>' + quick[anchor][1] +
                f'<details data-stats-level="detail"><summary>자세히 보기 · {escape(quick[anchor][0])}</summary>' +
                detail + '</details>')
        for anchor, title, detail in sections
    ]
    return dict(slug='statistics', title='웨이퍼 검사 통계: 평균 차이를 어떻게 판단할까?',
                subtitle='프레임과 웨이퍼를 구분하고, 같은 웨이퍼·다른 웨이퍼·세 조명 조건의 평균 차이와 불확실성을 읽습니다.',
                group='학습·평가', label='통계 입문 · STATISTICAL INFERENCE', minutes=22, sections=sections,
                sources=[
                    ('NIST/SEMATECH · 대응 관측의 분석', 'https://www.itl.nist.gov/div898/handbook/prc/section3/prc311.htm', '같은 대상의 측정 차이를 자료로 쓰는 대응 t 검정입니다.'),
                    ('NIST/SEMATECH · 두 모집단 평균의 t 검정', 'https://www.itl.nist.gov/div898/handbook/eda/section3/eda353.htm', 'Welch의 표준오차, 자유도와 유의성 검정의 전제를 확인합니다.'),
                    ('NIST/SEMATECH · 일원 분산분석', 'https://itl.nist.gov/div898/handbook/ppc/section2/ppc231.htm', '한 요인의 여러 수준에서 집단 안과 집단 사이 변동을 비교합니다.'),
                    ('NIST/SEMATECH · 평균의 신뢰한계', 'https://www.itl.nist.gov/div898/handbook/eda/section3/eda352.htm', '신뢰수준이 표본 추출을 반복하는 절차의 성질임을 설명합니다.'),
                    ('NIST Dataplot · 분산분석과 비교', 'https://www.itl.nist.gov/div898/software/dataplot/refman1/auxillar/onewayan.htm', '일원 분산분석 뒤의 여러 쌍 비교와 오류율 조정을 설명합니다.'),
                    ('SciPy · 두 독립 표본 t 검정', 'https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_ind.html', 'equal_var=False로 Welch 검정을 수행하고 평균 차이의 구간을 확인합니다.'),
                ])
