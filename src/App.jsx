import { useState, useEffect } from 'react'
import AskScreen from './screens/AskScreen.jsx'
import SearchingScreen from './screens/SearchingScreen.jsx'
import GuideScreen from './screens/GuideScreen.jsx'
import DoneScreen from './screens/DoneScreen.jsx'
import { tutorial } from './data/tutorial.js'

// 화면 흐름: 질문하기 → (검색 중) → 안내 진행 → 완료
export default function App() {
  const [stage, setStage] = useState('ask')
  const [question, setQuestion] = useState('')

  // 검색 중 화면을 잠깐 보여준 뒤 안내로 넘어갑니다.
  // 실제 서비스에서는 이 자리에서 RAG 검색이 일어납니다.
  useEffect(() => {
    if (stage !== 'searching') return
    const t = setTimeout(() => setStage('guide'), 1400)
    return () => clearTimeout(t)
  }, [stage])

  function handleAsk(q) {
    setQuestion(q)
    setStage('searching')
  }

  return (
    <div className="app">
      <header className="app-header">
        <div className="app-logo">
          다비 <span>davi</span>
        </div>
        <div className="app-tagline">
          대신 눌러주지 않습니다. 어디를 눌러야 하는지 알려드립니다.
        </div>
      </header>

      {stage === 'ask' && <AskScreen onAsk={handleAsk} />}
      {stage === 'searching' && <SearchingScreen question={question} />}
      {stage === 'guide' && (
        <GuideScreen
          tutorial={tutorial}
          onFinish={() => setStage('done')}
          onQuit={() => setStage('ask')}
        />
      )}
      {stage === 'done' && (
        <DoneScreen
          onRetry={() => setStage('guide')}
          onHome={() => setStage('ask')}
        />
      )}

      <p className="footnote">
        프로토타입입니다. 휴대폰 화면은 흉내 낸 것이고, 실제 서비스에서는
        진짜 휴대폰 화면 위에 안내 오버레이가 덮입니다.
      </p>
    </div>
  )
}
