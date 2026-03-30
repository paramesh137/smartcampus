# Face Recognition Attendance Guide

## Overview
The SmartCampus+ system now includes **biometric face recognition** for attendance marking. This modern feature allows admins to mark multiple students present simultaneously using facial recognition technology.

## Features

- **Real-time Webcam Capture**: Start your webcam and capture classroom scenes
- **Automatic Face Detection**: OpenCV detects faces in the captured frame
- **Student Identification**: Machine learning model identifies students from their faces
- **Bulk Attendance Marking**: Mark multiple recognized students present with one click
- **Confidence Scoring**: See recognition confidence percentage for each detected student
- **Fallback to Manual**: Traditional manual attendance selection still available as backup

## How to Use

### 1. Prepare Face Recognition Model
Before using face recognition, you must train the model with student face images:

```bash
# First, collect face images for each student
python face_recognition/collect_faces.py

# Then train the model
python face_recognition/train_model.py
```

The model files will be created in:
- `face_recognition/trained_model.yml` - The trained LBPH face recognizer
- `face_recognition/labels.json` - Mapping of recognition results to student IDs

### 2. Access Attendance Marking

1. Log in as **Admin** user
2. Navigate to **Attendance Management** from the sidebar
3. You'll see two tabs:
   - **✍️ Manual Selection** - Traditional checkbox-based marking
   - **🎥 Face Recognition** - Modern biometric attendance

### 3. Mark Attendance with Face Recognition

1. Click the **🎥 Face Recognition** tab
2. Enter the **Subject** name (e.g., "Data Structures", "Mathematics")
3. Click **📹 Start Camera** button
4. Position the classroom/group for face recognition
5. Click **📸 Capture** to analyze the frame
6. The system will display all **Recognized Students** with confidence scores
7. Review the list and click **✓ Mark Attendance** to mark all recognized students present
8. Click **⏹️ Stop Camera** when done

### 4. Recognition Confidence

Each recognized student shows a **confidence percentage**:
- **80-100%**: High confidence, reliable recognition
- **70-79%**: Medium confidence, review before marking
- **Below 70%**: Low confidence, may be incorrect (backend filters these)

The backend uses a confidence threshold of **80%** - only matches above this confidence are shown.

## Technical Details

### Backend API
```
POST /api/attendance/ai-recognize
Content-Type: application/json

Request body:
{
  "frame": "base64_encoded_image_data",
  "subject": "Mathematics"
}

Response:
{
  "success": true,
  "recognized": [
    {
      "student_id": "STU001",
      "confidence": 92,
      "time": "2024-01-15 10:30:45"
    }
  ],
  "faces_detected": 3
}
```

### Browser Requirements
- Modern browser with camera/webcam support (Chrome, Firefox, Edge, Safari)
- Camera permissions must be granted when prompted
- JavaScript enabled
- Stable internet connection (for API communication)

### Face Recognition Algorithm
- **Detection**: Haar Cascade Classifier (OpenCV)
- **Recognition**: LBPH (Local Binary Patterns Histograms) Face Recognizer
- **Frame Size**: 640×480 pixels
- **Face Requirements**: 
  - Minimum 60×60 pixels
  - Frontal face orientation
  - Good lighting conditions

## Troubleshooting

### Camera Permission Denied
- Check browser camera permissions in settings
- Try allowing camera access when prompted
- Ensure no other application is using the camera

### No Students Recognized
- Check if the model is trained (many images needed per student)
- Improve lighting conditions
- Position students facing the camera
- Move closer to the camera for better face clarity

### "Model not trained yet" Error
- Run the face collection and training scripts:
  ```bash
  python face_recognition/collect_faces.py
  python face_recognition/train_model.py
  ```
- Need at least 15-20 clear face images per student for good accuracy

### Connection Errors
- Check if Flask server is running
- Verify API endpoint accessibility
- Check browser console (F12) for error details

## Data Storage

Recognized attendance records are stored in the database with:
- Student ID
- Date and time of recognition
- Subject name
- Status (marked as "Present")
- Recognition confidence score
- Optional: Captured frame image path

## Privacy & Security

- Face images are **only** used for training (stored locally)
- Recognition happens **server-side** with base64-encoded frames
- Frames are **not permanently stored** unless explicitly saved by admin
- Attendance records are **accessible only to admins** by default
- Student face data requires explicit collection via training script

## Best Practices

1. **Clean Dataset**: Collect clear, well-lit face images for training
2. **Multiple Angles**: Include different angles and expressions for each student
3. **Regular Updates**: Retrain model as new students join
4. **Lighting**: Ensure good classroom lighting for recognition
5. **Backup System**: Always have manual attendance as fallback
6. **Verification**: Review recognized students list before marking

## Limitations

- Requires clear, frontal face images
- Works best with 20-30 students max per capture
- Recognition accuracy depends on training data quality
- Lighting conditions significantly affect recognition
- Glasses, masks, and makeup may affect accuracy
- Works only during scheduled classes (privacy consideration)

## Integration Points

The face recognition system integrates with:
1. **Attendance Database**: Records marked attendance
2. **Admin Dashboard**: Bulk marking statistics
3. **Reports**: Generates attendance reports including face-based marks
4. **Student Records**: Maintains accurate attendance history

## Future Enhancements

Potential improvements for future versions:
- Deep learning models (CNN-based) for better accuracy
- Real-time continuous recognition (auto-update as students enter)
- Multiple face angle training for robustness
- Attendance reports with face snapshots
- Email notifications for parents
- Integration with ID card photos
