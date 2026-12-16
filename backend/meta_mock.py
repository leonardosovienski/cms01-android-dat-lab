"""Simulated Meta adapter only. No real Meta SDK, camera or display access."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
from cms01.core import Core


@dataclass
class DisplayFrame:
    state: str = 'READY'
    status: str = ''
    answer: str = ''
    explanation: str = ''
    warning: str = ''
    operation_id: str = ''


class MetaMockAdapter:
    """Model of a non-voice control and display, independent of hardware."""

    def __init__(self, core: Core, session_id: str = 'meta_mock_1'):
        self.core = core
        self.session_id = session_id
        self.frame = DisplayFrame()
        self._in_capture = False

    def press_capture(self) -> DisplayFrame:
        """Start a simulated capture; a desktop file upload supplies the image."""
        self._in_capture = True
        self.frame = DisplayFrame(state='CAPTURING', status='AWAIT_IMAGE')
        return self.frame

    def submit_image(self, image: bytes, mime: str) -> DisplayFrame:
        if not self._in_capture:
            raise RuntimeError('CAPTURE_NOT_STARTED')
        self.frame = DisplayFrame(state='PROCESSING', status='PROCESSING')
        try:
            # SIMULATOR, not META: do not falsely label source as real hardware.
            result = self.core.analyze(self.session_id, image, mime, source='simulator')
            self.frame = DisplayFrame(
                state=result['state'], status=result['status'],
                answer=result['answer'], explanation=result['explanation'],
                warning=result['warning'], operation_id=result['operation_id'],
            )
        except Exception as exc:
            self.frame = DisplayFrame(state='ERROR', status=type(exc).__name__, warning=str(exc))
        finally:
            self._in_capture = False
        return self.frame

    def press_next(self) -> DisplayFrame:
        self._in_capture = False
        self.frame = DisplayFrame(state='READY', status='READY')
        return self.frame
