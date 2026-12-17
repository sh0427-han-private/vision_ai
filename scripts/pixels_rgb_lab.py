"""The optional park-photo experiment belongs to the Pixel note."""


def rgb_study_lab():
    return """
<details class="rgb-study" id="rgb-3d">
  <summary>실습: 사진을 픽셀 숫자와 RGB로 펼쳐 보기</summary>
  <div class="rgb-study-body">
    <nav class="rgb-study-nav" aria-label="사진과 RGB 실습 단계">
      <button type="button" data-rgb-prev disabled>← 이전</button>
      <div class="rgb-study-stage" role="status" aria-live="polite" aria-atomic="true">
        <span class="rgb-study-count" data-rgb-count>1 / 6</span>
        <strong data-rgb-title>공원 사진</strong>
      </div>
      <button type="button" data-rgb-next disabled>다음 →</button>
    </nav>
    <p class="rgb-study-copy" id="rgb-study-description" data-rgb-description>사람은 사진 속 대상과 동작부터 알아봅니다.</p>
    <div class="rgb-study-visual">
      <div class="rgb-study-view" data-rgb-view>
        <canvas data-rgb-paper aria-hidden="true"></canvas>
        <canvas data-rgb-canvas tabindex="0" aria-label="공원 사진의 픽셀과 RGB 채널 시각화" aria-describedby="rgb-study-description"></canvas>
        <canvas data-rgb-ink aria-hidden="true"></canvas>
        <p data-rgb-status class="rgb-study-status" role="status" hidden></p>
        <button type="button" class="rgb-study-retry" data-rgb-retry hidden>다시 시도</button>
      </div>
    </div>
    <div class="rgb-study-actions" data-rgb-tools="scene">
      <button type="button" data-rgb-action="intro" aria-pressed="true">사진 속 표시</button>
    </div>
    <div class="rgb-study-actions" data-rgb-tools="array" aria-label="숫자 배열 조작" hidden>
      <button type="button" data-rgb-action="compare" aria-pressed="false">사진 ↔ 숫자</button>
      <button type="button" data-rgb-action="fit">전체 배열</button>
      <button type="button" data-rgb-action="less" aria-label="배열 축소">−</button>
      <button type="button" data-rgb-action="more" aria-label="배열 확대">+</button>
      <button type="button" data-rgb-action="band" data-band="0" aria-label="R 채널" aria-pressed="true">R</button>
      <button type="button" data-rgb-action="band" data-band="1" aria-label="G 채널" aria-pressed="false">G</button>
      <button type="button" data-rgb-action="band" data-band="2" aria-label="B 채널" aria-pressed="false">B</button>
    </div>
    <div class="rgb-study-actions" data-rgb-tools="blend" aria-label="RGB 합성과 밝기" hidden>
      <button type="button" data-rgb-action="blend">채널 펼치기</button>
      <button type="button" data-rgb-action="tint" aria-pressed="true" hidden>채널색</button>
      <label data-rgb-gain-label>밝기 <input type="range" min="0" max="100" value="100" data-rgb-brightness>
        <output data-rgb-gain>100%</output></label>
    </div>
    <output class="rgb-study-readout" data-rgb-value aria-label="선택한 픽셀의 좌표와 RGB 값" hidden></output>
    <p class="rgb-study-credit"><a href="https://commons.wikimedia.org/wiki/File:Central_Park_in_Autumn.jpg" target="_blank" rel="noopener noreferrer">Central Park in Autumn · Paul Harrison</a> · <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener noreferrer">CC BY-SA 4.0</a> · 확대·채널 분리</p>
    <noscript><p>이 실습에는 자바스크립트가 필요합니다. 위의 사과 그림에서 같은 위치의 R·G·B 값을 비교해 보세요.</p></noscript>
  </div>
</details>"""
