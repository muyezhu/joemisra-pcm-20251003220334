const midiPortsSelect = document.getElementById('midi-ports');
const openPortButton = document.getElementById('open-port');
const closePortButton = document.getElementById('close-port');
const patchDataPre = document.getElementById('patch-data');
const patchTypeSelect = document.getElementById('patch-type');
const modMatrixTable = document.getElementById('mod-matrix-table').getElementsByTagName('tbody')[0];
const addModRowButton = document.getElementById('add-mod-row');
const macroControls = document.getElementById('macro-controls');

function renderMacros(macros) {
  macroControls.innerHTML = '';
  for (const [name, value] of Object.entries(macros)) {
    const controlDiv = document.createElement('div');
    controlDiv.innerHTML = `
      <label>${name}</label>
      <input type="range" min="0" max="127" value="${value}" data-name="${name}">
      <span>${value}</span>
    `;
    macroControls.appendChild(controlDiv);
  }
}

function renderModMatrix(modMatrix) {
  modMatrixTable.innerHTML = '';
  modMatrix.forEach((mod, index) => {
    const row = modMatrixTable.insertRow();
    row.innerHTML = `
      <td><input type="text" value="${mod.source}" data-index="${index}" data-prop="source"></td>
      <td><input type="text" value="${mod.destination}" data-index="${index}" data-prop="destination"></td>
      <td><input type="number" value="${mod.amount}" data-index="${index}" data-prop="amount"></td>
      <td><input type="text" value="${mod.via || ''}" data-index="${index}" data-prop="via"></td>
      <td><button data-index="${index}" class="remove-mod-row">Remove</button></td>
    `;
  });
}

function getMidiPorts() {
  fetch('http://127.0.0.1:5000/api/midi/ports')
    .then(response => response.json())
    .then(ports => {
      midiPortsSelect.innerHTML = '';
      ports.forEach(port => {
        const option = document.createElement('option');
        option.value = port;
        option.textContent = port;
        midiPortsSelect.appendChild(option);
      });
    });
}

function openPort() {
  const selectedPort = midiPortsSelect.value;
  fetch('http://127.0.0.1:5000/api/midi/ports/open', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ port_name: selectedPort })
  });
}

function closePort() {
  fetch('http://127.0.0.1:5000/api/midi/ports/close', {
    method: 'POST'
  });
}

function getPatch() {
  fetch('http://127.0.0.1:5000/api/patch')
    .then(response => response.json())
    .then(patch => {
      patchDataPre.textContent = JSON.stringify(patch, null, 2);
      if (patch.mod_matrix) {
        renderModMatrix(patch.mod_matrix);
      }
      if (patch.macros) {
        renderMacros(patch.macros);
      }
    });
}

macroControls.addEventListener('input', (event) => {
  if (event.target.tagName === 'INPUT') {
    const { name } = event.target.dataset;
    const value = parseInt(event.target.value);
    event.target.nextElementSibling.textContent = value;
    fetch('http://127.0.0.1:5000/api/patch/parameter', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ address: name, value })
    });
  }
});

addModRowButton.addEventListener('click', () => {
  const newMod = {
    source: 'LFO1',
    destination: 'PITCH',
    amount: 0,
    via: ''
  };
  fetch('http://127.0.0.1:5000/api/patch/parameter', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ address: ['mod_matrix', 'add'], value: newMod })
  }).then(getPatch);
});

modMatrixTable.addEventListener('change', (event) => {
  if (event.target.tagName === 'INPUT') {
    const { index, prop } = event.target.dataset;
    const value = event.target.type === 'number' ? parseFloat(event.target.value) : event.target.value;
    fetch('http://127.0.0.1:5000/api/patch/parameter', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ address: ['mod_matrix', parseInt(index), prop], value })
    }).then(getPatch);
  }
});

modMatrixTable.addEventListener('click', (event) => {
  if (event.target.classList.contains('remove-mod-row')) {
    const { index } = event.target.dataset;
    fetch('http://127.0.0.1:5000/api/patch/parameter', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ address: ['mod_matrix', 'remove'], value: parseInt(index) })
    }).then(getPatch);
  }
});

function selectPatch() {
  const selectedPatch = patchTypeSelect.value;
  fetch('http://127.0.0.1:5000/api/patch/select', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ patch_name: selectedPatch })
  }).then(() => {
    getPatch();
  });
}

openPortButton.addEventListener('click', openPort);
closePortButton.addEventListener('click', closePort);
patchTypeSelect.addEventListener('change', selectPatch);

getMidiPorts();
getPatch();
