from src.modulation import ModulationMatrix, ModulationDestination
from typing import Union, Dict


class Patch:
    def __init__(self, name, data):
        self.name = name
        self.data = data
        self.modulation_matrix = ModulationMatrix()
        
        # Mapping from parameter addresses to modulation destinations
        self.parameter_to_destination: Dict[int, Union[ModulationDestination, int]] = {}

    def get_parameter(self, address):
        """Get parameter value with modulation applied"""
        raise NotImplementedError

    def set_parameter(self, address, value):
        """Set parameter base value (before modulation)"""
        raise NotImplementedError
    
    def get_modulated_parameter(self, address):
        """Get parameter value with modulation applied"""
        base_value = self.get_parameter(address)
        
        # Check if this parameter has a modulation destination
        destination = self.parameter_to_destination.get(address)
        if destination:
            # Get modulation amount
            mod_amount = self.modulation_matrix.get_modulation_for_destination(destination)
            
            # Apply modulation (assuming normalized parameter range)
            # This should be adjusted based on actual parameter ranges
            return base_value + mod_amount
        
        return base_value

    def to_sysex(self):
        raise NotImplementedError

    @classmethod
    def from_sysex(cls, sysex_data):
        raise NotImplementedError
    
    def to_dict(self):
        """Convert patch to dictionary including modulation matrix"""
        return {
            'name': self.name,
            'data': self.data,
            'modulation_matrix': self.modulation_matrix.to_dict()
        }
    
    @classmethod
    def from_dict(cls, data_dict):
        """Create patch from dictionary including modulation matrix"""
        patch = cls(data_dict['name'], data_dict['data'])
        if 'modulation_matrix' in data_dict:
            patch.modulation_matrix = ModulationMatrix.from_dict(data_dict['modulation_matrix'])
        return patch
