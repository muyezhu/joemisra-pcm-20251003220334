#!/usr/bin/env python3
"""
Modulation Matrix Demo
Demonstrates how to use the modulation matrix with XV-5080 patches
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.xv5080 import XV5080Patch
from src.modulation import ModulationSource, ModulationDestination, ModulationMode


def main():
    # Create a new XV-5080 patch
    patch = XV5080Patch("Modulation Demo", {})
    
    # Set some base parameter values
    patch.set_parameter(0x00001000, 64)  # OSC1 Pitch: middle value
    patch.set_parameter(0x00002000, 64)  # Filter Cutoff: middle value
    patch.set_parameter(0x00003000, 100) # Amp Level: fairly loud
    
    print("Initial parameter values:")
    print(f"OSC1 Pitch: {patch.get_parameter(0x00001000)}")
    print(f"Filter Cutoff: {patch.get_parameter(0x00002000)}")
    print(f"Amp Level: {patch.get_parameter(0x00003000)}")
    print()
    
    # Add some modulation routings
    matrix = patch.modulation_matrix
    
    # LFO1 -> OSC1 Pitch (vibrato)
    matrix.add_modulation(
        source=ModulationSource.LFO1,
        destination=ModulationDestination.OSC1_PITCH,
        amount=0.1,  # Subtle vibrato
        mode=ModulationMode.BIPOLAR
    )
    
    # Velocity -> Filter Cutoff
    matrix.add_modulation(
        source=ModulationSource.VELOCITY,
        destination=ModulationDestination.FILTER1_CUTOFF,
        amount=0.5,
        mode=ModulationMode.UNIPOLAR
    )
    
    # Mod Wheel -> Filter Cutoff
    matrix.add_modulation(
        source=ModulationSource.MOD_WHEEL,
        destination=ModulationDestination.FILTER1_CUTOFF,
        amount=0.8,
        mode=ModulationMode.UNIPOLAR
    )
    
    # Macro 1 -> Multiple destinations
    matrix.add_modulation(
        source=ModulationSource.MACRO1,
        destination=ModulationDestination.FILTER1_CUTOFF,
        amount=-0.3,
        mode=ModulationMode.BIPOLAR
    )
    matrix.add_modulation(
        source=ModulationSource.MACRO1,
        destination=ModulationDestination.FILTER1_RESONANCE,
        amount=0.6,
        mode=ModulationMode.UNIPOLAR
    )
    
    print("Modulation routings added:")
    for i, slot in enumerate(matrix.slots):
        print(f"{i+1}. {slot.source.name} -> {slot.destination.name} "
              f"(amount: {slot.amount}, mode: {slot.mode.name})")
    print()
    
    # Simulate some modulation sources
    print("Simulating modulation sources...")
    
    # Set LFO1 to oscillate
    matrix.update_source(ModulationSource.LFO1, 0.5)  # LFO at mid position
    
    # Set velocity
    matrix.update_source(ModulationSource.VELOCITY, 0.8)  # High velocity
    
    # Set mod wheel
    matrix.update_source(ModulationSource.MOD_WHEEL, 0.3)  # Mod wheel at 30%
    
    # Set macro 1
    matrix.update_macro(0, -0.5)  # Macro 1 at -50%
    
    # Calculate all modulations
    matrix.calculate_modulations()
    
    print("\nParameter values with modulation:")
    print(f"OSC1 Pitch: {patch.get_parameter(0x00001000)} -> "
          f"{patch.get_modulated_parameter(0x00001000)}")
    print(f"Filter Cutoff: {patch.get_parameter(0x00002000)} -> "
          f"{patch.get_modulated_parameter(0x00002000)}")
    print(f"Amp Level: {patch.get_parameter(0x00003000)} -> "
          f"{patch.get_modulated_parameter(0x00003000)}")
    
    # Show modulation amounts
    print("\nModulation amounts per destination:")
    for dest, amount in matrix.destination_modulations.items():
        print(f"{dest.name}: {amount:.3f}")
    
    # Test serialization
    print("\nTesting serialization...")
    patch_dict = patch.to_dict()
    print(f"Patch name: {patch_dict['name']}")
    print(f"Number of modulation slots: {len(patch_dict['modulation_matrix']['slots'])}")
    print(f"Number of macros: {len(patch_dict['modulation_matrix']['macros'])}")
    
    # Test deserialization
    restored_patch = XV5080Patch.from_dict(patch_dict)
    print(f"\nRestored patch name: {restored_patch.name}")
    print(f"Restored modulation slots: {len(restored_patch.modulation_matrix.slots)}")


if __name__ == "__main__":
    main()