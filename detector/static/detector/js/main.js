// Main JavaScript for Object Detection UI

// Tab switching
document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const tabName = btn.dataset.tab;
        
        // Update active tab button
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        
        // Update active tab content
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });
        document.getElementById(`${tabName}-tab`).classList.add('active');
    });
});

// ============ IMAGE DETECTION ============
const imageUploadZone = document.getElementById('image-upload-zone');
const imageInput = document.getElementById('image-input');
const imageResults = document.getElementById('image-results');
const imageLoading = document.getElementById('image-loading');
const imagePreview = document.getElementById('image-preview');
const imageDetectionsList = document.getElementById('image-detections-list');

// Click to upload
imageUploadZone.addEventListener('click', () => imageInput.click());

// Drag and drop
imageUploadZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    imageUploadZone.classList.add('dragover');
});

imageUploadZone.addEventListener('dragleave', () => {
    imageUploadZone.classList.remove('dragover');
});

imageUploadZone.addEventListener('drop', (e) => {
    e.preventDefault();
    imageUploadZone.classList.remove('dragover');
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith('image/')) {
        handleImageUpload(file);
    }
});

// File input change
imageInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file) {
        handleImageUpload(file);
    }
});

async function handleImageUpload(file) {
    // Show loading
    imageUploadZone.style.display = 'none';
    imageResults.style.display = 'none';
    imageLoading.style.display = 'block';
    
    const formData = new FormData();
    formData.append('image', file);
    
    try {
        const response = await fetch('/detect/image/', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Display results
            imagePreview.src = data.annotated_image;
            displayImageDetections(data.detections, data.total_objects);
            
            imageLoading.style.display = 'none';
            imageResults.style.display = 'grid';
        } else {
            alert('Error: ' + (data.error || 'Unknown error'));
            resetImageTab();
        }
    } catch (error) {
        alert('Error processing image: ' + error.message);
        resetImageTab();
    }
}

function displayImageDetections(detections, total) {
    imageDetectionsList.innerHTML = '';
    
    if (detections.length === 0) {
        imageDetectionsList.innerHTML = '<p style="color: var(--text-muted);">No objects detected</p>';
        return;
    }
    
    const summary = document.createElement('div');
    summary.style.marginBottom = '1rem';
    summary.innerHTML = `<p style="color: var(--text-muted);">Found <strong>${total}</strong> object${total !== 1 ? 's' : ''}</p>`;
    imageDetectionsList.appendChild(summary);
    
    detections.forEach(det => {
        const item = document.createElement('div');
        item.className = 'detection-item';
        item.innerHTML = `
            <span class="detection-name">${det.class}</span>
            <span class="detection-confidence">${det.confidence}%</span>
        `;
        imageDetectionsList.appendChild(item);
    });
}

function resetImageTab() {
    imageLoading.style.display = 'none';
    imageResults.style.display = 'none';
    imageUploadZone.style.display = 'block';
    imageInput.value = '';
}

// ============ VIDEO DETECTION ============
const videoUploadZone = document.getElementById('video-upload-zone');
const videoInput = document.getElementById('video-input');
const videoResults = document.getElementById('video-results');
const videoLoading = document.getElementById('video-loading');
const videoPreview = document.getElementById('video-preview');
const videoDetectionsList = document.getElementById('video-detections-list');

// Click to upload
videoUploadZone.addEventListener('click', () => videoInput.click());

// Drag and drop
videoUploadZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    videoUploadZone.classList.add('dragover');
});

videoUploadZone.addEventListener('dragleave', () => {
    videoUploadZone.classList.remove('dragover');
});

videoUploadZone.addEventListener('drop', (e) => {
    e.preventDefault();
    videoUploadZone.classList.remove('dragover');
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith('video/')) {
        handleVideoUpload(file);
    }
});

// File input change
videoInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file) {
        handleVideoUpload(file);
    }
});

async function handleVideoUpload(file) {
    // Show loading
    videoUploadZone.style.display = 'none';
    videoResults.style.display = 'none';
    videoLoading.style.display = 'block';
    
    const formData = new FormData();
    formData.append('video', file);
    
    try {
        const response = await fetch('/detect/video/', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Display results
            videoPreview.src = data.video_url;
            displayVideoDetections(data.unique_objects, data.total_frames, data.processed_frames);
            
            videoLoading.style.display = 'none';
            videoResults.style.display = 'grid';
        } else {
            alert('Error: ' + (data.error || 'Unknown error'));
            resetVideoTab();
        }
    } catch (error) {
        alert('Error processing video: ' + error.message);
        resetVideoTab();
    }
}

