"""Native five-step inspection of an actual PCA fit on a synthetic cloud."""


def pca_plane():
    return '''
<link rel="stylesheet" href="../assets/pca-plane.css">
<script src="../assets/pca-plane-math.js" defer></script>
<script src="../assets/pca-plane.js" defer></script>
<section class="lab pca-plane" id="pca-plane" aria-labelledby="pca-plane-heading">
  <header class="lab-heading"><h3 id="pca-plane-heading">PCA는 왜 이 평면을 고를까?</h3><span class="lab-badge">3D 계산 실습</span></header>
  <p>아래 여섯 점 실습과 별도로 만든 합성 점 256개입니다. 세 특징의 단위 스케일은 같습니다. <strong>다음</strong>으로 한 단계씩 넘기며, 3D의 어떤 차이를 2D에서 잃는지 확인해 보세요.</p>
  <fieldset class="plane-view" data-plane-interactive aria-label="PCA 평면 단계와 보기 조작" disabled>
    <nav class="plane-nav" aria-label="평면 실습 단계">
      <button type="button" data-plane-prev disabled aria-label="이전 단계">← 이전</button>
      <ol class="plane-steps">
        <li aria-current="step"><b>1</b><span>3D 점구름</span></li><li><b>2</b><span>후보 비교</span></li>
        <li><b>3</b><span>PCA 평면</span></li><li><b>4</b><span>직각 투영</span></li><li><b>5</b><span>2D 좌표</span></li>
      </ol>
      <button type="button" data-plane-next aria-label="다음 단계">다음 →</button>
    </nav>
    <figure class="plane-figure">
      <div class="plane-top">
        <span data-plane-count>01 / 05</span>
        <h4 data-plane-title>3D에 흩어진 학습점 256개</h4>
      </div>
      <canvas width="960" height="520" tabindex="0" role="img" data-plane-canvas
          aria-label="세 특징 축과 256개 합성 학습점의 3D 장면" aria-describedby="plane-canvas-guide">숫자로 계산한 3차원 점들을 움직이며 보여 주는 장면입니다.</canvas>
      <figcaption id="plane-canvas-guide" data-plane-legend>파란 점: 학습점 · 십자: 학습 평균 · 특징 X/Y/Z는 같은 스케일</figcaption>
    </figure>
    <p data-plane-manual class="plane-manual">캔버스에 초점을 두면 좌우 화살표로 단계를 넘길 수 있습니다.</p>
    <div class="plane-controls">
      <div class="plane-candidates" data-plane-candidates role="group" aria-label="같은 30도 후보 평면" hidden>
        <button type="button" data-plane-candidate="0" aria-pressed="true">후보 A</button>
        <button type="button" data-plane-candidate="1" aria-pressed="false">후보 B</button>
      </div>
      <div class="plane-viewtools" data-plane-orbit role="group" aria-label="3D 보는 각도">
        <button type="button" data-plane-turn="-1" aria-label="보는 각도 왼쪽">보기 ↶</button>
        <button type="button" data-plane-turn="1" aria-label="보는 각도 오른쪽">보기 ↷</button>
      </div>
      <div class="plane-motion" role="group" aria-label="현재 단계 움직임 제어">
        <button type="button" data-plane-pause disabled>잠깐 멈춤</button>
        <button type="button" data-plane-replay>동작 다시 보기</button>
      </div>
    </div>
    <div class="plane-readout" data-plane-readout role="status" aria-live="polite" aria-atomic="true">
      <p>한 점은 특징값 세 개를 뜻합니다. 밝고 어두운 점의 차이는 화면에서 보이는 깊이이며, 모델의 등급이 아닙니다.</p>
    </div>
  </fieldset>
  <details class="plane-proof"><summary>왜 수직거리의 제곱합을 쓰나요?</summary>
    <p>평면을 학습 평균 μ를 지나게 하고, 길이가 1인 수직 방향(법선)을 n으로 잡습니다.
    점 x 하나의 수직거리는 <code>|(x − μ) · n|</code>, 평면 위 복원 좌표는
    <code>x̂ = x − ((x − μ) · n)n</code>입니다.</p>
    <p>평균을 뺀 원래 점의 제곱길이는 평면에 남기는 제곱길이와 수직으로 버리는 제곱길이의 합입니다.
    <strong>같은 학습점들에서 버리는 양을 최소화하는 평면이, 남기는 분산을 최대화합니다.</strong>
    PCA는 이 평면을 공분산의 두 주성분으로 찾습니다. 실습의 두 30° 후보 다루기는 비교를 위한 것이지 실제 PCA의 탐색 단계가 아닙니다.</p>
    <p>예시는 학습점만으로 평균과 공분산을 맞췄고 표준화하지 않았습니다.
    <a href="https://doi.org/10.1098/rsta.2015.0202">Jolliffe·Cadima의 PCA 설명</a></p>
  </details>
  <p class="lab-note"><a href="#pca-lab">이어 보기: 여섯 점으로 3D → 2D → 1D와 표준화 직접 계산하기</a></p>
  <noscript><p>실습은 JavaScript가 필요합니다. 접힌 부분에서 수식과 숫자 계산 실습의 기본 예시를 읽을 수 있습니다.</p></noscript>
</section>
'''
