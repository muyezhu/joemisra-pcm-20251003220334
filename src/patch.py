from __future__ import annotations

from typing import Optional

from src.modulation import ModulationMatrix


class Patch:
    """Base class for patches across different synthesiser engines."""

    def __init__(
        self,
        name: str,
        data,
        modulation_matrix: Optional[ModulationMatrix] = None,
    ) -> None:
        self.name = name
        self.data = data
        self.modulation_matrix = modulation_matrix or ModulationMatrix()

    def get_parameter(self, address):
        raise NotImplementedError

    def set_parameter(self, address, value):
        raise NotImplementedError

    def to_sysex(self):
        raise NotImplementedError

    @classmethod
    def from_sysex(cls, sysex_data):
        raise NotImplementedError
