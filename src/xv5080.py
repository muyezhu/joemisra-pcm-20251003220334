from src.jv1080 import JV1080Patch
from src.modulation import ModulationDestination
from typing import Dict, Tuple


class XV5080Patch(JV1080Patch):
    # XV-5080 Parameter address mapping to modulation destinations
    PARAMETER_MODULATION_MAP = {
        # Oscillator/Tone parameters (example addresses - adjust based on actual XV-5080 spec)
        0x00001000: ModulationDestination.OSC1_PITCH,      # Tone 1 Coarse Tune
        0x00001001: ModulationDestination.OSC1_PITCH,      # Tone 1 Fine Tune
        0x00001010: ModulationDestination.OSC1_LEVEL,      # Tone 1 Level
        0x00001011: ModulationDestination.OSC1_SHAPE,      # Tone 1 Wave Shape
        
        0x00001100: ModulationDestination.OSC2_PITCH,      # Tone 2 Coarse Tune
        0x00001101: ModulationDestination.OSC2_PITCH,      # Tone 2 Fine Tune
        0x00001110: ModulationDestination.OSC2_LEVEL,      # Tone 2 Level
        0x00001111: ModulationDestination.OSC2_SHAPE,      # Tone 2 Wave Shape
        
        0x00001200: ModulationDestination.OSC3_PITCH,      # Tone 3 Coarse Tune
        0x00001201: ModulationDestination.OSC3_PITCH,      # Tone 3 Fine Tune
        0x00001210: ModulationDestination.OSC3_LEVEL,      # Tone 3 Level
        0x00001211: ModulationDestination.OSC3_SHAPE,      # Tone 3 Wave Shape
        
        0x00001300: ModulationDestination.OSC4_PITCH,      # Tone 4 Coarse Tune
        0x00001301: ModulationDestination.OSC4_PITCH,      # Tone 4 Fine Tune
        0x00001310: ModulationDestination.OSC4_LEVEL,      # Tone 4 Level
        0x00001311: ModulationDestination.OSC4_SHAPE,      # Tone 4 Wave Shape
        
        # Filter parameters
        0x00002000: ModulationDestination.FILTER1_CUTOFF,   # TVF Cutoff Frequency
        0x00002001: ModulationDestination.FILTER1_RESONANCE,# TVF Resonance
        
        # Amplifier parameters
        0x00003000: ModulationDestination.AMP_LEVEL,        # TVA Level
        0x00003001: ModulationDestination.AMP_PAN,          # Pan
        
        # LFO parameters
        0x00004000: ModulationDestination.LFO1_RATE,        # LFO1 Rate
        0x00004001: ModulationDestination.LFO1_DEPTH,       # LFO1 Depth
        0x00004100: ModulationDestination.LFO2_RATE,        # LFO2 Rate
        0x00004101: ModulationDestination.LFO2_DEPTH,       # LFO2 Depth
        
        # Effects parameters
        0x00005000: ModulationDestination.FX1_PARAM1,       # MFX Parameter 1
        0x00005001: ModulationDestination.FX1_PARAM2,       # MFX Parameter 2
        0x00005100: ModulationDestination.FX2_PARAM1,       # Reverb Parameter 1
        0x00005101: ModulationDestination.FX2_PARAM2,       # Reverb Parameter 2
    }
    
    # Parameter ranges for proper scaling
    PARAMETER_RANGES: Dict[int, Tuple[int, int]] = {
        # Pitch parameters: -64 to +63 (semitones)
        0x00001000: (-64, 63), 0x00001100: (-64, 63), 0x00001200: (-64, 63), 0x00001300: (-64, 63),
        # Fine tune: -50 to +50 (cents)
        0x00001001: (-50, 50), 0x00001101: (-50, 50), 0x00001201: (-50, 50), 0x00001301: (-50, 50),
        # Level parameters: 0 to 127
        0x00001010: (0, 127), 0x00001110: (0, 127), 0x00001210: (0, 127), 0x00001310: (0, 127),
        # Filter cutoff: 0 to 127
        0x00002000: (0, 127),
        # Filter resonance: 0 to 127
        0x00002001: (0, 127),
        # Amp level: 0 to 127
        0x00003000: (0, 127),
        # Pan: -64 to +63 (L64 to R63)
        0x00003001: (-64, 63),
        # Default range for unknown parameters
        'default': (0, 127)
    }
    
    def __init__(self, name, data):
        super().__init__(name, data)
        # Initialize parameter to destination mapping
        self.parameter_to_destination = self.PARAMETER_MODULATION_MAP.copy()
    
    def get_parameter(self, address):
        """Get parameter base value (without modulation)"""
        return self.data.get(address, 0)

    def set_parameter(self, address, value):
        """Set parameter base value (before modulation)"""
        self.data[address] = value
    
    def get_modulated_parameter(self, address):
        """Get parameter value with modulation applied"""
        base_value = self.get_parameter(address)
        
        # Check if this parameter has a modulation destination
        destination = self.parameter_to_destination.get(address)
        if destination:
            # Get modulation amount (-1.0 to 1.0)
            mod_amount = self.modulation_matrix.get_modulation_for_destination(destination)
            
            # Get parameter range
            param_range = self.PARAMETER_RANGES.get(address, self.PARAMETER_RANGES['default'])
            min_val, max_val = param_range
            
            # Calculate modulation in parameter units
            range_size = max_val - min_val
            mod_value = mod_amount * (range_size / 2)  # Scale modulation to half the range
            
            # Apply modulation and clip to valid range
            modulated_value = base_value + mod_value
            modulated_value = max(min_val, min(max_val, modulated_value))
            
            return int(modulated_value)
        
        return base_value
    
    def register_custom_destination(self, address: int, destination_id: int):
        """Register a custom modulation destination for a parameter address"""
        self.parameter_to_destination[address] = destination_id

    def to_sysex(self):
        # Placeholder implementation
        header = [0xF0, 0x41, 0x10, 0x00, 0x00, 0x08, 0x12]
        data = []
        for address, value in self.data.items():
            data.extend(self._address_to_bytes(address))
            data.extend(self._value_to_bytes(value))
        checksum = self._calculate_checksum(data)
        footer = [checksum, 0xF7]
        return header + data + footer

    def _address_to_bytes(self, address):
        return [
            (address >> 21) & 0x7F,
            (address >> 14) & 0x7F,
            (address >> 7) & 0x7F,
            address & 0x7F,
        ]

    def _value_to_bytes(self, value):
        return [value]

    def _calculate_checksum(self, data):
        checksum = 0
        for byte in data:
            checksum += byte
        return 128 - (checksum % 128)
