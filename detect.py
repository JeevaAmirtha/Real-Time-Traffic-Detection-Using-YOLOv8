from ultralytics import YOLO
import cv2

# Load YOLOv8 Model
model = YOLO("yolov8n.pt")


def process_video(input_path, output_path):

    cap = cv2.VideoCapture(input_path)

    if not cap.isOpened():
        raise Exception("Error opening video file.")

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)

    if fps == 0:
        fps = 30

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')

    out = cv2.VideoWriter(
        output_path,
        fourcc,
        fps,
        (width, height)
    )

    # Vehicle Counters
    car_count = 0
    bike_count = 0
    bus_count = 0
    truck_count = 0

    frame_number = 0

    print("YOLO Detection Started...")

    while True:

        ret, frame = cap.read()

        if not ret:
            break

        frame_number += 1

        print(f"Processing Frame : {frame_number}")

        # Process every 3rd frame for better speed
        if frame_number % 30 != 0:
            out.write(frame)
            continue

        # YOLO Prediction
        results = model(
            frame,
            verbose=False
        )

        annotated_frame = frame.copy()

        for result in results:

            annotated_frame = result.plot()

            for box in result.boxes:

                cls = int(box.cls[0])

                # Car
                if cls == 2:
                    car_count += 1

                # Motorcycle
                elif cls == 3:
                    bike_count += 1

                # Bus
                elif cls == 5:
                    bus_count += 1

                # Truck
                elif cls == 7:
                    truck_count += 1

        out.write(annotated_frame)

    cap.release()
    out.release()

    total_vehicles = (
        car_count +
        bike_count +
        bus_count +
        truck_count
    )

    # Traffic Density
    if total_vehicles < 50:
        density = "Low"

    elif total_vehicles < 150:
        density = "Medium"

    else:
        density = "High"

    print("YOLO Detection Completed...")

    return {
        "total": total_vehicles,
        "cars": car_count,
        "bikes": bike_count,
        "buses": bus_count,
        "trucks": truck_count,
        "density": density,
        "output_video": output_path
    }