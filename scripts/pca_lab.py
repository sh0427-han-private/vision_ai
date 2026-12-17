"""Generate the fixed 3-D teaching data and progressive PCA experiment markup."""
from html import escape
import json

PCA_DEMO = {
    "features": ["윤곽 강도", "표면 대비", "미세 홈 반응"],
    "training": [
        {"id": "A", "xy": [8, 8, 3]}, {"id": "B", "xy": [2, 2, 3]},
        {"id": "C", "xy": [7, 3, 3]}, {"id": "D", "xy": [3, 7, 3]},
        {"id": "E", "xy": [5, 5, 4]}, {"id": "F", "xy": [5, 5, 2]},
    ],
    "test": [8, 8, 6],
    "reference": "A",
}


def pca_lab():
    demo = escape(json.dumps(PCA_DEMO, ensure_ascii=False), quote=True)
    return f'''
<link rel="stylesheet" href="../assets/pca-lab.css">
<script src="../assets/pca-lab.js?v=plane-1" defer></script>
<section class="lab pca-lab" aria-label="PCA 차원 축소 계산 실습" id="pca-lab" data-pca-fixture="{demo}">
  <header class="lab-heading"><h3>세 축에서 두 축, 한 축으로</h3><span class="lab-badge">계산 실습</span></header>
  <p>가상의 금속 표면에서 설명용 수치 세 개를 읽었다고 가정합니다. 정상 A (8, 8, 3)와 검사점 (8, 8, 6)은 <strong>미세 홈 반응 하나만</strong> 다릅니다. 학습 데이터의 분산을 많이 남겨도 이 차이를 볼 수 있을까요?</p>
  <fieldset class="pca-controls" disabled aria-label="PCA 실습 조작">
    <div class="pca-dim" role="group" aria-label="남길 주성분 수">
      <span>남길 축</span>
      <button type="button" data-pca-dim="3" aria-pressed="false">3개 · 3D</button>
      <button type="button" data-pca-dim="2" aria-pressed="true">2개 · 평면</button>
      <button type="button" data-pca-dim="1" aria-pressed="false">1개 · 직선</button>
    </div>
    <label><input type="checkbox" data-pca-standardize> 학습 데이터로 표준화</label>
  </fieldset>
  <div class="pca-plots">
    <figure>
      <h4><span>01</span> 원래 특징 공간</h4>
      <svg viewBox="0 0 328 244" role="img" aria-label="정상과 검사점의 원래 세 축" data-pca-raw></svg>
      <figcaption>학습 평균을 뺀 입체 좌표 · 큰 초록 점은 정상 A, 바깥 원은 복원점입니다.</figcaption>
    </figure>
    <figure>
      <h4><span>02</span> 남긴 주성분 공간</h4>
      <svg viewBox="0 0 328 244" role="img" aria-label="남긴 축에 투영한 정상과 검사점" data-pca-proj></svg>
      <figcaption>원: 학습 정상 · 마름모: 검사점 · 점선: 검사점과 정상 A 사이</figcaption>
    </figure>
  </div>
  <div class="pca-variance-bars" aria-label="학습 데이터의 주성분별 분산 비율" data-pca-bars></div>
  <div class="pca-result" role="status" aria-live="polite">
    <div class="pca-numbers">
      <p><span>학습 분산 보존</span><strong data-pca-variance>96.30%</strong></p>
      <p><span>원래 공간 거리</span><strong data-pca-rawdistance>3.00</strong></p>
      <p><span>투영 공간 거리</span><strong data-pca-newdistance>0.00</strong></p>
    </div>
    <p data-pca-caption>96.30%를 보존했지만 이 검사점은 정상 A와 겹쳐 보입니다.</p>
    <p data-pca-reconstruct>검사점 복원 (8, 8, 3) · 원래 단위 복원 오차 3.00</p>
  </div>
  <details class="pca-details"><summary>실제 수치로 검산하기</summary>
    <p data-pca-fit-info></p>
    <table class="pca-points"><caption>원래 특징과 PC 좌표 · A–F로만 학습</caption><thead><tr><th scope="col">점</th><th scope="col">원래 특징</th><th scope="col">남긴 PC 좌표</th></tr></thead><tbody data-pca-table></tbody></table>
    <p class="lab-note">학습 평균 μ를 빼고, 표준화를 켠 경우 학습 표준편차 σ로 나눕니다. 그 뒤 표본 공분산(분모 n−1)의 고유벡터를 큰 고윳값부터 적용합니다. 검사점은 학습한 μ·σ·주성분을 그대로 사용합니다. 점선의 거리와 복원 오차는 각각 표시된 공간에서 계산한 L2입니다. <a href="https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.PCA.html">PCA</a> · <a href="https://scikit-learn.org/stable/common_pitfalls.html#data-leakage">학습 데이터로만 전처리를 맞추는 이유</a></p>
  </details>
  <p class="lab-note"><strong>PatchCore의 실제 기준과 구분하세요.</strong> 이 예시의 PCA는 보이는 좌표를 바꾼 것입니다. 실제로는 모델에서 정한 특징 공간의 점수를 사용해야 하며, PCA를 점수 계산에 적용하려면 새 방식으로 다시 검증해야 합니다. 표준화를 켜면 분산의 기준 자체가 달라지므로 두 모드의 보존 비율이 크다고 무조건 더 낫지는 않습니다.</p>
  <noscript><p>JavaScript를 켜면 축과 좌표를 바꿀 수 있습니다. 위 숫자는 표준화하지 않고 앞의 두 축만 남긴 가상 예시입니다.</p></noscript>
</section>'''
