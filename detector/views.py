"""
Django views for object detection
"""

from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from .detection_service import get_detection_service
import os
import base64
import json


def index(request):
    """Render the main page"""
    return render(request, "detector/index.html")


@csrf_exempt
def detect_image(request):
    """Handle image upload and detection"""
    if request.method != "POST":
        return JsonResponse({"error": "POST request required"}, status=400)

    if "image" not in request.FILES:
        return JsonResponse({"error": "No image provided"}, status=400)

    try:
        # Save uploaded image
        image_file = request.FILES["image"]
        file_path = default_storage.save(
            f"uploads/{image_file.name}", ContentFile(image_file.read())
        )
        full_path = default_storage.path(file_path)

        # Get detection service and process image
        service = get_detection_service()
        result = service.detect_objects(full_path, confidence_threshold=0.3)

        # Encode annotated image to base64
        import cv2

        _, buffer = cv2.imencode(".jpg", result["annotated_image"])
        img_base64 = base64.b64encode(buffer).decode("utf-8")

        # Clean up uploaded file
        default_storage.delete(file_path)

        return JsonResponse(
            {
                "success": True,
                "detections": result["detections"],
                "total_objects": result["total_objects"],
                "annotated_image": f"data:image/jpeg;base64,{img_base64}",
            }
        )

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


@csrf_exempt
def detect_video(request):
    """Handle video upload and detection"""
    if request.method != "POST":
        return JsonResponse({"error": "POST request required"}, status=400)

    if "video" not in request.FILES:
        return JsonResponse({"error": "No video provided"}, status=400)

    try:
        # Save uploaded video
        video_file = request.FILES["video"]
        file_path = default_storage.save(
            f"uploads/{video_file.name}", ContentFile(video_file.read())
        )
        full_path = default_storage.path(file_path)

        # Output path for annotated video
        output_filename = f"annotated_{video_file.name}"
        output_path = default_storage.path(f"uploads/{output_filename}")

        # Get detection service and process video
        service = get_detection_service()
        result = service.detect_in_video(
            full_path, confidence_threshold=0.3, output_path=output_path
        )

        # Generate URL for annotated video
        video_url = default_storage.url(f"uploads/{output_filename}")

        # Clean up original uploaded file
        default_storage.delete(file_path)

        return JsonResponse(
            {
                "success": True,
                "unique_objects": result["unique_objects"],
                "total_frames": result["total_frames"],
                "processed_frames": result["processed_frames"],
                "video_url": video_url,
            }
        )

    except Exception as e:
        # Clean up on error
        if "file_path" in locals():
            default_storage.delete(file_path)
        return JsonResponse({"error": str(e)}, status=500)


@csrf_exempt
def detect_camera_frame(request):
    """Handle live camera frame detection"""
    if request.method != "POST":
        return JsonResponse({"error": "POST request required"}, status=400)

    try:
        # Get frame data from request
        data = json.loads(request.body)
        frame_data = data.get("frame")

        if not frame_data:
            return JsonResponse({"error": "No frame data provided"}, status=400)

        # Get detection service and process frame
        service = get_detection_service()
        result = service.detect_from_frame(frame_data, confidence_threshold=0.3)

        return JsonResponse(
            {
                "success": True,
                "detections": result["detections"],
                "total_objects": result["total_objects"],
                "annotated_frame": result["annotated_frame"],
            }
        )

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
