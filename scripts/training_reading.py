"""An accessible first pass through the existing training/evaluation lesson."""
from html import escape


# Match the existing threshold demonstration in assets/site.js. A test checks
# both lists, the visible marks, and both confusion matrices independently.
SCORES = ((1, .95), (1, .86), (1, .73), (1, .64), (1, .44),
          (0, .79), (0, .57), (0, .32), (0, .22), (0, .09))


def illustration(content, height, label, caption, attributes="", *, compact=False):
    """Fit this small drawing without a horizontal scroller on a phone."""
    space = ' style="max-width:600px;margin:12px 0 18px;padding:10px 14px"' if compact else ''
    caption_space = ' style="margin-top:6px;padding-top:8px"' if compact else ''
    return (
        f'<figure{attributes}{space}><svg viewBox="0 0 460 {height}" width="100%"'
        f' role="img" aria-label="{escape(label)}" font-family="system-ui, sans-serif">'
        f'{content}</svg><figcaption{caption_space}>{caption}</figcaption></figure>'
    )


def objectives():
    return (
        '<nav class="two-col" aria-label="먼저 알고 싶은 내용">'
        '<div class="mini-card"><h3>예측이 틀렸을 때</h3>'
        '<p><a href="#loop">학습: 가중치 하나가 어떻게 바뀌는지</a> 먼저 봅니다.</p></div>'
        '<div class="mini-card"><h3>알람이 너무 많을 때</h3>'
        '<p><a href="#metrics">검증: 같은 점수에서 판정선을 어떻게 고르는지</a> 봅니다.</p></div>'
        '</nav>'
    )


def confusion_at(limit):
    tp = sum(truth == 1 and score >= limit for truth, score in SCORES)
    fp = sum(truth == 0 and score >= limit for truth, score in SCORES)
    return tp, fp, 5 - tp, 5 - fp


def training_opening():
    """A first-screen preview of two settings on the same ten scores."""
    graphic = (
        '<text x="32" y="20" fill="#203455" font-size="17" font-weight="750">알림 기준</text>'
        '<text x="172" y="20" fill="#804319" font-size="17" font-weight="750">헛알람</text>'
        '<text x="314" y="20" fill="#285488" font-size="17" font-weight="750">놓친 이상</text>'
    )
    for i, limit in enumerate((.50, .70)):
        _, fp, fn, _ = confusion_at(limit)
        y = 31 + 38*i
        graphic += (
            f'<g data-opening-cutoff="{limit:.2f}" data-fp="{fp}" data-fn="{fn}">'
            f'<rect x="12" y="{y}" width="432" height="31" rx="6" fill="#f0f4fa"/>'
            f'<text x="37" y="{y+22}" fill="#203455" font-size="19" font-weight="750">{limit:.2f}</text>'
        )
        for x, count, color in ((172, fp, '#a6531d'), (314, fn, '#316299')):
            graphic += ''.join(
                f'<circle cx="{x+19*j}" cy="{y+15.5}" r="6.5" fill="{color}"/>' for j in range(count)
            )
            graphic += f'<text x="{x+52}" y="{y+22}" fill="{color}" font-size="18" font-weight="750">{count}건</text>'
        graphic += '</g>'
    return illustration(
        graphic, 110, '같은 가상 검사 10건의 점수에서 기준 0.50은 헛알람 2건, 놓침 1건이고 기준 0.70은 헛알람 1건, 놓침 2건입니다.',
        '같은 가상 부품 10개의 점수입니다. 불량 확률은 아닙니다. '
        '기준을 올리면 <strong>헛알람은 2→1건, 놓친 이상은 1→2건</strong>이 됩니다. '
        '<a href="#metrics">이 점수로 나머지 오류까지 비교하기 →</a>',
        ' data-learning-opening="training"', compact=True,
    )


