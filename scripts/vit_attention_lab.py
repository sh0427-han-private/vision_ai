"""Small deterministic, one-head ViT teaching example. No learned parameters."""
import json
import sys
from html import escape


def fixture():
    # Row identifiers are A–D column, 1–4 row (as on the shared study site's PatchCore lab).
    # The left and right rim sample share all four pixels, so we can isolate position.
    outside = (.06, .10, .10, .06)
    top = (.34, .55, .65, .85)
    left = (.82, .19, .79, .24)
    field = (.53, .56, .54, .57)
    corner = (.82, .67, .69, .52)
    spot = (.83, .66, .64, .28)
    bottom = (.67, .77, .39, .50)
    patches = [
        [outside, top, top, outside],
        [left, field, spot, corner],
        [left, field, field, left],
        [outside, bottom, bottom, outside],
    ]
    image = []
    for row in patches:
        image.extend([[v for p in row for v in p[:2]], [v for p in row for v in p[2:]]])
    return dict(
        image=image, side=4, patchSide=2, query=4, key=11, posStep=.19,
        E=[[.25,-.5,-.5],[.25,.5,-.5],[.25,-.5,.5],[.25,.5,.5]],
        WQ=[[1.65,.75],[-1.15,1.75],[1,.6]],
        WK=[[1.4,-.65],[-2.15,1.7],[1.45,1]],
        WV=[[1,.25],[.5,-1.5],[-.8,1.3]],
    )


