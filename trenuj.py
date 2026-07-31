from ultralytics import YOLO
import logging
import os

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

if __name__ == '__main__':
    logging.info("Inicjalizacja bazowego modelu YOLOv8-Classification...")
    model = YOLO('yolov8n-cls.pt')

    katalog_zbioru = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'zbior')

    logging.info(f"Rozpoczynanie treningu na zbiorze danych: {katalog_zbioru}")
    logging.info("Zostanie użyta akceleracja GPU (CUDA), device=0.")
    logging.info("UWAGA: Trening może potrwać kilka/kilkanaście minut w zależności od liczby epok.")

    model.train(
        data=katalog_zbioru,
        epochs=50, 
        patience=15,
        imgsz=224,
        device=0, 
        project='modele_owocowe',
        name='klasyfikator_v2'
    )

    logging.info("Trening został zakończony!")
    logging.info("Najlepsze wagi modelu znajdziesz w folderze: modele_owocowe/klasyfikator_v1/weights/best.pt")
    logging.info("Podmień teraz ścieżkę w 'sorter.py' zmienną MODEL_PATH na tę właśnie ścieżkę!")
