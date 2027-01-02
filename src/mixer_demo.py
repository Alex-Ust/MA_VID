"""Build the offline listening example from estimated tracks only."""
from base64 import b64encode
from pathlib import Path
import numpy as np
from experiment import estimated_tracks, selective, SR


def build():
    tracks = estimated_tracks()
    assert np.allclose(tracks.sum(axis=0), selective()[0])
    pcm = np.rint(tracks.clip(-1,1)*32767).astype('<i2')
    buf = b64encode(pcm.tobytes()).decode()
    bars = np.max(abs(tracks.reshape(3,210,-1)),axis=2)
    html = TEMPLATE.replace('PCM_DATA',buf).replace('SAMPLE_RATE',str(SR))
    dest = Path(__file__).resolve().parents[1]/'out'/'mixer.html'
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(html.replace('HEIGHTS',str(bars.round(4).tolist())),encoding='utf-8')


TEMPLATE = """<!doctype html><html lang="ru"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Одна запись · Три дорожки</title>
<style>
*{box-sizing:border-box}body{background:#0b0e14;color:#f2f4fa;font:17px/1.5 system-ui;margin:0}
main{width:min(850px,93%);margin:7vh auto}h1{font-size:clamp(28px,5vw,47px);letter-spacing:-.04em;margin:8px 0}
p{color:#b6c0cd;max-width:680px}small{color:#5cd9bd;letter-spacing:.13em}
button{color:inherit;font:inherit;cursor:pointer;border:none;border-radius:14px}
.row{width:100%;display:flex;align-items:center;padding:18px 4%;margin:8px 0;background:#171e29;gap:4%}
.row b{width:23%;text-align:left;font-size:clamp(13px,3vw,18px)}
.row[aria-pressed=false]{opacity:.48}.row i{width:54px;padding:4px;background:#546078;border-radius:24px}
i:after{content:'';display:block;background:white;width:22px;height:22px;border-radius:50%}
[aria-pressed=true] i{background:#238671}[aria-pressed=true] i:after{margin-left:auto}
svg{width:50%;height:64px;flex-grow:1}#play{background:#65dec4;color:#082721;padding:11px 26px;font-weight:650}
footer{display:flex;align-items:center;gap:22px;margin-top:24px}#pos{font-variant-numeric:tabular-nums}
</style><main><small>ФУРЬЕ &nbsp; / &nbsp; 07 СЕКУНД</small>
<h1>Что оставить в записи?</h1>
<p>Запустите запись и выключите тревогу. Слышны оба звонка? Теперь верните тревогу и отключите звонок.</p>
<div id="rows"></div><footer><button id="play">Слушать</button><span id="pos">0.0 / 7.0 с</span></footer>
<p>Запись повторяется по кругу. Сеть нашла тревогу и звонок в одной смеси. Фильтр выделил их примерные дорожки. В остатке слышны речь и следы других звуков.</p>
</main><script>
const data='PCM_DATA', bars=HEIGHTS, rate=SAMPLE_RATE, size=7*rate;
const enabled=[true,true,true], gains=[], marks=[], play=document.querySelector('#play');
let ctx, start;
['Остаток','Тревога','Звонок'].forEach((name,i)=>{
 const b=document.createElement('button');b.className='row';b.setAttribute('aria-pressed','true');
 const color=['#66c7e5','#ff877b','#ffcf59'][i];
 const lines=bars[i].map((v,j)=>{const a=2+28*Math.sqrt(v/Math.max(...bars[i]));return 'M'+(j*3)+' '+(32-a)+'v'+2*a}).join('');
 b.innerHTML='<b>'+name+'</b><svg viewBox="0 0 630 64" preserveAspectRatio="none" aria-hidden="true"><path stroke="'+color+'" stroke-width="2" d="'+lines+'"/><path stroke="white" stroke-width="3" d="M0 0v64"/></svg><i></i>';
 marks.push(b.querySelector('path:last-child'));
 b.onclick=()=>{enabled[i]=!enabled[i];b.setAttribute('aria-pressed',String(enabled[i]));
 if(ctx)gains[i].gain.setTargetAtTime(+enabled[i],ctx.currentTime,.008)};
 document.querySelector('#rows').append(b);
});
function init(){
 ctx=new AudioContext();
 const pcm=new Int16Array(Uint8Array.from(atob(data),c=>c.charCodeAt(0)).buffer);
 const sources=enabled.map((on,i)=>{
 const src=ctx.createBufferSource(), gain=ctx.createGain(), buf=ctx.createBuffer(1,size,rate);
 buf.copyToChannel(Float32Array.from(pcm.subarray(i*size,(i+1)*size),v=>v/32768),0);
 src.buffer=buf;src.loop=true;gain.gain.value=+on;gains.push(gain);
 src.connect(gain).connect(ctx.destination);return src});
 start=ctx.currentTime+.05;sources.forEach(s=>s.start(start));tick()
}
function tick(){
 const t=Math.max(0,ctx.currentTime-start)%7;
 marks.forEach(p=>p.setAttribute('transform','translate('+90*t+' 0)'));
 document.querySelector('#pos').textContent=t.toFixed(1)+' / 7.0 с';requestAnimationFrame(tick)
}
play.onclick=async()=>{
 if(!ctx){init();await ctx.resume()}else if(ctx.state==='running'){await ctx.suspend()}else{await ctx.resume()}
 play.textContent=ctx.state==='running'?'Пауза':'Слушать';
}
</script></html>"""

if __name__ == '__main__':
    build()
