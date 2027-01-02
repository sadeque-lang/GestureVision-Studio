"""Connect calibrated gesture matching to gating, routing and delay scheduling."""
from __future__ import annotations

from collections.abc import Iterable

from itsgiving.core.gating import GestureGate
from itsgiving.core.gestures import LandmarkTemplateClassifier
from itsgiving.core.models import GestureCandidate, GestureEvent, Handedness, HandObservation
from itsgiving.core.reactions import (
    ReactionBinding,
    ReactionRouter,
    ReactionScheduler,
    ScheduledReaction,
)


class GestureReactionEngine:
    """Turn stable hand observations into scheduled reaction events.

    Each tracked hand gets its own temporal gate. When multiple hands trigger
    simultaneously, the router applies explicit manual priority, then model
    confidence and gesture ID as deterministic tie-breakers.
    """

    def __init__(
        self,
        classifier: LandmarkTemplateClassifier,
        bindings: Iterable[ReactionBinding],
        scheduler: ReactionScheduler | None = None,
        required_frames: int = 4,
        minimum_confidence: float = 0.70,
        cooldown_ms: int = 700,
    ) -> None:
        if required_frames < 1:
            raise ValueError("required_frames must be at least 1")
        if not 0.0 <= minimum_confidence <= 1.0:
            raise ValueError("minimum_confidence must be between 0 and 1")
        if cooldown_ms < 0:
            raise ValueError("cooldown_ms cannot be negative")
        self.classifier = classifier
        self.router = ReactionRouter(bindings)
        self.scheduler = scheduler or ReactionScheduler()
        self.required_frames = required_frames
        self.minimum_confidence = minimum_confidence
        self.cooldown_ms = cooldown_ms
        self._gates: dict[str, GestureGate] = {}

    @staticmethod
    def _track_key(observation: HandObservation, index: int) -> str:
        if observation.track_id:
            return observation.track_id
        if observation.handedness is not Handedness.UNKNOWN:
            return f"hand:{observation.handedness.value}"
        return f"untracked:{index}"

    def process(self, observations: Iterable[HandObservation]) -> ScheduledReaction | None:
        """Consume one inference batch and schedule at most one reaction."""
        batch = tuple(observations)
        active_keys = {
            self._track_key(observation, index) for index, observation in enumerate(batch)
        }
        for key, gate in self._gates.items():
            if key not in active_keys:
                gate.reset()

        events: list[GestureEvent] = []
        for index, observation in enumerate(batch):
            key = self._track_key(observation, index)
            gate = self._gates.setdefault(
                key,
                GestureGate(
                    required_frames=self.required_frames,
                    minimum_confidence=self.minimum_confidence,
                    cooldown_ms=self.cooldown_ms,
                ),
            )
            event = gate.update(self.classifier.classify(observation))
            if event is not None:
                events.append(event)

        candidates = tuple(
            GestureCandidate(event.gesture_id, event.confidence, event.timestamp_ms, event.track_id)
            for event in events
        )
        resolved = self.router.resolve(candidates)
        if resolved is None:
            return None
        selected, binding = resolved
        event = next(
            item for item in events
            if item.gesture_id == selected.gesture_id and item.track_id == selected.track_id
        )
        return self.scheduler.schedule(event, binding)

    def pop_due(self, now_ms: int) -> tuple[ScheduledReaction, ...]:
        return self.scheduler.pop_due(now_ms)

    def reset(self) -> None:
        """Clear per-hand latches without deleting calibrated templates."""
        for gate in self._gates.values():
            gate.reset()
        self._gates.clear()
