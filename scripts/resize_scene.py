"""The same apple region at two real sampling resolutions; no network or JS required."""
ASSET='../assets/resize/'
ROI='<rect x="80" y="8" width="24" height="24" class="rs-mark-back"/><rect x="80" y="8" width="24" height="24" class="rs-mark"/>'

def _side(key, name, size, n):
    return f'''<div class="rs-side"><header><small>{name}</small><b>{size}</b></header>
<svg viewBox="80 8 24 24" data-resize-camera role="img" aria-label="{size} 영상의 꼭지와 잎 경계: 같은 영역의 가로와 세로가 각각 {n}픽셀">
<image href="{ASSET}{key}.png" width="160" height="90" preserveAspectRatio="none" image-rendering="pixelated"/>
<g class="rs-moving" opacity="0">{ROI}</g></svg><strong>{n} × {n}<small>픽셀</small></strong></div>'''

def resize_scene():
    return f'''<figure class="rs-scene" data-resize-scene aria-labelledby="rs-title">
<h3 id="rs-title">사진을 키우면 더 잘 보일까?</h3>
<p>사과 꼭지와 잎의 경계를 보세요. 두 사진을 같은 크기로 확대해도 보이는 윤곽은 다릅니다.</p>
<div class="rs-board"><div class="rs-source"><strong>사과의 같은 자리</strong>
<svg role="img" viewBox="0 0 160 90" aria-label="사과 사진에서 흰 테두리로 표시한 곳이 두 영상에서 비교할 영역입니다.">
<image href="{ASSET}source.webp" width="160" height="90" preserveAspectRatio="none"/>{ROI}</svg>
<small>같은 원본, 같은 위치입니다.</small></div>
<div class="rs-pair">{_side('low','낮은 해상도','160 × 90',24)}{_side('high','높은 해상도','640 × 360',96)}</div></div>
<figcaption><strong>같은 크기라도, 가진 정보는 다릅니다.</strong> 화면 확대는 픽셀을 크게 보여줄 뿐, 줄일 때 사라진 디테일을 되살리지는 못해요.</figcaption>
<button type="button" data-rs-replay hidden>확대 과정 보기</button><span class="rs-status" role="status"></span>
<details><summary>계산과 원본 보기</summary><p>실사형 생성 사과(800 × 600)에서 같은 800 × 450 영역을 한 번 잘랐습니다. 여기서 160 × 90과 640 × 360을 각각 Lanczos로 줄인 다음 더 작은 정사각형 영역을 같은 표시 크기로 확대했습니다. 작은 영상에서 왼쪽 위 (80, 8)부터 24 × 24칸, 큰 영상에서 (320, 32)부터 96 × 96칸입니다. 가로와 세로가 각각 4배이므로 같은 영역의 칸 수는 16배입니다. 실제 센서 실험이 아닌 이미지 리사이즈 예시입니다.</p></details></figure>'''
