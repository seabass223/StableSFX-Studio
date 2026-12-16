import { useId } from 'react'
import bars from './note.json'

export function LogoMark({ className = 'size-10' }: { className?: string }) {
  const gradient = useId()
  return (
    <svg viewBox="4 4 56 56" className={className} aria-hidden>
      <defs>
        <linearGradient id={gradient} gradientUnits="userSpaceOnUse" x1="0" y1="8" x2="0" y2="56">
          <stop offset="0" stopColor="#ffc167" />
          <stop offset="1" stopColor="#ff5813" />
        </linearGradient>
      </defs>
      <g fill={`url(#${gradient})`} style={{ filter: 'drop-shadow(0 0 3px #ff701940)' }}>
        {bars.map(([x, top, bottom]) => (
          <rect key={x} x={x - 1.8} y={top} width={3.6} height={bottom - top} rx={1.8} />
        ))}
      </g>
    </svg>
  )
}

/** The mockup's four-point star with two small companions. */
export function SparkIcon({ className }: { className?: string }) {
  const star = (cx: number, cy: number, r: number): string => {
    const k = r * 0.14
    return `M${cx} ${cy - r}Q${cx + k} ${cy - k} ${cx + r} ${cy}Q${cx + k} ${cy + k} ${cx} ${cy + r}Q${cx - k} ${cy + k} ${cx - r} ${cy}Q${cx - k} ${cy - k} ${cx} ${cy - r}Z`
  }
  return (
    <svg viewBox="0 0 24 24" className={className} fill="currentColor" aria-hidden>
      <path d={star(9.5, 12, 9.5)} />
      <path d={star(19.5, 6, 3)} />
      <path d={star(19.5, 18, 3)} />
    </svg>
  )
}

export function Wordmark() {
  return (
    <div className="flex items-center gap-3">
      <LogoMark className="size-11" />
      <div className="leading-none">
        <div className="wordmark whitespace-nowrap text-[20px]">
          <span className="text-[#efe2d4]">SFX</span> <span className="glow-text text-primary">STUDIO</span>
        </div>
        <div className="mt-1.5 whitespace-nowrap text-[10.5px] tracking-[0.2em] text-muted-foreground">Powered by Stable Audio 3</div>
      </div>
    </div>
  )
}
