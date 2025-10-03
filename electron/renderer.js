// API Configuration
const API_BASE = 'http://127.0.0.1:5000/api';

// DOM Elements
const midiPortsSelect = document.getElementById('midi-ports');
const openPortButton = document.getElementById('open-port');
const closePortButton = document.getElementById('close-port');
const patchDataPre = document.getElementById('patch-data');
const patchTypeSelect = document.getElementById('patch-type');
const patchNameInput = document.getElementById('patch-name');
const macroControlsDiv = document.getElementById('macro-controls');
const modulationMatrixDiv = document.getElementById('modulation-matrix');
const parametersDiv = document.getElementById('parameters');
const addModulationButton = document.getElementById('add-modulation');
const clearModulationsButton = document.getElementById('clear-modulations');

// State
let currentPatch = null;
let modulationSlots = [];
let macroControls = [];

// Modulation sources and destinations for dropdowns
const MODULATION_SOURCES = [
  'VELOCITY', 'AFTERTOUCH', 'PITCH_BEND', 'MOD_WHEEL',
  'LFO1', 'LFO2', 'LFO3', 'LFO4',
  'ENV1', 'ENV2', 'ENV3', 'ENV4',
  'MACRO1', 'MACRO2', 'MACRO3', 'MACRO4', 'MACRO5', 'MACRO6', 'MACRO7', 'MACRO8',
  'RANDOM', 'KEY_TRACKING', 'NOTE_NUMBER'
];

const MODULATION_DESTINATIONS = [
  'OSC1_PITCH', 'OSC2_PITCH', 'OSC3_PITCH', 'OSC4_PITCH',
  'OSC1_SHAPE', 'OSC2_SHAPE', 'OSC3_SHAPE', 'OSC4_SHAPE',
  'OSC1_LEVEL', 'OSC2_LEVEL', 'OSC3_LEVEL', 'OSC4_LEVEL',
  'FILTER1_CUTOFF', 'FILTER1_RESONANCE', 'FILTER2_CUTOFF', 'FILTER2_RESONANCE',
  'AMP_LEVEL', 'AMP_PAN',
  'LFO1_RATE', 'LFO1_DEPTH', 'LFO2_RATE', 'LFO2_DEPTH',
  'FX1_PARAM1', 'FX1_PARAM2', 'FX2_PARAM1', 'FX2_PARAM2'
];

const MODULATION_MODES = ['BIPOLAR', 'UNIPOLAR', 'INVERTED'];

// MIDI Functions
async function getMidiPorts() {
  try {
    const response = await fetch(`${API_BASE}/midi/ports`);
    const ports = await response.json();
    
    midiPortsSelect.innerHTML = '';
    ports.forEach(port => {
      const option = document.createElement('option');
      option.value = port;
      option.textContent = port;
      midiPortsSelect.appendChild(option);
    });
  } catch (error) {
    console.error('Error fetching MIDI ports:', error);
  }
}

async function openPort() {
  const selectedPort = midiPortsSelect.value;
  try {
    await fetch(`${API_BASE}/midi/ports/open`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ port_name: selectedPort })
    });
  } catch (error) {
    console.error('Error opening port:', error);
  }
}

async function closePort() {
  try {
    await fetch(`${API_BASE}/midi/ports/close`, { method: 'POST' });
  } catch (error) {
    console.error('Error closing port:', error);
  }
}

// Patch Functions
async function getPatch() {
  try {
    const response = await fetch(`${API_BASE}/patch`);
    currentPatch = await response.json();
    updateUI();
    patchDataPre.textContent = JSON.stringify(currentPatch, null, 2);
  } catch (error) {
    console.error('Error fetching patch:', error);
  }
}

async function selectPatch() {
  const selectedPatch = patchTypeSelect.value;
  try {
    await fetch(`${API_BASE}/patch/select`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ patch_name: selectedPatch })
    });
    await getPatch();
  } catch (error) {
    console.error('Error selecting patch:', error);
  }
}

async function updatePatch() {
  try {
    await fetch(`${API_BASE}/patch`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(currentPatch)
    });
  } catch (error) {
    console.error('Error updating patch:', error);
  }
}

