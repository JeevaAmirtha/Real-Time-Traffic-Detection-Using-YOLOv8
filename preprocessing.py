import cv2
import os


def preprocess_video(input_video, output_video, frame_size=(640, 640)):
    """
    Video Preprocessing
    1. Read Video
    2. Resize Frames
    3. Convert BGR -> RGB -> BGR
    4. Gaussian Blur (Noise Reduction)
    5. Brightness & Contrast Enhancement
    6. Save Preprocessed Video
    """

    cap = cv2.VideoCapture(input_video)

    if not cap.isOpened():
        raise Exception("Unable to open video.")

    fps = cap.get(cv2.CAP_PROP_FPS)

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')

    out = cv2.VideoWriter(
        output_video,
        fourcc,
        fps,
        frame_size
    )

    while True:

        ret, frame = cap.read()

        if not ret:
            break

        # Resize
        frame = cv2.resize(frame, frame_size)

        # BGR → RGB
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Noise Reduction
        frame = cv2.GaussianBlur(frame, (3, 3), 0)

        # Brightness & Contrast
        frame = cv2.convertScaleAbs(
            frame,
            alpha=1.2,
            beta=20
        )

        # RGB → BGR
        frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

        out.write(frame)

    cap.release()
    out.release()

    print("Video preprocessing completed.")
    print("Output Path :", output_video)

    return output_video