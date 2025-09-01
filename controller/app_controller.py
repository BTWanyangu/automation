import threading
from actions.bsky_actions import BlueSkyActions


class AppController:
    def __init__(self, gui):
        self.gui = gui
        self.bot = None
        self.running = False
        self.paused = False

    def start(self, urls, limit):
        if self.running:
            self.gui.log("Already running...")
            return

        self.running = True
        self.gui.log("Starting bot...")
        self.bot = BlueSkyActions(self.gui, urls, limit)

        thread = threading.Thread(target=self.bot.run, daemon=True)
        thread.start()

    def pause(self):
        if not self.running:
            return
        self.paused = not self.paused
        state = "paused" if self.paused else "resumed"
        self.gui.log(f"Bot {state}")
        self.bot.toggle_pause(self.paused)

    def stop(self):
        if not self.running:
            return
        self.running = False
        self.gui.log("Stopping bot...")
        self.bot.stop()

