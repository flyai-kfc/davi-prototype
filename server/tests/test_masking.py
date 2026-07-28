"""마스킹 테스트.

두 종류가 있다.
- **잡아야 하는 것** — 놓치면 개인정보가 밖으로 나간다.
- **잡으면 안 되는 것(오탐)** — 멀쩡한 화면 텍스트를 가려버리면 모델이 화면을 못 읽는다.

두 번째가 첫 번째만큼 중요하다. 정규식을 넓게 잡으면 "3개 남음" 같은 평범한 UI 문구가
[전화번호]로 바뀌어서, 개인정보는 잘 가려지는데 앱이 동작하지 않게 된다.
"""

import pytest

from app.masking import mask_request, mask_text
from app.schemas import Element, GuideRequest, Screen


@pytest.mark.parametrize(
    ("원본", "기대"),
    [
        ("010-1234-5678", "[전화번호]"),
        ("01012345678", "[전화번호]"),
        ("010 1234 5678", "[전화번호]"),
        ("02-123-4567", "[전화번호]"),
        ("990101-1234567", "[주민번호]"),
        ("1234-5678-9012-3456", "[카드번호]"),
        ("chulsoo@example.com", "[이메일]"),
    ],
)
def test_개인정보_패턴을_가린다(원본: str, 기대: str):
    assert mask_text(원본) == 기대


@pytest.mark.parametrize(
    "원본",
    [
        "큰아들",  # 이름은 못 가린다 — 의도된 한계 (SPEC §6)
        "채팅",
        "3개 남음",
        "2026년 7월 28일",
        "오후 3:45",
        "12,000원",
        "설정",
    ],
)
def test_멀쩡한_화면_텍스트는_건드리지_않는다(원본: str):
    assert mask_text(원본) == 원본


def test_문장_속에_섞여_있어도_가린다():
    결과 = mask_text("제 번호는 010-1234-5678 이고 메일은 a@b.com 입니다")
    assert 결과 == "제 번호는 [전화번호] 이고 메일은 [이메일] 입니다"


def test_카드번호가_전화번호로_잘리지_않는다():
    """패턴 순서를 잘못 두면 뒷 8자리만 전화번호로 잡혀 반쪽만 가려진다."""
    assert mask_text("1234-5678-9012-3456") == "[카드번호]"


def test_요청_전체를_마스킹한다():
    요청 = GuideRequest(
        goal="010-1234-5678 한테 문자 보내기",
        screen=Screen(
            app_package="com.kakao.talk",
            elements=[
                Element(id="e1", label="큰아들 010-9876-5432"),
                Element(id="e2", label="채팅"),
            ],
        ),
    )

    결과 = mask_request(요청)

    assert 결과.goal == "[전화번호] 한테 문자 보내기"
    assert 결과.screen.elements[0].label == "큰아들 [전화번호]"
    assert 결과.screen.elements[1].label == "채팅"
    # id는 우리가 만든 식별자다. 바뀌면 응답에서 대상을 못 찾는다.
    assert 결과.screen.elements[0].id == "e1"


def test_원본_요청을_고치지_않는다():
    """마스킹 전 데이터가 실수로 다른 곳에서 쓰이는 걸 막는다."""
    요청 = GuideRequest(goal="010-1234-5678", screen=Screen(elements=[]))

    mask_request(요청)

    assert 요청.goal == "010-1234-5678"
