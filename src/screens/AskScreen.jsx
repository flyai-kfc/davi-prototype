import { useState } from 'react'
import { examples } from '../data/tutorial.js'

export default function AskScreen({ onAsk }) {
  const [text, setText] = useState('')

  function submit(e) {
    e.preventDefault()
    if (!text.trim()) return
    onAsk(text.trim())
  }

  return (
    <div className="stage">
      <form className="ask-card" onSubmit={submit}>
        <h1 className="ask-title">무엇을 도와드릴까요?</h1>
        <p className="ask-sub">
          궁금한 것을 말씀해 주시면
          <br />
          어디를 눌러야 하는지 하나씩 알려드릴게요.
        </p>

        <div className="ask-input-row">
          <input
            className="ask-input"
            placeholder="예) 사진 보내는 법 알려줘"
            value={text}
            onChange={(e) => setText(e.target.value)}
          />
          <button type="button" className="mic-btn" title="말로 물어보기">
            🎤
          </button>
        </div>

        <button type="submit" className="ask-submit" disabled={!text.trim()}>
          물어보기
        </button>

        <div className="examples-label">이런 것도 물어보실 수 있어요</div>
        {examples.map((ex) => (
          <button
            type="button"
            key={ex}
            className="example-chip"
            onClick={() => onAsk(ex)}
          >
            {ex}
          </button>
        ))}
      </form>
    </div>
  )
}
