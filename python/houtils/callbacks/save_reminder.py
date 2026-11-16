import threading

import hdefereval
import hou
from houtils.utils.ui import corner_notify


class Save_Reminder:
    instance = None

    def __init__(
        self,
        interval: float = 20,
        max_loops: int = 3,
        min_interval: float = 0.05,
        decrease_interval: float = 5,
    ):
        for call_back in hou.hipFile.eventCallbacks():
            if (
                hasattr(call_back, "__self__")
                and type(call_back.__self__).__name__ == "Save_Reminder"
            ):
                hou.hipFile.removeEventCallback(call_back)

        if Save_Reminder.instance and Save_Reminder.instance.timer:
            Save_Reminder.instance.timer.cancel()

        Save_Reminder.instance = self

        self.max_loops = max_loops

        self.interval_sec = interval * 60
        self.original_interval = self.interval_sec
        self.min_interval = min_interval * 60
        self.decrease_interval = decrease_interval * 60
        self.loops = 0

        self.timer = None

        hou.hipFile.addEventCallback(self.on_file_event)
        self.start_timer()

    def start_timer(self):
        if self.timer:
            self.timer.cancel()

        self.timer = threading.Timer(
            self.interval_sec,
            lambda: hdefereval.executeDeferred(self.on_timeout),
        )
        self.timer.daemon = True
        self.timer.start()

    def on_timeout(self):
        self.loops += 1

        if self.loops >= self.max_loops:
            self.interval_sec = max(
                self.min_interval, self.interval_sec - self.decrease_interval
            )
        display = 15 if self.min_interval != self.interval_sec else 1
        corner_notify("BUTTONS_save", "Remember to Save!", display)
        self.start_timer()

    def on_file_event(self, event_type: hou.hipFileEventType, **kwargs):
        if event_type == hou.hipFileEventType.AfterSave:
            self.interval_sec = self.original_interval
            self.loops = 0
            self.start_timer()
