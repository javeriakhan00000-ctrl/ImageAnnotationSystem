
from ultralytics import YOLO

# Load pretrained YOLO model
model = YOLO("yolo11n.pt")


def detect_objects(image_path):
    """
    Detect common objects in an image.
    """
    results = model(image_path)

    detections = []

    for result in results:
        for box in result.boxes:
            x1, y1, x2, y2 = box.xyxy[0].tolist()

            detections.append({
                "label": model.names[int(box.cls[0])],
                "confidence": float(box.conf[0]),
                "x": x1,
                "y": y1,
                "width": x2 - x1,
                "height": y2 - y1,
            })

    return detections
