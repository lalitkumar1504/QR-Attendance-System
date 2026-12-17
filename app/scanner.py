
import cv2
import requests

API_URL = "http://127.0.0.1:8000/attendance/scan"


def start_scanner():
    camera = cv2.VideoCapture(0)
    detector = cv2.QRCodeDetector()

    print("QR Scanner Started!")
    print("Press Q to exit.")

    last_scanned = ""

    while True:
        success, frame = camera.read()

        if not success:
            print("Camera not available!")
            break

        data, bbox, _ = detector.detectAndDecode(frame)

        if data and data != last_scanned:
            try:
                response = requests.post(
                    API_URL,
                    json={"qr_data": data},
                    timeout=5
                )

                print(response.status_code)
                print(response.json())

                last_scanned = data

            except requests.RequestException as error:
                print("API Error:", error)

        cv2.imshow("QR Attendance Scanner", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    start_scanner()
