from flask import Flask, render_template, request, Response, jsonify, send_file, redirect, url_for, session
import cv2
import os
import csv
from ultralytics import YOLO
from database import create_database, save_result, get_all_data

app = Flask(__name__)
app.secret_key = "traffic_ai_project"
# -----------------------------
# CREATE DATABASE
# -----------------------------
create_database()

# -----------------------------
# LOAD YOLO MODEL
# -----------------------------
model = YOLO("yolov8n.pt")

# -----------------------------
# GLOBAL VARIABLES
# -----------------------------
video_path = None

vehicle_count = 0
car_count = 0
bike_count = 0
bus_count = 0
truck_count = 0


# -----------------------------
# HOME PAGE
# -----------------------------
@app.route("/")
def home():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("index.html")


# -----------------------------
# LOGIN PAGE
# -----------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "joshi" and password == "joshi0506":
            session["user"] = username
            return redirect(url_for("home"))

        return render_template("login.html", error="Invalid Username or Password")

    return render_template("login.html")


# -----------------------------
# LOGOUT
# -----------------------------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))


# -----------------------------
# UPLOAD VIDEO
# -----------------------------
@app.route("/upload", methods=["POST"])
def upload():

    global video_path

    file = request.files["video"]

    if file:

        os.makedirs("static/uploads", exist_ok=True)

        video_path = os.path.join(
            "static/uploads",
            file.filename
        )

        file.save(video_path)

        return render_template(
            "index.html",
            uploaded=True
        )

    return "No File Uploaded"


# -----------------------------
# DETECTION
# -----------------------------
def generate_frames():

    global vehicle_count
    global car_count
    global bike_count
    global bus_count
    global truck_count

    vehicle_count = 0
    car_count = 0
    bike_count = 0
    bus_count = 0
    truck_count = 0

    cap = cv2.VideoCapture(video_path)

    while True:

        success, frame = cap.read()

        if not success:
            break

        results = model(frame)

        car = 0
        bike = 0
        bus = 0
        truck = 0

        for r in results:

            for box in r.boxes:

                cls = int(box.cls[0])

                x1, y1, x2, y2 = map(
                    int,
                    box.xyxy[0]
                )

                if cls == 2:

                    car += 1

                    cv2.rectangle(
                        frame,
                        (x1, y1),
                        (x2, y2),
                        (0,255,0),
                        2
                    )

                    cv2.putText(
                        frame,
                        "Car",
                        (x1,y1-10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0,255,0),
                        2
                    )

                elif cls == 3:

                    bike += 1

                    cv2.rectangle(
                        frame,
                        (x1,y1),
                        (x2,y2),
                        (255,255,0),
                        2
                    )

                    cv2.putText(
                        frame,
                        "Bike",
                        (x1,y1-10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255,255,0),
                        2
                    )

                elif cls == 5:

                    bus += 1

                    cv2.rectangle(
                        frame,
                        (x1,y1),
                        (x2,y2),
                        (255,0,255),
                        2
                    )

                    cv2.putText(
                        frame,
                        "Bus",
                        (x1,y1-10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255,0,255),
                        2
                    )

                elif cls == 7:

                    truck += 1

                    cv2.rectangle(
                        frame,
                        (x1,y1),
                        (x2,y2),
                        (0,128,255),
                        2
                    )

                    cv2.putText(
                        frame,
                        "Truck",
                        (x1,y1-10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0,128,255),
                        2
                    )

        total = car + bike + bus + truck

        vehicle_count += total
        car_count += car
        bike_count += bike
        bus_count += bus
        truck_count += truck

        save_result(total)

        cv2.putText(frame, f"Cars : {car}", (20,40),
                    cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,255,0),2)

        cv2.putText(frame, f"Bikes : {bike}", (20,70),
                    cv2.FONT_HERSHEY_SIMPLEX,0.7,(255,255,0),2)

        cv2.putText(frame, f"Buses : {bus}", (20,100),
                    cv2.FONT_HERSHEY_SIMPLEX,0.7,(255,0,255),2)

        cv2.putText(frame, f"Trucks : {truck}", (20,130),
                    cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,128,255),2)

        cv2.putText(frame, f"Total : {total}", (20,170),
                    cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,0,255),2)

        _, buffer = cv2.imencode(".jpg", frame)
        frame = buffer.tobytes()

        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n'
            + frame +
            b'\r\n'
        )

    cap.release()
# -----------------------------
# VIDEO FEED
# -----------------------------
@app.route("/video_feed")

def video_feed():

    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )
@app.route("/count")
def count():

    return jsonify({
        "total": vehicle_count
    })

# -----------------------------
# TOTAL COUNT
# -----------------------------
@app.route("/density")
def density():

    if vehicle_count <= 20:
        level = "LOW"
        color = "green"

    elif vehicle_count <= 50:
        level = "MEDIUM"
        color = "orange"

    else:
        level = "HIGH"
        color = "red"

    return jsonify({
        "level": level,
        "color": color
    })


# -----------------------------
# VEHICLE TYPES
# -----------------------------
@app.route("/vehicle_types")
def vehicle_types():

    return jsonify({
        "car": car_count,
        "bike": bike_count,
        "bus": bus_count,
        "truck": truck_count
    })
@app.route("/pie_data")
def pie_data():

    return jsonify({
        "car": car_count,
        "bike": bike_count,
        "bus": bus_count,
        "truck": truck_count
    })


# -----------------------------
# GRAPH DATA
# -----------------------------
@app.route("/graph_data")
def graph_data():

    data = get_all_data()
    data = data[::-1]

    return jsonify({
        "time": [row[2] for row in data],
        "count": [row[1] for row in data]
    })


# -----------------------------
# HISTORY PAGE
# -----------------------------
@app.route("/history")
def history():

    data = get_all_data()

    return render_template(
        "history.html",
        records=data
    )


# -----------------------------
# DOWNLOAD CSV
# -----------------------------
@app.route("/download_csv")
def download_csv():

    data = get_all_data()

    filename = "traffic_report.csv"

    with open(filename, "w", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            "ID",
            "Vehicle Count",
            "Timestamp"
        ])

        for row in data:
            writer.writerow(row)

    return send_file(
        filename,
        as_attachment=True
    )


# -----------------------------
# RUN APP
# -----------------------------
if __name__ == "__main__":

    os.makedirs(
        "static/uploads",
        exist_ok=True
    )

    app.run(
        debug=True
    )