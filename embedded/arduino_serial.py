import serial
import time
import csv
import threading
import queue

class ArduinoCommunicator:
    def __init__(self, port='COM5', baud_rate=9600):
        # Input queue for sending messages
        self.send_queue = queue.Queue()

        # Output queue for receiving messages
        self.receive_queue = queue.Queue()

        # Stop flag for threads
        self.stop_event = threading.Event()

        try:
            # Open serial connection
            self.ser = serial.Serial(port, baud_rate, timeout=1)
            print(f"Connected to Arduino on {port}")

            # Longer initial delay to ensure Arduino is ready
            time.sleep(3)

            # Start receive and send threads
            self.receive_thread = threading.Thread(target=self.receive_messages)
            self.send_thread = threading.Thread(target=self.send_messages)

            self.receive_thread.daemon = True
            self.send_thread.daemon = True

            self.receive_thread.start()
            self.send_thread.start()

        except serial.SerialException as e:
            print(f"Error connecting to Arduino: {e}")
            raise

    def send_messages(self):
        """
        Thread to handle sending messages to Arduino
        """
        while not self.stop_event.is_set():
            try:
                # Try to get message from queue with timeout
                message = self.send_queue.get(timeout=0.5)

                # Clear any existing input buffer before sending
                self.ser.reset_input_buffer()

                # Send message
                full_message = message + '\n'
                self.ser.write(full_message.encode('utf-8'))
                print(f"[SENT] {message}")

                # Add delay between messages to prevent overwhelming Arduino
                time.sleep(0.5)

            except queue.Empty:
                # No message to send, continue
                continue
            except Exception as e:
                print(f"[SEND ERROR] {e}")

    def receive_messages(self):
        """
        Thread to handle receiving messages from Arduino
        """
        while not self.stop_event.is_set():
            try:
                # Check if data is available
                if self.ser.in_waiting > 0:
                    # Read message
                    message = self.ser.readline().decode('utf-8').strip()

                    # Put message in receive queue
                    self.receive_queue.put(message)
                    print(f"[RECEIVED] {message}")

                # Small delay to prevent tight loop
                time.sleep(0.1)

            except Exception as e:
                print(f"[RECEIVE ERROR] {e}")

    def queue_message(self, message):
        """
        Queue a message to be sent to Arduino
        """
        self.send_queue.put(message)

    def get_message(self):
        """
        Get a message from Arduino (non-blocking)
        """
        try:
            return self.receive_queue.get_nowait()
        except queue.Empty:
            return None

    def close(self):
        """
        Properly close serial connection and threads
        """
        # Set stop event
        self.stop_event.set()

        # Wait for threads to finish
        self.receive_thread.join(timeout=2)
        self.send_thread.join(timeout=2)

        # Close serial connection
        self.ser.close()
        print("Serial connection closed.")

def read_detections_csv(csv_path):
    """
    Read detections from CSV produced by vision/ultralytics/yolo/v8/detect/predict2.py
    """
    wild_animals = ['tiger', 'lion', 'leopard', 'cheetah', 'wolf',
                    'bear', 'jaguar', 'hyena']

    detected_animals = []

    try:
        with open(csv_path, 'r') as csvfile:
            csv_reader = csv.DictReader(csvfile)

            for row in csv_reader:
                # Check if class name is a wild animal
                if 'class_name' in row:
                    for animal in wild_animals:
                        if animal in row['class_name'].lower():
                            detected_animals.append(row['class_name'])

    except Exception as e:
        print(f"Error reading CSV: {e}")

    return detected_animals

def main():
    # CSV file path (output of the vision detection/tracking pipeline)
    csv_path = 'detections2.csv'

    try:
        # Create Arduino communicator
        arduino = ArduinoCommunicator()

        # Short initial delay
        time.sleep(1)

        # Read detections
        detected_animals = read_detections_csv(csv_path)

        # Send detected animals with delay
        for animal in detected_animals:
            arduino.queue_message(animal)
            # Add delay between animal detections
            time.sleep(1)

        # Keep main thread running and check for messages
        try:
            while True:
                # Check for user input
                user_input = input("Enter command (animal name/exit): ").strip().lower()

                if user_input == 'exit':
                    break
                elif user_input:
                    # Send user input as message
                    arduino.queue_message(user_input)

                # Check for received messages
                message = arduino.get_message()
                if message:
                    print(f"Debug Message: {message}")

                # Small delay to prevent tight loop
                time.sleep(0.2)

        except KeyboardInterrupt:
            print("\nProgram terminated by user.")

        finally:
            # Ensure connection is closed
            arduino.close()

    except Exception as e:
        print(f"Error in main: {e}")

if __name__ == "__main__":
    main()
