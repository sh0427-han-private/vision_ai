"""Compact static previews of the existing model exercises, with no new interaction."""
from html import escape
from vit_attention_lab import fixture

# Frozen copy of assets/site.js's 5×5 beginner convolution fixture.
# Its picture and the results are verified against the unchanged live exercise.
CONV_ROW = (0, 0, 1, 1, 1)
CONV_KERNEL = ((-1, 0, 1),) * 3


def text(x, y, value, size=13, color="#213b54", bold=False):
    return (f'<text x="{x}" y="{y}" text-anchor="middle" '
            f'font-size="{size}" font-weight="{750 if bold else 600}" '
            f'fill="{color}">{escape(str(value))}</text>')


def conv_opening():
    body = []
    for left, shift, label in ((15, 0, "경계가 창 안에"), (184, 2, "경계가 창 밖에")):
        top, px = 27, 13
        for y in range(5):
            for x, v in enumerate(CONV_ROW):
                fill = "#e9eef5" if v else "#364e68"
                body.append(f'<rect x="{left+x*px}" y="{top+y*px}" width="12" height="12" rx="1.5" fill="{fill}"/>')
        body.append(f'<rect x="{left+shift*px-1}" y="{top-1}" width="40" height="40" rx="3" fill="none" stroke="#17754c" stroke-width="2.2"/>')
        response = sum(v * k for row in CONV_KERNEL for v, k in zip(CONV_ROW[shift:shift+3], row))
        body.append(f'<rect x="{left+78}" y="39" width="57" height="31" rx="7" fill="#e2f3ed"/>')
        body.append(text(left+106, 59, f"반응 {response}", 14, "#17684a", True))
        body.append(text(left+66, 19, label, 12))
    body.append('<path d="M152 58h18m-6-5 6 5-6 5" stroke="#526c86" stroke-width="2" fill="none"/>')
    return ''.join(body), 100


def vit_opening():
    cfg = fixture()
    specs = ((cfg["query"], "A2", 190, "#17694d", ""), (cfg["key"], "D3", 254, "#29548c", 'stroke-dasharray="3 2"'))
    body = [text(67, 15, "같은 그림 · 8×8", 12)]
    for y, row in enumerate(cfg["image"]):
        for x, v in enumerate(row):
            gray = round(v * 255)
            body.append(f'<rect x="{27 + x*10}" y="{22 + y*10}" width="10" height="10" fill="rgb({gray},{gray},{gray})"/>')
    body.append('<path d="M128 61h27m-6-5 6 5-6 5" stroke="#526c86" stroke-width="2" fill="none"/>')
    for i, name, left, ink, dash in specs:
        r, c = divmod(i, cfg["side"])
        x0, y0 = c*cfg["patchSide"], r*cfg["patchSide"]
        body.append(f'<rect x="{27+x0*10}" y="{22+y0*10}" width="20" height="20" fill="none" stroke="white" stroke-width="4"/>')
        body.append(f'<rect x="{27+x0*10}" y="{22+y0*10}" width="20" height="20" fill="none" stroke="{ink}" stroke-width="2.2" {dash}/>')
        body.append(text(left+22, 26, name, 13, ink, True))
        for y in range(2):
            for x in range(2):
                v = cfg["image"][y0+y][x0+x]
                gray = round(v * 255)
                body.append(f'<rect x="{left+x*22}" y="{37+y*22}" width="22" height="22" fill="rgb({gray},{gray},{gray})"/>')
                body.append(text(left+x*22+11, 51+y*22, f"{v:.2f}", 9.5, "#233941" if v>.5 else "white", True))
        body.append(f'<rect x="{left}" y="37" width="44" height="44" fill="none" stroke="{ink}" stroke-width="2" {dash}/>')
    body.append(text(245, 100, "픽셀 값은 같고 위치는 다릅니다", 11, "#38566f"))
    return ''.join(body), 110


def opening(model):
    if model == "cnn":
        body, height = conv_opening()
        description = "같은 5×5 숫자 그림에서 3×3 창을 옮깁니다. 세로 경계가 창 안에 있을 때 반응 3, 창 밖에 있을 때 0입니다."
        explain = "점을 찾는 첫 단서로 밝기 경계만 단순하게 그렸습니다. 같은 창에서 경계를 읽으면 3, 일정한 곳을 읽으면 0입니다."
        link, action = "#convolution", "같은 창 계산과 실습 보기"
    elif model == "vit":
        body, height = vit_opening()
        description = "같은 8×8 숫자 그림에서 다른 위치의 A2, D3를 펼칩니다. 두 조각의 네 값은 0.82, 0.19, 0.79, 0.24로 같습니다."
        explain = "멀리 떨어진 두 조각의 픽셀 값이 똑같습니다. 조각이 원래 어느 자리에 있었는지는 어떻게 구별할까요?"
        link, action = "#vit-token-lab", "실습에서 위치 정보 껐다 켜기"
    else:
        raise ValueError(model)
    title = f"model-first-{model}-title"
    return (f'<figure class="model-first" data-first-model-example="{model}">'
            '<p class="model-first-label">처음 예시</p>'
            f'<svg viewBox="0 0 320 {height}" role="img" aria-labelledby="{title}">'
            f'<title id="{title}">{description}</title>{body}</svg>'
            f'<figcaption>{explain} <a href="{link}">{action} →</a></figcaption></figure>')
