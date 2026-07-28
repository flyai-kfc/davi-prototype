// 화면을 검게 덮되, 눌러야 할 곳만 뚫어서 보여주는 오버레이.
//
// - 검은 부분(svg)을 누르면 onMiss  → "여기가 아니에요" 피드백
// - 뚫린 부분(ring)을 누르면 onHit  → 다음 단계로
//
// AI가 대신 누르지 않고, 사용자가 직접 누르게 하는 것이 이 서비스의 핵심입니다.

export default function Spotlight({ rect, shape, onHit, onMiss }) {
  if (!rect) return null

  const pad = shape === 'circle' ? 10 : 8
  const x = rect.x - pad
  const y = rect.y - pad
  const w = rect.w + pad * 2
  const h = rect.h + pad * 2

  return (
    <>
      <svg className="overlay-svg" width="100%" height="100%" onClick={onMiss}>
        <defs>
          <mask id="davi-hole">
            <rect x="0" y="0" width="100%" height="100%" fill="white" />
            {shape === 'circle' ? (
              <ellipse cx={x + w / 2} cy={y + h / 2} rx={w / 2} ry={h / 2} fill="black" />
            ) : (
              <rect x={x} y={y} width={w} height={h} rx="14" fill="black" />
            )}
          </mask>
        </defs>
        <rect
          x="0"
          y="0"
          width="100%"
          height="100%"
          fill="rgba(0,0,0,0.8)"
          mask="url(#davi-hole)"
        />
      </svg>

      <button
        type="button"
        className={`ring ${shape}`}
        style={{ left: x, top: y, width: w, height: h }}
        onClick={onHit}
        aria-label="여기를 눌러주세요"
      />
    </>
  )
}
