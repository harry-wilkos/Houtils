import hou
from houtils.utils.ui import corner_notify

try:
    from PySide6.QtCore import QTimer
except ImportError:
    from PySide2.QtCore import QTimer


class Save_Reminder:
    def __init__(self, interval: int = 20, max_loops: int = 3, min_interval: int = 5, decrease_interval: int = 5):
        self.max_loops = max_loops
        self.interval_ms = interval * 60000
        self.original_interval = self.interval_ms
        self.min_interval = min_interval * 60000
        self.decrease_interval = decrease_interval * 60000
        self.loops = 0

        self.timer = QTimer()
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(  # pyright: ignore[reportAttributeAccessIssue]
            self.on_timeout
        )

        hou.hipFile.addEventCallback(self.on_file_event)
        hou.ui.addEventLoopCallback(self.start_timer_callback)

    def on_timeout(self):
        self.loops += 1
        if self.loops >= self.max_loops:
            self.interval_ms = max(self.min_interval, self.interval_ms - self.decrease_interval)
        corner_notify("BUTTONS_save", "Remember to Save!", 5)
        self.timer.start(self.interval_ms)

    def on_file_event(self, event_type: hou.hipFileEventType, **kwargs):
        if event_type == hou.hipFileEventType.AfterSave:
            self.interval_ms = self.original_interval
            self.loops = 0
            self.timer.start(self.interval_ms)

    def start_timer_callback(self):
        self.timer.start(self.interval_ms)
        hou.ui.removeEventLoopCallback(self.start_timer_callback)
