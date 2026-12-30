const $=s=>document.querySelector(s), cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const seg=(t,a,b)=>cl((t-a)/(b-a)), lerp=(a,b,k)=>a+(b-a)*k;
const out=k=>1-Math.pow(1-k,3), io=k=>k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;
const back=k=>k<=0?0:k>=1?1:1+2.2*Math.pow(k-1,3)+1.2*Math.pow(k-1,2);
const S=(s,o)=>Object.assign((typeof s=='string'?$(s):s).style,o);
// porta un testo alla larghezza voluta
const fit=(el,w,max=400)=>{el.style.fontSize='100px';el.style.fontSize=Math.min(max,100*w/el.offsetWidth)+'px'};
const lips=(c='#ff8d9e')=>`<svg viewBox="19 30 166 119" style="height:1em;vertical-align:-.18em"><path fill="${c}" d="${LOGO.up} ${LOGO.low}"/></svg>`;
