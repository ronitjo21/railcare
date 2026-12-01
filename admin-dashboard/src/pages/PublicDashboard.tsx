import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { CheckCircle2, Globe2, MapPin, MessageCircle, Phone, ShieldCheck, RefreshCw, Waves, Ticket, Clock3 } from 'lucide-react';
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { api } from '@/lib/api';
import Brand from '../components/brand/Brand';
import TrainScene from '../components/TrainScene';

interface PublicStats {
  total_tickets_resolved_this_month: number;
  supported_languages: string[];
  station_count: number;
  tickets_resolved_per_day: { date: string; count: number }[];
}

export default function PublicDashboard() {
  const [stats, setStats] = useState<PublicStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [failed, setFailed] = useState(false);
  const load = useCallback(async () => {
    setLoading(true); setFailed(false);
    try { const response = await api.get<PublicStats>('/public/stats'); setStats(response.data); }
    catch { setFailed(true); } finally { setLoading(false); }
  }, []);
  useEffect(() => { void load(); }, [load]);
  const activity = useMemo(() => Array.from({length:7},(_,i)=> {
    const date = new Date(); date.setDate(date.getDate()-(6-i));
    const key = date.toLocaleDateString('en-CA');
    return {date:key,label:date.toLocaleDateString('en-IN',{weekday:'short'}),count:stats?.tickets_resolved_per_day.find(row=>row.date===key)?.count || 0};
  }),[stats]);
  return <main className="rail-home">
    <header className="rail-nav"><div className="rail-container"><Link to="/" aria-label="RailCare home"><Brand/></Link><nav aria-label="Main navigation"><a href="#experience">The experience</a><a href="#insights">Service insights</a></nav><Link to="/admin" className="rail-admin"><ShieldCheck size={16}/> Admin workspace</Link></div></header>
    <section className="rail-hero"><div className="rail-container">
      <div className="hero-editorial"><div className="hero-title"><p className="rail-eyebrow"><span/> PEOPLE FIRST. EVERY STOP.</p><h1>Good journeys start<br/>with <em>better care.</em></h1></div><div className="hero-description"><p>A smoother ride, even before you board. Passenger support that listens, understands, and keeps you moving.</p><a className="rail-cta" href="#experience"><MessageCircle size={18}/> Explore passenger care</a><span className="hero-caption">Chat. Call. Feel heard.</span></div></div>
      <TrainScene/>
      <div className="hero-service-strip"><span><MessageCircle/> WhatsApp assistance</span><span><Waves/> Voice that understands</span><span><Globe2/> Three languages. One connection.</span></div>
    </div></section>
    <section className="rail-container rail-experience" id="experience"><div className="rail-section-title"><div><p className="rail-eyebrow">HERE FOR THE WHOLE JOURNEY</p><h2>A human touch.<br/>An intelligent connection.</h2></div><p>From a quick question to a concern that needs care, find your way to the right support.</p></div>
      <div className="care-grid">{[
        {icon:MessageCircle,title:'A conversation away',text:'Ask about stations, fares, timings, and travel rules through WhatsApp chat.',tag:'CHAT ASSISTANCE',color:'mint'},
        {icon:Phone,title:'Sometimes, a voice helps',text:'Talk through your questions with voice assistance, in a language that feels like home.',tag:'VOICE SUPPORT',color:'peach'},
        {icon:Ticket,title:'Every concern counts',text:'Share feedback, report an issue, or track a service request. Your voice has a place here.',tag:'PASSENGER FEEDBACK',color:'lilac'}
      ].map(({icon:Icon,title,text,tag,color})=><article className={`care-card ${color}`} key={title}><div className="care-icon"><Icon/></div><span>{tag}</span><h3>{title}</h3><p>{text}</p></article>)}</div>
    </section>
    <section className="rail-insights" id="insights"><div className="rail-container"><div className="rail-section-title"><div><p className="rail-eyebrow">CARE YOU CAN COUNT ON</p><h2>A window into our service.</h2></div><button className="rail-refresh" onClick={load} disabled={loading}><RefreshCw size={15} className={loading?'spin':''}/> Refresh insights</button></div>
      {failed && <div className="rail-notice" role="status">We couldn’t connect to service statistics. Try refreshing in a moment.</div>}
      <div className="rail-stats" aria-busy={loading}>{[
        {icon:CheckCircle2,value:stats?.total_tickets_resolved_this_month,label:'Tickets resolved',detail:'This month'},
        {icon:Globe2,value:stats?.supported_languages.length,label:'Languages supported',detail:stats?.supported_languages.join(' · ') || 'English · Hindi · Marathi'},
        {icon:MapPin,value:stats?.station_count,label:'Stations connected',detail:'Across the active network'}
      ].map(({icon:Icon,value,label,detail})=><div key={label}><Icon/><strong>{value===undefined ? '—' : value.toLocaleString().padStart(2,'0')}</strong><h3>{label}</h3><span>{detail}</span></div>)}</div>
      <div className="rail-insight-grid"><section className="rail-chart"><div className="rail-panel-title"><div><h3>Making progress, every day.</h3><p>Tickets resolved over the last seven days</p></div><span>PAST 7 DAYS</span></div>{loading ? <div className="rail-chart-empty" role="status">Loading service activity…</div> : failed ? <div className="rail-chart-empty"><Clock3/><h4>Insights are taking a short pause.</h4><p>Reconnect to the service to see resolution activity.</p></div> : activity.every(item=>!item.count) ? <div className="rail-chart-empty"><CheckCircle2/><h4>A fresh start to the week.</h4><p>Resolved tickets will appear here as they’re recorded.</p><div className="empty-week">{activity.map(item=><span key={item.date}>{item.label}</span>)}</div></div> : <ResponsiveContainer width="100%" height={240}><AreaChart data={activity} margin={{top:25,right:12,left:-25,bottom:0}}><defs><linearGradient id="careFill" x1="0" y1="0" x2="0" y2="1"><stop stopColor="#2d8064" stopOpacity={0.25}/><stop offset="1" stopColor="#2d8064" stopOpacity={0}/></linearGradient></defs><CartesianGrid vertical={false} stroke="#e5eae4" strokeDasharray="3 5"/><XAxis dataKey="label" axisLine={false} tickLine={false} tick={{fill:'#718077',fontSize:12}}/><YAxis allowDecimals={false} axisLine={false} tickLine={false}/><Tooltip contentStyle={{borderRadius:12,border:'1px solid #dbe4da'}}/><Area type="monotone" dataKey="count" name="Resolved tickets" stroke="#28795b" strokeWidth={3} fill="url(#careFill)"/></AreaChart></ResponsiveContainer>}</section>
      <aside className="rail-languages"><Globe2/><p className="rail-eyebrow">IN YOUR OWN WORDS</p><h3>Different languages.<br/>The same care.</h3><p>Comfort starts with being understood.</p><div>{(stats?.supported_languages || ['English','Hindi','Marathi']).map((lang,i)=><span key={lang}><b>{['Hello','नमस्ते','नमस्कार'][i] || lang}</b><small>{lang}</small></span>)}</div></aside></div>
    </div></section>
    <footer className="rail-footer rail-container"><Brand/><p>Better connections. Better journeys.</p><span>© {new Date().getFullYear()} RailCare</span></footer>
  </main>;
}
