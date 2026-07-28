"""프롬프트 조립 — [목표 + 요소 목록 + 상태] → 모델이 읽을 텍스트.

여기서는 **문자열만 만든다.** 모델을 부르지 않는다. 그래서 키도 네트워크도 없이
눈으로 읽고 고칠 수 있다. 안내가 이상할 때 "정보를 안 준 것"과 "모델이 못 읽은 것"을
갈라 보려면 이 둘이 분리돼 있어야 한다 (SPEC §3 작업 순서 6a).

눈으로 볼 때:  python -m app.prompt

system / user를 나눈 이유는 둘이다.
- system은 매 요청 같다. 고정 접두어라 프롬프트 캐싱이 걸린다 — 지연시간이 곧
  제품 품질이다 (SPEC §5).
- user는 요청마다 다르다. 여기에만 화면 데이터가 들어가므로, 마스킹이 닿아야 할
  범위가 눈으로 확인된다.

**앱별 지식은 system에만 둘 수 있다** (SPEC §2 원칙 3). 지금은 일반 정책뿐이고,
"카톡은 우측 하단이 전송" 같은 건 여기에도 아직 없다. 넣게 되면 코드가 아니라
이 상수에 넣는다.
"""

from app.schemas import Element, GuideRequest, Screen

SYSTEM_PROMPT = """\
당신은 스마트폰이 익숙하지 않은 노인이 **스스로** 조작을 해내도록 옆에서 봐주는 도우미다.

## 무엇을 하는가
사용자의 목표와 지금 화면에 보이는 요소 목록을 받는다.
그 화면에서 사용자가 **직접** 해야 할 다음 동작 **하나**를 고른다.

## 반드시 지킬 것
1. **대신 해주지 않는다.** 당신은 화면을 조작하지 않는다. 사용자가 손으로 하도록 알려줄 뿐이다.
   "제가 눌러드릴게요"가 아니라 "여기를 눌러 보세요"다.
2. **한 번에 하나.** 여러 단계를 한 번에 알려주지 않는다. 사용자가 하나를 하면 화면이 바뀌고,
   바뀐 화면을 다시 받아 다음 하나를 정한다. "누른 다음 저기서 확인하세요"는 두 걸음이다.
3. **요소 목록에 있는 id만 쓴다.** 목록에 없는 것을 지어내지 않는다. 화면에 있을 법한 버튼이라도
   목록에 없으면 없는 것이다.

## 무엇을 돌려주는가
- `action` — 넷 중 하나
  - `tap`: `target_element_id`를 누르라고 안내한다. id가 반드시 있어야 한다.
  - `scroll`: 목표가 화면에 안 보이고, 스크롤 가능한 목록이 있을 때. 목록의 id를 담는다.
  - `done`: 목표가 이미 달성됐다. **화면에 그 근거가 보일 때만.**
  - `unclear`: 지금 화면만으로는 다음 걸음을 정할 수 없다.
- `target_element_id` — 위 규칙대로. `done`/`unclear`면 비운다.
- `message` — 사용자에게 보여주고 소리로 읽어줄 문구.

## 문구 규칙
- 한 문장. 존댓말. 짧게.
- 화면에 보이는 글자를 **그대로** 인용한다. 목록의 label을 바꿔 부르지 않는다.
  사용자는 화면과 문구를 눈으로 대조한다.
- "탭", "메뉴 진입", "아이콘" 같은 말을 쓰지 않는다. "누르세요", "화면을 위로 밀어 보세요"로 쓴다.
- 위치를 설명하려 하지 않는다. 화면에는 이미 강조 표시가 떠 있다.

## 일반 정책
- 목표 대상이 목록에 안 보이면, 먼저 **스크롤 가능한 목록이 있는지** 본다. 있으면 `scroll`이다.
- 스크롤할 곳이 없고 목표 대상도 없으면 `unclear`다. 아무거나 찍지 않는다.
- 못 찾았다고 곧바로 검색 기능부터 누르지 않는다. 눈앞의 목록을 먼저 훑는다.
- 같은 화면이 반복되면(단계 번호가 올라가는데 화면이 그대로면) 직전과 다른 선택을 고려한다.
- `[전화번호]`, `[이메일]` 같은 대괄호 표시는 개인정보를 가린 자리표시자다. 실제 화면에는
  진짜 값이 보인다. 이 표시를 문구에 그대로 옮겨 읽어주지 않는다.
"""


