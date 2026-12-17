"""Supplemental classical ML lesson: one synthetic 2D classifier lab and OLS."""
from html import escape
from pathlib import Path
from statistics import mean
import json


ROOT = Path(__file__).resolve().parents[1]


def load_fixture():
    return json.loads((ROOT / 'assets/classical-ml/fixture.json').read_text(encoding='utf-8'))


def fit_line(pairs):
    """Least-squares slope and intercept for the fixed continuous exercise."""
    x, y = zip(*pairs)
    avg_x, avg_y = mean(x), mean(y)
    slope = sum((a-avg_x)*(b-avg_y) for a,b in pairs) / sum((a-avg_x)**2 for a in x)
    intercept = avg_y-slope*avg_x
    predictions = tuple(intercept+slope*a for a in x)
    residuals = tuple(b-a for a,b in zip(predictions,y))
    return dict(slope=slope, intercept=intercept, predictions=predictions,
                residuals=residuals, sse=sum(r*r for r in residuals))


def math(tex, mathml, spoken):
    return (
        f'<div class="equation"><math display="block" aria-label="{escape(spoken)}">'
        f'<semantics><mrow>{mathml}</mrow><annotation encoding="application/x-tex">'
        f'{escape(tex)}</annotation></semantics></math></div>'
    )


def regression_figure(pairs, fit):
    def px(x):
        return 51 + (x-.75)/3.5*292

    def py(y):
        return 210 - (y-2)/8*176

    def text(x, y, value, anchor='middle', color='#203455', size=11.8):
        return (f'<text x="{x:.2f}" y="{y:.2f}" fill="{color}" font-size="{size}" '
                f'text-anchor="{anchor}">{escape(str(value))}</text>')

    def line(x1,y1,x2,y2,color='#c5d2e4',width=1,dash=''):
        style = f' stroke-dasharray="{dash}"' if dash else ''
        return (f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
                f'stroke="{color}" stroke-width="{width}"{style}/>')

    body = text(51,19,'기준 계측 위치 오차 (μm)','start')
    for val in range(2,11,2):
        body += line(px(.75),py(val),px(4.25),py(val)) + text(45,py(val)+4,val,'end')
    for val in range(1,5):
        body += line(px(val),py(2),px(val),py(10),dash='2 4') + text(px(val),229,val)
    body += text(190,249,'영상 흔들림 지표 x (설명용 단계)') + line(px(.75),py(2),px(4.25),py(2),'#52677d')
    body += line(px(1),py(fit['predictions'][0]),px(4),py(fit['predictions'][-1]),'#2454a6',2.5)
    for x,y in pairs:
        body += f'<circle cx="{px(x):.2f}" cy="{py(y):.2f}" r="4.5" fill="#203455"/>'
    x = px(pairs[1][0])
    measured, predicted = py(pairs[1][1]), py(fit['predictions'][1])
    body += line(x,measured,x,predicted,'#a45314',2.3,'3 2')
    body += (
        f'<circle cx="{x:.2f}" cy="{predicted:.2f}" r="5" fill="white" stroke="#a45314" stroke-width="2"/>'
        + text(x+11,predicted-4,'예측 5.1','start','#a45314',10.6)
        + text(x+11,measured+12,'측정 4.0','start','#203455',10.6)
        + text(334,47,'최소제곱 직선','end','#2454a6',11.8)
    )
    return (
        '<figure class="study-diagram">'
        '<svg data-ml-regression viewBox="0 0 360 259" role="img" '
        'aria-label="네 가상 관측값의 최소제곱 직선. x가 2일 때 예측 5.1과 측정 4.0의 차이는 음의 1.1 μm" '
        'style="display:block;width:100%;max-width:620px;height:auto;margin:auto" font-family="Inter,Malgun Gothic,Noto Sans CJK KR,sans-serif">'
        f'{body}</svg><figcaption>검은 점은 측정값, 파란 선은 예측입니다. 세로 점선은 x=2에서 '
        '측정값이 선보다 1.1 μm 낮다는 뜻입니다. 분류 경계가 아니라 연속값을 예측하는 선입니다.</figcaption></figure>'
    )


