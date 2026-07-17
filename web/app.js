(() => {
  const exprEl = document.getElementById('expr');
  const resultEl = document.getElementById('result');
  const modeEl = document.getElementById('mode');
  const historyPanel = document.getElementById('historyPanel');
  const historyList = document.getElementById('historyList');

  let pyodideReady = false;
  let pyodide = null;
  let pyCalc = null;
  let localHistory = [];

  // Load history from localStorage
  function loadHistoryFromStorage() {
    try {
      const stored = localStorage.getItem('calcHistory');
      localHistory = stored ? JSON.parse(stored) : [];
    } catch (e) {
      localHistory = [];
    }
  }

  // Save history to localStorage (keep last 10)
  function saveHistoryToStorage() {
    try {
      // Keep only last 10 items
      const recent = localHistory.slice(-10);
      localStorage.setItem('calcHistory', JSON.stringify(recent));
    } catch (e) {
      console.error('Failed to save history:', e);
    }
  }

  // Add calculation to history
  function addToHistory(expr, result) {
    localHistory.push([expr, result]);
    // Keep only last 10
    if (localHistory.length > 10) {
      localHistory = localHistory.slice(-10);
    }
    saveHistoryToStorage();
  }

  loadHistoryFromStorage();

  async function loadPyodideAndPkg(){
    try{
      resultEl.textContent = 'Loading Python (this may take a moment on mobile)...';
      
      // Determine base URL for fetching py_calc.py
      const baseUrl = window.location.href.substring(0, window.location.href.lastIndexOf('/') + 1);
      const pyCalcUrl = baseUrl + 'py_calc.py';
      
      pyodide = await loadPyodide({indexURL:'https://cdn.jsdelivr.net/pyodide/v0.23.4/full/'});
      
      // fetch and run the python calculator module
      const resp = await fetch(pyCalcUrl);
      if(!resp.ok) throw new Error(`Failed to fetch py_calc.py from ${pyCalcUrl}: ${resp.status} ${resp.statusText}`);
      const code = await resp.text();
      pyodide.runPython(code);
      
      // wrappers available: evaluate_expr, set_mode, get_mode, store_key, recall_key, get_history
      pyCalc = {
        evaluate: pyodide.globals.get('evaluate_expr'),
        set_mode: pyodide.globals.get('set_mode'),
        get_mode: pyodide.globals.get('get_mode'),
        store_key: pyodide.globals.get('store_key'),
        recall_key: pyodide.globals.get('recall_key'),
        get_history: pyodide.globals.get('get_history'),
      };
      pyodideReady = true;
      resultEl.textContent = 'Ready';
    }catch(e){
      resultEl.textContent = 'Error: ' + e.message + '. Try refreshing the page.';
      console.error('Load error:', e);
    }
  }

  // Add timeout message for slow loads
  setTimeout(() => {
    if(!pyodideReady && resultEl.textContent.includes('Loading')) {
      resultEl.textContent = 'Still loading... (slow connection?)';
    }
  }, 10000);

  loadPyodideAndPkg();

  function renderHistory(){
    historyList.innerHTML = '';
    const hist = pyodideReady ? pyodide.runPython('list(Calculator().history)') : [];
    // we maintain local history from Python via calls below instead
  }

  document.querySelectorAll('.keypad .btn').forEach(btn=>{
    btn.addEventListener('click', async ()=>{
      const v = btn.dataset.value;
      const action = btn.dataset.action;
      if(action==='mode'){
        if(!pyodideReady){ resultEl.textContent='Loading...'; return }
        const current = pyCalc.get_mode();
        const newMode = current === 'RAD' ? 'DEG' : current === 'DEG' ? 'GRAD' : 'RAD';
        pyCalc.set_mode(newMode);
        modeEl.textContent = newMode;
        btn.textContent = newMode;
        return;
      }
      if(action==='eval'){
        if(!pyodideReady){ resultEl.textContent='Loading...'; return }
        const raw = exprEl.value.trim();
        if(!raw) return;
        try{
          const val = pyCalc.evaluate(raw);
          resultEl.textContent = String(val);
          addToHistory(raw, val);
        }catch(e){
          resultEl.textContent = 'Error: ' + e;
        }
        return;
      }
      if(action==='clear'){
        exprEl.value=''; resultEl.textContent='0'; return;
      }
      if(action==='del'){
        exprEl.value = exprEl.value.slice(0,-1); return;
      }
      if(action==='history'){
        historyList.innerHTML = '';
        if(localHistory.length === 0) {
          const li = document.createElement('li');
          li.textContent = 'No history yet';
          li.style.opacity = '0.6';
          historyList.appendChild(li);
        } else {
          // Display in reverse order (newest first)
          for(let i=localHistory.length-1; i>=0; i--){
            const [e, v] = localHistory[i];
            const li = document.createElement('li');
            li.textContent = `${e} = ${v}`;
            li.style.cursor = 'pointer';
            li.addEventListener('click', () => {
              exprEl.value = e;
              historyPanel.hidden = true;
              exprEl.focus();
            });
            li.addEventListener('mouseover', () => li.style.opacity = '0.7');
            li.addEventListener('mouseout', () => li.style.opacity = '1');
            historyList.appendChild(li);
          }
        }
        historyPanel.hidden=false;
        return;
      }
      if(action==='mstore'){
        if(!pyodideReady){ resultEl.textContent='Loading...'; return }
        try{ pyCalc.store_key('M'); resultEl.textContent='M stored'; }catch(e){ resultEl.textContent='Error: '+e }
        return;
      }
      if(action==='mrecall'){
        if(!pyodideReady){ resultEl.textContent='Loading...'; return }
        try{ const m = pyCalc.recall_key('M'); exprEl.value += String(m); }catch(e){ resultEl.textContent='Error: '+e }
        return;
      }
      if(v!==undefined){ exprEl.value += v; }
    });
  });

  document.getElementById('closeHistory').addEventListener('click', ()=>{ historyPanel.hidden=true });
  exprEl.addEventListener('keydown', (e)=>{ if(e.key==='Enter') document.querySelector('[data-action="eval"]').click() });

})();
