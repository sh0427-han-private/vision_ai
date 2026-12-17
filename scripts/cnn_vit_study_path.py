"""Reader-first openings for the two model notes, preserving their worked examples and labs."""
from re import subn
from model_openings import opening


def first_paragraph(content, replacement):
    # Refuse to rewrite an unexpected section; it may have changed in a parallel study release.
    result, n = subn(r"^<p>.*?</p>", lambda _: replacement, content, count=1)
    if n != 1:
        raise ValueError("Expected an existing first paragraph in the CNN/ViT learning path")
    return result


CNN = {
    "overview": (
        "사진의 작은 점을 어디서든 찾으려면?",
        """<p>컨베이어 위 사과가 조금 오른쪽으로 갔습니다. 사진의 숫자들은 달라졌지만 찾고 싶은 작은 어두운 점은 같습니다. CNN은 창 안의 <strong>가까운 숫자를 비교</strong>하고, 같은 가중치를 다른 위치에서도 씁니다. 점이 옮겨졌다면 반응 위치도 옮겨질 수 있습니다. 사진을 옮겨도 최종 판정이 항상 같다는 뜻은 아닙니다.</p><p>작은 가중치 격자를 <strong>커널</strong>, 창을 옮기며 얻은 값의 격자를 <strong>특징 맵</strong>이라고 부릅니다. 실제 학습에서는 어떤 커널이 검사에 유용한지 데이터를 보고 정합니다.</p>""",
        "replace",
    ),
    "kernel": (
        "작은 숫자 격자로 어느 쪽이 더 밝은지 봅니다",
        """<p>세 칸 <code>[0, 1, 2]</code>에서 오른쪽 값 2와 왼쪽 값 0을 비교하면 차이는 2입니다. 아래 좌우 차분 커널은 이 계산을 위·가운데·아래 행에서 한 번씩 적용합니다. 크고 작은 반응은 이 커널이 찾는 방향의 밝기 차이이지, 불량 여부가 아닙니다.</p><p>여기서 입력은 5×5 합성 숫자, 커널은 각 행이 <code>[−1, 0, 1]</code>인 3×3 가중치 격자입니다. 같은 위치의 아홉 쌍을 곱하고 더해 출력의 한 칸을 채웁니다. 편향은 0이고 출력 격자는 3×3입니다.</p>""",
        "replace",
    ),
    "convolution": (
        "같은 창을 옮기면 어떤 출력 칸이 달라질까요?",
        """<p>이번에는 아래 5×5 입력에서 밝기가 갑자기 바뀌는 세로 경계를 찾아봅니다. 슬라이더를 첫 위치에서 오른쪽으로 두 칸 옮겨 보세요. 밝기 경계가 창에서 빠지면 출력은 <strong>3에서 0</strong>으로 바뀝니다. 앞의 연속 정수 입력과 커널은 같고, 비교하는 입력만 다릅니다.</p><p>각 위치의 아홉 쌍을 곱해 더하고 편향을 더합니다. 딥러닝에서 보통 Conv라고 부르지만, 커널을 뒤집지 않으므로 수학적으로는 <em>상호상관(cross-correlation)</em>입니다.</p>""",
        "replace",
    ),
    "channels": (
        "RGB 세 장을 함께 보고, 필터마다 특징 맵 한 장을 얻습니다",
        """<p>같은 작은 창을 빨강·초록·파랑 세 장에 겹쳐 놓으세요. 필터 <strong>하나</strong>는 세 채널의 같은 위치를 모두 읽고 3×3×3 = 27개의 값을 가중합해 출력 한 칸을 계산합니다. 이 필터를 사진 전체에 옮기면 맵 한 장, 다른 필터까지 32개 쓰면 맵 32장이 생깁니다.</p><p>PyTorch에서 그룹을 나누지 않은 <code>Conv2d(groups=1)</code>의 가중치 배열은 <code>[출력 채널, 입력 채널, 커널 높이, 커널 너비]</code>입니다. 다음 층은 RGB 대신 이전 층에서 받은 맵을 읽습니다.</p>""",
        "replace",
    ),
    "shape": (
        "창을 어떻게 옮기느냐에 따라 출력 격자가 달라집니다",
        """<p>5×5 입력에 3×3 창을 놓습니다. 바깥을 채우지 않고 한 칸씩 움직이면 가로·세로 각각 3곳에 놓을 수 있습니다. 두 칸씩 움직이면 각각 2곳입니다. 대신 한 칸씩 움직이면서 양쪽에 한 칸씩 채우면 5곳까지 놓을 수 있습니다. <strong>커널 크기는 같고, 창을 놓는 위치의 개수만 바뀝니다.</strong></p>""",
        "prepend",
    ),
    "nonlinear": (
        "가중합 뒤에 ReLU를 두는 이유",
        """<p>합성곱에서 음수 점수도 나옵니다. 이 예의 ReLU는 <strong>−2 → 0, 0.5 → 0.5</strong>처럼 음수만 0으로 바꿉니다. 맵의 높이·너비·채널 수는 그대로입니다. 큰 양수가 곧 불량이라는 의미도 아닙니다.</p><p>가중치 곱과 편향 덧셈뿐인 층을 여러 번 이으면 하나의 아핀 변환으로 합칠 수 있습니다. 그 사이에 ReLU처럼 선을 꺾는 연산을 넣으면 단순한 가중합만 반복할 때와 다른 관계를 표현할 수 있습니다.</p>""",
        "replace",
    ),
    "pooling": (
        "최대 풀링과 평균 풀링은 무엇을 남길까요?",
        """<p>이미 찾은 강한 반응 하나를 남길지, 영역 전체의 평균 반응을 남길지 골라봅시다. 두 방식 모두 더 작은 격자를 만들기 때문에, 반응이 있던 <strong>칸의 위치 정보 일부</strong>는 사라집니다. 미세한 점을 찾는 검사에서는 이 손실이 중요한지 확인하세요.</p>""",
        "prepend",
    ),
    "architectures": (
        "두세 번 반복하면 넓은 패턴을 볼 수 있습니다",
        """<p>첫 층은 작은 경계 하나에 반응하고, 다음 층은 가까운 여러 반응을 입력 삼아 더 넓은 패턴을 계산할 수 있습니다. 층을 어떻게 반복하느냐가 CNN 설계의 한 부분입니다. 아래 VGG는 3×3 층을 반복하는 설계, ResNet은 그 층을 더 깊게 학습하기 위한 연결 방식입니다.</p><p>특징을 분류에 쓸지, 위치나 영역을 찾는 데 쓸지는 뒷부분인 <strong>과제별 출력부</strong>가 정합니다. 풀링·Flatten·완전연결층이 모든 CNN의 필수 순서는 아닙니다.</p>""",
        "replace",
    ),
    "resnet_problem": (
        "왜 더 깊은 CNN이 학습 데이터부터 덜 맞혔을까요?",
        """<p>층을 더 쌓았다면 적어도 기존 모델이 하던 일을 그대로 할 수 있을 것처럼 보입니다. 그런데 ResNet 논문에서는 일부 더 깊은 일반 CNN이 <strong>학습 데이터에서도 오차가 더 컸습니다</strong>. 학습 오차는 낮고 새 데이터에서만 나빠지는 과적합과는 다른 현상입니다. 논문은 이 최적화 문제를 <em>degradation</em>이라고 설명합니다.</p>""",
        "replace",
    ),
    "residual_block": (
        "ResNet: 원래 특징에 필요한 변화만 더합니다",
        """<p>입력 <code>x</code>는 한 경로로 그대로 보내고, 다른 경로는 그 특징을 얼마나 바꿀지 나타내는 <code>F(x)</code>를 계산합니다. 그다음 <strong>같은 위치의 숫자끼리 더해서</strong> 두 경로를 하나로 만듭니다. 변화가 필요 없는 합산 지점이라면 <code>F(x)=0</code>일 때 <code>x</code>가 그대로 남습니다.</p>""",
        "prepend",
    ),
    "residual_shape": (
        "두 경로의 모양을 맞춘 뒤 같은 칸끼리 더합니다",
        """<p>한쪽에 특징 맵 64장, 다른 쪽에 128장이 있거나 가로·세로가 다르면 같은 칸이 맞지 않습니다. 아래에서는 주 경로가 <code>[B,64,56,56] → [B,128,28,28]</code>로 바뀝니다. 우회 경로의 <strong>1×1 합성곱</strong>이 채널을 128개로 바꾸고, <strong>stride 2</strong>가 28×28 위치만 읽어 덧셈의 크기를 맞춥니다.</p><p>이를 <em>projection shortcut</em>이라고 합니다. 모양이 같다면 원본을 그대로 우회할 수 있습니다. 원 논문은 모양을 맞추는 방법으로 프로젝션 외에 공간 다운샘플링과 채널 0 채우기도 비교했습니다.</p>""",
        "replace",
    ),
    "resnet_scope": (
        "논문 결과를 새 검사 장비로 바로 옮길 수는 없습니다",
        """<p>원 논문의 ImageNet 실험은, 같은 깊이의 일반 네트워크와 비교했을 때 residual 연결이 깊은 모델 학습에 도움이 될 수 있음을 보여줍니다. <strong>모든 기울기 문제를 없애거나 깊을수록 늘 좋아진다는 결과는 아닙니다.</strong></p>""",
        "replace",
    ),
}

