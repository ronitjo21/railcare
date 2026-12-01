import { useState } from 'react';
import { Pause, Play } from 'lucide-react';

export default function TrainScene({ compact = false }: { compact?: boolean }) {
  const [paused, setPaused] = useState(false);
  return <div className={`rail-scene ${compact ? 'compact' : ''} ${paused ? 'is-paused' : ''}`}>
    <div className="scene-caption"><span>THE NEXT STOP IS A BETTER EXPERIENCE</span><span>EST. 2026</span></div>
    <svg className="rail-city" viewBox="0 0 1200 380" role="img" aria-label="Animated electric passenger train travelling above a city skyline">
      <defs>
        <linearGradient id="railBody" x1="0" y1="0" x2="0" y2="1"><stop stopColor="#f4f7ed"/><stop offset=".65" stopColor="#d5e1dc"/><stop offset="1" stopColor="#8fa69e"/></linearGradient>
        <linearGradient id="railGlass"><stop stopColor="#173f3a"/><stop offset="1" stopColor="#305b52"/></linearGradient>
        <pattern id="cityWindows" width="18" height="22" patternUnits="userSpaceOnUse"><rect x="6" y="6" width="3" height="6" fill="#81b8a1" opacity=".22"/></pattern>
      </defs>
      <circle cx="930" cy="110" r="80" fill="#c8f39c" opacity=".06"/>
      <circle cx="930" cy="110" r="118" fill="none" stroke="#a6ccb5" opacity=".1"/>
      <g className="city-far" fill="#173b32">{Array.from({length:23},(_,i)=><rect key={i} x={i*58-15} y={125+(i*31)%100} width={35+(i%3)*9} height="210" rx="2"/>)}</g>
      <g fill="#20483b">{Array.from({length:16},(_,i)=><g key={i}><rect x={i*85-30} y={165+(i*43)%80} width="58" height="180" rx="2"/><rect x={i*85-30} y={165+(i*43)%80} width="58" height="180" fill="url(#cityWindows)"/></g>)}</g>
      <path d="M0 290H1200" stroke="#526d57" strokeWidth="3"/><path d="M0 302H1200" stroke="#afc3a9" strokeWidth="6"/><path d="M0 313H1200" stroke="#345644" strokeWidth="14"/>
      {[70,360,650,940].map(x=><path key={x} d={`M${x} 320v60h24v-60`} fill="#294737"/>)}
      <g className="travelling-train">
        <g className="train-suspension">
          {[0,246,492].map((x,i)=><g key={x} transform={`translate(${x} 0)`}>
            <rect x="0" y="202" width="240" height="80" rx="10" fill="url(#railBody)"/>
            <rect x="0" y="256" width="240" height="9" fill="#bbef8a"/>
            <rect x="0" y="266" width="240" height="4" fill="#1b6551"/>
            {[17,58,149,190].map(w=><rect key={w} x={w} y="216" width="32" height="29" rx="5" fill="url(#railGlass)"/>)}
            <rect x="102" y="211" width="34" height="64" rx="3" fill="#9aafa5" stroke="#6e8e7d"/><path d="M119 212v62" stroke="#526f60"/>
            <rect x="106" y="216" width="10" height="25" rx="2" fill="#1e453b"/><rect x="122" y="216" width="10" height="25" rx="2" fill="#1e453b"/>
            <rect x="40" y="280" width="42" height="8" rx="4" fill="#0a241c"/><rect x="173" y="280" width="42" height="8" rx="4" fill="#0a241c"/>
            {i<2 && <rect x="240" y="216" width="6" height="60" fill="#63776d"/>}
          </g>)}
          <path d="M732 202h28c23 0 49 39 49 61 0 12-13 19-28 19h-49z" fill="url(#railBody)"/>
          <path d="M756 213c14 0 31 22 35 34h-43v-34z" fill="#143d32"/>
          <path d="M733 256h69l4 9h-73z" fill="#bbef8a"/>
          <rect x="788" y="266" width="12" height="5" rx="2" fill="#f3fbbd"/>
          <text x="687" y="258" fontSize="8" fontFamily="sans-serif" fill="#1f5a42">railcare</text>
          <path d="M280 201l18-21h34l-20 21m-22-24h52" fill="none" stroke="#93ad98" strokeWidth="3"/>
        </g>
      </g>
      <path d="M0 177H1200" stroke="#779b7b" opacity=".25"/>
    </svg>
    <div className="scene-bottom"><span><i/> A little motion. A lot of connection.</span><button type="button" onClick={()=>setPaused(!paused)} aria-label={paused ? 'Play train animation' : 'Pause train animation'}>{paused ? <Play/> : <Pause/>}</button></div>
  </div>;
}