// UI Creation Functions
function createMacroControls() {
  macroControlsDiv.innerHTML = '';
  
  for (let i = 0; i < 8; i++) {
    const macroDiv = document.createElement('div');
    macroDiv.className = 'macro-control';
    
    const macro = currentPatch?.modulation_matrix?.macros?.[i] || {
      name: `Macro ${i + 1}`,
      value: 0,
      min_value: -1,
      max_value: 1
    };
    
    macroDiv.innerHTML = `
      <h3>${macro.name}</h3>
      <input type="range" class="macro-slider" 
             id="macro-${i}" 
             min="-100" max="100" 
             value="${macro.value * 100}"
             data-index="${i}">
      <div class="macro-value" id="macro-value-${i}">${(macro.value * 100).toFixed(0)}%</div>
    `;
    
    macroControlsDiv.appendChild(macroDiv);
    
    // Add event listener
    const slider = macroDiv.querySelector('.macro-slider');
    slider.addEventListener('input', handleMacroChange);
  }
}

function createModulationSlot(slot, index) {
  const slotDiv = document.createElement('div');
  slotDiv.className = `mod-slot ${!slot.enabled ? 'disabled' : ''}`;
  slotDiv.dataset.index = index;
  
  slotDiv.innerHTML = `
    <div class="mod-slot-index">${index + 1}</div>
    <select class="mod-source" data-index="${index}">
      ${MODULATION_SOURCES.map(src => 
        `<option value="${src}" ${slot.source === src ? 'selected' : ''}>${src}</option>`
      ).join('')}
    </select>
    <span>→</span>
    <select class="mod-destination" data-index="${index}">
      ${MODULATION_DESTINATIONS.map(dest => 
        `<option value="${dest}" ${slot.destination === dest ? 'selected' : ''}>${dest}</option>`
      ).join('')}
    </select>
    <input type="range" class="mod-amount" 
           data-index="${index}"
           min="-100" max="100" 
           value="${slot.amount * 100}">
    <select class="mod-mode" data-index="${index}">
      ${MODULATION_MODES.map(mode => 
        `<option value="${mode}" ${slot.mode === mode ? 'selected' : ''}>${mode}</option>`
      ).join('')}
    </select>
    <input type="checkbox" class="mod-enabled" 
           data-index="${index}"
           ${slot.enabled ? 'checked' : ''}>
    <button class="mod-delete" data-index="${index}">×</button>
  `;
  
  // Add event listeners
  slotDiv.querySelector('.mod-source').addEventListener('change', handleModulationChange);
  slotDiv.querySelector('.mod-destination').addEventListener('change', handleModulationChange);
  slotDiv.querySelector('.mod-amount').addEventListener('input', handleModulationChange);
  slotDiv.querySelector('.mod-mode').addEventListener('change', handleModulationChange);
  slotDiv.querySelector('.mod-enabled').addEventListener('change', handleModulationChange);
  slotDiv.querySelector('.mod-delete').addEventListener('click', handleDeleteModulation);
  
  return slotDiv;
}

function updateModulationMatrix() {
  modulationMatrixDiv.innerHTML = '';
  
  const slots = currentPatch?.modulation_matrix?.slots || [];
  slots.forEach((slot, index) => {
    modulationMatrixDiv.appendChild(createModulationSlot(slot, index));
  });
}

function createParameterControls() {
  parametersDiv.innerHTML = '';
  
  // Example parameters - in real implementation, these would come from the patch
  const parameters = [
    { name: 'OSC1 Pitch', address: 0x00001000, value: 64, min: -64, max: 63 },
    { name: 'OSC1 Level', address: 0x00001010, value: 100, min: 0, max: 127 },
    { name: 'Filter Cutoff', address: 0x00002000, value: 64, min: 0, max: 127 },
    { name: 'Filter Resonance', address: 0x00002001, value: 0, min: 0, max: 127 },
    { name: 'Amp Level', address: 0x00003000, value: 100, min: 0, max: 127 },
    { name: 'Pan', address: 0x00003001, value: 0, min: -64, max: 63 }
  ];
  
  parameters.forEach(param => {
    const paramDiv = document.createElement('div');
    paramDiv.className = 'parameter';
    
    const value = currentPatch?.data?.[param.address] || param.value;
    
    paramDiv.innerHTML = `
      <label>${param.name}</label>
      <input type="range" class="param-slider"
             data-address="${param.address}"
             min="${param.min}" max="${param.max}"
             value="${value}">
      <div class="parameter-value">${value}</div>
    `;
    
    parametersDiv.appendChild(paramDiv);
    
    // Add event listener
    const slider = paramDiv.querySelector('.param-slider');
    slider.addEventListener('input', handleParameterChange);
  });
}

