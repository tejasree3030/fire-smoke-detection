
from flask import Flask, render_template, request
import cv2
import os
from datetime import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)

UPLOAD = "static/uploads"
os.makedirs(UPLOAD, exist_ok=True)

history = []

def detect_image(image):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    fire = cv2.inRange(hsv, (0, 100, 100), (35, 255, 255))
    smoke = cv2.inRange(hsv, (0, 0, 80), (180, 60, 220))

    total = image.shape[0] * image.shape[1]
    fire_ratio = cv2.countNonZero(fire) / total
    smoke_ratio = cv2.countNonZero(smoke) / total

    if fire_ratio > 0.02:
        return "🔥 Possible Fire Detected!"
    elif smoke_ratio > 0.25:
        return "💨 Possible Smoke Detected!"
    return "✅ No Fire or Smoke Detected"

@app.route("/", methods=["GET", "POST"])
def home():
    result = ""
    filename = ""
    video_result = ""

    if request.method == "POST":
        if "file" in request.files and request.files["file"].filename:
            file = request.files["file"]
            filename = secure_filename(file.filename)
            path = os.path.join(UPLOAD, filename)
            file.save(path)

            image = cv2.imread(path)
            if image is not None:
                result = detect_image(image)
            else:
                result = "Invalid image file"

            history.insert(0, {
                "file": filename,
                "result": result,
                "time": datetime.now().strftime("%d-%m-%Y %I:%M %p")
            })

        elif "video" in request.files and request.files["video"].filename:
            video = request.files["video"]
            filename = secure_filename(video.filename)
            path = os.path.join(UPLOAD, filename)
            video.save(path)

            cap = cv2.VideoCapture(path)
            frames = 0
            fire_count = 0
            smoke_count = 0

            while True:
                success, frame = cap.read()
                if not success:
                    break

                frames += 1
                if frames % 10 == 0:
                    detected = detect_image(frame)
                    if "Fire" in detected:
                        fire_count += 1
                    elif "Smoke" in detected:
                        smoke_count += 1

            cap.release()

            if frames == 0:
                video_result = "Unable to read video"
            elif fire_count:
                video_result = "🔥 Possible Fire Detected in video!"
            elif smoke_count:
                video_result = "💨 Possible Smoke Detected in video!"
            else:
                video_result = "✅ No Fire or Smoke Detected"

            history.insert(0, {
                "file": filename,
                "result": video_result,
                "time": datetime.now().strftime("%d-%m-%Y %I:%M %p")
            })

        history[:] = history[:10]

    return render_template(
        "index.html",
        result=result,
        filename=filename if result else "",
        video_result=video_result,
        history=history
    )

if __name__ == "__main__":
    app.run(debug=True)



