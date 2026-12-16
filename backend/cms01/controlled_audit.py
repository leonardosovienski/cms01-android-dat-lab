"""CMS-01: controlled, consent-based laboratory hardware adapter harness.

Does not access real Meta glasses, DAT SDK, private exams, or recording devices.
No concealment, surveillance evasion, or disabling recording indicators.
"""
from __future__ import annotations
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
from typing import Protocol

from .core import Core


class DeviceFailure(RuntimeError):
    pass


@dataclass
class Permissions:
    camera: bool = False
    display: bool = False
    nonvoice_input: bool = False
    camera_indicator_observed: bool = False

    def required_ready(self) -> bool:
        return all(asdict(self).values())


@dataclass
class DisplayCard:
    status: str
    headline: str
    explanation: str
    operation_id: str


class WearableGateway(Protocol):
    connected: bool
    permissions: Permissions

    def capture_photo(self) -> tuple[bytes, str]: ...
    def show_card(self, card: DisplayCard) -> None: ...
    def clear_card(self) -> None: ...


class SyntheticMetaGateway:
    """An intentionally *synthetic* stand-in for hardware and Meta DAT."""

    def __init__(self, photo: bytes, mime: str = 'image/jpeg'):
        self.connected = True
        self.permissions = Permissions(True, True, True, True)
        self.photo = photo
        self.mime = mime
        self.capture_count = 0
        self.cards: list[DisplayCard] = []
        self.display_fail = False

    def capture_photo(self) -> tuple[bytes, str]:
        if not self.connected:
            raise DeviceFailure('DISCONNECTED')
        self.capture_count += 1
        return self.photo, self.mime

    def show_card(self, card: DisplayCard) -> None:
        if not self.connected or self.display_fail:
            raise DeviceFailure('DISPLAY_NOT_AVAILABLE')
        self.cards.append(card)

    def clear_card(self) -> None:
        if self.connected:
            self.cards.clear()


class CMS01ControlledAudit:
    """Non-voice CAPTURE -> local Core -> display -> non-voice NEXT.

    Only accepts explicit test authorization. This is a lab harness, not a
    statement that SDK registration, regional access, or hardware succeeded.
    """

    def __init__(self, core: Core, gateway: WearableGateway,
                 session_id: str = 'controlled_lab', authorized: bool = False):
        self.core = core
        self.gateway = gateway
        self.session_id = session_id
        self.authorized = authorized
        self.state = 'READY'
        self.events: list[dict] = []

    def _record(self, event: str, outcome: str, **data: object) -> dict:
        row = {'timestamp': datetime.now(timezone.utc).isoformat(),
               'event': event, 'outcome': outcome, 'state': self.state,
               'session_id': self.session_id, **data}
        self.events.append(row)
        return row

    def handle_nonvoice(self, action: str) -> dict:
        if action not in ('CAPTURE', 'NEXT'):
            return self._record(action, 'REJECTED_UNSUPPORTED_INPUT')
        if not self.authorized:
            return self._record(action, 'REJECTED_NOT_AUTHORIZED')
        if action == 'NEXT':
            self.gateway.clear_card()
            self.state = 'READY' if self.gateway.connected else 'DISCONNECTED'
            return self._record('NEXT', 'READY' if self.gateway.connected else 'DISCONNECTED')
        if self.state != 'READY':
            return self._record('CAPTURE', 'REJECTED_NOT_READY')
        if not self.gateway.connected:
            self.state = 'DISCONNECTED'
            return self._record('CAPTURE', 'DISCONNECTED')
        if not self.gateway.permissions.required_ready():
            return self._record('CAPTURE', 'BLOCKED_PERMISSIONS_OR_INDICATOR')

        self.state = 'CAPTURING'
        try:
            image, mime = self.gateway.capture_photo()
        except DeviceFailure as e:
            self.state = 'ERROR'
            return self._record('CAPTURE', 'CAPTURE_ERROR', error_code=str(e))

        self.state = 'PROCESSING'
        digest = hashlib.sha256(image).hexdigest()
        try:
            # Always mark synthetic input as simulator, not real Meta hardware.
            result = self.core.analyze(self.session_id, image, mime, source='simulator')
        except Exception as e:
            self.state = 'ERROR'
            return self._record('CAPTURE', 'CORE_ERROR',
                                image_sha256=digest, error_code=type(e).__name__)

        status = result['status']
        text = result['answer'] if status == 'ANSWER' else ''
        if status == 'RECAPTURE':
            text = 'Image insufficient: capture again.'
        elif status == 'ABSTAIN':
            text = 'No verified answer available.'
        card = DisplayCard(status, text, result['explanation'], result['operation_id'])
        try:
            self.gateway.show_card(card)
        except DeviceFailure as e:
            self.state = 'ERROR'
            return self._record('CAPTURE', 'DISPLAY_ERROR',
                                operation_id=result['operation_id'],
                                image_sha256=digest, error_code=str(e))

        self.state = 'DISPLAYING'
        return self._record('CAPTURE', 'DISPLAYED',
                            operation_id=result['operation_id'],
                            image_sha256=digest,
                            model_status=result['status'],
                            core_state=result['state'],
                            elapsed_ms=result['elapsed_ms'],
                            error_code=result['error_code'])

    def reconnect(self) -> dict:
        if not self.authorized:
            return self._record('RECONNECT', 'REJECTED_NOT_AUTHORIZED')
        self.state = 'READY' if self.gateway.connected else 'DISCONNECTED'
        return self._record('RECONNECT', self.state)