function displayVideoDetections(uniqueObjects, totalFrames, processedFrames) {
    videoDetectionsList.innerHTML = '';
    
    const summary = document.createElement('div');
    summary.style.marginBottom = '1rem';
    summary.innerHTML = `
        <p style="color: var(--text-muted); margin-bottom: 0.5rem;">
            Processed <strong>${processedFrames}</strong> frames
        </p>
        <p style="color: var(--text-muted);">
            Found <strong>${Object.keys(uniqueObjects).length}</strong> unique object${Object.keys(uniqueObjects).length !== 1 ? 's' : ''}
        </p>
    `;
    videoDetectionsList.appendChild(summary);
    
    // Sort by count
    const sorted = Object.entries(uniqueObjects).sort((a, b) => b[1] - a[1]);
    
    sorted.forEach(([objName, count]) => {
        const item = document.createElement('div');
        item.className = 'detection-item';
        item.innerHTML = `
            <span class="detection-name">${objName}</span>
            <span class="detection-count">${count}x</span>
        `;
        videoDetectionsList.appendChild(item);
    });
}

function resetVideoTab() {
    videoLoading.style.display = 'none';
    videoResults.style.display = 'none';
    videoUploadZone.style.display = 'block';
    videoInput.value = '';
}

// ============ LIVE CAMERA DETECTION ============
const cameraVideo = document.getElementById('camera-video');
const cameraCanvas = document.getElementById('camera-canvas');
const cameraPreview = document.getElementById('camera-preview');
const startCameraBtn = document.getElementById('start-camera-btn');
const stopCameraBtn = document.getElementById('stop-camera-btn');
const cameraDetectionsList = document.getElementById('camera-detections-list');

let cameraStream = null;
let detectionInterval = null;

startCameraBtn.addEventListener('click', async () => {
    try {
        cameraStream = await navigator.mediaDevices.getUserMedia({ 
            video: { width: 1280, height: 720 } 
        });
        cameraVideo.srcObject = cameraStream;
        
        startCameraBtn.style.display = 'none';
        stopCameraBtn.style.display = 'flex';
        
        // Start detection loop
        detectionInterval = setInterval(detectCameraFrame, 1000); // Every 1 second
    } catch (error) {
        alert('Error accessing camera: ' + error.message);
    }
});

stopCameraBtn.addEventListener('click', () => {
    if (cameraStream) {
        cameraStream.getTracks().forEach(track => track.stop());
        cameraStream = null;
    }
    
    if (detectionInterval) {
        clearInterval(detectionInterval);
        detectionInterval = null;
    }
    
    cameraVideo.srcObject = null;
    cameraPreview.src = '';
    cameraDetectionsList.innerHTML = '';
    
    startCameraBtn.style.display = 'flex';
    stopCameraBtn.style.display = 'none';
});

async function detectCameraFrame() {
    if (!cameraStream) return;
    
    // Capture frame from video
    const canvas = cameraCanvas;
    const context = canvas.getContext('2d');
    canvas.width = cameraVideo.videoWidth;
    canvas.height = cameraVideo.videoHeight;
    context.drawImage(cameraVideo, 0, 0);
    
    // Convert to base64
    const frameData = canvas.toDataURL('image/jpeg', 0.8);
    
    try {
        const response = await fetch('/detect/camera/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ frame: frameData })
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Display annotated frame
            cameraPreview.src = data.annotated_frame;
            displayCameraDetections(data.detections, data.total_objects);
        }
    } catch (error) {
        console.error('Error detecting frame:', error);
    }
}

function displayCameraDetections(detections, total) {
    cameraDetectionsList.innerHTML = '';
    
    if (detections.length === 0) {
        cameraDetectionsList.innerHTML = '<p style="color: var(--text-muted);">No objects detected</p>';
        return;
    }
    
    const summary = document.createElement('div');
    summary.style.marginBottom = '1rem';
    summary.innerHTML = `<p style="color: var(--text-muted);">Detecting <strong>${total}</strong> object${total !== 1 ? 's' : ''}</p>`;
    cameraDetectionsList.appendChild(summary);
    
    detections.forEach(det => {
        const item = document.createElement('div');
        item.className = 'detection-item';
        item.innerHTML = `
            <span class="detection-name">${det.class}</span>
            <span class="detection-confidence">${det.confidence}%</span>
        `;
        cameraDetectionsList.appendChild(item);
    });
}
