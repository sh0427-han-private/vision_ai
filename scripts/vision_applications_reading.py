"""Easy-first visual openings for Pixels and Vision Tasks only."""
from html import escape


def read_in_two_levels(title, easy, detail):
    return ('<h3>쉽게 보기</h3>' + easy +
            f'<details data-study-depth="detail"><summary>자세히 보기 · {escape(title)}</summary>'
            f'{detail}</details>')


def pick_out(body, fragment):
    """Move an existing figure or exercise, without recreating its markup."""
    if body.count(fragment) != 1:
        raise ValueError('Expected one visual or exercise in the original lesson section')
    return body.replace(fragment, '', 1)


def image_figure(key, alt, markup, *, width=360, height=120):
    return (f'<figure class="study-diagram"><svg data-reading-visual="{key}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(alt)}" '
            f'style="display:block;width:100%;height:auto" '
            f'font-family="Inter,Malgun Gothic,Noto Sans CJK KR,sans-serif">{markup}</svg></figure>')


def image_label(x, y, text, *, color='#203455', size=12, bold=False):
    return (f'<text x="{x}" y="{y}" fill="{color}" text-anchor="middle" '
            f'font-size="{size}" font-weight="{700 if bold else 450}">{escape(text)}</text>')


def same_scene(mode):
    scene = ('<rect x="6" y="6" width="128" height="102" rx="9" fill="#eaf0f8"/>'
             '<rect x="18" y="19" width="104" height="76" rx="12" fill="#bed0e4" stroke="#607d9f"/>'
             '<circle cx="48" cy="47" r="7" fill="#425a72"/>'
             '<path d="M76 74L82 60L88 66L97 47" stroke="#425a72" stroke-width="4" fill="none" '
             'stroke-linecap="round" stroke-linejoin="round"/>')
    if mode == 'box':
        scene += ('<rect x="35" y="34" width="26" height="26" rx="2" fill="none" stroke="#2454a6" stroke-width="2.5"/>'
                  '<rect x="70" y="41" width="34" height="40" rx="2" fill="none" stroke="#2454a6" stroke-width="2.5"/>')
    if mode in ('mask', 'instances'):
        second = '#dc960e' if mode == 'instances' else '#108273'
        scene += ('<circle cx="48" cy="47" r="7" fill="#108273" stroke="#065649" stroke-width="1"/>'
                  f'<path d="M76 74L82 60L88 66L97 47" stroke="{second}" stroke-width="4" fill="none" '
                  'stroke-linecap="round" stroke-linejoin="round"/>')
    return scene


def output_gallery():
    cards = [
        ('label', '무엇?', '결함 있음', '그림 전체에 붙인 이름: 결함 있음'),
        ('box', '어디?', '네모 두 개', '결함을 둘러싼 네모 두 개'),
        ('mask', '어떤 픽셀?', '결함 모양만 색칠', '결함 경계를 따른 픽셀 영역 두 곳'),
    ]
    return ('<div class="vision-output-grid">'
            + ''.join(f'<figure class="study-diagram vision-output-card" data-vision-output="{key}">'
                      f'<figcaption><strong>{question}</strong><span>{result}</span></figcaption>'
                      f'<svg viewBox="0 0 140 114" role="img" aria-label="{alt}" '
                      f'style="display:block;width:100%;height:auto">{same_scene(key)}</svg></figure>'
                      for key, question, result, alt in cards)
            + '</div>')


def mask_comparison():
    markup = ('<g transform="translate(19,4)">' + same_scene('mask') + '</g>'
              '<g transform="translate(202,4)">' + same_scene('instances') + '</g>'
              + image_label(89, 135, '같은 종류, 같은 색', bold=True)
              + image_label(272, 135, '두 개체, 따로 표시', bold=True))
    return image_figure('mask-classes', '왼쪽: 픽셀마다 결함 종류 표시. 오른쪽: 같은 종류라도 별개의 결함 두 개를 구분.',
                        markup, height=147)


