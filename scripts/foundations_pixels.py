"""One tiny synthetic camera example for the seven Foundations openings."""
from html import escape

TILE_A = ((2, 7), (4, 6))
TILE_B = ((7, 2), (6, 4))
GREEN = ((3, 1), (5, 2))
BLUE = ((8, 0), (1, 9))
WEIGHTS = ((1, -1), (1, -1))


def trace():
    def rgb(red):
        return tuple(tuple((red[r][c], GREEN[r][c], BLUE[r][c])
                           for c in range(2)) for r in range(2))

    nhwc = tuple(map(rgb, (TILE_A, TILE_B)))
    nchw = tuple(tuple(tuple(tuple(frame[r][c][channel] for c in range(2))
                             for r in range(2)) for channel in range(3))
                 for frame in nhwc)
    terms = tuple(tuple(tile[r][c] * WEIGHTS[r][c]
                        for r in range(2) for c in range(2))
                  for tile in (TILE_A, TILE_B))
    dots = tuple(map(sum, terms))
    return dict(rgb=nhwc[0], nhwc=nhwc, nchw=nchw, terms=terms, dots=dots,
                wrong_first_row=nhwc[0][0][0][:2],
                relu=tuple(max(0, x) for x in dots))


INK = '#193451'
MUTED = '#435b76'
BLUE_INK = '#174995'
GREEN_INK = '#106255'


def txt(x, y, value, size=14, color=INK, bold=False):
    value = str(value).replace('-', '−')
    return (f'<text x="{x}" y="{y}" text-anchor="middle" dominant-baseline="middle" '
            f'font-size="{size}" font-weight="{700 if bold else 500}" fill="{color}">{escape(value)}</text>')


def rect(x, y, w, h, fill, edge='#bed0e1', rx=5):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{edge}"/>'


def gray_ink(shade):
    """Choose the higher-contrast black or white on a neutral sRGB tile."""
    s = shade / 255
    light = s / 12.92 if s <= .04045 else ((s + .055) / 1.055) ** 2.4
    white_contrast = 1.05 / (light + .05)
    black_contrast = (light + .05) / .05
    return '#fff' if white_contrast >= black_contrast else '#000'


def cells(rows, x, y, *, size=35, selected=None, tint=None):
    chunks = []
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            l, top = x + c * size, y + r * size
            active = (r, c) == selected
            shade = 38 + 23 * max(0, min(9, value)) if isinstance(value, int) else 241
            color = tint or f'rgb({shade},{shade},{shade})'
            ink = INK if tint else gray_ink(shade)
            chunks += [rect(l, top, size, size, color, '#2862b6' if active else '#b8c8d9', 2),
                       txt(l + size / 2, top + size / 2, value, min(18, size * .44), ink, True)]
    return ''.join(chunks)


def arrow(x1, x2, y):
    return (f'<path d="M{x1} {y} H{x2} m-5 -5 5 5 -5 5" fill="none" '
            'stroke="#55779e" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')


def panel(x, y, w, h, label, value, selected=False):
    return (rect(x, y, w, h, '#e8f5ef' if selected else '#eef4fc') +
            txt(x+w/2, y+13, label, 11, MUTED) +
            txt(x+w/2, y+h*.67, value, 17, GREEN_INK if selected else BLUE_INK, True))


def figure(slug, body, height, caption):
    title = f'p4-pixels-{slug}-title'
    return (f'<figure data-p4-pixel="{slug}"><svg viewBox="0 0 320 {height}" '
            f'width="100%" style="display:block;max-width:30rem;margin-inline:auto;height:auto" '
            f'role="img" aria-labelledby="{title}"><title id="{title}">{escape(caption)}</title>'
            f'{body}</svg><figcaption>{escape(caption)}</figcaption></figure>')


