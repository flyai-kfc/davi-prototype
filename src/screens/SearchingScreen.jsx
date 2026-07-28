export default function SearchingScreen({ question }) {
  return (
    <div className="stage">
      <div className="searching">
        <div className="searching-q">&ldquo;{question}&rdquo;</div>
        <div className="dots">
          <i />
          <i />
          <i />
        </div>
        <div className="searching-label">따라 하실 방법을 찾고 있어요…</div>
      </div>
    </div>
  )
}