def label(index):
    return 'ABCD'[index % 4] + str(index // 4 + 1)


def pixels_svg():
    # The real teaching image is 8×8 monochrome. Render each supplied pixel, without illustration overlays.
    img = fixture()['image']
    parts = []
    for r, row in enumerate(img):
        for c, v in enumerate(row):
            grey = round(255 * v)
            parts.append(f'<rect x="{c}" y="{r}" width="1" height="1" fill="rgb({grey},{grey},{grey})"/>')
    return '<svg viewBox="0 0 8 8" aria-hidden="true" shape-rendering="crispEdges">' + ''.join(parts) + '</svg>'


def buttons(group):
    selected = fixture()['query' if group == 'query' else 'key']
    items = []
    description = {'query':'질의 패치','token':'비교 토큰','weight':'가중치 칸'}
    for i in range(16):
        name = label(i)
        value = ('<small data-va-value>–</small>' if group == 'weight' else
                 '<span class="va-vector" aria-hidden="true"><i></i><i></i><i></i></span>' if group == 'token' else '')
        order = f'<small class="va-order" aria-hidden="true">{i+1:02d}</small>' if group == 'token' else ''
        items.append(f'<button type="button" data-va-button="{i}" aria-label="{description[group]} {name}" aria-pressed="{str(i == selected).lower()}" tabindex="{0 if i == selected else -1}"><b>{name}</b>{value}{order}</button>')
    return ''.join(items)


def matrix_table(title, rows):
    data = ''.join('<tr>' + ''.join(f'<td>{format(v, "g")}</td>' for v in row) + '</tr>' for row in rows)
    return f'<table class="va-matrix"><caption>{title}</caption><tbody>{data}</tbody></table>'


def vit_attention_lab():
    cfg = fixture()
    payload = escape(json.dumps(cfg, separators=(',', ':')), quote=True)
    matrices = ''.join(matrix_table(name, cfg[name]) for name in ('E', 'WQ', 'WK', 'WV'))
    return f'''<section class="lab vit-attn" id="vit-token-lab" data-va-fixture="{payload}" aria-labelledby="va-heading">
  <div class="va-intro"><span class="va-badge">계산 실습</span><h3 id="va-heading">한 패치에서 Attention 한 줄까지</h3>
  <p>8 × 8 합성 이미지에서 칸을 골라 <strong>질의(Query)</strong>를 바꾸세요. 02의 토큰이나 03의 가중치 칸을 골라 해당 토큰이 얼마나 섞이는지 볼 수 있습니다. A2를 질의로 둔 채 위치 정보를 껐다 켜서 A2와 D3의 가중치를 비교해 보세요.</p></div>
  <fieldset class="va-live" aria-label="ViT 계산 실습" disabled>
    <div class="va-stages">
      <figure>
        <h4><span>01</span> 이미지에서 질의 고르기</h4>
        <div class="va-photo">{pixels_svg()}<div class="va-grid va-patches" data-va-grid="query" role="group" aria-label="질의 패치 선택">{buttons('query')}</div></div>
        <figcaption>8 × 8 흑백 그림 · 2 × 2 픽셀씩 나눔</figcaption>
      </figure>
      <div class="va-between" aria-hidden="true">→</div>
      <figure>
        <h4><span>02</span> 같은 ID를 토큰으로 옮기기</h4>
        <div class="va-grid va-cards" data-va-grid="token" role="group" aria-label="비교 토큰 선택">{buttons('token')}</div>
        <figcaption>이미지의 각 행을 왼쪽부터 읽은 01~16번 토큰 · 막대는 토큰의 세 숫자(파랑 +, 갈색 −)</figcaption>
      </figure>
    </div>
    <div class="va-position">
      <label><input type="checkbox" data-va-position checked> 위치 정보 더하기</label>
      <p data-va-pair>A2와 D3는 픽셀이 같습니다. 위치 정보를 껐다 켜 보세요.</p>
    </div>
    <p class="va-encoding" data-va-encoding>질의 패치의 4개 밝기 값 → 임베딩 3개 → 위치 벡터를 더한 값</p>
    <div class="va-mix">
      <figure>
        <h4><span>03</span> 질의 한 개가 보는 가중치</h4>
        <div class="va-grid va-weights" data-va-grid="weight" role="group" aria-label="현재 질의의 가중치 칸 선택">{buttons('weight')}</div>
        <figcaption data-va-sum>16개 가중치 합: 1 · 한 행을 다시 격자로 표시</figcaption>
      </figure>
      <div class="va-inspect" aria-labelledby="va-calculation">
        <h4 id="va-calculation"><span>04</span> Value를 가중합하기</h4>
        <p class="va-active" data-va-active>질의 A2 · 비교 D3</p>
        <dl class="va-math"><div><dt>Q · K</dt><dd data-va-qk>–</dd></div>
        <div><dt>점수</dt><dd data-va-score>–</dd></div>
        <div><dt>Value × 비중</dt><dd data-va-term>–</dd></div></dl>
        <p class="va-result" data-va-result aria-live="polite">16개의 Value를 모두 가중합한 결과</p>
      </div>
    </div>
  </fieldset>
  <p class="lab-note"><strong>실습의 범위:</strong> 설명용 고정 가중치를 쓰는 한 개의 헤드입니다. 위치도 이해를 위한 고정 3차원 벡터입니다. 원 ViT는 학습한 위치 임베딩을 사용합니다. 여기서는 자기 자신을 포함해 16개 모두 비교합니다(마스크 없음). CLS·LayerNorm·residual·MLP·분류기는 생략했습니다. 가중치는 이 계산에서 섞이는 양이지, 분류 근거나 결함 위치가 아닙니다.</p>
  <p class="lab-note">작은 합성곱 커널 한 층은 가까운 위치를 읽지만, 이 헤드는 멀리 떨어진 패치도 한 번에 비교합니다. 여러 합성곱 층을 쌓으면 보는 범위가 넓어지고, attention도 설계에 따라 이웃 위치만 볼 수 있습니다.</p>
  <details class="va-parameters"><summary>실습에 사용한 행렬과 위치 규칙</summary>
    <p>밝기는 0~1에 놓은 예시 값입니다. 2 × 2를 왼쪽 위, 오른쪽 위, 왼쪽 아래, 오른쪽 아래 순서로 펼칩니다. <code>z = 픽셀 행벡터 × E + 위치</code>, 위치는 <code>[0, 0.19 × (열 − 1.5), 0.19 × (행 − 1.5)]</code>입니다(행·열 0부터, 위치 끄면 [0, 0, 0]). <code>Q = z × WQ</code>, <code>K = z × WK</code>, <code>V = z × WV</code>로 각각 계산합니다. 세 행렬에서 bias는 0입니다.</p>
    <div class="va-matrices">{matrices}</div>
    <p>한 행의 최대 점수를 모두에서 뺀 후 <code>exp</code>를 취하고 그 합으로 나눕니다. 화면은 반올림하지만 계산은 반올림 전의 값으로 합니다.</p>
  </details>
  <noscript><p>상호작용 계산을 보려면 JavaScript가 필요합니다. 기본 흐름과 원 논문 설명은 위아래 본문에서 읽을 수 있습니다.</p></noscript>
</section>'''


if __name__ == '__main__':
    if sys.argv[1:] == ['--fixture']:
        print(json.dumps(fixture()))
    else:
        print(vit_attention_lab())
