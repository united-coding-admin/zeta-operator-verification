async function loadControlRoom() {
  const response = await fetch('./control_room.json');
  const data = await response.json();

  const searchEl = document.getElementById('search');
  const decisionFilter = document.getElementById('decisionFilter');

  function renderUniverse() {
    const q = (searchEl.value || '').toLowerCase();
    const d = decisionFilter.value;
    const rows = data.universe_control
      .filter(x => (x.ticker || '').toLowerCase().includes(q) || (x.name || '').toLowerCase().includes(q))
      .filter(x => d === 'ALL' ? true : x.decision === d)
      .map(x => `<tr>
        <td>${x.ticker}</td>
        <td>${x.primary_state}</td>
        <td><span class="badge ${x.decision}">${x.decision}</span></td>
        <td>${x.drift_score ?? '-'}</td>
        <td>${x.witness_count}</td>
      </tr>`)
      .join('');

    document.getElementById('universe').innerHTML = `
      <table>
        <tr><th>Ticker</th><th>State</th><th>Decision</th><th>Drift</th><th>Witnesses</th></tr>
        ${rows}
      </table>`;
  }

  searchEl.addEventListener('input', renderUniverse);
  decisionFilter.addEventListener('change', renderUniverse);
  renderUniverse();

  document.getElementById('decision').textContent = JSON.stringify(data.decision_console, null, 2);
  document.getElementById('proof').textContent = JSON.stringify(data.proof_panel, null, 2);
  document.getElementById('tactical').textContent = JSON.stringify(data.tactical_layer, null, 2);
}

loadControlRoom();