def lead(slug):
    t = trace()
    chapters = {
        'scalar': (
            '카메라 그림에서 오른쪽 위 칸만 보세요. 이 칸의 밝기 값은 <strong>7</strong>입니다. 이처럼 숫자 하나만 떼어 보면 스칼라입니다.',
            cells(TILE_A, 52, 23, selected=(0, 1)) + arrow(131, 174, 48) +
            panel(185, 22, 84, 55, '선택한 값', TILE_A[0][1], True),
            103, '가상 카메라의 2×2 그림에서 오른쪽 위 칸만 읽으면 밝기 값 7입니다.',
            '밝기 7과 거리 7 mm는 숫자만 같고 뜻은 다릅니다. 검사 기록에는 값뿐 아니라 위치, 단위, 표현 범위도 남깁니다. 여기서 밝기는 0~9의 예시 숫자입니다.'),
        'vector': (
            '이번엔 위쪽 두 칸을 왼쪽부터 읽습니다. <strong>[2, 7]</strong>처럼 순서가 있는 목록이 벡터입니다.',
            txt(88, 16, '왼쪽 → 오른쪽', 12, MUTED) + cells((TILE_A[0],), 50, 31) +
            arrow(130, 170, 49) + panel(184, 23, 90, 60, '위쪽 줄', list(TILE_A[0]), True),
            86, '왼쪽 2, 오른쪽 7을 순서대로 읽으면 [2, 7]입니다. [7, 2]는 다른 줄입니다.',
            '값을 검사 기준과 비교할 때도 같은 위치끼리 짝지어야 합니다. 순서를 뒤집으면 값이 두 개라는 사실은 그대로지만, 검사 위치의 뜻이 바뀝니다.'),
        'matrix': (
            '아래쪽 줄 <strong>[4, 6]</strong>도 보관해 두 줄로 놓습니다. 이제 가로 위치뿐 아니라 몇 번째 줄인지도 알 수 있습니다. 이렇게 행과 열로 놓은 표가 행렬입니다.',
            txt(55, 43, '윗줄', 12, MUTED) + txt(55, 79, '아랫줄', 12, MUTED) +
            txt(109, 13, '왼쪽', 12, MUTED) + txt(144, 13, '오른쪽', 12, MUTED) +
            cells(TILE_A, 91, 25, selected=(1, 0)) + arrow(170, 201, 76) +
            panel(209, 48, 76, 48, '[1, 0]', TILE_A[1][0], True),
            102, '행을 먼저, 열을 나중에 적습니다. 0부터 세면 [1, 0]은 왼쪽 아래 값 4입니다.',
            '결함을 화면에 표시할 때 행(위→아래)과 열(왼쪽→오른쪽)을 바꾸면 다른 칸을 가리킵니다. 이 2×2 그림은 순서를 뒤집어도 크기는 같아서 특히 헷갈립니다.'),
        'tensor': (
            '같은 칸에 빨강·초록·파랑 숫자가 각각 있다면 어떨까요? 밝기에서 보던 2×2 그림을 빨강 판으로 삼고, 같은 크기의 초록·파랑 판도 놓아 봅니다.',
            ''.join(txt(60+i*100, 17, lab, 13, INK, True) +
                    cells(layer, 26+i*100, 30, size=34, selected=(0, 1), tint=color)
                    for i, (lab, layer, color) in enumerate((
                        ('빨강 R', TILE_A, '#fae9ea'), ('초록 G', GREEN, '#e5f3e9'),
                        ('파랑 B', BLUE, '#e7effb')))) +
            txt(160, 120, '오른쪽 위 · RGB = ' + str(t['rgb'][0][1]), 14, BLUE_INK, True),
            135, '각 판의 오른쪽 위 값은 R=7, G=1, B=0입니다. 한 장에 총 2×2×3=12개 값이 있습니다.',
            '세 판을 함께 다루는 배열에는 행·열뿐 아니라 색을 고르는 축도 필요합니다. 영상을 시간순으로 묶으면 시간 축이 더 생깁니다. 순서 없이 사진 두 장을 입력용 묶음으로 모은 배치 축과 시간 축은 같은 뜻이 아닙니다.'),
        'shape': (
            '사진 두 장을 한 묶음으로 모델에 보냅니다. 모델마다 “사진, 행, 열, 색”을 기대하기도 하고 “사진, 색, 행, 열”을 기대하기도 합니다. 숫자는 그대로 두고 들어갈 자리만 맞춥니다.',
            panel(8, 20, 136, 50, 'NHWC · 사진/행/열/색', '(2, 2, 2, 3)') +
            arrow(147, 172, 45) +
            panel(176, 20, 136, 50, 'NCHW · 사진/색/행/열', '(2, 3, 2, 2)', True) +
            txt(75, 91, '[0, 0, 1, 0] = 7', 13, BLUE_INK, True) +
            txt(244, 91, '[0, 0, 0, 1] = 7', 13, GREEN_INK, True),
            109, '첫 사진 오른쪽 위의 빨강 값 7을 추적했습니다. 축 위치가 달라져도 값과 사진 속 위치는 같습니다.',
            'N은 사진 장수, H는 높이, W는 너비, C는 색/채널입니다. 이 예시에서 '
            '<code>nchw = nhwc.transpose(0, 3, 1, 2)</code>처럼 채널 축을 옮기면 빨강 윗줄이 [2, 7]로 유지됩니다. '
            '같은 크기로 <code>reshape</code>만 하면 행 우선으로 펼친 순서가 유지되어 그 자리에 [2, 3]이 놓입니다. 원소 수 검사를 통과해도 색과 위치가 뒤섞일 수 있으므로 모델의 입력 계약과 dtype을 함께 확인합니다.'),
        'dot-product': (
            '그림에서 왼쪽과 오른쪽 중 어느 쪽이 더 밝은지 숫자 하나로 요약해 봅시다. 왼쪽은 +1, 오른쪽은 −1을 곱한 뒤 네 결과를 더합니다.',
            txt(52, 13, '밝기', 12, MUTED) + cells(TILE_A, 22, 25, size=30) +
            txt(106, 57, '×', 18) +
            txt(155, 13, '칸별 가중치', 12, MUTED) + cells(WEIGHTS, 125, 25, size=30, tint='#edf4fe') +
            arrow(197, 224, 56) + panel(234, 26, 72, 59, '모두 더해', t['dots'][0], True) +
            txt(160, 103, '2 − 7 + 4 − 6 = −7', 15, BLUE_INK, True),
            117, '같은 위치끼리 곱합니다. 네 곱 2, −7, 4, −6의 합은 −7로 오른쪽이 더 밝다는 뜻입니다.',
            '합성곱에서도 작은 칸 묶음마다 이 곱셈과 덧셈을 반복해 결과 지도에 기록합니다. 두 표를 같은 순서로 펼쳐야 합니다. 길이만 같고 위치가 어긋나면 틀린 결과가 나와도 오류 메시지는 없을 수 있습니다.'),
        'function': (
            '앞에서 오른쪽이 더 밝은 그림은 <strong>−7</strong>이 나왔습니다. 좌우를 바꾸면 <strong>+7</strong>입니다. 이제 “음수는 0으로, 0과 양수는 그대로”라는 한 가지 규칙을 적용합니다.',
            txt(68, 15, '앞 단계에서', 12, MUTED) + txt(253, 15, '규칙을 거치면', 12, MUTED) +
            panel(17, 28, 102, 49, '오른쪽이 밝음', t['dots'][0]) + arrow(123, 192, 52) +
            panel(202, 28, 102, 49, '음수 → 0', t['relu'][0], True) +
            panel(17, 87, 102, 49, '왼쪽이 밝음', f'{t["dots"][1]:+d}') + arrow(123, 192, 111) +
            panel(202, 87, 102, 49, '양수 유지', t['relu'][1], True),
            145, '같은 ReLU 규칙에 −7을 넣으면 0, +7을 넣으면 7입니다. 두 결과 모두 불량 판정은 아닙니다.',
            '이 함수는 신호의 크기만 바꾸고 배열의 모양은 바꾸지 않습니다. 예제에서는 한쪽 방향의 반응만 남지만, 실제 모델에서는 필터별 반응이 이후 계산에 쓰입니다. 입력보다 큰 수가 항상 좋은 결과라는 뜻은 아닙니다.'),
    }
    lead_text, body, height, caption, practical = chapters[slug]
    bridge = {
        'shape': '이제 별도 검산 예제로, 사진 한 장의 18개 값만 가지고 HWC → CHW를 직접 계산합니다.',
        'dot-product': '이제 별도 검산 예제로, 길이 3인 벡터 두 개의 내적을 직접 계산합니다.',
    }.get(slug)
    return (f'<p>{lead_text}</p>' + figure(slug, body, height, caption) +
            f'<p><strong>검사에서 왜 쓸까요?</strong> {practical}</p>' +
            (f'<p class="small">{bridge}</p>' if bridge else ''))