// Event Handlers
function handleMacroChange(event) {
  const index = parseInt(event.target.dataset.index);
  const value = parseInt(event.target.value) / 100;
  
  if (!currentPatch.modulation_matrix) {
    currentPatch.modulation_matrix = { macros: [], slots: [] };
  }
  
  if (!currentPatch.modulation_matrix.macros[index]) {
    currentPatch.modulation_matrix.macros[index] = {
      name: `Macro ${index + 1}`,
      value: 0,
      min_value: -1,
      max_value: 1
    };
  }
  
  currentPatch.modulation_matrix.macros[index].value = value;
  document.getElementById(`macro-value-${index}`).textContent = `${(value * 100).toFixed(0)}%`;
  
  updatePatch();
}

function handleModulationChange(event) {
  const index = parseInt(event.target.dataset.index);
  const slots = currentPatch.modulation_matrix.slots;
  
  if (!slots[index]) return;
  
  if (event.target.classList.contains('mod-source')) {
    slots[index].source = event.target.value;
  } else if (event.target.classList.contains('mod-destination')) {
    slots[index].destination = event.target.value;
  } else if (event.target.classList.contains('mod-amount')) {
    slots[index].amount = parseInt(event.target.value) / 100;
  } else if (event.target.classList.contains('mod-mode')) {
    slots[index].mode = event.target.value;
  } else if (event.target.classList.contains('mod-enabled')) {
    slots[index].enabled = event.target.checked;
    event.target.closest('.mod-slot').classList.toggle('disabled', !event.target.checked);
  }
  
  updatePatch();
}

function handleDeleteModulation(event) {
  const index = parseInt(event.target.dataset.index);
  currentPatch.modulation_matrix.slots.splice(index, 1);
  updateModulationMatrix();
  updatePatch();
}

function handleAddModulation() {
  if (!currentPatch.modulation_matrix) {
    currentPatch.modulation_matrix = { macros: [], slots: [] };
  }
  
  const newSlot = {
    source: 'LFO1',
    destination: 'FILTER1_CUTOFF',
    amount: 0.5,
    mode: 'BIPOLAR',
    enabled: true
  };
  
  currentPatch.modulation_matrix.slots.push(newSlot);
  updateModulationMatrix();
  updatePatch();
}

function handleClearModulations() {
  if (confirm('Clear all modulation routings?')) {
    currentPatch.modulation_matrix.slots = [];
    updateModulationMatrix();
    updatePatch();
  }
}

function handleParameterChange(event) {
  const address = parseInt(event.target.dataset.address);
  const value = parseInt(event.target.value);
  
  if (!currentPatch.data) {
    currentPatch.data = {};
  }
  
  currentPatch.data[address] = value;
  event.target.nextElementSibling.textContent = value;
  
  updatePatch();
}

// UI Update
function updateUI() {
  if (currentPatch) {
    patchNameInput.value = currentPatch.name || '';
    createMacroControls();
    updateModulationMatrix();
    createParameterControls();
  }
}

// Event Listeners
openPortButton.addEventListener('click', openPort);
closePortButton.addEventListener('click', closePort);
patchTypeSelect.addEventListener('change', selectPatch);
patchNameInput.addEventListener('change', (e) => {
  if (currentPatch) {
    currentPatch.name = e.target.value;
    updatePatch();
  }
});
addModulationButton.addEventListener('click', handleAddModulation);
clearModulationsButton.addEventListener('click', handleClearModulations);

// Initialize
getMidiPorts();
getPatch();