"""
Object Detection Service using YOLOv8
Handles detection for images, videos, and live camera feeds
"""

import cv2
import numpy as np
from pathlib import Path
import base64

# Lazy import to avoid PyTorch DLL errors at startup
_YOLO = None


def _get_yolo():
    """Lazy load YOLO to defer PyTorch import"""
    global _YOLO
    if _YOLO is None:
        try:
            from ultralytics import YOLO

            _YOLO = YOLO
        except Exception as e:
            raise ImportError(
                f"Failed to import YOLO. This is likely due to PyTorch DLL issues on Windows. "
                f"Please install Visual C++ Redistributables from https://aka.ms/vs/17/release/vc_redist.x64.exe "
                f"or use Python 3.11. Error: {str(e)}"
            )
    return _YOLO


class ObjectDetectionService:
    # Room-related objects from COCO dataset
    ROOM_OBJECTS = {
        "person",
        "bicycle",
        "car",
        "motorcycle",
        "airplane",
        "bus",
        "train",
        "truck",
        "boat",
        "traffic light",
        "fire hydrant",
        "stop sign",
        "parking meter",
        "bench",
        "bird",
        "cat",
        "dog",
        "horse",
        "sheep",
        "cow",
        "elephant",
        "bear",
        "zebra",
        "giraffe",
        "backpack",
        "umbrella",
        "handbag",
        "tie",
        "suitcase",
        "frisbee",
        "skis",
        "snowboard",
        "sports ball",
        "kite",
        "baseball bat",
        "baseball glove",
        "skateboard",
        "surfboard",
        "tennis racket",
        "bottle",
        "wine glass",
        "cup",
        "fork",
        "knife",
        "spoon",
        "bowl",
        "banana",
        "apple",
        "sandwich",
        "orange",
        "broccoli",
        "carrot",
        "hot dog",
        "pizza",
        "donut",
        "cake",
        "chair",
        "couch",
        "potted plant",
        "bed",
        "dining table",
        "toilet",
        "tv",
        "laptop",
        "mouse",
        "remote",
        "keyboard",
        "cell phone",
        "microwave",
        "oven",
        "toaster",
        "sink",
        "refrigerator",
        "book",
        "clock",
        "vase",
        "scissors",
        "teddy bear",
        "hair drier",
        "toothbrush",
    }

    def __init__(self):
        """Initialize the YOLO model (lazy loaded)"""
        YOLO = _get_yolo()
        self.model = YOLO("yolov8n.pt")  # Using nano model for speed

    def detect_objects(self, image_path, confidence_threshold=0.3):
        """
        Detect objects in an image

        Args:
            image_path: Path to the image file
            confidence_threshold: Minimum confidence score for detection

        Returns:
            dict: Contains detected objects, annotated image, and metadata
        """
        # Read image
        image = cv2.imread(str(image_path))
        if image is None:
            raise ValueError("Could not read image")

        # Run detection
        results = self.model(image, conf=confidence_threshold)

        # Process results
        detections = []
        annotated_image = image.copy()

        for result in results:
            boxes = result.boxes
            for box in boxes:
                # Get box coordinates
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                confidence = float(box.conf[0])
                class_id = int(box.cls[0])
                class_name = self.model.names[class_id]

                # Filter for room objects
                if class_name in self.ROOM_OBJECTS:
                    detections.append(
                        {
                            "class": class_name,
                            "confidence": round(confidence * 100, 2),
                            "bbox": [x1, y1, x2, y2],
                        }
                    )

                    # Draw bounding box
                    color = self._get_color(class_id)
                    cv2.rectangle(annotated_image, (x1, y1), (x2, y2), color, 2)

                    # Draw label
                    label = f"{class_name} {confidence:.2f}"
                    label_size, _ = cv2.getTextSize(
                        label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2
                    )
                    cv2.rectangle(
                        annotated_image,
                        (x1, y1 - label_size[1] - 10),
                        (x1 + label_size[0], y1),
                        color,
                        -1,
                    )
                    cv2.putText(
                        annotated_image,
                        label,
                        (x1, y1 - 5),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5,
                        (255, 255, 255),
                        2,
                    )

        return {
            "detections": detections,
            "annotated_image": annotated_image,
            "total_objects": len(detections),
        }

    def detect_in_video(self, video_path, confidence_threshold=0.3, output_path=None):
        """
        Detect objects in a video

        Args:
            video_path: Path to the video file
            confidence_threshold: Minimum confidence score
            output_path: Path to save annotated video

        Returns:
            dict: Video metadata and detection summary
        """
        cap = cv2.VideoCapture(str(video_path))

        if not cap.isOpened():
            raise ValueError("Could not open video")

        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        # Setup video writer if output path provided
        out = None
        if output_path:
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            out = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))

        all_detections = []
        frame_count = 0

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            # Process every 5th frame for efficiency
            if frame_count % 5 == 0:
                results = self.model(frame, conf=confidence_threshold)

                for result in results:
                    boxes = result.boxes
                    for box in boxes:
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        confidence = float(box.conf[0])
                        class_id = int(box.cls[0])
                        class_name = self.model.names[class_id]

                        if class_name in self.ROOM_OBJECTS:
                            all_detections.append(class_name)

                            # Draw on frame
                            color = self._get_color(class_id)
                            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                            label = f"{class_name} {confidence:.2f}"
                            cv2.putText(
                                frame,
                                label,
                                (x1, y1 - 5),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                0.5,
                                color,
                                2,
                            )

            if out:
                out.write(frame)

            frame_count += 1

        cap.release()
        if out:
            out.release()

        # Get unique objects and their counts
        unique_objects = {}
        for obj in all_detections:
            unique_objects[obj] = unique_objects.get(obj, 0) + 1

        return {
            "total_frames": total_frames,
            "processed_frames": frame_count,
            "unique_objects": unique_objects,
            "output_path": output_path,
        }

    def detect_from_frame(self, frame_data, confidence_threshold=0.3):
        """
        Detect objects in a single frame (for live camera)

        Args:
            frame_data: Base64 encoded image data or numpy array
            confidence_threshold: Minimum confidence score

        Returns:
            dict: Detections and annotated frame
        """
        # Decode base64 if needed
        if isinstance(frame_data, str):
            # Remove data URL prefix if present
            if "base64," in frame_data:
                frame_data = frame_data.split("base64,")[1]

            img_bytes = base64.b64decode(frame_data)
            nparr = np.frombuffer(img_bytes, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        else:
            frame = frame_data

        if frame is None:
            raise ValueError("Could not decode frame")

        # Run detection
        results = self.model(frame, conf=confidence_threshold)

        detections = []
        annotated_frame = frame.copy()

        for result in results:
            boxes = result.boxes
            for box in boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                confidence = float(box.conf[0])
                class_id = int(box.cls[0])
                class_name = self.model.names[class_id]

                if class_name in self.ROOM_OBJECTS:
                    detections.append(
                        {
                            "class": class_name,
                            "confidence": round(confidence * 100, 2),
                            "bbox": [x1, y1, x2, y2],
                        }
                    )

                    color = self._get_color(class_id)
                    cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
                    label = f"{class_name} {confidence:.2f}"
                    cv2.putText(
                        annotated_frame,
                        label,
                        (x1, y1 - 5),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5,
                        color,
                        2,
                    )

        # Encode annotated frame to base64
        _, buffer = cv2.imencode(".jpg", annotated_frame)
        img_base64 = base64.b64encode(buffer).decode("utf-8")

        return {
            "detections": detections,
            "annotated_frame": f"data:image/jpeg;base64,{img_base64}",
            "total_objects": len(detections),
        }

    def _get_color(self, class_id):
        """Generate consistent color for each class"""
        np.random.seed(class_id)
        return tuple(map(int, np.random.randint(50, 255, 3)))


# Singleton instance
_detection_service = None


def get_detection_service():
    """Get or create detection service instance"""
    global _detection_service
    if _detection_service is None:
        _detection_service = ObjectDetectionService()
    return _detection_service
