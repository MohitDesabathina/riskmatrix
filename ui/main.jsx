import React,{useState,useEffect} from "react"
import {createRoot} from "react-dom/client"
const num=(x,k=2)=>x==null?'n/a':(Math.abs(x)<.5*10**(-k)?0:x).toLocaleString("en-US",{minimumFractionDigits:k,maximumFractionDigits:k})
const pct=(x,k=2)=>x==null?'n/a':num(x*100,k)+'%'
function Table({heads,rows}){
 return <div className="scroll"><table><thead><tr>{heads.map(h=><th key={h}>{h}</th>)}</tr></thead>
 <tbody>{rows.map((row,i)=><tr key={i}>{row.map((v,j)=><td key={j}>{v}</td>)}</tr>)}</tbody></table></div>
}
function Metrics({items}){
 return <div className="metrics">{items.map(([k,v])=><div key={k}><small>{k}</small><b>{v}</b></div>)}</div>
}
function App(){
 const [data,set]=useState(null),[note,msg]=useState("Loading"),[busy,lock]=useState(false)
 useEffect(()=>{fetch('/snapshot').then(r=>{if(!r.ok)throw Error();return r.json()}).then(d=>{set(d);msg('Ready')}).catch(()=>msg('Check the local setup and saved settings.'))},[])
 if(!data)return <main>{note}</main>
 const {result:r,inputs:v,revision}=data
 async function submit(e){
  e.preventDefault()
  const form=new FormData(e.currentTarget)
  const inputs=Object.fromEntries([...form].map(([k,val])=>[k,typeof v[k]==="number"?Number(val):val]))
  lock(true)
  try{
   const resp=await fetch(e.nativeEvent.submitter?.id==='save'?'/save':'/price',{method:'POST',headers:{'Content-Type':'application/json','X-Lab':'synthetic'},body:JSON.stringify({inputs,revision})})
   if(!resp.ok)throw Error(resp.status===409?'Newer settings exist. Reload.':'Check the input ranges and retry.')
   const next=await resp.json()
   set({...data,...next});msg('Calculated')
  }catch(err){msg(err.message)}finally{lock(false)}
 }
 const field=(k,label,min,max,step=1)=><label key={k}>{label}<input name={k} id={k} type="number" required min={min} max={max} step={step} defaultValue={v[k]}/></label>
 return <main><header><b>{title}</b><span>{subtitle}</span></header>
 <div className="grid"><section><h2>Scenario</h2>
 <form onSubmit={submit} onChange={()=>msg('Inputs changed · recalculate')}><fieldset disabled={busy}><div className="params">
 {controls.map(args=>field(...args))}
 </div><div className="row"><button>Calculate</button><button id="save">Save</button></div></fieldset></form>
 <div role="status">{busy?'Working…':note} · Saved revision {revision}</div>
 <p>{help}</p></section>
 <div><Results r={r} v={v}/></div></div></main>
}
createRoot(document.querySelector('#root')).render(<App/>)
const title="RiskMatrix",subtitle="ONE-DAY LOSS · SYNTHETIC REGIMES"
const controls=[['equity','Equity weight · %',1,99],['seed','Sample seed',0,99999],['confidence','Confidence · per mille',950,990],['paths','Monte Carlo paths',2000,100000,2]]
const help="The remainder is split between rates, credit and gold in a 45:35:20 ratio. Losses are positive. 975 per mille means 97.5% confidence."
const assets=["Equity","Rates","Credit","Gold"]
function History({series}){
 const lim=Math.max(...series.flat().map(Math.abs))
 const x=i=>10+i*690/(series.length-1),y=n=>110-98*n/lim
 return <section><h2>Recent losses and forecasts</h2><p>Last 180 days · Blue daily loss · Dashed VaR · Orange breaches</p>
 <svg viewBox="0 0 720 225" role="img" aria-label="Realized losses and trailing Gaussian value at risk">
 <path d="M10 110H700" stroke="currentColor"/>
 {[0,1].map(j=><polyline key={j} points={series.map((s,i)=>x(i)+','+y(s[j])).join(' ')} stroke={j?'var(--gold)':'var(--blue)'} strokeDasharray={j?'6 4':'none'} fill="none" strokeWidth="2"/>)}
 {series.map(([loss,q],i)=>loss>q&&<circle key={i} cx={x(i)} cy={y(loss)} r="4" fill="var(--gold)"/>)}</svg>
 <p>Symmetric range ±{pct(lim)} around zero · Most recent at right</p></section>
}
function Exceptions({test}){
 const [order,sort]=useState("excess")
 const [clusters,limit]=useState(false)
 const rows=test.exceptions.filter(e=>!clusters||e.run>1)
 rows.sort((a,b)=>b[order]-a[order]||b.day-a.day)
 return <section><h2>Exception review</h2>
 <p>{test.episodes} distinct runs · Longest run {test.longest} days. Day 1 follows the 500 training observations.</p>
 <label>Show first<select id="order" value={order} onChange={e=>sort(e.target.value)}>
 <option value="excess">Largest excess</option><option value="day">Most recent</option><option value="run">Longest run</option>
 </select></label>
 <button type="button" className="alt" aria-pressed={clusters} onClick={()=>limit(!clusters)}>
 {clusters?'Show all breaches':'Consecutive breaches only'}</button>
 <p aria-live="polite">{rows.length} matching days. Excess is loss minus daily VaR. Run length uses the full sample.</p>
 {!!rows.length&&<div className="exceptions" tabIndex={0} aria-label="Breach history">
 <Table heads={['Day','Run days','Loss','VaR','ES','Excess']} rows={rows.map(e=>[e.day,e.run,pct(e.loss),pct(e.var),pct(e.es),pct(e.excess)])}/></div>}
 </section>
}
function Results({r,v}){
 const t=r.test
 return <><h1>Tail loss estimates</h1><p>2,000 days · {pct(v.confidence/1000,1)} confidence · {v.paths} stratified draws · Synthetic data only</p>
 <Metrics items={[['Historical VaR',pct(r.methods.Historical[0])],['Historical ES',pct(r.methods.Historical[1])],['Breaches',t.count+' / '+t.n],['Expected',num(t.expected,1)]]}/>
 <section><h2>Model comparison</h2><Table heads={['One-day loss','VaR','ES']} rows={Object.entries(r.methods).map(([k,[q,e]])=>[k,pct(q),pct(e)])}/>
 <p>EVT uses a generalized Pareto fit above the 90th percentile. Shape {num(r.shape,3)}. Monte Carlo uses six degrees of freedom and sample volatility.</p></section>
 <History series={r.series}/>
 <Exceptions test={t}/>
 <section><h2>Rolling calibration</h2><p>Gaussian forecasts from 500 preceding observations. Small p values indicate evidence against calibration.</p>
 <Table heads={['Test','p value']} rows={[['Kupiec coverage',num(t.kupiec,5)],['Christoffersen independence',num(t.independence,5)],['Conditional coverage',num(t.conditional,5)],['Joint ES residual',num(t.esP,5)]]}/>
 <p>Mean residual {pct(t.residual,3)} · HAC z {num(t.z,3)} · Lag 5. A negative residual means excess losses outran the forecasts. Few breaches limit inference. Missing transition estimates display n/a.</p></section>
 <section><h2>Gaussian attribution</h2><Table heads={['Exposure','Weight','VaR part','ES part','Marg. VaR','Marg. ES']} rows={assets.map((a,i)=>[a,pct(r.weights[i]),...r.components.map(row=>pct(row[i],3)),...r.margins.map(row=>pct(row[i],3))])}/>
 <p>Marginals use a one-unit weight increase without rebalancing. Parts multiply marginal risk by weight.</p></section>
 <section><h2>Joint stress losses</h2><Table heads={['Scenario',...assets,'Total']} rows={Object.entries(r.stresses).map(([s,values])=>[s,...values.map(x=>pct(x)),pct(values.reduce((a,b)=>a+b,0))])}/></section>
 <section><h2>Variance reduction</h2><p>Plain variance divided by method variance over 24 replications. A ratio below one indicates worse precision.</p>
 <Table heads={['Sampler','VaR ratio','ES ratio']} rows={[['Antithetic',...r.ratio.map(x=>num(x))],['Stratified',...r.stratified.map(x=>num(x))]]}/>
 <p>Ratios are specific to this simulation. Stratification uses the inverse distribution of a single linear portfolio.</p></section></>
}
