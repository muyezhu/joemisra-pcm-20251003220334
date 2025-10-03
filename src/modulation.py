"""Core data structures for the modulation matrix and macro system.

The Nord Modular G2 exposes modulation routings as a combination of sources
feeding destinations through per-route modifiers (amount, polarity, curves,
etc.).  The goal for the smart patch editor is to model that concept in a way
that is expressive enough for advanced routing while still being easy to
serialize inside :class:`Patch` objects.  The classes in this module provide
that abstraction.

The matrix is composed of slots.  Each slot defines a single routing from a
modulation source (an LFO, envelope, macro knob, MIDI controller, ... ) to a
destination parameter.  A slot can optionally apply a transform before the
signal reaches the destination.  The transform mirrors the Nord concept of
modifiers like scaling, offsets, and polarity changes.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional


@dataclass
class ModulationTransform:
    """Describes how a modulation signal is altered before reaching a target.

    Attributes
    ----------
    curve:
        The response curve.  ``"linear"`` corresponds to a straight scaling,
        while other values (``"log"``, ``"exp"``, ``"s-curve"``, etc.) can be
        introduced later without changing the representation.
    amount:
        A multiplier applied to the source value.  A value of ``1.0`` keeps the
        original range, negative values invert the signal.
    offset:
        Adds a static bias before the value is sent to the destination.  This is
        useful for recreating the Nord "offset" modifier.
    bipolar:
        Indicates whether the slot expects a bipolar (``True``) or unipolar
        (``False``) destination.  This flag allows the UI to present the correct
        range to the user and makes serialisation explicit.
    """

    curve: str = "linear"
    amount: float = 1.0
    offset: float = 0.0
    bipolar: bool = True

    def to_dict(self) -> Dict[str, Any]:
        """Serialise the transform into a JSON friendly dictionary."""

        return {
            "curve": self.curve,
            "amount": self.amount,
            "offset": self.offset,
            "bipolar": self.bipolar,
        }

    @classmethod
    def from_dict(cls, payload: Optional[Dict[str, Any]]) -> "ModulationTransform":
        """Create a transform from a dictionary representation."""

        if not payload:
            return cls()
        return cls(
            curve=payload.get("curve", "linear"),
            amount=float(payload.get("amount", 1.0)),
            offset=float(payload.get("offset", 0.0)),
            bipolar=bool(payload.get("bipolar", True)),
        )


@dataclass
class ModulationSlot:
    """Single modulation routing entry.

    Attributes
    ----------
    source:
        Identifier for the modulation source.  The identifier is kept as a
        string so hardware-specific implementations can choose the format that
        makes the most sense (e.g. ``"LFO1"``, ``"ENV-3"``, ``"MIDI-CC:74"``).
    destination:
        Identifier for the parameter being controlled.  Similar to ``source``,
        this is intentionally flexible so it can reference a SysEx address, a
        parameter path, or any other representation required by the patch
        format.
    amount:
        An additional scaling factor applied after ``transform``.  This mirrors
        the per-route amount control in the Nord editor.
    transform:
        Optional :class:`ModulationTransform` applied before ``amount``.
    enabled:
        Allows slots to be toggled without destroying their configuration.
    notes:
        Arbitrary annotations.  These are handy for macro descriptions and UI
        tooltips.
    """

    source: str
    destination: str
    amount: float = 1.0
    transform: ModulationTransform = field(default_factory=ModulationTransform)
    enabled: bool = True
    notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """Serialise the slot to a dictionary for persistence."""

        return {
            "source": self.source,
            "destination": self.destination,
            "amount": self.amount,
            "transform": self.transform.to_dict(),
            "enabled": self.enabled,
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, payload: Dict[str, Any]) -> "ModulationSlot":
        """Instantiate a slot from a dictionary representation."""

        return cls(
            source=payload["source"],
            destination=payload["destination"],
            amount=float(payload.get("amount", 1.0)),
            transform=ModulationTransform.from_dict(payload.get("transform")),
            enabled=bool(payload.get("enabled", True)),
            notes=payload.get("notes", ""),
        )


@dataclass
class ModulationMatrix:
    """Collection of modulation slots with optional metadata.

    The matrix is intentionally kept lightweight—primarily a container for
    :class:`ModulationSlot` instances—so that individual synthesiser
    implementations can extend it or wrap it with convenience APIs.
    """

    slots: List[ModulationSlot] = field(default_factory=list)
    max_slots: Optional[int] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def add_slot(self, slot: ModulationSlot) -> None:
        """Append a slot to the matrix, enforcing ``max_slots`` when set."""

        if self.max_slots is not None and len(self.slots) >= self.max_slots:
            raise ValueError("Maximum number of modulation slots reached")
        self.slots.append(slot)

    def remove_slot(self, slot: ModulationSlot) -> None:
        """Remove a slot from the matrix if it exists."""

        if slot in self.slots:
            self.slots.remove(slot)

    def iter_enabled(self) -> Iterable[ModulationSlot]:
        """Yield only the slots that are currently enabled."""

        return (slot for slot in self.slots if slot.enabled)

    def to_dict(self) -> Dict[str, Any]:
        """Serialise the matrix to a dictionary."""

        return {
            "slots": [slot.to_dict() for slot in self.slots],
            "max_slots": self.max_slots,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, payload: Optional[Dict[str, Any]]) -> "ModulationMatrix":
        """Create a matrix from a dictionary."""

        if not payload:
            return cls()

        slots_payload = payload.get("slots", [])
        slots = [ModulationSlot.from_dict(slot) for slot in slots_payload]
        return cls(
            slots=slots,
            max_slots=payload.get("max_slots"),
            metadata=payload.get("metadata", {}),
        )
