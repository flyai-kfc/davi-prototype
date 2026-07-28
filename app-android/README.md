# app-android — 기기측 실행기

Kotlin / Android. 화면을 읽고, 서버에 물어보고, **강조를 그린다.** 대신 누르지는 않는다.

## 책임

| | |
|---|---|
| 화면 읽기 | `AccessibilityService`로 접근성 트리 수집 |
| 직렬화 | 클릭 가능 노드에 자손 텍스트를 합쳐 `label`을 만든다 |
| 가지치기 | 보낼 것만 남긴다 (`SPEC.md` §4) |
| 1차 마스킹 | 네트워크에 나가기 **전에** 개인정보 패턴 치환 |
| 오버레이 | `SYSTEM_ALERT_WINDOW`로 다른 앱 위에 강조 |
| 음성 | 입력은 온디바이스 `SpeechRecognizer`, 출력은 `TextToSpeech` |
| 정체 감지 | 이벤트가 아니라 **시간(폴링)** 기반으로 "사용자가 멈춤"을 판단 |

**여기서 안 하는 것** — 모델 호출, API 키 보관, `performAction`으로 대신 조작.

## 준비

Android Studio로 `app-android/` 폴더를 연다.

`local.properties`에 서버 주소를 넣는다 (gitignore됨):

```properties
DAVI_SERVER_URL=http://localhost:8000
```

## 기기 설정 (수동, 앱 설치 후 1회)

두 권한 모두 **사용자가 설정에서 직접 켜야 한다.** 자동 활성화는 하지 않는다.

1. **접근성** — 설정 → 접근성 → 설치된 앱 → davi → 사용
2. **다른 앱 위에 표시** — 설정 → 앱 → davi → 다른 앱 위에 표시 → 허용

앱을 재설치하면 접근성 권한이 꺼진다. 매번 다시 켜야 한다.

## 실행

```bash
adb reverse tcp:8000 tcp:8000
```

서버가 개발 PC에서 돌고 있어야 한다 (`server/README.md`).

## 로그 보기

```bash
adb logcat -s GuideSvc
```

재현 직전에 `adb logcat -c`로 비우면 깨끗하다.
**로그에 원본 트리를 찍지 않는다** — 마스킹된 형태만 남긴다.

## 확인 (커밋 전)

빌드 통과는 확인이 아니다. **실기기에서 눈으로 본다** — 강조가 맞는 요소 위에 뜨는지,
좌표가 상태표시줄만큼 밀리지 않는지, 안내 문구가 읽히는지. 확인했으면 커밋 본문에
`adb logcat -s GuideSvc` 발췌를 붙인다.
