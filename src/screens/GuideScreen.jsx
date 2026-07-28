import { useState, useRef, useLayoutEffect, useEffect, useCallback } from 'react'
import FakeScreen from '../components/FakeScreens.jsx'
import Spotlight from '../components/Spotlight.jsx'

export default function GuideScreen({ tutorial, onFinish, onQuit }) {
  const [index, setIndex] = useState(0)
  const [rect, setRect] = useState(null)
  const [missed, setMissed] = useState(false)
  const screenRef = useRef(null)

  const step = tutorial.steps[index]
  const total = tutorial.steps.length

  // 하이라이트할 요소의 위치를 실제 화면에서 직접 재서 가져옵니다.
  // (좌표를 손으로 적어두면 화면이 조금만 바뀌어도 어긋나기 때문)
  const measure = useCallback(() => {
    const screen = screenRef.current
    if (!screen) return
    const el = screen.querySelector(`[data-target="${step.target}"]`)
    if (!el) {
      setRect(null)
      return
    }
    const base = screen.getBoundingClientRect()
    const box = el.getBoundingClientRect()
    setRect({
      x: box.left - base.left,
      y: box.top - base.top,
      w: box.width,
      h: box.height,
    })
  }, [step.target])

  useLayoutEffect(() => {
    measure()
    // 웹폰트가 늦게 적용되며 위치가 밀리는 경우를 대비해 한 번 더 잽니다.
    const t = setTimeout(measure, 350)
    return () => clearTimeout(t)
  }, [measure, index])

  useEffect(() => {
    window.addEventListener('resize', measure)
    return () => window.removeEventListener('resize', measure)
  }, [measure])

  function handleHit() {
    setMissed(false)
    if (index + 1 >= total) {
      onFinish()
    } else {
      setIndex(index + 1)
    }
  }

  function handleMiss() {
    setMissed(true)
    setTimeout(() => setMissed(false), 1600)
  }

  return (
    <div className="stage">
      <div className="guide-top">
        <div className="progress-row">
          <span className="progress-title">{tutorial.title}</span>
          <span className="progress-count">
            {index + 1} / {total}
          </span>
        </div>
        <div className="progress-bar">
          <div
            className="progress-fill"
            style={{ width: `${((index + 1) / total) * 100}%` }}
          />
        </div>
      </div>

      <div className="coach">
        <div className="coach-text">{step.text}</div>
        {step.hint && <div className="coach-hint">{step.hint}</div>}
        {missed && (
          <div className="coach-miss">거기가 아니에요. 빨간 동그라미 안을 눌러주세요.</div>
        )}
      </div>

      <div className="phone-wrap">
        <div className={`phone ${missed ? 'shake' : ''}`}>
          <div className="phone-screen" ref={screenRef}>
            <FakeScreen name={step.screen} />
            <Spotlight
              rect={rect}
              shape={step.shape}
              onHit={handleHit}
              onMiss={handleMiss}
            />
          </div>
        </div>
      </div>

      <div className="guide-controls">
        <button
          className="ghost-btn"
          onClick={() => setIndex(Math.max(0, index - 1))}
          disabled={index === 0}
        >
          ← 이전 단계
        </button>
        <button className="ghost-btn" onClick={onQuit}>
          그만하기
        </button>
      </div>
    </div>
  )
}
