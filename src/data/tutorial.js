// 안내 시나리오 데이터.
// 실제 서비스에서는 RAG로 찾아온 튜토리얼이 이 모양으로 들어옵니다.
//
// screen : 이 단계에서 휴대폰에 보여줄 화면
// target : 하이라이트할 요소 (FakeScreens.jsx 의 data-target 값과 짝을 이룸)
// shape  : 구멍 모양 ('circle' 또는 'rect')
// text   : 어르신께 보여줄 큰 안내 문장
// hint   : 작게 덧붙이는 설명

export const tutorial = {
  question: '카카오톡에서 사진 조용히 보내는 법 알려줘',
  title: '카카오톡에서 사진 조용히 보내기',
  steps: [
    {
      screen: 'home',
      target: 'kakao',
      shape: 'circle',
      text: '먼저 카카오톡을 눌러주세요',
      hint: '노란색 말풍선 모양이에요',
    },
    {
      screen: 'list',
      target: 'room',
      shape: 'rect',
      text: '사진을 보낼 대화방을 눌러주세요',
      hint: '여기서는 딸 영희님과의 대화방이에요',
    },
    {
      screen: 'room',
      target: 'plus',
      shape: 'circle',
      text: '왼쪽 아래 더하기 버튼을 눌러주세요',
      hint: '사진을 고르는 창이 열려요',
    },
    {
      screen: 'album',
      target: 'photo',
      shape: 'rect',
      text: '보낼 사진을 눌러주세요',
      hint: '사진을 누르면 파란 체크가 생겨요',
    },
    {
      screen: 'preview',
      target: 'send',
      shape: 'circle',
      text: '보내기 버튼을 꾹 길게 눌러주세요',
      hint: '그냥 누르면 소리가 나요. 꾹 눌러야 메뉴가 나와요',
    },
    {
      screen: 'menu',
      target: 'silent',
      shape: 'rect',
      text: '조용히 보내기를 눌러주세요',
      hint: '상대방 휴대폰에서 소리가 나지 않아요',
    },
  ],
}

// 첫 화면에서 보여줄 예시 질문들
export const examples = [
  '카카오톡에서 사진 조용히 보내는 법 알려줘',
  '글씨 크게 하는 법 알려줘',
  '사진 여러 장 한 번에 지우는 법 알려줘',
]