def weight_step():
    x, target, initial, rate = 2, 4, 1, .1
    loss = lambda w: (w * x - target) ** 2
    derivative = 2 * x * (initial * x - target)
    next_w = initial - rate * derivative
    px = lambda w: 66 + (w - .8) * 265
    py = lambda value: 178 - value * 24
    curve = ' '.join(f'{px(.8+i*.025):.1f},{py(loss(.8+i*.025)):.1f}' for i in range(57))
    lines = (
        '<path d="M66 35V178H444" fill="none" stroke="#526681" stroke-width="2"/>'
        '<path d="M66 82H444" fill="none" stroke="#e1e8f0" stroke-width="1"/>'
        '<text x="57" y="87" text-anchor="end" fill="#526681" font-size="15">4</text>'
        '<text x="57" y="183" text-anchor="end" fill="#526681" font-size="15">0</text>'
        '<text x="66" y="25" fill="#203455" font-size="17" font-weight="700">손실</text>'
        '<text x="444" y="215" text-anchor="end" fill="#203455" font-size="17">가중치 w</text>'
        f'<polyline points="{curve}" fill="none" stroke="#9bb8d5" stroke-width="4"/>'
    )
    for index, (w, color) in enumerate(((initial, '#a34d20'), (next_w, '#126851')), 1):
        x0, y0 = px(w), py(loss(w))
        lines += (
            f'<path d="M{x0:g} {y0:g}V178" stroke="{color}" stroke-dasharray="4 4"/>'
            f'<circle cx="{x0:g}" cy="{y0:g}" r="7" fill="{color}"/>'
            f'<text x="{x0:g}" y="{y0-15:g}" fill="{color}" font-weight="700" '
            f'font-size="18" text-anchor="middle">{index} · 손실 {loss(w):g}</text>'
            f'<text x="{x0:g}" y="202" fill="{color}" font-size="17" text-anchor="middle">{w:g}</text>'
        )
    return illustration(
        lines, 224, '가중치 1에서 1.8로 이동하면 같은 예제의 제곱 손실이 4에서 0.16으로 내려갑니다.',
        '정답은 4입니다. 같은 사진에서 뽑은 특징 하나를 고정한 채 예측은 <strong>2 → 3.6</strong>, '
        '그 예측의 제곱 손실은 <strong>4 → 0.16</strong>이 됩니다. 회귀용으로 단순화한 학습 한 번입니다.',
        f' data-weight-step data-from-prediction="{initial*x:g}" data-to-prediction="{next_w*x:g}"'
        f' data-from-loss="{loss(initial):g}" data-to-loss="{loss(next_w):g}"',
    )


def fold_map():
    group_names = ('A', 'B', 'C')
    drawing = ''.join(f'<text x="{170+102*i}" y="30" fill="#203455" text-anchor="middle" font-size="17">'
                      f'그룹 {key}</text>' for i, key in enumerate(group_names))
    for i, held_out in enumerate(group_names):
        y = 51 + 47*i
        drawing += (f'<g data-validate-fold="{held_out}"><text x="104" y="{y+25}" font-size="16" '
                    f'text-anchor="end" fill="#203455">{i+1}번째</text>')
        for j, key in enumerate(group_names):
            color = '#cbeade' if key == held_out else '#ebf1f9'
            drawing += (
                f'<rect x="{125+102*j}" y="{y}" width="90" height="37" rx="5" fill="{color}"/>'
                f'<text x="{170+102*j}" y="{y+25}" text-anchor="middle" font-size="17" '
                f'fill="#203455">{"검증" if key == held_out else "학습"}</text>'
            )
        drawing += '</g>'
    return illustration(
        drawing, 195, '첫 실행은 A, 다음은 B, 마지막은 C만 검증에 씁니다.',
        '가상 로트를 A·B·C에 담아 칸을 옮겨 봅니다. 같은 그룹의 사진은 쪼개지 않습니다. '
        '매번 새로 학습하며, 맨 마지막에 쓸 별도 테스트 그룹은 이 그림에 없습니다.',
    )


