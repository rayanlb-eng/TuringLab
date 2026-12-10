(() => {
  const $ = (selector) => document.querySelector(selector);
  const ui = {
    select: $('#machine-select'), description: $('#machine-description'), input: $('#input-value'),
    inputError: $('#input-error'), limit: $('#max-steps'), state: $('#current-state'), steps: $('#step-count'),
    tape: $('#tape'), viewport: $('#tape-viewport'), head: $('#head-position'), result: $('#result-message'),
    transition: $('#transition-readout'), step: $('#step-button'), run: $('#run-button'), pause: $('#pause-button')
  };
  const defaults = {incrementer: '101', palindrome: '1001'};
  let catalog = {};
  let machine;
  let tape = {};
  let head = 0;
  let state = '';
  let steps = 0;
  let status = 'running';
  let timer = null;

  function setMessage(message, kind = '') {
    ui.result.className = `result-message ${kind}`;
    ui.result.lastElementChild.textContent = message;
  }

  function readAt(position) { return tape[position] ?? '_'; }

  function renderTape(focusHead = false) {
    const positions = Object.keys(tape).map(Number);
    const low = Math.min(-3, head - 5, ...positions);
    const high = Math.max(7, head + 5, ...positions);
    const fragment = document.createDocumentFragment();
    for (let position = low; position <= high; position += 1) {
      const cell = document.createElement('div');
      const symbol = readAt(position);
      cell.className = `tape-cell${symbol === '_' ? ' blank' : ''}${position === head ? ' reading' : ''}`;
      cell.dataset.position = position;
      cell.textContent = symbol === '_' ? '·' : symbol;
      cell.setAttribute('aria-label', `Position ${position} : ${symbol === '_' ? 'blanc' : symbol}${position === head ? ', lue par la tête' : ''}`);
      fragment.append(cell);
    }
    ui.tape.replaceChildren(fragment);
    ui.state.textContent = state;
    ui.steps.textContent = String(steps);
    ui.head.textContent = `POSITION ${head}`;
    if (focusHead) {
      const cell = ui.tape.querySelector(`[data-position="${head}"]`);
      if (cell) cell.scrollIntoView({behavior: 'smooth', block: 'nearest', inline: 'center'});
    }
  }

  function loadMachine(key, input = defaults[key]) {
    machine = catalog[key];
    ui.select.value = key;
    ui.description.textContent = machine.description;
    ui.input.value = input;
    reset();
  }

  function reset() {
    stopRun();
    if (!machine) return;
    const value = ui.input.value;
    ui.inputError.textContent = '';
    if (!/^[01]*$/.test(value)) {
      status = 'error';
      ui.inputError.textContent = 'Saisissez uniquement des 0 et des 1.';
      setMessage('Entrée invalide.', 'error');
      updateControls();
      return;
    }
    if (value.length > 512) {
      status = 'error';
      ui.inputError.textContent = 'L’entrée est limitée à 512 symboles.';
      setMessage('Entrée trop longue.', 'error');
      updateControls();
      return;
    }
    const maxSteps = Number(ui.limit.value);
    if (!Number.isInteger(maxSteps) || maxSteps < 1 || maxSteps > 100000) {
      status = 'error';
      ui.inputError.textContent = 'La limite doit être comprise entre 1 et 100 000.';
      setMessage('Limite invalide.', 'error');
      updateControls();
      return;
    }
    tape = {};
    [...value].forEach((symbol, index) => { tape[index] = symbol; });
    head = 0;
    state = machine.initial_state;
    steps = 0;
    status = 'running';
    ui.transition.textContent = '—';
    setMessage('Prête à démarrer.');
    updateControls();
    renderTape(true);
  }

  function finish(nextStatus, message) {
    status = nextStatus;
    setMessage(message, nextStatus);
    stopRun();
    updateControls();
  }

  function step() {
    if (status !== 'running') return;
    const maxSteps = Number(ui.limit.value);
    if (steps >= maxSteps) {
      finish('limit', `Limite de ${maxSteps} étapes atteinte.`);
      return;
    }
    const read = readAt(head);
    const rule = machine.transitions.find((item) => item.state === state && item.read === read);
    if (!rule) {
      finish('blocked', `Bloquée : aucune règle pour (${state}, ${read === '_' ? 'blanc' : read}).`);
      return;
    }
    const previousState = state;
    tape[head] = rule.write;
    head += rule.move === 'L' ? -1 : 1;
    state = rule.next_state;
    steps += 1;
    ui.transition.textContent = `${previousState} · ${read === '_' ? 'blanc' : read} → ${rule.write === '_' ? 'blanc' : rule.write} · ${rule.move === 'L' ? '←' : '→'} · ${state}`;
    renderTape(true);
    if (machine.accept_states.includes(state)) finish('accepted', 'Entrée acceptée. La machine a atteint un état final.');
    else if (machine.reject_states.includes(state)) finish('rejected', 'Entrée rejetée par la machine.');
    else if (steps >= maxSteps) finish('limit', `Limite de ${maxSteps} étapes atteinte.`);
    else updateControls();
  }

  function updateControls() {
    const isRunning = Boolean(timer);
    ui.step.disabled = status !== 'running' || isRunning;
    ui.run.disabled = status !== 'running' || isRunning;
    ui.pause.disabled = !isRunning;
  }

  function stopRun() {
    if (timer) window.clearInterval(timer);
    timer = null;
    updateControls();
  }

  function run() {
    if (status !== 'running' || timer) return;
    timer = window.setInterval(step, 260);
    updateControls();
  }

  $('#load-button').addEventListener('click', reset);
  $('#reset-button').addEventListener('click', reset);
  ui.step.addEventListener('click', step);
  ui.run.addEventListener('click', run);
  ui.pause.addEventListener('click', () => { stopRun(); setMessage('Simulation mise en pause.'); });
  ui.select.addEventListener('change', (event) => loadMachine(event.target.value));
  $('#clear-input').addEventListener('click', () => { ui.input.value = ''; ui.input.focus(); });
  $('#limit-minus').addEventListener('click', () => { ui.limit.value = Math.max(1, Number(ui.limit.value || 1) - 100); });
  $('#limit-plus').addEventListener('click', () => { ui.limit.value = Math.min(100000, Number(ui.limit.value || 0) + 100); });
  ui.input.addEventListener('keydown', (event) => { if (event.key === 'Enter') reset(); });

  fetch('/api/machines')
    .then((response) => { if (!response.ok) throw new Error('Impossible de charger les machines.'); return response.json(); })
    .then((machines) => {
      catalog = machines;
      ui.select.replaceChildren(...Object.entries(machines).map(([key, item]) => {
        const option = document.createElement('option');
        option.value = key;
        option.textContent = item.name;
        return option;
      }));
      ui.select.disabled = false;
      $('#load-button').disabled = false;
      $('#reset-button').disabled = false;
      loadMachine('incrementer');
    })
    .catch(() => {
      ui.inputError.textContent = 'Le catalogue des machines est indisponible. Rechargez la page.';
      setMessage('Erreur de chargement.', 'error');
    });
})();
