import './fake.css'

// 프로토타입용 가짜 휴대폰 화면들.
// 실제 서비스에서는 이 자리에 진짜 휴대폰 화면이 있고,
// 우리 앱은 그 위에 오버레이만 덮습니다.

function StatusBar() {
  return (
    <div className="fs-status">
      <span>오후 2:14</span>
      <span>■■■ 100%</span>
    </div>
  )
}

const APPS = [
  { key: 'phone', icon: '📞', label: '전화' },
  { key: 'msg', icon: '💬', label: '메시지' },
  { key: 'camera', icon: '📷', label: '카메라' },
  { key: 'gallery', icon: '🖼️', label: '갤러리' },
  { key: 'kakao', icon: '🗨️', label: '카카오톡', bg: '#fae100' },
  { key: 'youtube', icon: '▶️', label: '유튜브' },
  { key: 'weather', icon: '⛅', label: '날씨' },
  { key: 'settings', icon: '⚙️', label: '설정' },
]

function HomeScreen() {
  return (
    <div className="fs fs-home">
      <StatusBar />
      <div className="fs-grid">
        {APPS.map((a) => (
          <div className="fs-app" key={a.key}>
            <div
              className="fs-icon"
              style={a.bg ? { background: a.bg } : undefined}
              data-target={a.key === 'kakao' ? 'kakao' : undefined}
            >
              {a.icon}
            </div>
            <span>{a.label}</span>
          </div>
        ))}
      </div>
      <div className="fs-dock">
        {['📞', '💬', '🌐', '📷'].map((i, n) => (
          <div className="fs-icon" key={n}>{i}</div>
        ))}
      </div>
    </div>
  )
}

const ROOMS = [
  { name: '영희 (딸)', msg: '엄마 밥 챙겨드세요~', time: '오후 1:40', icon: '👩', target: 'room' },
  { name: '민준이 (손자)', msg: '할머니 다음주에 갈게요!', time: '오전 11:02', icon: '👦' },
  { name: '우리가족', msg: '주말에 모이는거 맞죠?', time: '어제', icon: '👨‍👩‍👧' },
  { name: '경로당 친구들', msg: '내일 10시에 봐요', time: '어제', icon: '🌸' },
]

function ChatListScreen() {
  return (
    <div className="fs fs-kakao">
      <StatusBar />
      <div className="fs-kheader">채팅</div>
      <div className="fs-search">🔍 이름, 대화 검색</div>
      <div className="fs-rooms">
        {ROOMS.map((r) => (
          <div className="fs-room" key={r.name} data-target={r.target}>
            <div className="fs-avatar">{r.icon}</div>
            <div className="fs-room-body">
              <div className="fs-room-name">{r.name}</div>
              <div className="fs-room-msg">{r.msg}</div>
            </div>
            <div className="fs-room-time">{r.time}</div>
          </div>
        ))}
      </div>
    </div>
  )
}

function ChatRoomScreen({ showAlbum }) {
  return (
    <div className="fs fs-kakao">
      <StatusBar />
      <div className="fs-kheader">
        <span>‹</span>
        <span>영희 (딸)</span>
      </div>
      <div className="fs-chat">
        <div className="fs-bubble them">엄마 밥 챙겨드세요~</div>
        <div className="fs-bubble me">응 먹었어</div>
        <div className="fs-bubble them">사진 찍은거 있으면 보내주세요!</div>
      </div>

      {showAlbum && (
        <div className="fs-sheet">
          <div className="fs-sheet-title">최근 사진</div>
          <div className="fs-photos">
            <div className="fs-photo p1" data-target="photo" />
            <div className="fs-photo p2" />
            <div className="fs-photo p3" />
            <div className="fs-photo p4" />
            <div className="fs-photo p5" />
            <div className="fs-photo p6" />
          </div>
        </div>
      )}

      <div className="fs-inputbar">
        <div className="fs-plus" data-target="plus">+</div>
        <div className="fs-textfield" />
        <div className="fs-sendsmall">전송</div>
      </div>
    </div>
  )
}

function PreviewScreen({ showMenu }) {
  return (
    <div className="fs">
      <StatusBar />
      <div className="fs-preview">
        <div className="fs-preview-img">🌷</div>
      </div>
      <div className="fs-sendbar">
        <span className="fs-sendbar-label">사진 1장 선택됨</span>
        <div className="fs-send" data-target="send">➤</div>
        {showMenu && (
          <div className="fs-menu">
            <div className="fs-menu-item" data-target="silent">🔕 조용히 보내기</div>
            <div className="fs-menu-item">⏰ 예약해서 보내기</div>
          </div>
        )}
      </div>
    </div>
  )
}

export default function FakeScreen({ name }) {
  switch (name) {
    case 'home':
      return <HomeScreen />
    case 'list':
      return <ChatListScreen />
    case 'room':
      return <ChatRoomScreen showAlbum={false} />
    case 'album':
      return <ChatRoomScreen showAlbum />
    case 'preview':
      return <PreviewScreen showMenu={false} />
    case 'menu':
      return <PreviewScreen showMenu />
    default:
      return null
  }
}
