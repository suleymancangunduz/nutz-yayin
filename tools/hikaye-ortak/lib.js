const YE='#ffd23c',CR='#f6e3c5',IK='#140e08',RE='#ff5a4a',CY='#5bdcf0';
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),P=(t,a,d=.3)=>cl((t-a)/d),L=(a,b,x)=>a+(b-a)*x,eo=x=>1-(1-x)**3,io=x=>x<.5?4*x**3:1-(-2*x+2)**3/2,bk=x=>x<=0?0:x>=1?1:1+2.5*(x-1)**3+1.5*(x-1)**2,S=Math.sin,C=Math.cos,PI=Math.PI;
const rnd=i=>{let x=S(i*127.1+3.7)*43758.5;return x-Math.floor(x)};
const G=(c,x=0,y=0,s=1,r=0,o=1)=>o<=.01||s<=.001?'':`<g transform="translate(${x} ${y}) rotate(${r}) scale(${s})" opacity="${o}">${c}</g>`;
const R=(x,y,w,h,r,f,sw=0,s=IK)=>`<rect x="${x}" y="${y}" width="${Math.max(0,w)}" height="${Math.max(0,h)}" rx="${r}" fill="${f}" ${sw?`stroke="${s}" stroke-width="${sw}"`:''}/>`;
const O=(x,y,r,f,sw=0,s=IK)=>`<circle cx="${x}" cy="${y}" r="${Math.max(0,r)}" fill="${f}" ${sw?`stroke="${s}" stroke-width="${sw}"`:''}/>`;
const E=(x,y,a,b,f,sw=0,s=IK)=>`<ellipse cx="${x}" cy="${y}" rx="${a}" ry="${b}" fill="${f}" ${sw?`stroke="${s}" stroke-width="${sw}"`:''}/>`;
const D=(d,f='none',sw=8,s=IK,o=1)=>`<path d="${d}" fill="${f}" stroke="${s}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round" opacity="${o}"/>`;
const T=(x,y,t,z,f='#fff',sh=1,a='middle',w=700)=>`<text x="${x}" y="${y}" font-family="Poppins" font-weight="${w}" font-size="${z}" text-anchor="${a}" fill="${f}" ${sh?'style="filter:drop-shadow(0 6px 10px rgba(0,0,0,.6))"':''}>${t}</text>`;
const pill=(t,w,f=YE,c=IK,z=54)=>R(-w/2,-z*.86,w,z*1.72,z*.86,f)+T(0,z*.36,t,z,c,0);
const pop=(t,a,x,y,c,r=0)=>{let k=bk(P(t,a,.3));return k>0?G(c,x,y,k,r):''};
let W=[],LN=[];const w=i=>W[i].start;
// kelimeleri noktalama ve uzunluğa göre satırlara böl
function satirla(max=24){LN=[];let a=0,n=0;W.forEach((x,i)=>{n+=x.text.length+1;let son=i==W.length-1;if(son||/[!?.,:…]$/.test(x.text)&&(i-a>=1||/[!?:]$/.test(x.text))||n+(W[i+1]?.text.length||0)>max){LN.push([a,i+1]);a=i+1;n=0}})}
function cap(t,y=1500,show={}){let c=null;for(const q of LN)if(t>=w(q[0])-.05)c=q;if(!c||t>W[W.length-1].end+.1)return'';let s='';for(let i=c[0];i<c[1];i++){let x=show[i]??W[i].text;if(!x)continue;let on=t>=w(i)-.03&&(i+1>=c[1]||t<w(i+1)-.03);s+=`<tspan fill="${on?YE:'#fff'}">${x}</tspan> `}
 return s?G(`<text text-anchor="middle" font-family="Poppins" font-weight="700" font-size="66" stroke="${IK}" stroke-width="16" stroke-linejoin="round" paint-order="stroke">${s.trim()}</text>`,540,y,.88+.12*bk(P(t,w(c[0])-.05,.16))):''}
const logo=`<text x="48" y="110" font-family="Poppins" font-weight="700" font-size="52" fill="#e9e3dc">nutz<tspan fill="${YE}">?</tspan></text>`;
const ekran=s=>{r.innerHTML=`<svg width="1080" height="1920" viewBox="0 0 1080 1920">${s}</svg>`};
const gec=(t,a,c)=>{let k=(t-a+.22)/.44;if(k<0||k>1)return'';let x=L(-1600,1500,io(k));return`<path d="M${x-200} -20H${x+1300}L${x+1140} 1940H${x-360}Z" fill="${c}"/>`};
const son=(t,a,y)=>pop(t,a,540,y,pill('YouTube @NutzDevGames',860))+pop(t,a+.15,540,y+130,pill('Instagram @nutzdev',700,'#fff'));
