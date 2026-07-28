"""안내 하나를 정하는 곳 — **서버의 단일 결정 지점**.

지금은 더미다. 모델을 부르지 않고 화면의 첫 요소를 고른다.

앞으로 이 함수 안이 이렇게 자란다 (SPEC §3 작업 순서):
    6번  더미를 Claude 호출로 교체. 구조화 출력으로 GuideResponse 스키마를 강제한다.
    이후  가드레일 — 모델의 전형적 실수를 코드로 교정한다.
    이후  완료 검증 — 조기에 DONE을 내는 걸 막는 2차 판정.

**결정은 전부 여기서 한다.** `main.py`는 HTTP만 다룬다. 가드레일이 앱과 서버,
혹은 라우트와 로직에 흩어지면 "왜 이 안내가 나왔나"를 추적할 수 없게 된다.
"""

from app.schemas import Action, GuideRequest, GuideResponse


def decide_guide(request: GuideRequest) -> GuideResponse:
    """[목표 + 현재 화면] → 다음 안내 하나."""
    # TODO(SPEC §3-6): 이 아래를 통째로 모델 호출로 교체한다.
    #   지금 로직에 의미를 두지 않는다. 계약과 루프가 도는지 확인하는 용도다.
    tappable = [e for e in request.screen.elements if e.clickable]

    if not tappable:
        return GuideResponse(
            action=Action.UNCLEAR,
            message="지금 화면에서는 무엇을 눌러야 할지 모르겠어요.",
        )

    target = tappable[0]
    return GuideResponse(
        action=Action.TAP,
        target_element_id=target.id,
        message=f"'{target.label}'을(를) 눌러 주세요.",
    )