def overlap_picture():
    groups = [('정답만 20', 2, '#b5d9f5'), ('겹침 80', 8, '#24858a'), ('예측만 40', 4, '#f3cd90')]
    markup, k = '', 0
    for label, count, tint in groups:
        markup += image_label(18 + (k + count / 2) * 23, 24, label, bold=True, size=11)
        for i in range(k, k + count):
            markup += (f'<rect data-iou-tile="{i + 1}" x="{18 + i * 23}" y="35" width="20" height="28" '
                       f'rx="2" fill="{tint}" stroke="#52718e"/>')
        k += count
    markup += '<path d="M18 72v6h322v-6" fill="none" stroke="#526884"/>'
    markup += image_label(180, 99, '한 번이라도 칠해진 140픽셀', bold=True)
    return image_figure('iou-cells', '한 칸은 10픽셀. 정답만 20, 겹침 80, 예측만 40. 합집합 140픽셀.',
                        markup, height=113)


def unet_picture():
    markup = (
        '<path d="M72 33 V14 H284 V33 M281 30l3 4 3-4" fill="none" stroke="#11786a" stroke-width="2"/>'
        '<defs><pattern id="mask-square-grid" width="12" height="12" patternUnits="userSpaceOnUse">'
        '<path d="M 0 12 V 0 H12" fill="none" stroke="#c2d4e5"/></pattern></defs>'
        '<rect x="30" y="34" width="84" height="72" rx="4" fill="#e9f2fe" stroke="#89a7cb"/>'
        '<rect x="30" y="34" width="84" height="72" rx="4" fill="url(#mask-square-grid)"/>'
        '<path d="M52 88l15-34 12 13 14-16" stroke="#2454a6" stroke-width="4" fill="none"/>'
        '<rect x="156" y="59" width="48" height="47" rx="5" fill="#cad7e5" stroke="#627a98"/>'
        '<path d="M168 92l12-19 12 5" stroke="#577892" stroke-width="10" fill="none"/>'
        '<rect x="242" y="34" width="84" height="72" rx="4" fill="#edf8f5" stroke="#64a99e"/>'
        '<rect x="242" y="34" width="84" height="72" rx="4" fill="url(#mask-square-grid)"/>'
        '<path d="M264 88l15-34 12 13 14-16" stroke="#11786a" stroke-width="4" fill="none"/>'
        '<path d="M119 72h29m-5-4 5 4-5 4m67-4h25m-5-4 5 4-5 4" fill="none" stroke="#4b6786" stroke-width="2"/>')
    markup += image_label(180, 12, '세밀한 위치 정보도 전달', color='#11786a', bold=True, size=11)
    markup += image_label(72, 127, '처음 · 세밀함', bold=True, size=11)
    markup += image_label(180, 127, '줄여서 · 큰 모양', bold=True, size=11)
    markup += image_label(284, 127, '펼쳐서 · 경계 표시', bold=True, size=11)
    return image_figure('unet-outline', '작아질 때 잃기 쉬운 세밀한 위치 정보를 위쪽 길로 전달하고, 전체 모양 특징과 결합해 경계를 표시하는 개념도.',
                        markup, height=136)


