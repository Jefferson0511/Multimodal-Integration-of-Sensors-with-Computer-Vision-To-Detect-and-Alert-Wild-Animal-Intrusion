import subprocess
import csv
import re

def run_model_and_store_output():
    command = ["python", "predict.py", "model=best7.pt", "source=tiger2.mp4"]

    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    tiger_detections = []

    for line in process.stdout:
        print(line.strip())  # Debugging

        # Extract "Tiger" with confidence score
        match = re.search(r"Detected Tiger with confidence: ([0-9.]+)", line)
        if match:
            confidence = match.group(1)
            tiger_detections.append(["Tiger", confidence])

    process.wait()  # Ensure the process completes

    # Save results to CSV
    with open("output.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Class", "Confidence"])
        writer.writerows(tiger_detections)

    print("Results saved to output.csv")

run_model_and_store_output()
