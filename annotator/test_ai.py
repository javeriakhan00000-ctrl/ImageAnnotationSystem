
from annotator.ai_detector import detect_objects

image_path = r"C:\Users\Administrator\Documents\ImageAnnotationSystem\media\dataset_images\00077732f5b546d9968dae298c527186.jpg"

results = detect_objects(image_path)

print("\nDetected Objects:")

for item in results:
    print(item)