PIXELS_OPENINGS = {
    'overview': ('파일에서 픽셀 배열과 모델 입력까지',
                 '<p><strong>사진을 읽으면 ‘사과’라는 이름 대신 색 숫자가 나와요.</strong> '
                 '설명용 한 칸의 빨강·초록·파랑은 <strong>[173, 9, 13]</strong>을 그림에서 찾아보세요.</p>'),
    'pixels': ('흑백·RGB·RGBA의 배열과 값 범위',
               '<p><strong>같은 칸의 색을 어떻게 적을까요?</strong> 흑백은 밝기 하나로, RGB 색은 같은 위치의 빨강·초록·파랑 세 값으로 표현해요. '
               '빨강·초록·파랑이 세 단계로 바뀌는 게 아니라, <strong>그 칸에 동시에 붙은 값</strong>이에요. 앞의 8 × 8 격자는 설명용 숫자이고, 아래 사과 채널 그림의 숫자는 원본 이미지의 한 위치에서 읽었어요.</p>'
               '<p>아래 공원 실습은 생성 사과의 확대 그림과 다른 자료입니다. 실제 사진에서 <strong>(x 938, y 599)의 RGB는 (130, 122, 103)</strong>이에요. '
               '같은 사진을 확대하고 이 숫자들이 채널마다 갈라졌다가 원래 색으로 합쳐지는 것을 확인하세요.</p>'),
    'layout': ('HWC·CHW·NCHW와 채널 순서',
               '<p><strong>사진은 그대로인데 칸을 세는 순서를 바꾸면?</strong> 가로·세로·색 정보를 어떤 순서로 적는지만 달라져요. '
               '어떤 순서인지 모델과 약속하지 않으면, 같은 숫자도 다른 위치나 색으로 읽힐 수 있어요.</p>'
               '<div class="two-col"><div class="mini-card"><strong>위치마다 세 색</strong><p><code>224 × 224 × 3</code></p></div>'
               '<div class="mini-card"><strong>색마다 한 장씩</strong><p><code>3 × 224 × 224</code></p></div></div>'),
    'resize': ('늘이기·자르기·채우기와 세밀한 부분 손실',
               '<p><strong>직사각형 사진을 정사각형 칸에 넣으면?</strong> 강제로 늘이면 모양이 찌그러지고, 넘치는 부분을 자르면 가장자리를 놓쳐요. '
               '빈 칸을 채우는 방법은 전체를 남기지만, 사진 밖의 빈 부분을 구분해야 해요. 같은 사과를 네 가지로 비교해 보세요.</p>'),
    'illumination': ('밝기 실습의 계산식과 실제 조명과의 차이',
                     '<p><strong>같은 물체를 더 밝게 비추면 숫자가 바뀝니다.</strong> 아래는 공원 사진이 아닌 '
                     '<strong>합성 8 × 8 밝기 실습</strong>이에요. 밝기를 높이면 값은 커지지만 8비트에서 255를 넘겨 적을 수 없어요. '
                     '<strong>170 × 1.8</strong>은 306이지만 표시되는 값은 255예요.</p>'),
    'normalization': ('자료형·범위·채널별 정규화 공식',
                      '<p><strong>모델에 주기 전에 숫자를 맞춰 적어요.</strong> 같은 빨강 173도 정수 173으로 쓸지, 소수 173.0으로 쓸지, '
                      '255로 나눠 약 0.678로 쓸지는 다른 선택이에요. 그다음 평균을 빼는 변환은 또 다른 일입니다.</p>'
                      '<div class="callout"><p><strong>173 → 173.0</strong> 적는 형식만 변경 · '
                      '<strong>173.0 ÷ 255 ≈ 0.678</strong> 숫자 범위 변경</p></div>'),
}