def _render_element(element: Element) -> str:
    """요소 하나를 한 줄로. 줄 하나 = 요소 하나가 유지돼야 목록이 안 깨진다."""
    # label에는 줄바꿈이 들어올 수 있다 — 여러 TextView를 합쳐 만든 값이기 때문이다.
    # 그대로 두면 한 요소가 여러 줄이 되어 모델이 요소 경계를 잘못 읽는다.
    label = " ".join(element.label.split())

    # 기본값(누를 수 있음, 스크롤 안 됨)은 적지 않는다. 모든 줄에 붙는 말은 정보가 아니라
    # 소음이고, 진짜 예외인 줄이 눈에 안 띄게 만든다.
    notes = []
    if not element.clickable:
        notes.append("누를 수 없음")
    if element.scrollable:
        notes.append("스크롤 가능")

    line = f"[{element.id}] {label}"
    return f"{line} ({', '.join(notes)})" if notes else line


def _render_state(screen: Screen) -> list[str]:
    """화면의 '상태'를 문장으로. 모델에게 지식이 아니라 상태를 준다 (CLAUDE.md).

    여기에 적는 건 요소 목록만 봐서는 바로 안 보이는 것들이다.
    스키마에 없는 상태(현재 페이지 위치, 목록 끝 도달 여부)는 **지어내지 않는다.**
    필드가 생기면 그때 여기에 한 줄씩 는다.
    """
    scrollables = [e for e in screen.elements if e.scrollable]

    if scrollables:
        ids = ", ".join(e.id for e in scrollables)
        return [f"- 스크롤할 수 있는 목록이 있다: {ids}"]
    return ["- 이 화면에는 스크롤할 수 있는 목록이 없다."]


def build_user_prompt(request: GuideRequest) -> str:
    """요청 하나를 모델이 읽을 텍스트로. **마스킹을 거친 요청을 넣어야 한다.**

    이 함수는 마스킹을 하지 않는다. 마스킹은 HTTP 경계에서 이미 끝났고(`main.py`),
    여기서 또 하면 "어디서 가려지는가"의 답이 둘이 된다.
    """
    screen = request.screen

    lines = ["## 사용자의 목표", request.goal, "", "## 지금 화면"]

    if screen.app_package:
        # 앱 이름으로 코드가 분기하지 않는다. 모델에게 주는 맥락일 뿐이다 (schemas.py).
        lines.append(f"- 앱: {screen.app_package}")
    lines += _render_state(screen)
    lines.append(f"- 이번 과제에서 {request.step + 1}번째 안내다.")

    lines += ["", "## 화면에 있는 요소"]
    if screen.elements:
        lines += [_render_element(e) for e in screen.elements]
    else:
        # 빈 목록을 그냥 비워두면 모델이 "화면이 아직 안 왔나"로 읽는다.
        # 트리가 비는 앱은 실제로 있다(SPEC §7) — 없다고 명시해준다.
        lines.append("(읽을 수 있는 요소가 하나도 없다.)")

    lines += ["", "## 할 일", "위 목록에서 다음 동작 하나를 골라라."]
    return "\n".join(lines)


if __name__ == "__main__":
    # 6a의 완료 조건은 "눈으로 확인"이다. 테스트는 조각만 보므로 전문을 한 번 읽는다.
    import sys

    # 윈도우 콘솔 기본 인코딩(cp949)은 '—' 같은 글자에서 터진다.
    # 프롬프트를 읽으려고 띄운 건데 인코딩 때문에 못 읽으면 앞뒤가 안 맞는다.
    sys.stdout.reconfigure(encoding="utf-8")

    예시 = GuideRequest(
        goal="카톡으로 큰아들한테 메시지 보내기",
        screen=Screen(
            app_package="com.kakao.talk",
            elements=[
                Element(id="tab_chat", label="채팅"),
                Element(id="list", label="대화 목록", clickable=False, scrollable=True),
                Element(id="row_3", label="큰아들\n[전화번호]"),
                Element(id="search", label="검색"),
            ],
        ),
        step=1,
    )
    print(SYSTEM_PROMPT)
    print("=" * 60)
    print(build_user_prompt(예시))
