from flask import Flask, jsonify, request
from flask_cors import CORS
from src.midi import MidiController
from src.patch import Patch
from src.jv1080 import JV1080Patch
from src.xv5080 import XV5080Patch
from src.modulation import ModulationSource

app = Flask(__name__)
CORS(app)  # Enable CORS for Electron frontend
midi_controller = MidiController()
patches = {
    'JV-1080': JV1080Patch("Default JV-1080 Patch", {}),
    'XV-5080': XV5080Patch("Default XV-5080 Patch", {})
}
current_patch_name = 'XV-5080'

def get_current_patch():
    return patches[current_patch_name]

@app.route('/api/midi/ports', methods=['GET'])
def get_midi_ports():
    return jsonify(midi_controller.available_ports)

@app.route('/api/midi/ports/open', methods=['POST'])
def open_midi_port():
    port_name = request.json.get('port_name')
    try:
        midi_controller.open_port(port_name)
        return jsonify({'status': 'success'})
    except ValueError as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/api/midi/ports/close', methods=['POST'])
def close_midi_port():
    midi_controller.close_port()
    return jsonify({'status': 'success'})

@app.route('/api/patch', methods=['GET'])
def get_patch():
    patch = get_current_patch()
    return jsonify(patch.to_dict())

@app.route('/api/patch', methods=['PUT'])
def update_patch():
    """Update the entire patch from the frontend"""
    patch_data = request.json
    patch = get_current_patch()
    
    # Update patch name
    if 'name' in patch_data:
        patch.name = patch_data['name']
    
    # Update patch data
    if 'data' in patch_data:
        patch.data = patch_data['data']
    
    # Update modulation matrix
    if 'modulation_matrix' in patch_data:
        from src.modulation import ModulationMatrix
        patch.modulation_matrix = ModulationMatrix.from_dict(patch_data['modulation_matrix'])
    
    return jsonify({'status': 'success'})

@app.route('/api/patch/parameter', methods=['POST'])
def set_parameter():
    address = request.json.get('address')
    value = request.json.get('value')
    get_current_patch().set_parameter(address, value)
    return jsonify({'status': 'success'})

@app.route('/api/patch/parameter/<int:address>', methods=['GET'])
def get_parameter(address):
    """Get parameter value with and without modulation"""
    patch = get_current_patch()
    base_value = patch.get_parameter(address)
    modulated_value = patch.get_modulated_parameter(address)
    
    return jsonify({
        'base_value': base_value,
        'modulated_value': modulated_value,
        'modulation_amount': modulated_value - base_value
    })

@app.route('/api/patch/select', methods=['POST'])
def select_patch():
    global current_patch_name
    patch_name = request.json.get('patch_name')
    if patch_name in patches:
        current_patch_name = patch_name
        return jsonify({'status': 'success'})
    else:
        return jsonify({'status': 'error', 'message': 'Patch not found'}), 404

@app.route('/api/patch/modulation/source/<source_name>', methods=['POST'])
def update_modulation_source(source_name):
    """Update a modulation source value (for testing)"""
    value = request.json.get('value', 0.0)
    patch = get_current_patch()
    
    try:
        source = ModulationSource[source_name]
        patch.modulation_matrix.update_source(source, value)
        patch.modulation_matrix.calculate_modulations()
        return jsonify({'status': 'success'})
    except KeyError:
        return jsonify({'status': 'error', 'message': 'Invalid source'}), 400

@app.route('/api/patch/modulation/macro/<int:index>', methods=['POST'])
def update_macro(index):
    """Update a macro control value"""
    value = request.json.get('value', 0.0)
    patch = get_current_patch()
    
    if 0 <= index < len(patch.modulation_matrix.macros):
        patch.modulation_matrix.update_macro(index, value)
        patch.modulation_matrix.calculate_modulations()
        return jsonify({'status': 'success'})
    else:
        return jsonify({'status': 'error', 'message': 'Invalid macro index'}), 400

if __name__ == '__main__':
    app.run(debug=True)