TASKS_OPENINGS = {
    'overview': ('정답 자료와 네 가지 출력 형식',
                 '<p><strong>같은 부품에서 무엇을 답할까요?</strong> 점과 가느다란 금이 그려진 예시입니다.</p>'
                 + output_gallery() +
                 '<p>사진은 같지만 질문에 따라 답을 이름, 네모, 픽셀 색칠로 달리 표시합니다.</p>'),
    'visual': ('같은 그림에서 상자와 마스크가 다른 점',
               '<p><strong>‘결함’이라는 종류만 칠할까요, 두 결함을 따로 셀까요?</strong> '
               '왼쪽은 모든 결함 픽셀을 같은 색으로, 오른쪽은 같은 종류라도 두 대상을 서로 다르게 표시합니다.</p>'
               + mask_comparison()),
    'pipeline': ('특징 추출·결합·출력과 후처리',
                 '<p><strong>사진을 보고 바로 네모부터 그리는 것은 아니에요.</strong> 먼저 선과 무늬 같은 단서를 모으고, '
                 '작은 흠과 넓은 부분의 단서를 함께 살핀 뒤, 필요한 답 모양으로 바꿉니다.</p>'
                 '<div class="callout"><p>사진 → <strong>단서 찾기</strong> → <strong>여러 크기 단서 모으기</strong> → '
                 '<strong>이름·상자·마스크 중 필요한 답</strong></p></div>'),
    'iou': ('IoU·Dice 공식과 쓰는 상황',
            '<p><strong>두 사람이 같은 곳을 칠했을까요?</strong> 정답과 모델이 공통으로 칠한 부분만 세고, '
            '둘 중 하나라도 칠한 곳 전체에서 어느 정도를 차지하는지 봅니다. 그림의 작은 칸 하나가 10픽셀이에요.</p>'
            + overlap_picture()
            + '<p>80픽셀이 겹쳤고 한 번이라도 칠해진 곳은 140픽셀이에요. <strong>80 ÷ 140 ≈ 0.57</strong>이 '
            '겹침을 보는 한 방법인 IoU입니다.</p>'),
    'segmentation_context': ('작게 줄이는 이점과 경계 손실',
                             '<p><strong>작은 사진은 전체 모양을 빠르게 보지만, 가느다란 금의 위치는 흐려질 수 있어요.</strong> '
                             '반대로 확대된 조각만 보면 세밀하지만 그 조각이 전체에서 어디인지 놓칠 수 있어요. '
                             '경계까지 칠하려면 큰 모양과 세밀한 위치가 둘 다 필요합니다.</p>'),
    'unet_architecture': ('U-Net 단계별 크기와 채널 연결',
                          '<p><strong>전체 모양을 본 뒤 다시 크게 펼쳐도, 사라진 위치 단서가 저절로 돌아오지는 않아요.</strong> '
                          'U-Net은 크게 펼치는 길에, 작게 줄이기 전 더 세밀한 단서도 건네줘요. 두 단서를 함께 써서 경계를 그립니다.</p>'
                          + unet_picture()),
    'unet_original': ('원 논문의 입력·출력 크기와 crop·loss',
                      '<p><strong>원래 U-Net은 들어온 그림 그대로의 크기로 내보내지 않았어요.</strong> '
                      '가장자리까지 같은 크기로 남기는 현대 방식도 있지만, 논문과 같은 조건인지 먼저 확인해야 합니다.</p>'),
    'unet_scope': ('원 논문의 적용 범위와 검사 한계',
                   '<p><strong>좋은 윤곽 모델도 사진에서 놓친 정보를 만들어내지는 못해요.</strong> '
                   '금이 너무 작아 몇 칸에 뭉개졌거나 정답 표시가 들쭉날쭉하면, 우리 사진에 잘 맞는지 따로 확인해야 해요.</p>'),
}


def use_easy_openings(notes, promoted_pixels):
    for item in notes:
        slug = item['slug']
        if slug not in ('pixels', 'tasks'):
            continue
        openings = PIXELS_OPENINGS if slug == 'pixels' else TASKS_OPENINGS
        sections = []
        for anchor, title, body in item['sections']:
            if anchor in openings:
                label, easy = openings[anchor]
                if slug == 'pixels':
                    visible = promoted_pixels.get(anchor, ())
                    for visual in visible:
                        body = pick_out(body, visual)
                        easy += visual
                if slug == 'pixels' and anchor == 'overview':
                    easy += ('<p>세 숫자는 그 칸의 색을 알려 줍니다. 숫자 어느 곳에도 사과라는 이름은 없어요. '
                             '실제 이미지의 한 점은 다음 구역에서 살펴봅니다.</p>')
                if '<div class="diagram">' in body:
                    body = ('<p class="small">자세한 도식이 화면보다 넓으면 도식 안을 좌우로 밀어 보세요.</p>' + body)
                body = read_in_two_levels(label, easy, body)
            sections.append((anchor, title, body))
        item['sections'] = sections
