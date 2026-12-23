from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import supervision as sv
from ultralytics import YOLO


def process_video(
    input_path: Path,
    output_path: Path,
    model_name: str = "yolo11n.pt",
    confidence: float = 0.35,
) -> None:
    """Run YOLO detection and supervision annotation on a video."""
    if not input_path.is_file():
        raise FileNotFoundError(f"Input video was not found: {input_path}")

    capture = cv2.VideoCapture(str(input_path))
    if not capture.isOpened():
        raise RuntimeError(f"Could not open input video: {input_path}")

    width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = capture.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        fps = 30.0

    output_path.parent.mkdir(parents=True, exist_ok=True)
    writer = cv2.VideoWriter(
        str(output_path),
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (width, height),
    )
    if not writer.isOpened():
        capture.release()
        raise RuntimeError(f"Could not create output video: {output_path}")

    model = YOLO(model_name)
    box_annotator = sv.BoxAnnotator()
    label_annotator = sv.LabelAnnotator()

    frame_number = 0
    try:
        while True:
            success, frame = capture.read()
            if not success:
                break

            result = model(frame, conf=confidence, verbose=False)[0]
            detections = sv.Detections.from_ultralytics(result)

            labels = [
                model.names[class_id]
                for class_id in detections.class_id
            ]
            annotated_frame = box_annotator.annotate(
                scene=frame.copy(),
                detections=detections,
            )
            annotated_frame = label_annotator.annotate(
                scene=annotated_frame,
                detections=detections,
                labels=labels,
            )
            writer.write(annotated_frame)

            frame_number += 1
            if frame_number % 100 == 0:
                print(f"Processed {frame_number} frames")
    finally:
        capture.release()
        writer.release()

    print(f"Saved annotated video to: {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run YOLO detection and supervision annotation on a video."
    )
    parser.add_argument("input", type=Path, help="Path to the input video")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Output path (default: <input>_annotated.mp4)",
    )
    parser.add_argument(
        "--model",
        default="yolo11n.pt",
        help="Ultralytics model name or path (default: yolo11n.pt)",
    )
    parser.add_argument(
        "--confidence",
        type=float,
        default=0.35,
        help="Minimum detection confidence (default: 0.35)",
    )
    args = parser.parse_args()

    output_path = args.output or args.input.with_name(
        f"{args.input.stem}_annotated.mp4"
    )
    process_video(args.input, output_path, args.model, args.confidence)


if __name__ == "__main__":
    main()