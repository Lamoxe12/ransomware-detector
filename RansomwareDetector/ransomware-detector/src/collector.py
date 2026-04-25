"""
File behavior collector (core signal)
- simulate ransomware behavior via mass file modifications
"""
import time, json
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path

LOG_FILE = Path("data/raw/events.jsonl")

class FileEventHandler(FileSystemEventHandler):
    def on_modified(self, event):
        if not event.is_directory:
            LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
            with LOG_FILE.open("a") as f:
                f.write(json.dumps({
                    "event": "modified",
                    "path": event.src_path,
                    "ts": time.time()
                }) + "\n")

if __name__ == "__main__":
    path = "monitored"
    Path(path).mkdir(exist_ok=True)

    observer = Observer()
    observer.schedule(FileEventHandler(), path, recursive=True)
    observer.start()

    print("[*] Monitoring ./monitored for file changes")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