def comparison_lab(fixture):
    document = json.dumps(fixture, ensure_ascii=False, separators=(',', ':')).replace('<','\\u003c')
    return f'''
<div class="lab" data-classical-lab>
  <div class="lab-heading"><h3>같은 새 점, 다른 판정 규칙</h3><span class="lab-badge">가상 학습점 12개</span></div>
  <div class="controls">
    <label for="ml-probe">새 점 <select id="ml-probe" data-ml-probe>
      <option value="A">A (25, 0.44)</option><option value="B">B (42, 0.15)</option><option value="C">C (44, 0.38)</option>
    </select></label>
    <label for="ml-mode">k-NN 규칙 <select id="ml-mode" data-ml-mode>
      <option value="scale3">표준화 · 3개</option><option value="raw3">원래 단위 · 3개</option><option value="scale1">표준화 · 1개</option>
    </select></label>
    <label for="ml-threshold">로지스틱 기준 <select id="ml-threshold" data-ml-threshold>
      <option value=".35">0.35</option><option value=".50" selected>0.50</option><option value=".65">0.65</option>
    </select></label>
  </div>
  <p class="small">● 파란 원: 정상 학습점 · ▲ 주황 삼각형: 확인 후보 학습점 · ⊕ 십자 원: 새로운 점<br>
  연한 파랑 영역은 정상 예측, 연한 주황 영역은 확인 후보 예측입니다.</p>
  <p data-ml-point-text>두 그래프가 같은 새 점 A (25, 0.44)를 봅니다.</p>
  <div class="two-col">
    <figure style="padding:10px;margin:0">
      <h4>k-NN · 가까운 점의 투표</h4>
      <svg data-ml-knn-svg viewBox="0 0 355 249" role="img" aria-label="k-NN 결정 영역" style="display:block;width:100%;height:auto" font-family="Inter,Malgun Gothic,Noto Sans CJK KR,sans-serif"></svg>
      <figcaption><strong data-ml-vote>정상 예측 · 정상 2표 / 후보 1표</strong><ol data-ml-neighbors>
        <li>#7 · 확인 후보 · 거리 0.4425</li><li>#6 · 정상 · 거리 0.5549</li><li>#2 · 정상 · 거리 1.0224</li></ol></figcaption>
    </figure>
    <figure style="padding:10px;margin:0">
      <h4>로지스틱 회귀 · 점수와 기준</h4>
      <svg data-ml-logistic-svg viewBox="0 0 355 249" role="img" aria-label="로지스틱 회귀 결정 영역" style="display:block;width:100%;height:auto" font-family="Inter,Malgun Gothic,Noto Sans CJK KR,sans-serif"></svg>
      <figcaption><strong data-ml-logit>확인 후보 예측 · z 0.1378, σ(z) 0.5344 / 기준 0.50</strong>
      <br>여기서는 점수가 기준 이상이면 확인 후보입니다. 이 점수는 현장 신뢰도가 아닙니다.</figcaption>
    </figure>
  </div>
  <p role="status" class="visually-hidden" data-ml-summary></p>
  <noscript><p>그림을 바꾸려면 자바스크립트가 필요합니다. 기본 결과와 계산 순서는 본문에 있습니다.</p></noscript>
</div>
<script type="application/json" id="classical-ml-fixture">{document}</script>
<script type="module" src="../assets/classical-ml/lab.mjs" async></script>
'''


