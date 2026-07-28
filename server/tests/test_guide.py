"""더미 단계의 테스트.

여기서 검증하는 건 안내의 **품질이 아니라 계약**이다. 어떤 요소를 고르는지는
6번에서 모델로 바뀌면 통째로 달라진다. 그래도 아래는 그대로 남는다 —
요청/응답 모양과 "TAP이면 대상이 있어야 한다"는 불변식은 모델이 붙어도 안 바뀐다.
"""

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import app
from app.schemas import Action, GuideResponse

client = TestClient(app)


def _payload(elements: list[dict], *, goal: str = "카톡으로 큰아들한테 메시지 보내기") -> dict:
    return {"goal": goal, "screen": {"app_package": "com.example.app", "elements": elements}}


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_누를_수_있는_요소가_있으면_TAP을_돌려준다():
    response = client.post(
        "/guide",
        json=_payload([{"id": "e1", "label": "채팅"}, {"id": "e2", "label": "설정"}]),
    )

    assert response.status_code == 200
    body = response.json()
    assert body["action"] == Action.TAP
    assert body["target_element_id"] == "e1"
    assert "채팅" in body["message"]


def test_누를_것이_없으면_UNCLEAR를_돌려준다():
    response = client.post("/guide", json=_payload([]))

    assert response.status_code == 200
    body = response.json()
    assert body["action"] == Action.UNCLEAR
    assert body["target_element_id"] is None


def test_스크롤_전용_요소는_탭_대상이_아니다():
    """scrollable 노드는 상태 정보지 누를 곳이 아니다 (SPEC §4)."""
    response = client.post(
        "/guide",
        json=_payload(
            [
                {"id": "list", "label": "대화 목록", "clickable": False, "scrollable": True},
                {"id": "e1", "label": "큰아들"},
            ]
        ),
    )

    assert response.json()["target_element_id"] == "e1"


def test_대상_없는_TAP은_만들_수_없다():
    """앱에서 '강조할 곳이 없음'으로 조용히 사라지는 버그를 스키마에서 막는다."""
    with pytest.raises(ValidationError):
        GuideResponse(action=Action.TAP, message="누르세요")


def test_goal이_없으면_거부한다():
    response = client.post("/guide", json={"screen": {"elements": []}})
    assert response.status_code == 422


def test_엔드포인트를_지나면_마스킹이_걸려_있다():
    """배선 확인. 마스킹 자체는 test_masking.py가 보고, 여기서는 '실제로 불리는가'만 본다.

    이게 깨지면 원본 화면이 그대로 모델로 나간다 (SPEC §6). 단위 테스트가 아무리
    많아도 main.py에서 호출을 빠뜨리면 소용없으므로 경계에서 한 번 더 확인한다.
    """
    response = client.post(
        "/guide",
        json=_payload([{"id": "e1", "label": "큰아들 010-1234-5678"}]),
    )

    message = response.json()["message"]
    assert "[전화번호]" in message
    assert "010-1234-5678" not in message
