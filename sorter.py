"""
Core vision sorting logic using YOLO classification.
"""
import os
import time
import shutil
import logging
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from ultralytics import YOLO

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).parent.resolve()
INBOX_DIR = BASE_DIR / "_INBOX_"
FRESH_DIR = BASE_DIR / "OWOCE_SWIEZE"
ROTTEN_DIR = BASE_DIR / "OWOCE_ZGNITE"

CONFIDENCE_THRESHOLD = 0.75

def get_latest_model_path() -> str:
    runs_dir = BASE_DIR / "runs" / "classify"
    if not runs_dir.exists():
        return "yolov8n-cls.pt"
    
    model_files = list(runs_dir.rglob("best.pt"))
    if not model_files:
        return "yolov8n-cls.pt"
        
    latest_model = max(model_files, key=lambda p: p.stat().st_mtime)
    return str(latest_model)


class FruitSortingHandler(FileSystemEventHandler):
    def __init__(self, system_ref):
        super().__init__()
        self.system = system_ref

    def on_created(self, event):
        if event.is_directory:
            return
            
        filepath = Path(event.src_path)
        if filepath.suffix.lower() not in ('.png', '.jpg', '.jpeg'):
            return

        retries = 10
        while retries > 0:
            try:
                with open(filepath, 'a'):
                    break
            except IOError:
                time.sleep(0.2)
                retries -= 1
                
        if retries > 0:
            self.system.process_file(filepath)


class SortingSystem:
    def __init__(self, result_callback=None):
        for d in [INBOX_DIR, FRESH_DIR, ROTTEN_DIR]:
            d.mkdir(exist_ok=True)
            
        self.result_callback = result_callback
        self.observer = None
        self.model = None

    def start(self):
        if self.observer and self.observer.is_alive():
            return

        model_path = get_latest_model_path()
        self.model = YOLO(model_path)
        
        handler = FruitSortingHandler(self)
        self.observer = Observer()
        self.observer.schedule(handler, str(INBOX_DIR), recursive=False)
        self.observer.start()

    def stop(self):
        if self.observer and self.observer.is_alive():
            self.observer.stop()
            self.observer.join()
            self.observer = None
            
    def process_file(self, filepath: Path, is_manual_upload=False):
        if not self.model:
            return
            
        try:
            results = self.model.predict(source=str(filepath), device=0, verbose=False)
            filename = filepath.name
            
            status = "NIEZNANY"
            is_rotten = False
            
            for result in results:
                if result.probs is not None:
                    top1_idx = result.probs.top1
                    confidence = float(result.probs.top1conf)
                    class_name = result.names[top1_idx].lower()
                    
                    if class_name.startswith('rotten'):
                        if confidence >= CONFIDENCE_THRESHOLD:
                            is_rotten = True
                            status = "ZEPSUTY"
                        else:
                            status = "ŚWIEŻY (Niska pewność)"
                    else:
                        status = "ŚWIEŻY"

            if not is_manual_upload:
                destination = ROTTEN_DIR / filename if is_rotten else FRESH_DIR / filename
                shutil.move(str(filepath), str(destination))
            
            if self.result_callback:
                self.result_callback(status, is_rotten, str(filepath))
                
        except Exception as e:
            logger.error(f"Błąd analizy: {e}")

    def is_running(self):
        return self.observer is not None and self.observer.is_alive()