def make_classical_models_note(section, table, callout):
    fixture = load_fixture()
    model = fixture['model']
    pairs = fixture['regression']
    fit = fit_line(pairs)
    training = fixture['training']
    sections = [
        section('features', '사진에서 어떤 두 숫자를 꺼낼까요?', '''
<p>웨이퍼 주변의 작은 검사 영역에서 <strong>기준 영상과의 평균 밝기 차이</strong>와 <strong>경계 불규칙도</strong> 두 특징만 뽑았다고 가정합니다. 밝기 차이는 0~255 밝기 단계로 기록하고, 불규칙도는 클수록 경계가 고르지 않다고 정의한 0~1 예시 지표입니다. 실제 장비에서 쓰는 지표나 합격 기준은 아닙니다.</p>
<p>점 하나는 가상 검사 영역 하나입니다. <strong>정상</strong>과 <strong>확인 후보</strong>는 예제로 미리 붙인 라벨입니다. 후보는 추가 확인할 곳이지, 실제 불량 확정이 아닙니다. 같은 학습점 12개와 답을 정해 두지 않은 새 점 3개를 두 방법에 주면, 어떤 규칙 때문에 답이 달라지는지 볼 수 있습니다.</p>
<p><span class="term-inline"><strong class="term-name">k-NN</strong> <span class="term-explain">(k-Nearest Neighbors, k-최근접 이웃)</span></span>은 가까운 학습점의 라벨을 읽습니다. <span class="term-inline"><strong class="term-name">로지스틱 회귀</strong> <span class="term-explain">(Logistic Regression)</span></span>는 입력을 점수로 계산하고 기준을 넘는지 봅니다.</p>
<p><a href="#compare">두 방법을 같은 그림에서 비교</a> · <a href="#distance">거리와 단위</a> · <a href="#logistic-rule">로지스틱 점수와 기준</a> · <a href="#regression">연속값을 예측하는 선형 회귀</a></p>
'''),
        section('compare', '같은 새 점 A, 왜 결과가 다를까요?', comparison_lab(fixture) + '''
<p>아무 조작도 하지 않으면 A의 세 최근접 표는 <strong>정상 2표 대 후보 1표</strong>라서 정상입니다. 반면 로지스틱의 A 점수는 <strong>0.5344</strong>로 0.50을 넘으므로 후보입니다. 어느 쪽이 정답인지 보여 주는 실험이 아니라, <strong>같은 점에 서로 다른 판정 규칙</strong>을 쓴 예입니다.</p>
<ul><li>새 점은 A로 둔 채 k-NN을 <strong>원래 단위 · 3개</strong>로 바꾸면 가까운 세 점이 바뀌고 후보가 됩니다. 표준화로 되돌린 뒤 <strong>표준화 · 1개</strong>를 골라도 가장 가까운 후보 하나가 결정을 내립니다.</li>
<li>로지스틱 기준만 <strong>0.65</strong>로 바꾸면 A의 점수 0.5344는 그대로지만 판정은 정상이 됩니다. B나 C를 골라 두 그래프에서 동시에 다른 위치를 확인할 수 있습니다.</li></ul>
<p>두 그래프의 축은 같은 원래 단위입니다. 영역 경계는 표시용 격자가 아니라 실제 거리 규칙 또는 점수식으로 그렸습니다. 거리 동점은 작은 학습점 번호가 먼저이며, 로지스틱은 점수가 기준과 같으면 후보로 표시합니다.</p>
'''),
        section('distance', 'k-NN: 가까움은 특징의 단위에 따라 달라집니다', '''
<p><strong>k-NN</strong>은 저장한 라벨 있는 점에서 새 점과 가장 가까운 k개를 찾아 투표합니다. 여기서는 두 축의 차이를 제곱해 더한 뒤 제곱근을 구하는 <strong>유클리드 거리(L2)</strong>를 씁니다. 아래 표의 번호는 그림에서 이웃으로 표시한 번호와 같습니다.</p>
''' + table(['학습점', '밝기 차이', '경계 불규칙도', '가상 라벨'],
            [(f'#{point["id"]}', point['point'][0], f'{point["point"][1]:.2f}',
              '확인 후보' if point['label'] else '정상') for point in training]) +
        f'''
<p>새 점 A는 (25, 0.44), 7번은 (20, 0.40)입니다. 원래 단위의 차이는 5와 0.04입니다. 그대로 제곱하면 5의 영향이 훨씬 커서, 불규칙도가 의미 있는지와 별개로 밝기 축이 거리를 거의 결정합니다.</p>
<p><strong>표준화(Standardization)</strong>는 축마다 훈련 평균을 빼고 훈련 표준편차로 나눠 대략 한 표준편차 차이를 서로 비교합니다. 이 예에서 두 표준편차는 {model['scale'][0]:.4f}와 {model['scale'][1]:.4f}입니다. 평균은 두 점을 빼면 사라져, 표준화한 A와 7번의 거리는 √((5/{model['scale'][0]:.4f})² + (0.04/{model['scale'][1]:.4f})²) ≈ <strong>0.4425</strong>입니다. 새 점은 평균·표준편차를 계산할 때 넣지 않습니다.</p>
''' + callout('가까움은 설계 선택입니다',
              '다른 거리(L1 등), 특징의 배율, k를 바꾸면 이웃이 달라집니다. k가 작으면 한 점의 라벨 영향이 크고, 너무 크게 잡으면 드문 후보가 주변 정상 표에 묻힐 수 있습니다. 검증 자료에서 비교하되 평가 자료로 배율이나 k를 정하지 않습니다.')),
        section('logistic-rule', '로지스틱 회귀: 점수와 판정 기준을 나눠 봅니다', f'''
<p><strong>로지스틱 회귀</strong>는 이름에 ‘회귀’가 있지만 여기서 다루는 출력은 두 라벨의 분류입니다. 표준화한 밝기 차이와 경계 불규칙도에 각각 가중치를 곱하고 절편을 더해 <strong>로짓(Logit)</strong> z를 만듭니다. 시그모이드 함수가 z를 0~1의 모델 점수로 바꿉니다.</p>
<p>이 가중치는 임의로 넣지 않았습니다. 가상 학습점 12개만 표준화하고 <strong>L2 정규화 로지스틱 회귀</strong>를 학습해 얻은 값입니다. 화면은 고정된 가중치로 점수를 다시 계산하며, 선택할 때 모델을 다시 학습하지 않습니다.</p>
<p>가중치: 밝기 {model['weights'][0]:.6f}, 불규칙도 {model['weights'][1]:.6f}, 절편 {model['bias']:.6f}. A는 로짓 0.1378, 시그모이드 0.5344입니다. k-NN 표준화 조작은 이 고정된 로지스틱 계산을 바꾸지 않습니다.</p>
''' + math(r'\sigma(z)=\frac{1}{1+e^{-z}}',
        '<mi>σ</mi><mo>(</mo><mi>z</mi><mo>)</mo><mo>=</mo><mfrac><mn>1</mn><mrow><mn>1</mn><mo>+</mo><msup><mi>e</mi><mrow><mo>−</mo><mi>z</mi></mrow></msup></mrow></mfrac>',
        '시그모이드 지는 1을 1 더하기 이의 마이너스 지 제곱으로 나눈 값') + '''
<p>기준 0.50은 로짓 0과 같습니다. 가중합이 일정한 점들을 이으면 두 특징을 놓은 평면에서 <strong>직선 경계</strong>가 됩니다. 기준값을 높이면 같은 직선의 방향은 그대로이고, 더 높은 점수를 받은 쪽으로 경계가 밀려 후보 영역이 줄어듭니다.</p>
<p>0.5344를 이 현장에서 결함일 확률 53.44% 또는 담당자가 신뢰할 확률로 읽으면 안 됩니다. 여기서는 가상 입력의 모델 점수입니다. 실제 운영 판단은 검증에서 정한 기준과 비용, 점수 보정 여부, 적용 조건의 변화까지 따로 확인합니다.</p>
'''),
        section('regression', '선형 회귀: 라벨 대신 오차의 수치를 예측합니다', '''
<p>이번에는 완전히 별개의 가상 실험입니다. 영상으로 얻은 흔들림 지표 x(설명용 단계)에서, 기준 계측기로 확인한 위치의 절대 오차 y(μm)를 예측합니다. 원하는 답은 정상/후보가 아니라 <strong>몇 μm인가</strong>입니다. 선형 회귀는 관측값과 예측값의 차이를 제곱해 더한 값이 가장 작도록 이 예의 직선 기울기와 절편을 고릅니다.</p>
''' + regression_figure(pairs,fit) +
        table(['흔들림 x', '측정 (μm)', '예측 (μm)', '잔차 (μm)'],
              [(x,f'{y:.1f}',f'{yh:.1f}',f'{r:+.1f}'.replace('-','−'))
               for (x,y),yh,r in zip(pairs,fit['predictions'],fit['residuals'])]) +
        f'''
<p>직선은 <strong>예측 ŷ = {fit['intercept']:.1f} + {fit['slope']:.1f}x</strong>입니다. x=2에서 예측 5.1 μm, 실제 측정 4.0 μm이므로, 잔차(측정 − 예측)는 <strong>−1.1 μm</strong>입니다. 네 점의 잔차 제곱합은 {fit['sse']:.2f} μm²입니다. x=3.5에 대한 예측 7.8 μm는 계산할 수 있지만, 그 지점의 실측 오차가 확인되었다는 뜻은 아닙니다.</p>
''' + callout('분류의 경계선과 회귀의 예측선은 역할이 다릅니다',
                  '분류에서는 선 양쪽의 라벨이 달라지고, 회귀에서는 선 위의 높이 자체가 예측값입니다. 작은 예시의 적합선은 원인 분석이나 새 조건에서의 성능 보장이 아닙니다.')),
        section('decisions', '현장에서 먼저 정할 것', '''
<ol>
<li><strong>어떤 답이 필요한가?</strong> 후보 표시가 필요한지, 오차의 수치까지 재야 하는지 먼저 정합니다. 비교할 지표와 라벨 정의도 같은 기준으로 맞춥니다.</li>
<li><strong>거리 또는 기준의 변경이 어떤 실수를 바꾸는가?</strong> k·배율·기준을 조절하면 같은 입력에 다른 후보 표시가 나올 수 있습니다. 과검(정상을 후보로 표시)과 미검(실제 확인 대상을 놓침)의 비용이 다르면 숫자 하나만으로 모델을 고르지 않습니다.</li>
<li><strong>무엇으로 검증할 것인가?</strong> 새 웨이퍼·새 로트에도 쓰려면 같은 웨이퍼나 영상의 이웃 프레임을 학습·평가에 나눠 섞지 않습니다. 예제의 서로 다른 판정은 우열을 입증하지 않습니다.</li>
</ol>
<p>이어서 <a href="training.html#split">학습·평가의 독립 분할</a>, <a href="training.html#metrics">판정 기준과 지표</a>, <a href="prml.html#ch4">PRML의 분류 모형</a>을 읽어 보세요.</p>
''' + f'''
<details><summary>가상 로지스틱 가중치 검산 · scikit-learn 1.8.0</summary>
<pre><code>from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

train = {[(p['point'][0],p['point'][1],p['label']) for p in training]}
x = [row[:2] for row in train]
y = [row[2] for row in train]
scale = StandardScaler().fit(x)
model = LogisticRegression(C=1, solver="lbfgs", tol=1e-12, max_iter=1000)
model.fit(scale.transform(x), y)
probe = scale.transform([[25, 0.44]])
print(scale.mean_, scale.scale_, model.coef_, model.intercept_)
print(model.decision_function(probe), model.predict_proba(probe)[:, 1])</code></pre>
<p>재현 코드에서만 scikit-learn이 필요합니다. 이 장의 생성과 브라우저 조작에는 외부 라이브러리를 추가하지 않았습니다.</p>
</details>
'''),
    ]
    return dict(slug='classical-models', title='같은 검사 특징, 다른 판정: k-NN과 로지스틱 회귀',
                subtitle='두 검사 특징을 같은 평면에 놓고 거리·스케일·임계값이 판정을 바꾸는 이유를 봅니다. 숫자를 예측하는 선형 회귀와도 구분합니다.',
                group='학습·평가', label='고전 머신러닝 · CLASSICAL ML', minutes=20, sections=sections,
                sources=[
                    ('Stanford CS231n · Image Classification', 'https://cs231n.github.io/classification/', '가까운 학습점의 라벨로 분류하는 방식과 거리·k 선택을 설명합니다.'),
                    ('scikit-learn · StandardScaler', 'https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html', '훈련 표본의 평균·표준편차로 특징을 변환하는 공식 도구입니다.'),
                    ('scikit-learn · Logistic Regression', 'https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html', '로지스틱의 정규화, 결정함수와 출력의 정의를 확인합니다.'),
                    ('scikit-learn · Tuning the decision threshold', 'https://scikit-learn.org/stable/modules/classification_threshold.html', '모델 점수와 이후의 분류 결정을 구분합니다.'),
                    ('NIST/SEMATECH · Linear Least Squares Regression', 'https://www.itl.nist.gov/div898/handbook/pmd/section1/pmd141.htm', '최소제곱 회귀가 편차 제곱합을 줄이는 원리를 설명합니다.'),
                ])