VIT = {
    "problem": (
        "멀리 떨어진 두 부분도 한 번에 비교할 수 있을까요?",
        """<p>위의 흑백 그림은 원리 확인용으로 만든 합성 그림입니다. 왼쪽과 오른쪽의 조각을 비교해 봤습니다. ViT는 사진을 고정 크기의 <strong>패치</strong>로 나눈 다음, 각 조각을 숫자 벡터인 <strong>토큰</strong>으로 바꿉니다. 원 ViT의 전역 self-attention에서는 한 토큰이 같은 층에서 다른 위치의 토큰과도 직접 비교할 수 있습니다.</p>""",
        "replace",
    ),
    "patches": (
        "2×2 패치의 숫자 네 개부터 토큰을 만듭니다",
        """<p>아래 실습의 흑백 패치 A2는 2×2입니다. 위 행, 아래 행 순으로 읽으면 <code>[0.82, 0.19, 0.79, 0.24]</code>가 됩니다. 네 값을 그대로 이어 놓는 것이 <strong>펼치기</strong>, 행렬을 곱해 새 숫자 벡터로 바꾸는 것이 <strong>선형 투영</strong>입니다. 이 실습에서는 네 값이 세 값짜리 토큰 하나가 됩니다.</p><p>실제 ViT-B/16의 예에서는 224×224 RGB 사진에 16×16 패치를 쓰므로 <strong>14×14=196개 조각</strong>입니다. 한 RGB 조각을 펼치면 16×16×3=768개 값, 선형 변환을 거치면 D차원 토큰 벡터가 됩니다.</p>""",
        "replace",
    ),
    "tokens": (
        "같은 모양이라도 원래 위치가 다를 수 있습니다",
        """<p>아래의 A2와 D3는 네 픽셀 값이 같습니다. 같은 행렬로 바꾼 임베딩도 처음에는 같습니다. 실습에서 위치를 끄면 이 둘의 키와 가중치가 같아지고, 위치 벡터를 더하면 달라질 수 있습니다. 이렇게 해야 토큰 순서열 안에 <strong>조각이 원래 어디에 있었는지</strong> 단서가 남습니다.</p><p>원 ViT에서 위치 임베딩은 순서와 연결된 학습 가능한 값입니다. 아래 실습은 원리를 보기 위해 고정된 예시 위치 벡터를 씁니다.</p>""",
        "prepend",
    ),
    "attention": (
        "한 토큰이 어디를 얼마나 섞을지 계산합니다",
        """<p>A2를 기준으로 정하면 A2의 <strong>Q(질의)</strong>를 모든 토큰의 <strong>K(키)</strong>와 비교합니다. 두 벡터의 내적을 √dₖ로 나누면 비교 점수가 됩니다. 같은 질의에 대한 점수 한 줄을 Softmax에 넣으면 합이 1인 가중치가 나오고, 그 비율로 <strong>V(값)</strong> 벡터를 더하면 A2에 돌아가는 정보가 됩니다.</p><p>Q·K·V는 같은 토큰 벡터를 서로 다른 행렬로 바꾼 숫자입니다. 원 ViT에선 그 행렬을 학습하지만 아래 실습은 고정된 행렬과 마스크 없는 한 헤드를 사용합니다.</p>""",
        "replace",
    ),
    "encoder": (
        "토큰끼리 섞고, 각 토큰 안의 숫자를 다시 바꿉니다",
        """<p>첫 단계는 다른 토큰에서 넘겨받은 정보를 합칩니다. 둘째 단계의 MLP는 각 토큰 안의 숫자만 바꿉니다. 두 단계 모두 입력을 더하는 우회 경로가 있고, 원 ViT는 각 변환 앞에서 LayerNorm을 적용합니다.</p><p>토큰 197개, 토큰당 768개 값이라는 입출력 크기는 블록을 지나는 동안 유지됩니다. <a href="cnn.html#residual_block">ResNet의 원소별 덧셈</a>과 같은 아이디어를 이 순서열에도 적용합니다.</p>""",
        "replace",
    ),
    "limits": (
        "작은 결함과 넓은 문맥 중 무엇이 중요한가요?",
        """<p>좁은 흠집을 찾는다면 패치와 입력 해상도가 미세한 정보를 살리는지 먼저 보세요. 멀리 떨어진 부분을 함께 봐야 하는 검사라면 전역 관계가 도움이 되는지 확인할 수 있습니다. 깊은 CNN도 여러 층에 걸쳐 넓은 범위를 보며, 일부 ViT는 계산을 줄이려고 가까운 토큰만 비교합니다.</p><p>학습 때 보지 못한 카메라·조명·설비에서 성능이 유지되는지도 확인해야 합니다. 같은 해상도와 분할 조건에서 오류와 처리 시간을 비교하세요. Attention 점수는 정보가 섞이는 양이지, 어떤 패치가 불량 판정의 원인인지 입증하는 근거는 아닙니다.</p>""",
        "prepend",
    ),
}


