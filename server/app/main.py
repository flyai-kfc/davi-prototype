"""HTTP 경계. 여기서는 받고 넘기고 돌려주기만 한다 — 판단은 `guide.py`가 한다."""

from fastapi import FastAPI

from app.guide import decide_guide
from app.schemas import GuideRequest, GuideResponse

app = FastAPI(title="davi-server", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    """서버가 떠 있는지 확인용. 기기에서 `adb reverse`가 걸렸는지 볼 때 쓴다."""
    return {"status": "ok"}


@app.post("/guide", response_model=GuideResponse)
def guide(request: GuideRequest) -> GuideResponse:
    """[목표 + 현재 화면]을 받아 다음 안내 하나를 돌려준다."""
    # TODO(SPEC §3-5): 2차 마스킹이 여기 들어온다.
    #   반드시 모델 호출(6번)보다 **먼저** 들어와야 한다. 순서가 뒤집히면
    #   마스킹 안 된 화면이 외부로 나가는 창이 생긴다.
    return decide_guide(request)
