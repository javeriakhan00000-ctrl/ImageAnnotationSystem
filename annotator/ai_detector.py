
_model = None


def detect_objects(image_path):
    global _model

    try:
        from ultralytics import YOLO
    except ImportError as exc:
        raise RuntimeError(
            "AI detection is not configured on this server yet."
        ) from exc

    if _model is None:
        _model = YOLO("yolo11n.pt")

    results = _model(image_path)

    detections = []

    for result in results:
        for box in result.boxes:
            x1, y1, x2, y2 = box.xyxy[0].tolist()

            detections.append({
                "label": _model.names[int(box.cls[0])],
                "confidence": float(box.conf[0]),
                "x": x1,
                "y": y1,
                "width": x2 - x1,
                "height": y2 - y1,
            })

    return detections
