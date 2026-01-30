"""
URL configuration for detector app
"""

from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("detect/image/", views.detect_image, name="detect_image"),
    path("detect/video/", views.detect_video, name="detect_video"),
    path("detect/camera/", views.detect_camera_frame, name="detect_camera"),
]
