import subprocess
import sys
from watchdog.observers import Observer # type: ignore
from watchdog.events import FileSystemEventHandler # type: ignore

class ChangeHandler(FileSystemEventHandler):
    def on_any_event(self, event):
        if event.src_path.endswith('.py'):
            print("Detected change. Restarting...")
            subprocess.call([sys.executable, "-m", "tai_backend.server"])


def start():
    print("Server started at...")
    observer = Observer()
    observer.schedule(ChangeHandler(), path='.', recursive=True)
    observer.start()

    try:
        subprocess.call([sys.executable, "-m", "tai_backend.server"])
    except KeyboardInterrupt:
        observer.stop()
    observer.join() 
    
if __name__ == "__main__":
    start()
