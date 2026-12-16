import { Utensils } from 'lucide-react'

const emoji = {
  apel: '🍎', 'daging ayam': '🍗', 'daging sapi': '🥩', 'jagung segar': '🌽',
  jeruk: '🍊', 'kacang tanah': '🥜', kentang: '🥔', pisang: '🍌',
  'telur ayam': '🥚', 'ubi jalar': '🍠', wortel: '🥕',
  telur: '🥚', ayam: '🍗', jagung: '🌽', nasi: '🍚', alpukat: '🥑', ikan: '🐟',
}

const fish = {
  'ikan bandeng': ['#559b99', 0.77],
  'ikan kembung': ['#287e92', 1],
  'ikan lele': ['#536174', 0.8],
  'ikan mujair': ['#64806a', 1.3],
  'ikan tongkol': ['#34597a', 0.9],
  'ikan tuna': ['#255278', 1.08],
}

function Fish({ name }) {
  const [color, height] = fish[name]
  const whiskers = name === 'ikan lele'
  const fin = name === 'ikan tuna' ? '#efab30' : color
  return (
    <g transform={`rotate(-18 32 32) translate(0 32) scale(1 ${height})`}>
      <path fill={fin} d="M20 -8L33 -20L38 -7M23 8L36 17L37 6M47 0L62 -13L59 0L62 13Z"/>
      <path fill={color} d="M3 0Q18 -25 52 0Q22 26 3 0"/>
      <path fill="#c0dfdf" d="M4 1Q22 -6 51 0Q22 25 4 1"/>
      <path fill={color} d="M19 1L30 2L27 7Z"/>
      <circle cx="13" cy="-3" r="4" fill="white"/><circle cx="13" cy="-3" r="2.5" fill="#243342"/>
      {whiskers && <path stroke={color} strokeWidth="2.5" fill="none" d="M5 1Q0 6 3 17M6 2Q6 12 15 17"/>}
      {['ikan mujair', 'ikan kembung', 'ikan tongkol'].includes(name) &&
        <path d="M22 -10l3 5m4 -5l3 5m4 -3l2 4" stroke="#183b48" strokeWidth="2.5" opacity=".65"/>}
    </g>
  )
}

const drawings = {
  pepaya: <g transform="rotate(34 32 32)">
    <path fill="#599347" d="M32 2C15 2 27 13 14 32C-3 71 67 71 50 32C37 13 49 2 32 2"/>
    <path fill="#ffbb42" d="M32 4C19 4 30 14 17 33C3 65 61 65 47 33C34 14 45 4 32 4"/>
    <path fill="#ff752c" d="M32 9C27 12 31 17 20 35C9 59 55 59 44 35C33 17 37 12 32 9"/>
    <ellipse cx="32" cy="37" rx="9" ry="14" fill="#ffcf86"/>
    {[[32,25],[28,31],[35,31],[25,37],[32,37],[39,37],[28,43],[35,43],[32,49]].map(([x,y]) =>
      <circle key={x+'-'+y} cx={x} cy={y} r="2.8" fill="#402d24"/>)}
  </g>,
  bayam: [-40,40,0].map((angle,i) => (
    <g key={angle} transform={`rotate(${angle} 32 49)`}>
      <path fill={['#4b9746','#85b345','#297847'][i]} d="M32 43C12 36 19 10 32 3C45 10 52 36 32 43"/>
      <path stroke="#a2cc61" strokeWidth="3" fill="none" d="M32 61V14M32 35l-8 -9M32 29l7 -9"/>
    </g>
  )),
  'kacang panjang': [0,8,16].map((x,i) => (
    <path key={x} d="M35 5Q0 19 16 40Q24 52 13 59" transform={`translate(${x} 0)`}
      fill="none" stroke={['#377743','#66a340','#97bb42'][i]} strokeWidth="6" strokeLinecap="round"/>
  )),
  'kacang kedelai': [[32,15],[16,36],[43,44]].map(([x,y]) => (
    <g key={x} transform={`translate(${x} ${y}) rotate(${x*3})`}>
      <ellipse rx="15" ry="13" fill="#ce8735"/><ellipse cy="-2" rx="14" ry="12" fill="#f5cc72"/>
      <path d="M-7 -8Q-3 -11 2 -9" stroke="#ffedb2" strokeWidth="4" fill="none" strokeLinecap="round"/>
      <ellipse cx="6" cy="3" rx="2" ry="5" fill="#976129"/>
    </g>
  )),
  beras: <g>
    <path fill="#c88442" d="M8 36L18 10Q32 16 46 10L56 36Z"/>
    {Array.from({length: 15}, (_,i) => (
      <ellipse key={i} cx={14+i%5*9} cy={20+Math.floor(i/5)*7} rx="5" ry="3"
        transform={`rotate(${i%2 ? 25 : -25} ${14+i%5*9} ${20+Math.floor(i/5)*7})`}
        fill="#fffdf1" stroke="#debc7e"/>
    ))}
    <path fill="#d69a53" d="M6 30Q32 40 58 30L60 55Q32 63 4 55Z"/>
    <path stroke="#ffda91" strokeWidth="4" d="M7 34Q32 44 57 34" fill="none"/>
  </g>,
}

export default function FoodIcon({ name }) {
  const key = String(name ?? '').trim().toLowerCase().replace(/\s+/g, ' ')
  if (Object.hasOwn(emoji, key)) return <span aria-hidden="true">{emoji[key]}</span>
  const isFish = Object.hasOwn(fish, key)
  if (!isFish && !Object.hasOwn(drawings, key)) return <Utensils aria-hidden="true" size="1em" />
  return (
    <svg viewBox="0 0 64 64" width="1.3em" height="1.3em" aria-hidden="true" style={{ verticalAlign: 'middle' }}>
      {isFish ? <Fish name={key} /> : drawings[key]}
    </svg>
  )
}
