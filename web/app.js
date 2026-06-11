(() => {
  const exprEl = document.getElementById('expr');
  const resultEl = document.getElementById('result');
  const modeEl = document.getElementById('mode');
  const historyPanel = document.getElementById('historyPanel');
  const historyList = document.getElementById('historyList');

  let mode = 'RAD';
  let ans = 0;
  let memory = 0;
  const history = [];

  function toRadians(x){
    if(mode === 'DEG') return x * Math.PI/180;
    if(mode === 'GRAD') return x * Math.PI/200;
    return x;
  }
  function fromRadians(x){
    if(mode === 'DEG') return x * 180/Math.PI;
    if(mode === 'GRAD') return x * 200/Math.PI;
    return x;
  }

  const sandbox = {
    sin: x => Math.sin(toRadians(x)),
    cos: x => Math.cos(toRadians(x)),
    tan: x => Math.tan(toRadians(x)),
    asin: x => fromRadians(Math.asin(x)),
    acos: x => fromRadians(Math.acos(x)),
    atan: x => fromRadians(Math.atan(x)),
    sqrt: Math.sqrt,
    ln: Math.log,
    log: (x,b=10)=>Math.log(x)/Math.log(b),
    abs: Math.abs,
    round: Math.round,
    fact: n => { n = Math.floor(n); if(n<0) return NaN; let r=1; for(let i=2;i<=n;i++) r*=i; return r },
    comb: (n,k)=>{n=Math.floor(n);k=Math.floor(k); if(k<0||k>n) return 0; let num=1,den=1; for(let i=1;i<=k;i++){num*=n-(k-i);den*=i} return num/den},
    perm: (n,k)=>{n=Math.floor(n);k=Math.floor(k); if(k<0||k>n) return 0; let r=1; for(let i=0;i<k;i++) r*=(n-i); return r},
    pi: Math.PI,
    e: Math.E,
    ans: ()=>ans,
  };

  function evaluateExpression(raw){
    try{
      let src = raw.replace(/\^/g,'**').replace(/%/g,'/100');
      // replace standalone ans with sandbox.ans()
      src = src.replace(/\bans\b/g,'ans()');
      const fn = new Function('sandbox', `with(sandbox){ return (${src}); }`);
      const value = fn(sandbox);
      return value;
    }catch(e){
      return {error: e.message};
    }
  }

  function renderHistory(){
    historyList.innerHTML = '';
    for(let i=history.length-1;i>=0;i--){
      const li = document.createElement('li');
      li.textContent = `${history[i][0]} => ${history[i][1]}`;
      historyList.appendChild(li);
    }
  }

  document.querySelectorAll('.keypad .btn').forEach(btn=>{
    btn.addEventListener('click', ()=>{
      const v = btn.dataset.value;
      const action = btn.dataset.action;
      if(action==='mode'){
        mode = mode==='RAD' ? 'DEG' : mode==='DEG' ? 'GRAD' : 'RAD';
        modeEl.textContent = mode;
        btn.textContent = mode;
        return;
      }
      if(action==='eval'){
        const raw = exprEl.value.trim();
        const out = evaluateExpression(raw);
        if(out && out.error){ resultEl.textContent = 'Error: '+out.error; return }
        ans = out;
        resultEl.textContent = String(out);
        history.push([raw, out]);
        return;
      }
      if(action==='clear'){
        exprEl.value=''; resultEl.textContent='0'; return;
      }
      if(action==='del'){
        exprEl.value = exprEl.value.slice(0,-1); return;
      }
      if(action==='history'){
        historyPanel.hidden=false; renderHistory(); return;
      }
      if(action==='mstore'){ memory = ans; resultEl.textContent='M stored'; return; }
      if(action==='mrecall'){ exprEl.value += String(memory); return; }
      if(v!==undefined){ exprEl.value += v; }
    });
  });

  document.getElementById('closeHistory').addEventListener('click', ()=>{ historyPanel.hidden=true });
  exprEl.addEventListener('keydown', (e)=>{ if(e.key==='Enter') document.querySelector('[data-action="eval"]').click() });

})();
