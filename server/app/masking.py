"""2차 마스킹 — 앱의 1차 마스킹이 놓친 개인정보 패턴을 잡는 방어선.

**모델을 부르기 전에 반드시 지나야 하는 관문이다** (SPEC §3 작업 순서 5a < 6).

왜 두 겹인가 — 1차(앱)만 있으면 앱에 버그가 나는 순간 방어선이 사라진다.
앱은 여러 버전이 기기에 깔려 있고 되돌릴 수 없지만, 서버는 한 곳이고 즉시 고칠 수 있다.
서버 쪽이 마지막 방어선이다.

**가리지 못하는 것: 연락처 이름.** 모양이 없어 정규식으로 잡을 수 없고,
가리면 "큰아들한테 보내기"를 수행할 수 없게 된다. SPEC §6 참고.
"""

import re

from app.schemas import GuideRequest

# 순서가 중요하다. 긴 패턴을 먼저 돌려야 한다.
# 예: 카드번호 "1234-5678-9012-3456"에 전화번호 패턴을 먼저 대면
#     뒷부분만 잘려서 "1234-5678-[전화번호]" 같은 이상한 결과가 나온다.
#
# 치환 문구에 종류를 남기는 것도 의도적이다. 그냥 "[가림]"으로 뭉개면
# 모델이 "여기 뭔가 있었다"만 알고 "전화번호가 있었다"는 모른다.
_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    # 주민등록번호 — 뒷자리 첫 글자는 1~4(내국인) / 5~8(외국인)
    ("주민번호", re.compile(r"\b\d{6}\s*[-–]\s*[1-8]\d{6}\b")),
    # 카드번호 — 4자리 4묶음. 구분자는 하이픈/공백/없음
    ("카드번호", re.compile(r"\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b")),
    # 전화번호 — 0으로 시작하는 국내 번호. 02-123-4567 ~ 010-1234-5678
    ("전화번호", re.compile(r"\b0\d{1,2}[-\s]?\d{3,4}[-\s]?\d{4}\b")),
    # 이메일
    ("이메일", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")),
]


def mask_text(text: str) -> str:
    """문자열 하나에서 개인정보 패턴을 자리표시자로 바꾼다.

    >>> mask_text("연락처 010-1234-5678 로 전화")
    '연락처 [전화번호] 로 전화'
    """
    for name, pattern in _PATTERNS:
        text = pattern.sub(f"[{name}]", text)
    return text


def mask_request(request: GuideRequest) -> GuideRequest:
    """요청 전체에서 사용자가 볼 수 있는 텍스트를 전부 마스킹한다.

    대상은 두 곳이다 — 목표(사용자가 말한 것)와 화면 요소의 label.
    `id`는 우리가 만든 식별자라 개인정보가 없고, 바꾸면 응답에서
    대상을 못 찾게 되므로 건드리지 않는다.

    원본을 고치지 않고 새 객체를 만들어 돌려준다. 마스킹 전 데이터가
    실수로 다른 곳에서 쓰이는 걸 막기 위해서다.
    """
    masked_elements = [
        element.model_copy(update={"label": mask_text(element.label)})
        for element in request.screen.elements
    ]

    return request.model_copy(
        update={
            "goal": mask_text(request.goal),
            "screen": request.screen.model_copy(update={"elements": masked_elements}),
        }
    )
