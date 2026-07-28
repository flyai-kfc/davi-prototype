"""앱↔서버 계약.

이 파일은 **앱과 서버가 동시에 무는 지점**이다. 한쪽만 고치면 조용히 깨진다.
필드를 바꾸면 앱 쪽 대응 파일도 같은 커밋에서 같이 고치고, 커밋 본문에 계약 변경을 적는다.

여기 없는 것들은 일부러 없다:
- 좌표 — 서버는 `element_id`만 돌려준다. 좌표 계산은 기기 몫이다 (SPEC §4).
- 스크린샷 — 접근성 트리로 간다 (SPEC §3 비목표).
- `expected_result` / `evidence` — 완료 검증은 작업 순서 6번 이후. 안 쓰는 필드를 미리 두지 않는다.
"""

from enum import StrEnum

from pydantic import BaseModel, Field, model_validator


class Element(BaseModel):
    """가지치기를 통과한 화면 요소 하나.

    앱이 보내기 전에 걸러낸 결과만 여기 담긴다 — 누를 수 없는 레이아웃 컨테이너,
    화면 밖으로 밀려난 노드, label이 빈 노드는 애초에 오지 않는다 (SPEC §4).
    """

    id: str = Field(description="서버가 대상을 지목할 때 쓰는 식별자. 기기가 좌표로 되돌린다.")
    label: str = Field(description="클릭 가능 노드에 자손 텍스트를 합친 것.")
    clickable: bool = True
    scrollable: bool = Field(
        default=False,
        description="탭 대상이 아니라 상태 정보. 어느 목록이 스크롤되는지 알려준다.",
    )


class Screen(BaseModel):
    """지금 사용자가 보고 있는 화면."""

    app_package: str | None = Field(
        default=None,
        description=(
            "현재 앱 패키지명. 코드가 앱을 분기하는 데 쓰지 않는다 — 모델에게 주는 맥락일 뿐이다."
        ),
    )
    elements: list[Element] = Field(default_factory=list)


class GuideRequest(BaseModel):
    """앱 → 서버. 요청마다 필요한 게 통째로 온다. 서버는 상태를 저장하지 않는다."""

    goal: str = Field(description="사용자가 말한 목표. 1차 마스킹을 거친 상태로 온다.")
    screen: Screen
    step: int = Field(
        default=0,
        ge=0,
        description="이번 과제에서 몇 번째 안내인지. 같은 화면을 맴도는 걸 잡는 데 쓴다.",
    )


class Action(StrEnum):
    """사용자에게 시킬 동작. **우리가 대신 하는 게 아니라 하라고 알려주는 것이다.**"""

    TAP = "tap"
    """`target_element_id`를 누르라고 안내한다."""

    SCROLL = "scroll"
    """화면을 내려/올려 보라고 안내한다. 대상 목록이 있으면 `target_element_id`에 담는다."""

    DONE = "done"
    """목표가 달성됐다. 루프를 끝낸다."""

    UNCLEAR = "unclear"
    """지금 화면에서는 다음 걸음을 정할 수 없다. 사용자에게 되묻거나 기다린다."""


class GuideResponse(BaseModel):
    """서버 → 앱. **안내는 항상 하나다** (SPEC §2 원칙 2)."""

    action: Action
    target_element_id: str | None = Field(
        default=None,
        description="TAP이면 필수. 화면에 실제로 있던 Element.id여야 한다.",
    )
    message: str = Field(description="노인분에게 보여주고 읽어줄 안내 문구.")

    @model_validator(mode="after")
    def _tap_needs_target(self) -> "GuideResponse":
        # 대상 없는 TAP은 앱에서 "강조할 곳이 없다"로 조용히 무시된다.
        # 화면에 아무것도 안 뜨는 버그가 되므로 여기서 막는다.
        if self.action is Action.TAP and not self.target_element_id:
            raise ValueError("action이 TAP이면 target_element_id가 있어야 한다")
        return self
