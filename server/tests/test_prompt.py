"""프롬프트 조립 테스트.

프롬프트의 **품질**은 테스트로 못 잰다. 좋은 안내가 나오는지는 모델을 붙여봐야 안다.
여기서 지키는 건 그보다 아래층, **정보가 새지 않는가**다 —
목록에 있던 요소가 텍스트에서 사라지면 모델은 그걸 절대 고를 수 없다.

문구 자체(어투, 표현)는 검사하지 않는다. 프롬프트는 자주 고치는 물건이라
문장을 붙들어 매면 손볼 때마다 테스트가 깨지고, 그러면 테스트를 안 믿게 된다.
"""

from app.prompt import SYSTEM_PROMPT, build_user_prompt
from app.schemas import Action, Element, GuideRequest, Screen


def _request(elements: list[Element], **kwargs) -> GuideRequest:
    screen_kwargs = {"app_package": kwargs.pop("app_package", "com.example.app")}
    return GuideRequest(
        goal=kwargs.pop("goal", "카톡으로 큰아들한테 메시지 보내기"),
        screen=Screen(elements=elements, **screen_kwargs),
        **kwargs,
    )


def test_요소의_id와_label이_모두_들어간다():
    """하나라도 빠지면 모델은 그 요소를 고를 방법이 없다."""
    prompt = build_user_prompt(
        _request([Element(id="e1", label="채팅"), Element(id="e2", label="설정")])
    )

    assert "e1" in prompt
    assert "채팅" in prompt
    assert "e2" in prompt
    assert "설정" in prompt


def test_목표가_들어간다():
    prompt = build_user_prompt(_request([], goal="사진 보내기"))
    assert "사진 보내기" in prompt


def test_label의_줄바꿈은_한_줄로_접힌다():
    """label은 자손 TextView들을 합친 값이라 줄바꿈이 섞여 온다.

    그대로 두면 한 요소가 여러 줄이 되어 모델이 요소 경계를 잘못 읽는다.
    """
    prompt = build_user_prompt(_request([Element(id="e1", label="큰아들\n어제\n사진")]))

    요소_줄 = [line for line in prompt.splitlines() if "e1" in line]
    assert 요소_줄 == ["[e1] 큰아들 어제 사진"]


def test_누를_수_없거나_스크롤되는_요소는_표시된다():
    prompt = build_user_prompt(
        _request([Element(id="list", label="대화 목록", clickable=False, scrollable=True)])
    )

    assert "[list] 대화 목록 (누를 수 없음, 스크롤 가능)" in prompt


def test_평범한_요소에는_군더더기가_안_붙는다():
    """모든 줄에 붙는 말은 정보가 아니라 소음이고, 진짜 예외를 가린다."""
    prompt = build_user_prompt(_request([Element(id="e1", label="채팅")]))

    assert "[e1] 채팅" in prompt
    assert "누를 수 있음" not in prompt


def test_스크롤_가능한_목록이_상태로_따로_적힌다():
    """요소 목록을 훑지 않아도 '내려볼 수 있다'가 보여야 한다 (CLAUDE.md: 지식 말고 상태)."""
    prompt = build_user_prompt(
        _request(
            [
                Element(id="e1", label="채팅"),
                Element(id="list", label="대화 목록", clickable=False, scrollable=True),
            ]
        )
    )

    assert "스크롤할 수 있는 목록이 있다: list" in prompt


def test_스크롤할_곳이_없으면_없다고_적는다():
    """안 적으면 모델이 '스크롤해 보세요'를 안내로 낼 수 있다. 없다는 것도 상태다."""
    prompt = build_user_prompt(_request([Element(id="e1", label="확인")]))

    assert "스크롤할 수 있는 목록이 없다" in prompt


def test_요소가_하나도_없으면_명시한다():
    """트리가 비는 앱은 실제로 있다 (SPEC §7). 빈칸으로 두면 '화면이 아직 안 왔나'로 읽힌다."""
    prompt = build_user_prompt(_request([]))

    assert "요소가 하나도 없다" in prompt


def test_단계는_1부터_센다():
    """step은 0부터지만 사람이 읽을 자리에서는 1번째다."""
    assert "1번째 안내" in build_user_prompt(_request([], step=0))
    assert "3번째 안내" in build_user_prompt(_request([], step=2))


def test_앱_패키지가_없으면_그_줄도_없다():
    """모르는 걸 빈칸으로 적으면 모델이 'None이라는 앱'으로 읽는다."""
    prompt = build_user_prompt(_request([], app_package=None))

    assert "앱:" not in prompt
    assert "None" not in prompt


def test_system이_모든_action을_설명한다():
    """스키마에 action을 늘리고 프롬프트를 안 고치면, 모델은 그게 있는 줄도 모른다.

    조용히 어긋나는 자리라 여기서 묶어둔다. 이 테스트가 깨지면
    `SYSTEM_PROMPT`의 '무엇을 돌려주는가'를 같이 고치라는 뜻이다.
    """
    for action in Action:
        assert f"`{action.value}`" in SYSTEM_PROMPT
