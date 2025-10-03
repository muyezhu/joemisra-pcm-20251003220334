# Modulation Matrix System

## Overview

The modulation matrix system is inspired by the Nord Modular G2 and provides flexible routing between modulation sources and destinations. This allows for complex sound design by modulating multiple parameters simultaneously.

## Architecture

### Core Components

1. **ModulationMatrix** - The main container that manages all modulation routings
2. **ModulationSlot** - Individual routing connections between sources and destinations
3. **MacroControl** - High-level controls that can modulate multiple parameters
4. **ModulationSource** - Available modulation sources (LFOs, envelopes, MIDI controls, etc.)
5. **ModulationDestination** - Parameters that can be modulated

### Data Flow

```
Modulation Sources → ModulationMatrix → Parameter Modulation
     ↑                                          ↓
  MIDI/UI Input                        Applied to Synth Parameters
```

## Features

### Modulation Sources
- **MIDI Controls**: Velocity, Aftertouch, Pitch Bend, Mod Wheel
- **LFOs**: LFO1-4
- **Envelopes**: ENV1-4
- **Macros**: MACRO1-8 (assignable performance controls)
- **Other**: Random, Key Tracking, Note Number

### Modulation Destinations
- **Oscillators**: Pitch, Shape, Level (OSC1-4)
- **Filters**: Cutoff, Resonance (Filter1-2)
- **Amplifier**: Level, Pan
- **LFOs**: Rate, Depth
- **Effects**: Parameters 1-2

### Modulation Modes
- **Bipolar**: -1 to +1 (default)
- **Unipolar**: 0 to +1
- **Inverted**: Inverts the modulation signal

## Implementation Details

### Parameter Mapping

The XV-5080 patch class maps hardware parameter addresses to modulation destinations:

```python
PARAMETER_MODULATION_MAP = {
    0x00001000: ModulationDestination.OSC1_PITCH,      # Tone 1 Coarse Tune
    0x00002000: ModulationDestination.FILTER1_CUTOFF,  # TVF Cutoff
    # ... etc
}
```

### Modulation Calculation

1. Source values are updated (range: -1.0 to +1.0)
2. Each slot applies its modulation based on:
   - Source value
   - Amount setting
   - Mode (bipolar/unipolar/inverted)
   - Optional curve function
3. Modulations are accumulated per destination
4. Final values are scaled to parameter ranges

### Macro System

Macros provide high-level control over multiple parameters:

```python
# Macro 1 controls filter cutoff and resonance
matrix.add_modulation(
    source=ModulationSource.MACRO1,
    destination=ModulationDestination.FILTER1_CUTOFF,
    amount=-0.4
)
matrix.add_modulation(
    source=ModulationSource.MACRO1,
    destination=ModulationDestination.FILTER1_RESONANCE,
    amount=0.8
)
```

## Frontend UI

The Electron frontend provides:
- **Macro Controls**: 8 sliders for quick parameter adjustment
- **Modulation Matrix**: Visual routing editor
- **Parameter Display**: Shows base and modulated values

## API Endpoints

- `GET /api/patch` - Get current patch with modulation matrix
- `PUT /api/patch` - Update entire patch including modulations
- `POST /api/patch/modulation/source/<name>` - Update modulation source
- `POST /api/patch/modulation/macro/<index>` - Update macro value

## Usage Example

```python
# Create patch and add modulation
patch = XV5080Patch("My Patch", {})
matrix = patch.modulation_matrix

# Add LFO to pitch modulation
matrix.add_modulation(
    source=ModulationSource.LFO1,
    destination=ModulationDestination.OSC1_PITCH,
    amount=0.1,  # Subtle vibrato
    mode=ModulationMode.BIPOLAR
)

# Update LFO value
matrix.update_source(ModulationSource.LFO1, 0.5)
matrix.calculate_modulations()

# Get modulated parameter value
modulated_pitch = patch.get_modulated_parameter(0x00001000)
```

## Future Enhancements

1. **Custom Curves**: Non-linear modulation curves (exponential, logarithmic, S-curve)
2. **Modulation Targets**: User-definable parameter destinations
3. **Matrix Presets**: Save/load modulation configurations
4. **Visual Feedback**: Real-time modulation visualization
5. **MIDI Learn**: Assign MIDI controls to modulation sources