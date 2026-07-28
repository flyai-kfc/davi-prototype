export default function DoneScreen({ onRetry, onHome }) {
  return (
    <div className="stage">
      <div className="done-card">
        <div className="done-mark">✓</div>
        <h2 className="done-title">잘 하셨어요!</h2>
        <p className="done-sub">
          조용히 사진 보내기를 직접 해내셨어요.
          <br />
          다음에는 혼자서도 하실 수 있을 거예요.
        </p>
        <div className="done-actions">
          <button className="primary-btn" onClick={onRetry}>
            한 번 더 연습하기
          </button>
          <button className="ghost-btn" onClick={onHome}>
            처음으로
          </button>
        </div>
      </div>
    </div>
  )
}
