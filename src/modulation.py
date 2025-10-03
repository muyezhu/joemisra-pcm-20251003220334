"""
Modulation Matrix and Macro System
Inspired by Nord Modular G2's flexible modulation routing
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Union, Callable
from enum import Enum, auto
import numpy as np


class ModulationSource(Enum):
    """Available modulation sources"""
    # Standard MIDI sources
    VELOCITY = auto()
    AFTERTOUCH = auto()
    PITCH_BEND = auto()
    MOD_WHEEL = auto()
    
    # LFOs
    LFO1 = auto()
    LFO2 = auto()
    LFO3 = auto()
    LFO4 = auto()
    
    # Envelopes
    ENV1 = auto()
    ENV2 = auto()
    ENV3 = auto()
    ENV4 = auto()
    
    # Performance controls
    MACRO1 = auto()
    MACRO2 = auto()
    MACRO3 = auto()
    MACRO4 = auto()
    MACRO5 = auto()
    MACRO6 = auto()
    MACRO7 = auto()
    MACRO8 = auto()
    
    # Additional sources
    RANDOM = auto()
    KEY_TRACKING = auto()
    NOTE_NUMBER = auto()
    
    # User-defined sources (for extensibility)
    USER1 = auto()
    USER2 = auto()
    USER3 = auto()
    USER4 = auto()


class ModulationDestination(Enum):
    """Available modulation destinations"""
    # Oscillator parameters
    OSC1_PITCH = auto()
    OSC2_PITCH = auto()
    OSC3_PITCH = auto()
    OSC4_PITCH = auto()
    OSC1_SHAPE = auto()
    OSC2_SHAPE = auto()
    OSC3_SHAPE = auto()
    OSC4_SHAPE = auto()
    OSC1_LEVEL = auto()
    OSC2_LEVEL = auto()
    OSC3_LEVEL = auto()
    OSC4_LEVEL = auto()
    
    # Filter parameters
    FILTER1_CUTOFF = auto()
    FILTER1_RESONANCE = auto()
    FILTER2_CUTOFF = auto()
    FILTER2_RESONANCE = auto()
    
    # Amplitude
    AMP_LEVEL = auto()
    AMP_PAN = auto()
    
    # LFO parameters (for LFO modulation)
    LFO1_RATE = auto()
    LFO1_DEPTH = auto()
    LFO2_RATE = auto()
    LFO2_DEPTH = auto()
    
    # Effects
    FX1_PARAM1 = auto()
    FX1_PARAM2 = auto()
    FX2_PARAM1 = auto()
    FX2_PARAM2 = auto()
    
    # Custom destinations (for extensibility)
    CUSTOM_START = 1000  # Starting value for custom destinations


class ModulationMode(Enum):
    """Modulation modes"""
    UNIPOLAR = auto()      # 0 to +1
    BIPOLAR = auto()       # -1 to +1
    INVERTED = auto()      # +1 to 0 or +1 to -1


@dataclass
class ModulationSlot:
    """A single modulation routing slot"""
    source: ModulationSource
    destination: Union[ModulationDestination, int]  # int for custom destinations
    amount: float = 0.0  # -1.0 to 1.0
    mode: ModulationMode = ModulationMode.BIPOLAR
    enabled: bool = True
    curve: Optional[Callable[[float], float]] = None  # Custom curve function
    
    def apply_modulation(self, source_value: float) -> float:
        """Apply modulation based on source value and slot settings"""
        if not self.enabled:
            return 0.0
            
        # Apply mode
        if self.mode == ModulationMode.UNIPOLAR:
            value = max(0.0, source_value)
        elif self.mode == ModulationMode.INVERTED:
            value = -source_value
        else:  # BIPOLAR
            value = source_value
            
        # Apply curve if defined
        if self.curve:
            value = self.curve(value)
            
        # Apply amount
        return value * self.amount


@dataclass
class MacroControl:
    """A macro control that can modulate multiple parameters"""
    name: str
    value: float = 0.0  # -1.0 to 1.0
    default_value: float = 0.0
    min_value: float = -1.0
    max_value: float = 1.0
    curve: Optional[Callable[[float], float]] = None
    targets: List[Dict[str, Union[int, float]]] = field(default_factory=list)
    # Each target is: {'destination': destination_id, 'amount': float, 'mode': ModulationMode}


@dataclass
class ModulationMatrix:
    """The main modulation matrix"""
    slots: List[ModulationSlot] = field(default_factory=list)
    max_slots: int = 32  # Maximum number of modulation slots
    
    # Source values cache
    source_values: Dict[ModulationSource, float] = field(default_factory=dict)
    
    # Destination modulation accumulator
    destination_modulations: Dict[Union[ModulationDestination, int], float] = field(default_factory=dict)
    
    # Macro controls
    macros: List[MacroControl] = field(default_factory=lambda: [
        MacroControl(f"Macro {i+1}") for i in range(8)
    ])
    
    def add_modulation(self, source: ModulationSource, 
                      destination: Union[ModulationDestination, int],
                      amount: float = 1.0,
                      mode: ModulationMode = ModulationMode.BIPOLAR) -> Optional[ModulationSlot]:
        """Add a new modulation routing"""
        if len(self.slots) >= self.max_slots:
            return None
            
        slot = ModulationSlot(source, destination, amount, mode)
        self.slots.append(slot)
        return slot
    
    def remove_modulation(self, slot: ModulationSlot) -> bool:
        """Remove a modulation routing"""
        if slot in self.slots:
            self.slots.remove(slot)
            return True
        return False
    
    def update_source(self, source: ModulationSource, value: float) -> None:
        """Update a modulation source value"""
        self.source_values[source] = np.clip(value, -1.0, 1.0)
    
    def update_macro(self, macro_index: int, value: float) -> None:
        """Update a macro control value"""
        if 0 <= macro_index < len(self.macros):
            macro = self.macros[macro_index]
            macro.value = np.clip(value, macro.min_value, macro.max_value)
            # Update the corresponding modulation source
            macro_source = getattr(ModulationSource, f"MACRO{macro_index + 1}")
            self.update_source(macro_source, macro.value)
    
    def calculate_modulations(self) -> Dict[Union[ModulationDestination, int], float]:
        """Calculate all modulation amounts for all destinations"""
        # Reset accumulator
        self.destination_modulations.clear()
        
        # Process each active slot
        for slot in self.slots:
            if not slot.enabled:
                continue
                
            # Get source value
            source_value = self.source_values.get(slot.source, 0.0)
            
            # Calculate modulation amount
            mod_amount = slot.apply_modulation(source_value)
            
            # Accumulate to destination
            if slot.destination in self.destination_modulations:
                self.destination_modulations[slot.destination] += mod_amount
            else:
                self.destination_modulations[slot.destination] = mod_amount
        
        # Clip all modulation values to reasonable range
        for dest in self.destination_modulations:
            self.destination_modulations[dest] = np.clip(
                self.destination_modulations[dest], -1.0, 1.0
            )
        
        return self.destination_modulations
    
    def get_modulation_for_destination(self, destination: Union[ModulationDestination, int]) -> float:
        """Get the current modulation amount for a specific destination"""
        return self.destination_modulations.get(destination, 0.0)
    
    def clear_all(self) -> None:
        """Clear all modulation routings"""
        self.slots.clear()
        self.source_values.clear()
        self.destination_modulations.clear()
    
    def to_dict(self) -> Dict:
        """Convert modulation matrix to dictionary for serialization"""
        return {
            'slots': [
                {
                    'source': slot.source.name,
                    'destination': slot.destination.name if isinstance(slot.destination, ModulationDestination) else slot.destination,
                    'amount': slot.amount,
                    'mode': slot.mode.name,
                    'enabled': slot.enabled
                }
                for slot in self.slots
            ],
            'macros': [
                {
                    'name': macro.name,
                    'value': macro.value,
                    'default_value': macro.default_value,
                    'min_value': macro.min_value,
                    'max_value': macro.max_value,
                    'targets': macro.targets
                }
                for macro in self.macros
            ]
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'ModulationMatrix':
        """Create modulation matrix from dictionary"""
        matrix = cls()
        
        # Load slots
        for slot_data in data.get('slots', []):
            source = ModulationSource[slot_data['source']]
            
            # Handle destination (could be enum or int)
            dest_value = slot_data['destination']
            if isinstance(dest_value, str):
                destination = ModulationDestination[dest_value]
            else:
                destination = dest_value
                
            mode = ModulationMode[slot_data['mode']]
            
            slot = ModulationSlot(
                source=source,
                destination=destination,
                amount=slot_data['amount'],
                mode=mode,
                enabled=slot_data.get('enabled', True)
            )
            matrix.slots.append(slot)
        
        # Load macros
        macro_data_list = data.get('macros', [])
        for i, macro_data in enumerate(macro_data_list):
            if i < len(matrix.macros):
                macro = matrix.macros[i]
                macro.name = macro_data['name']
                macro.value = macro_data['value']
                macro.default_value = macro_data.get('default_value', 0.0)
                macro.min_value = macro_data.get('min_value', -1.0)
                macro.max_value = macro_data.get('max_value', 1.0)
                macro.targets = macro_data.get('targets', [])
        
        return matrix


# Preset curve functions
def linear_curve(x: float) -> float:
    """Linear curve (no change)"""
    return x


def exponential_curve(x: float) -> float:
    """Exponential curve"""
    return np.sign(x) * (np.exp(abs(x)) - 1) / (np.e - 1)


def logarithmic_curve(x: float) -> float:
    """Logarithmic curve"""
    return np.sign(x) * np.log1p(abs(x)) / np.log(2)


def sigmoid_curve(x: float) -> float:
    """S-shaped curve"""
    return np.tanh(x * 2) / np.tanh(2)


# Curve presets
CURVE_PRESETS = {
    'linear': linear_curve,
    'exponential': exponential_curve,
    'logarithmic': logarithmic_curve,
    'sigmoid': sigmoid_curve
}