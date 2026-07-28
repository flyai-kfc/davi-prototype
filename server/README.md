# server — 추론 오케스트레이터

Python 3.14 / FastAPI. 앱이 보낸 [목표 + 현재 화면]을 받아 **다음 안내 하나**를 돌려준다.

**상태를 저장하지 않는다.** 요청마다 필요한 게 통째로 온다. DB 없음.

## 책임

| | |
|---|---|
| 2차 마스킹 | 앱의 1차 마스킹이 놓친 패턴을 잡는 방어선 |
| 프롬프트 조립 | 목표 + 화면 요소 목록 + 상태(스크롤 가능 여부 등) |
| 모델 호출 | 구조화 출력으로 응답 스키마를 강제한다 |
| 가드레일 | 모델의 전형적 실수를 코드로 교정. **단일 결정 지점** |
| 완료 검증 | 조기 종료를 막는 2차 판정 |

**여기서 안 하는 것** — 좌표 계산(기기 몫), 화면 캡처, 사용자 대신 조작.

## 준비

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
copy .env.example .env
```

`.env`에 `ANTHROPIC_API_KEY`를 넣는다. **이 키는 앱에 절대 들어가지 않는다** — 서버만 갖는다.
`.env`는 gitignore된다.

## 실행

```bash
uvicorn app.main:app --reload --port 8000
```

기기에서 개발 PC의 서버를 부르려면:

```bash
adb reverse tcp:8000 tcp:8000
```

이러면 앱에서 `http://localhost:8000`으로 부를 수 있다. 같은 와이파이·IP 설정이 필요 없다.

## 프롬프트를 눈으로 보기

모델에게 실제로 나가는 텍스트를 그대로 찍는다. 키도 네트워크도 필요 없다.

```bash
python -m app.prompt
```

안내가 이상할 때 **먼저 이걸 본다.** 여기 없는 정보를 모델이 알 리 없다.

## 검사 (커밋 전)

```bash
ruff check . && ruff format --check . && pytest
```