def apply_study_paths(notes):
    for slug, changes in (("cnn", CNN), ("vit", VIT)):
        note = next(it for it in notes if it["slug"] == slug)
        note["intro_blurb"] = (
            "작은 창으로 사진의 무늬를 찾고, 여러 층에서 그 결과를 조합하는 방법을 살펴봅니다."
            if slug == "cnn" else
            "사진을 잘라 숫자로 바꾸고, 멀리 떨어진 조각의 정보까지 함께 보는 방법을 살펴봅니다."
        )
        seen = set()
        for i, (anchor, title, content) in enumerate(note["sections"]):
            if anchor not in changes:
                continue
            revised_title, lead, action = changes[anchor]
            revised_content = first_paragraph(content, lead) if action == "replace" else lead + content
            if (slug, anchor) in (("cnn", "overview"), ("vit", "problem")):
                route = ("작은 창 → 위치와 색 → 원래 값에 변화를 더하는 층" if slug == "cnn"
                         else "그림 조각 → 숫자와 위치 → 어떤 조각의 정보를 섞을지 계산")
                revised_content = (opening(slug) + f'<p class="model-route" data-learning-path="{slug}">이 글에서: {route}</p>'
                                   + revised_content)
            note["sections"][i] = (anchor, revised_title, revised_content)
            seen.add(anchor)
        if seen != set(changes):
            raise ValueError(f"Missing expected {slug} sections: {set(changes) - seen}")
