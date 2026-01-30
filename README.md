# Room Object Detection System

A Django-based web application that detects objects in rooms using YOLOv8. Supports image uploads, video uploads, and live camera feeds.

## Features

- 🖼️ **Image Detection**: Upload images to detect room objects
- 🎥 **Video Detection**: Upload videos for frame-by-frame object detection
- 📹 **Live Camera**: Real-time object detection using your webcam
- 🎨 **Modern UI**: Clean, responsive interface with dark theme
- 🎯 **Accurate Detection**: Powered by YOLOv8 for high-accuracy object recognition

## Detected Objects

The system can detect common room objects including:

- Furniture: bed, chair, couch, dining table
- Decor: potted plant, vase, clock
- Electronics: TV, laptop, keyboard, mouse
- Lighting: lamp
- Storage: backpack, handbag, suitcase
- And many more household items

## Installation

1. **Clone or navigate to the project directory**

   ```bash
   cd C:\Radiant\DataScience
   ```

2. **Create a virtual environment**

   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**

   ```bash
   python manage.py migrate
   ```

5. **Start the development server**

   ```bash
   python manage.py runserver
   ```

6. **Open your browser**
   Navigate to `http://localhost:8000`

## Usage

### Image Detection

1. Click on the "Image" tab
2. Drag and drop an image or click to browse
3. View detected objects with bounding boxes and confidence scores

### Video Detection

1. Click on the "Video" tab
2. Upload a video file
3. The system will process and display detected objects

### Live Camera

1. Click on the "Live Camera" tab
2. Allow camera access when prompted
3. See real-time object detection

## Technology Stack

- **Backend**: Django 5.0
- **Object Detection**: YOLOv8 (Ultralytics)
- **Computer Vision**: OpenCV
- **Frontend**: HTML5, CSS3, JavaScript
- **Camera Access**: WebRTC

## Project Structure

```
DataScience/
├── object_detector/          # Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── detector/                 # Main detection app
│   ├── detection_service.py  # YOLOv8 detection logic
│   ├── views.py              # Django views
│   ├── urls.py               # URL routing
│   ├── templates/            # HTML templates
│   └── static/               # CSS and JavaScript
├── media/                    # Uploaded files
├── manage.py
└── requirements.txt
```

## Notes

- First run will download the YOLOv8 model (~6MB)
- Ensure your camera is not being used by other applications
- For best results, use well-lit images/videos

## License

MIT License