def scoring_example(table):
    x = lambda limit: 112 + 327*limit
    drawing = (
        '<rect x="112" y="46" width="327" height="112" fill="#f2f6fa" rx="5"/>'
        '<path d="M112 158H439 M112 84H439 M112 132H439" stroke="#bdcddd" fill="none"/>'
        '<text x="100" y="89" text-anchor="end" font-size="16" fill="#203455">실제 이상</text>'
        '<text x="100" y="137" text-anchor="end" font-size="16" fill="#203455">실제 정상</text>'
        '<text x="112" y="181" font-size="16" text-anchor="middle" fill="#526681">0</text>'
        '<text x="439" y="181" font-size="16" text-anchor="middle" fill="#526681">1</text>'
        '<text x="276" y="211" font-size="16" text-anchor="middle" fill="#203455">이상 점수 (오른쪽일수록 높음)</text>'
    )
    for limit, color in ((.50, '#9a4e14'), (.70, '#795188')):
        drawing += (
            f'<line x1="{x(limit):g}" x2="{x(limit):g}" y1="35" y2="158" stroke="{color}" '
            f'stroke-width="3" stroke-dasharray="5 4"/>'
            f'<text x="{x(limit):g}" y="28" font-weight="700" text-anchor="middle" '
            f'font-size="17" fill="{color}">{limit:.2f}</text>'
        )
    for truth, score in SCORES:
        meta = f' data-teaching-score="{score:.2f}" data-true="{truth}"'
        if truth:
            drawing += f'<circle{meta} cx="{x(score):g}" cy="84" r="6.6" fill="#0e6c58"/>'
        else:
            drawing += f'<rect{meta} x="{x(score)-6:g}" y="126" width="12" height="12" fill="#2a5993"/>'

    rows = []
    for limit in (.50, .70):
        tp, fp, fn, tn = confusion_at(limit)
        rows.append((f'<span data-teaching-threshold="{limit:.2f}" data-tp="{tp}" data-fp="{fp}" '
                     f'data-fn="{fn}" data-tn="{tn}">{limit:.2f}</span>', tp, fp, fn, tn))
    return (
        illustration(drawing, 224, '동일한 정상 5개와 이상 5개의 점수에 0.50과 0.70 기준선을 표시했습니다.',
                     '점 하나가 부품 한 개입니다. 각 점선과 그 오른쪽이 해당 설정의 알람 범위입니다. '
                     '이 점수는 설명용이며 실제 불량 확률이 아닙니다.')
        + table(['기준선', '잡은 이상<br>TP', '헛알람<br>FP', '놓친 이상<br>FN', '통과한 정상<br>TN'], rows)
        + '<p>0.50에서 0.70으로 올리면 헛알람은 2개에서 1개로 줄지만, '
          '놓친 이상은 1개에서 2개로 늘어납니다. 점수나 모델이 아니라 <strong>채택한 기준선</strong>이 바뀐 결과입니다.</p>'
    )


def add_training_reading(note, section, table):
    starts = {
        'loop': '<p>같은 가상 웨이퍼 영상에서 자국의 넓이가 몇 단위인지 맞히는 연습입니다. '
                '실제 넓이가 4인데 모델이 처음 2를 냈다면, 무엇을 바꿔야 숫자가 가까워질까요?</p>'
                + weight_step() + '<p>여기서는 넓이라는 연속값을 예측하는 회귀입니다. 손실은 (예측 − 정답)²입니다. '
                '가중치가 왜 1.8이 되는지는 '
                '<a href="cs231n.html#optimization">CS231n에서 같은 예제의 기울기 계산</a>으로 확인합니다. '
                '합격·불합격을 고를 때는 정답과 손실의 종류가 달라집니다.</p>',
        'split': '<p>같은 웨이퍼를 찍은 영상의 앞·뒤 프레임은 같은 쪽에 둡니다. '
                 '새 로트에서도 통하는지 보려면 로트를 통째로 떼고, 새 장비가 목표라면 장비 단위로도 분리합니다. '
                 '먼저 <strong>어떤 새 상황을 검증할지</strong> 정해야 나눌 단위가 정해집니다.</p>',
        'cv': fold_map(),
        'metrics': '<p>이제 넓이 예측과 별개로, 정답이 정상·이상으로 알려진 부품 10개를 봅니다. '
                   '같은 점수에서 기준선만 옮길 때 어느 알람이 사라질까요?</p>' + scoring_example(table),
        'report': '<p>별도 예로 정상 95개와 이상 5개를 모두 정상이라고 답하면 정확도는 95%지만 '
                  '이상은 하나도 못 잡습니다. 이 수치를 앞의 10개 예제와 섞지 말고, '
                  '각 데이터셋의 정답 비율과 평가 단위를 적어 두세요.</p>',
    }
    introduction = (
        training_opening()
        + '<p>가상의 웨이퍼 가장자리 검사입니다. 자국을 놓치면 나중에 찾기 어렵고, '
        '정상까지 알람을 울리면 사람이 매번 확인해야 합니다. 틀린 예측을 고칠 때와 '
        '같은 예측으로 알람을 고를 때, 손대는 것은 서로 다릅니다.</p>'
        + objectives()
        + table(['언제', '무엇을 바꾸나요?'], [
            ('학습<br>Train', '정답 예제를 보고 모델의 가중치 값을 바꿉니다.'),
            ('검증<br>Validation', '사용할 모델과 경보 기준을 고릅니다.'),
            ('테스트<br>Test', '모델과 기준을 고정한 뒤, 처음 보는 그룹에서 실제 오류를 셉니다.'),
        ])
        + '<p class="small">같은 테스트에서 점수를 보고 기준을 다시 바꾸면 그 테스트는 모델 선택에 쓰인 것입니다. '
          '새 독립 그룹으로 평가해야 합니다.</p>'
    )
    note['sections'] = [section('start', '새 웨이퍼를 검사할 때 무엇부터 고칠까요?', introduction)] + [
        (anchor, title, starts.get(anchor, '') + content) for anchor, title, content in note['sections']
    ]
