import os
import numpy as np

# Dataset directories, relative to this script's location
_BASE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Animal-detection-yolov8-4")
dataset_dirs = [os.path.join(_BASE_DIR, split, "labels") for split in ("train", "valid", "test")]

def polygon_to_bbox(polygon):
    """Convert segmentation polygon to bounding box in YOLO format (x_center, y_center, width, height)."""
    x_coords = polygon[0::2]  # Extract x values
    y_coords = polygon[1::2]  # Extract y values

    x_min, x_max = min(x_coords), max(x_coords)
    y_min, y_max = min(y_coords), max(y_coords)

    width = x_max - x_min
    height = y_max - y_min

    x_center = x_min + width / 2
    y_center = y_min + height / 2

    return x_center, y_center, width, height

def process_label_file(label_path):
    """Convert segmentation label file to bounding box format."""
    with open(label_path, "r") as file:
        lines = file.readlines()

    new_lines = []
    for line in lines:
        values = list(map(float, line.strip().split()))

        class_id = int(values[0])  # First value is the class ID
        polygon = values[1:]  # Remaining values are polygon points

        if len(polygon) % 2 != 0:
            print(f"Skipping invalid label in {label_path}: {polygon}")
            continue

        # Convert polygon to bounding box
        x_center, y_center, width, height = polygon_to_bbox(polygon)

        # Save in YOLO bounding box format
        new_line = f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n"
        new_lines.append(new_line)

    # Overwrite file with corrected labels
    with open(label_path, "w") as file:
        file.writelines(new_lines)

def convert_dataset_labels():
    """Iterate through dataset folders and convert labels."""
    for dataset_dir in dataset_dirs:
        if not os.path.exists(dataset_dir):
            print(f"Directory not found: {dataset_dir}")
            continue

        for label_file in os.listdir(dataset_dir):
            if label_file.endswith(".txt"):
                label_path = os.path.join(dataset_dir, label_file)
                process_label_file(label_path)

# Run the conversion
convert_dataset_labels()
print("✅ Segmentation labels successfully converted to bounding box format!")
