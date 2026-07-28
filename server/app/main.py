"""HTTP 경계. 여기서는 받고 넘기고 돌려주기만 한다 — 판단은 `guide.py`가 한다."""

from fastapi import FastAPI

from app.guide import decide_guide
from app.masking import mask_request
from app.schemas import GuideRequest, GuideResponse

app = FastAPI(title="davi-server", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    """서버가 떠 있는지 확인용. 기기에서 `adb reverse`가 걸렸는지 볼 때 쓴다."""
    return {"status": "ok"}


@app.post("/guide", response_model=GuideResponse)
def guide(request: GuideRequest) -> GuideResponse:
    """[목표 + 현재 화면]을 받아 다음 안내 하나를 돌려준다."""
    # 2차 마스킹은 **가장 먼저** 온다. 이 아래로는 마스킹된 데이터만 흐른다 (SPEC §6).
    # decide_guide 안에서 모델을 부르게 되므로, 여기서 놓치면 원본이 외부로 나간다.
    # 원본 request는 이 줄 아래로 절대 쓰지 않는다.
    masked = mask_request(request)
    return decide_guide(masked)
