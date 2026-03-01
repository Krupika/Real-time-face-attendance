"""
Face Recognition Attendance System
A professional attendance system using OpenCV LBPH Face Recognizer
Author: Rebuilt from original diploma project
"""

import tkinter as tk
from tkinter import messagebox, ttk
import cv2
import csv
import os
import numpy as np
from PIL import Image, ImageTk
import pandas as pd
import datetime
import time
import subprocess


class FaceAttendanceSystem:
    """Main class for Face Recognition Attendance System"""
    
    def __init__(self):
        """Initialize the system and create required folders"""
        self.root = tk.Tk()
        self.root.title("Face Recognition Attendance System")
        self.root.geometry('1280x720')
        self.root.configure(background='snow')
        
        # Create required folders if they don't exist
        self.create_required_folders()
        
        # Initialize variables
        self.enrollment_var = tk.StringVar()
        self.name_var = tk.StringVar()
        
        # Create GUI elements
        self.create_gui()
        
        # Bind window close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def create_required_folders(self):
        """Create required folders and files if they don't exist"""
        folders = [
            'TrainingImage',
            'TrainingImageLabel', 
            'StudentDetails',
            'Attendance'
        ]
        
        for folder in folders:
            if not os.path.exists(folder):
                os.makedirs(folder)
        
        # Create StudentDetails.csv with header if it doesn't exist
        csv_path = 'StudentDetails/StudentDetails.csv'
        if not os.path.exists(csv_path):
            with open(csv_path, 'w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(['Enrollment', 'Name', 'Date', 'Time'])
    
    def create_gui(self):
        """Create the main GUI layout"""
        # Title
        title_label = tk.Label(
            self.root, 
            text="Face Recognition Attendance System", 
            bg="white", 
            fg="black", 
            width=50,
            height=3, 
            font=('times', 30, 'bold')
        )
        title_label.place(x=80, y=20)
        
        # Enrollment section
        enrollment_label = tk.Label(
            self.root, 
            text="Enter Enrollment", 
            width=20, 
            height=3, 
            fg="black", 
            bg="white", 
            font=('times', 15, 'bold')
        )
        enrollment_label.place(x=200, y=200)
        
        self.enrollment_entry = tk.Entry(
            self.root, 
            textvariable=self.enrollment_var,
            validate="key", 
            width=20, 
            bg="white", 
            fg="green", 
            font=('times', 25, 'bold')
        )
        self.enrollment_entry['validatecommand'] = (self.enrollment_entry.register(self.validate_enrollment), '%P', '%d')
        self.enrollment_entry.place(x=550, y=210)
        
        clear_enrollment_btn = tk.Button(
            self.root, 
            text="Clear", 
            command=self.clear_enrollment,
            fg="black", 
            bg="gray", 
            width=10, 
            height=1, 
            activebackground="Red", 
            font=('times', 15, 'bold')
        )
        clear_enrollment_btn.place(x=950, y=210)
        
        # Name section
        name_label = tk.Label(
            self.root, 
            text="Enter Name", 
            width=20, 
            fg="black", 
            bg="white", 
            height=3, 
            font=('times', 15, 'bold')
        )
        name_label.place(x=200, y=300)
        
        self.name_entry = tk.Entry(
            self.root, 
            textvariable=self.name_var,
            width=20, 
            bg="white", 
            fg="green", 
            font=('times', 25, 'bold')
        )
        self.name_entry.place(x=550, y=310)
        
        clear_name_btn = tk.Button(
            self.root, 
            text="Clear", 
            command=self.clear_name,
            fg="black", 
            bg="gray", 
            width=10, 
            height=1, 
            activebackground="Red", 
            font=('times', 15, 'bold')
        )
        clear_name_btn.place(x=950, y=310)
        
        # Function buttons
        take_images_btn = tk.Button(
            self.root, 
            text="Take Images", 
            command=self.take_images,
            fg="black", 
            bg="pale green", 
            width=20, 
            height=3, 
            activebackground="Red", 
            font=('times', 15, 'bold')
        )
        take_images_btn.place(x=90, y=500)
        
        train_images_btn = tk.Button(
            self.root, 
            text="Train Images", 
            command=self.train_images,
            fg="black", 
            bg="khaki1", 
            width=20, 
            height=3, 
            activebackground="Red", 
            font=('times', 15, 'bold')
        )
        train_images_btn.place(x=390, y=500)
        
        auto_attendance_btn = tk.Button(
            self.root, 
            text="Automatic Attendance", 
            command=self.automatic_attendance,
            fg="black", 
            bg="alice blue", 
            width=20, 
            height=3, 
            activebackground="Red", 
            font=('times', 15, 'bold')
        )
        auto_attendance_btn.place(x=690, y=500)
        
        admin_panel_btn = tk.Button(
            self.root, 
            text="Admin Panel", 
            command=self.admin_panel,
            fg="black", 
            bg="pale goldenrod", 
            width=19, 
            height=1, 
            activebackground="Red", 
            font=('times', 15, 'bold')
        )
        admin_panel_btn.place(x=1050, y=600)
        
        clean_duplicates_btn = tk.Button(
            self.root, 
            text="Clean Duplicates", 
            command=self.clean_duplicate_registrations,
            fg="black", 
            bg="orange", 
            width=15, 
            height=1, 
            activebackground="Red", 
            font=('times', 12, 'bold')
        )
        clean_duplicates_btn.place(x=1050, y=650)
    
    def validate_enrollment(self, in_str, act_type):
        """Validate enrollment input to accept only digits"""
        if act_type == '1':  # insert
            if not in_str.isdigit():
                return False
        return True
    
    def clear_enrollment(self):
        """Clear enrollment entry field"""
        self.enrollment_var.set("")
    
    def clear_name(self):
        """Clear name entry field"""
        self.name_var.set("")
    
    def show_notification(self, message, color="Green"):
        """Show temporary popup notification"""
        # Create a temporary popup window
        popup = tk.Toplevel(self.root)
        popup.overrideredirect(True)  # Remove window decorations
        popup.configure(bg=color)
        
        # Set popup size and position (top-right corner)
        popup_width = 300
        popup_height = 60
        screen_width = popup.winfo_screenwidth()
        x = screen_width - popup_width - 20
        y = 20
        popup.geometry(f"{popup_width}x{popup_height}+{x}+{y}")
        
        # Add message label
        label = tk.Label(
            popup, 
            text=message, 
            bg=color, 
            fg="white", 
            font=('times', 12, 'bold')
        )
        label.pack(expand=True, fill='both', padx=10, pady=5)
        
        # Auto-close after 3 seconds
        popup.after(3000, popup.destroy)
        
        # Bring to front
        popup.lift()
        popup.attributes('-topmost', True)
    
    def validate_input(self):
        """Validate enrollment and name input"""
        enrollment = self.enrollment_var.get().strip()
        name = self.name_var.get().strip()
        
        if not enrollment:
            messagebox.showerror("Error", "Please enter enrollment number!")
            return False
        if not name:
            messagebox.showerror("Error", "Please enter student name!")
            return False
        
        return True
    
    def is_student_registered(self, enrollment, name):
        """Check if student is already registered"""
        try:
            if not os.path.exists("StudentDetails/StudentDetails.csv"):
                return False
            
            with open("StudentDetails/StudentDetails.csv", 'r') as file:
                reader = csv.reader(file)
                next(reader)  # Skip header
                
                for row in reader:
                    if len(row) >= 2:
                        existing_enrollment = row[0].strip()
                        existing_name = row[1].strip()
                        if existing_enrollment == enrollment and existing_name == name:
                            return True
            return False
        except Exception as e:
            print(f"Error checking registration: {str(e)}")
            return False
    
    def clean_duplicate_registrations(self):
        """Remove duplicate registrations keeping only the first entry"""
        try:
            if not os.path.exists("StudentDetails/StudentDetails.csv"):
                return
            
            # Read all data
            with open("StudentDetails/StudentDetails.csv", 'r') as file:
                reader = csv.reader(file)
                header = next(reader)  # Get header
                rows = list(reader)
            
            # Remove duplicates keeping first occurrence
            seen_students = set()
            unique_rows = []
            
            for row in rows:
                if len(row) >= 2:
                    student_key = (row[0].strip(), row[1].strip())  # (enrollment, name)
                    if student_key not in seen_students:
                        seen_students.add(student_key)
                        unique_rows.append(row)
            
            # Write back cleaned data
            with open("StudentDetails/StudentDetails.csv", 'w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(header)
                writer.writerows(unique_rows)
                
            if len(rows) > len(unique_rows):
                self.show_notification(f"Cleaned {len(rows) - len(unique_rows)} duplicate registrations", "SpringGreen3")
                
        except Exception as e:
            print(f"Error cleaning duplicates: {str(e)}")
    
    def take_images(self):
        """Capture 70 face images for student registration"""
        if not self.validate_input():
            return
        
        enrollment = self.enrollment_var.get().strip()
        name = self.name_var.get().strip()
        
        # Check if student is already registered
        if self.is_student_registered(enrollment, name):
            messagebox.showinfo("Already Registered", 
                                f"Student {name} (Enrollment: {enrollment}) is already registered.\n"
                                "Please mark attendance instead.")
            self.clear_enrollment()
            self.clear_name()
            return
        
        try:
            # Check if Haar Cascade file exists
            cascade_path = 'haarcascade_frontalface_default.xml'
            if not os.path.exists(cascade_path):
                messagebox.showerror("Error", f"Haar Cascade file not found: {cascade_path}")
                return
            
            # Initialize Haar Cascade
            detector = cv2.CascadeClassifier(cascade_path)
            if detector.empty():
                messagebox.showerror("Error", "Failed to load Haar Cascade classifier!")
                return
            
            # Initialize camera
            cam = cv2.VideoCapture(0)
            if cam.isOpened() is False:
                messagebox.showerror("Error", "Camera not found or cannot be accessed!")
                return
            
            # Test camera
            ret, test_frame = cam.read()
            if not ret or test_frame is None:
                messagebox.showerror("Error", "Camera cannot capture images!")
                cam.release()
                return
            
            sample_num = 0
            messagebox.showinfo("Info", f"Capturing 70 images for {name} ({enrollment})\nPress 'q' to stop early")
            
            while True:
                ret, img = cam.read()
                if not ret:
                    break
                    
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                faces = detector.detectMultiScale(gray, 1.3, 5)
                
                for (x, y, w, h) in faces:
                    cv2.rectangle(img, (x, y), (x + w, y + h), (255, 0, 0), 2)
                    sample_num += 1
                    
                    # Save captured face
                    face_path = f"TrainingImage/{name}.{enrollment}.{sample_num}.jpg"
                    cv2.imwrite(face_path, gray[y:y + h, x:x + w])
                    
                    # Show progress
                    cv2.putText(img, f"Image: {sample_num}/70", (10, 30), 
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                    cv2.imshow('Capturing Faces', img)
                
                # Break conditions
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
                elif sample_num >= 70:
                    break
            
            cam.release()
            cv2.destroyAllWindows()
            
            if sample_num > 0:
                # Save student details
                self.save_student_details(enrollment, name)
                
                self.show_notification(f"Images saved for {name} ({enrollment}) - {sample_num} images", "SpringGreen3")
                self.clear_enrollment()
                self.clear_name()
            else:
                messagebox.showwarning("Warning", "No faces captured! Please try again.")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to capture images: {str(e)}")
            # Ensure camera is released on error
            try:
                if 'cam' in locals():
                    cam.release()
                cv2.destroyAllWindows()
            except:
                pass
    
    def save_student_details(self, enrollment, name):
        """Save student details to CSV file"""
        try:
            ts = time.time()
            date = datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d')
            time_stamp = datetime.datetime.fromtimestamp(ts).strftime('%H:%M:%S')
            
            row = [enrollment, name, date, time_stamp]
            
            with open('StudentDetails/StudentDetails.csv', 'a', newline='') as csv_file:
                writer = csv.writer(csv_file)
                writer.writerow(row)
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save student details: {str(e)}")
    
    def train_images(self):
        """Train the LBPH face recognizer"""
        try:
            # Check if there are any registered students
            if not os.path.exists("StudentDetails/StudentDetails.csv"):
                messagebox.showerror("Error", "No students registered yet! Please register students first.")
                return
            
            # Check if there are training images
            if not os.path.exists("TrainingImage") or len(os.listdir("TrainingImage")) == 0:
                messagebox.showerror("Error", "No training images found! Please capture images first.")
                return
            
            # Check if Haar Cascade file exists
            cascade_path = "haarcascade_frontalface_default.xml"
            if not os.path.exists(cascade_path):
                messagebox.showerror("Error", f"Haar Cascade file not found: {cascade_path}")
                return
            
            # Load Haar Cascade
            face_cascade = cv2.CascadeClassifier(cascade_path)
            if face_cascade.empty():
                messagebox.showerror("Error", "Failed to load Haar Cascade classifier!")
                return
            
            # Create and train recognizer
            recognizer = cv2.face.LBPHFaceRecognizer_create()
            
            # Get training images and labels
            faces, ids = self.get_images_and_labels("TrainingImage")
            
            if len(faces) == 0:
                messagebox.showerror("Error", "No training images found! Please capture images first.")
                return
            
            # Train the recognizer
            recognizer.train(faces, np.array(ids))
            
            # Debug output
            unique_ids = list(set(ids))
            print(f"Training completed! Trained on {len(faces)} faces from {len(unique_ids)} students:")
            for student_id in unique_ids:
                count = ids.count(student_id)
                print(f"  - Student ID: {student_id}: {count} faces")
            
            # Save the trained model
            try:
                print(f"Attempting to save model to: TrainingImageLabel/Trainner.yml")
                recognizer.save("TrainingImageLabel/Trainner.yml")
                print("Model save operation completed")
                
                # Verify model was saved
                if os.path.exists("TrainingImageLabel/Trainner.yml"):
                    file_size = os.path.getsize("TrainingImageLabel/Trainner.yml")
                    print(f"Model saved successfully! File size: {file_size} bytes")
                    if file_size == 0:
                        print("WARNING: Model file exists but is empty!")
                else:
                    print("ERROR: Model file was not created!")
            except Exception as save_error:
                print(f"ERROR during model save: {save_error}")
                messagebox.showerror("Save Error", f"Failed to save model: {save_error}")
                return
            
            self.show_notification("Model trained successfully!", "SpringGreen3")
            
        except Exception as e:
            messagebox.showerror("Error", f"Training failed: {str(e)}")
    
    def get_images_and_labels(self, path):
        """Extract faces and IDs from training images"""
        image_paths = [os.path.join(path, f) for f in os.listdir(path) 
                      if f.endswith(('.jpg', '.jpeg', '.png'))]
        
        face_samples = []
        ids = []
        
        # Check if Haar Cascade file exists
        cascade_path = "haarcascade_frontalface_default.xml"
        if not os.path.exists(cascade_path):
            raise Exception(f"Haar Cascade file not found: {cascade_path}")
        
        detector = cv2.CascadeClassifier(cascade_path)
        if detector.empty():
            raise Exception("Failed to load Haar Cascade classifier!")
        
        for image_path in image_paths:
            try:
                # Load image and convert to grayscale
                pil_image = Image.open(image_path).convert('L')
                image_np = np.array(pil_image, 'uint8')
                
                # Extract ID from filename
                try:
                    filename = os.path.split(image_path)[-1]
                    print(f"Processing file: {filename}")
                    id = int(filename.split(".")[1])
                    print(f"Extracted ID: {id}")
                except (IndexError, ValueError):
                    print(f"Skipping invalid filename: {image_path}")
                    continue
                
                # Detect faces
                faces = detector.detectMultiScale(image_np)
                
                for (x, y, w, h) in faces:
                    face_samples.append(image_np[y:y + h, x:x + w])
                    ids.append(id)
                    
            except Exception as e:
                print(f"Error processing {image_path}: {str(e)}")
                continue
        
        return face_samples, ids
    
    def automatic_attendance(self):
        """Automatic face recognition attendance"""
        subject_window = tk.Toplevel(self.root)
        subject_window.title("Enter Subject Name")
        subject_window.geometry('580x320')
        subject_window.configure(background='snow')
        
        tk.Label(
            subject_window, 
            text="Enter Subject", 
            width=15, 
            height=2, 
            fg="white", 
            bg="blue2", 
            font=('times', 15, 'bold')
        ).place(x=30, y=100)
        
        subject_var = tk.StringVar()
        subject_entry = tk.Entry(
            subject_window, 
            textvariable=subject_var,
            width=20, 
            bg="yellow", 
            fg="red", 
            font=('times', 23, 'bold')
        )
        subject_entry.place(x=250, y=105)
        
        def start_attendance():
            subject = subject_var.get().strip()
            if not subject:
                messagebox.showerror("Error", "Please enter subject name!")
                return
            
            subject_window.destroy()
            self.capture_attendance(subject)
        
        tk.Button(
            subject_window, 
            text="Start Attendance", 
            command=start_attendance,
            fg="white", 
            bg="deep pink", 
            width=20, 
            height=2,
            activebackground="Red", 
            font=('times', 15, 'bold')
        ).place(x=250, y=160)
    
    def capture_attendance(self, subject):
        """Capture attendance using face recognition"""
        try:
            # Load trained model
            recognizer = cv2.face.LBPHFaceRecognizer_create()
            
            if not os.path.exists("TrainingImageLabel/Trainner.yml"):
                messagebox.showerror("Error", "Model not found! Please train the model first.")
                return
            
            recognizer.read("TrainingImageLabel/Trainner.yml")
            
            # Check if Haar Cascade file exists
            cascade_path = "haarcascade_frontalface_default.xml"
            if not os.path.exists(cascade_path):
                messagebox.showerror("Error", f"Haar Cascade file not found: {cascade_path}")
                return
            
            face_cascade = cv2.CascadeClassifier(cascade_path)
            
            if face_cascade.empty():
                messagebox.showerror("Error", "Failed to load Haar Cascade classifier!")
                return
            
            # Load student details
            if not os.path.exists("StudentDetails/StudentDetails.csv"):
                messagebox.showerror("Error", "Student details not found!")
                return
            
            df = pd.read_csv("StudentDetails/StudentDetails.csv")
            
            # Initialize camera
            cam = cv2.VideoCapture(0)
            if not cam.isOpened():
                messagebox.showerror("Error", "Camera not found!")
                return
            
            # Test camera
            ret, test_frame = cam.read()
            if not ret or test_frame is None:
                messagebox.showerror("Error", "Camera cannot capture images!")
                cam.release()
                return
            
            # Attendance tracking
            attendance_data = []
            recognized_students = set()
            start_time = time.time()
            duration = 10  # 10 seconds
            
            messagebox.showinfo("Info", f"Taking attendance for {subject}\nDuration: 10 seconds\nPress 'q' to stop early")
            
            while True:
                ret, frame = cam.read()
                if not ret:
                    break
                
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = face_cascade.detectMultiScale(gray, 1.2, 5)
                
                current_time = time.time()
                elapsed_time = current_time - start_time
                
                # Display timer and subject
                remaining_time = max(0, duration - elapsed_time)
                cv2.putText(frame, f"Subject: {subject}", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.putText(frame, f"Time: {int(remaining_time)}s", (10, 60), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
                for (x, y, w, h) in faces:
                    try:
                        id, confidence = recognizer.predict(gray[y:y + h, x:x + w])
                        
                        # Debug output for all faces
                        print(f"Face detected - ID: {id}, Confidence: {confidence:.1f}%")
                        
                        # Check if this ID exists in our database
                        student_info = df[df['Enrollment'] == id]
                        
                        if not student_info.empty and confidence < 70:
                            # Face exists in database AND confidence is good enough - show ID and name
                            name = student_info['Name'].values[0]
                            enrollment = str(id)
                            
                            # Display student info
                            display_text = f"ID: {enrollment}\n{name}"
                            confidence_text = f"Conf: {confidence:.1f}%"
                            
                            # Calculate text size for better positioning
                            text_size = cv2.getTextSize(display_text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                            text_width = text_size[0][0]
                            text_height = text_size[0][1]
                            
                            # Position text above face rectangle with more padding
                            text_x = x
                            text_y = y - text_height - 20
                            
                            # Ensure text doesn't go above frame
                            if text_y < text_height + 10:
                                text_y = y + h + text_height + 10
                            
                            # Draw background rectangle for better visibility
                            bg_rect_top_left = (text_x - 8, text_y - text_height - 8)
                            bg_rect_bottom_right = (text_x + text_width + 8, text_y + 8)
                            cv2.rectangle(frame, bg_rect_top_left, bg_rect_bottom_right, (0, 0, 0), -1)
                            
                            # Draw border around background
                            cv2.rectangle(frame, bg_rect_top_left, bg_rect_bottom_right, (0, 255, 0), 1)
                            
                            # Draw main text
                            cv2.putText(frame, display_text, (text_x, text_y), 
                                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                            
                            # Draw confidence text below main text
                            cv2.putText(frame, confidence_text, (text_x, text_y + text_height + 5), 
                                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
                            
                            # Check confidence for attendance marking
                            if confidence < 95 and id not in recognized_students:
                                # Debug output for recognized faces
                                print(f"✓ MARKED ATTENDANCE: ID={id}, Name={name}, Confidence={confidence:.1f}%")
                                
                                # Add to attendance
                                timestamp = datetime.datetime.now().strftime('%H:%M:%S')
                                attendance_data.append([enrollment, name, 
                                                     datetime.datetime.now().strftime('%Y-%m-%d'), 
                                                     timestamp])
                                recognized_students.add(id)
                                
                                # Draw rectangle and label for attendance
                                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                            else:
                                # Draw rectangle for detected but not marked for attendance
                                cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 255, 0), 2)  # Yellow rectangle
                                
                                if confidence >= 95:
                                    print(f"⚠ LOW CONFIDENCE: ID={id}, Name={name}, Confidence={confidence:.1f}% (not marked)")
                                else:
                                    print(f"ℹ ALREADY MARKED: ID={id}, Name={name}, Confidence={confidence:.1f}%")
                        else:
                            # Either face not found in database OR confidence too low - show as Unknown
                            if not student_info.empty:
                                print(f"✗ LOW CONFIDENCE MATCH: ID={id}, Confidence={confidence:.1f}% (confidence too low for display)")
                            else:
                                print(f"✗ UNKNOWN FACE: ID={id}, Confidence={confidence:.1f}% (not in database)")
                            
                            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
                            
                            # Display Unknown with background for consistency
                            display_text = "Unknown Person"
                            confidence_text = f"Conf: {confidence:.1f}%"
                            
                            # Calculate text size
                            text_size = cv2.getTextSize(display_text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                            text_width = text_size[0][0]
                            text_height = text_size[0][1]
                            
                            # Position text above face rectangle
                            text_x = x
                            text_y = y - text_height - 20
                            
                            # Ensure text doesn't go above frame
                            if text_y < text_height + 10:
                                text_y = y + h + text_height + 10
                            
                            # Draw background rectangle
                            bg_rect_top_left = (text_x - 8, text_y - text_height - 8)
                            bg_rect_bottom_right = (text_x + text_width + 8, text_y + 8)
                            cv2.rectangle(frame, bg_rect_top_left, bg_rect_bottom_right, (0, 0, 0), -1)
                            
                            # Draw border around background
                            cv2.rectangle(frame, bg_rect_top_left, bg_rect_bottom_right, (0, 0, 255), 1)
                            
                            # Draw main text
                            cv2.putText(frame, display_text, (text_x, text_y), 
                                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                            
                            # Draw confidence text below main text
                            cv2.putText(frame, confidence_text, (text_x, text_y + text_height + 5), 
                                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
                    
                    except Exception as e:
                        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
                        cv2.putText(frame, "Unknown", (x, y-10), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)
                
                cv2.imshow('Face Recognition Attendance', frame)
                
                # Break conditions
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
                elif elapsed_time >= duration:
                    break
            
            cam.release()
            cv2.destroyAllWindows()
            
            # Save attendance
            if attendance_data:
                self.display_attendance(subject, attendance_data)
            else:
                messagebox.showinfo("Info", "No faces recognized during attendance period!")
                
        except Exception as e:
            messagebox.showerror("Error", f"Attendance capture failed: {str(e)}")
            # Ensure camera is released on error
            try:
                if 'cam' in locals():
                    cam.release()
                cv2.destroyAllWindows()
            except:
                pass
                
        except Exception as e:
            messagebox.showerror("Error", f"Attendance capture failed: {str(e)}")
            # Ensure camera is released on error
            try:
                if 'cam' in locals():
                    cam.release()
                cv2.destroyAllWindows()
            except:
                pass
                
        except Exception as e:
            messagebox.showerror("Error", f"Attendance capture failed: {str(e)}")
            # Ensure camera is released on error
            try:
                if 'cam' in locals():
                    cam.release()
                cv2.destroyAllWindows()
            except:
                pass
                
    def display_attendance(self, subject, attendance_data):
        """Display attendance in a new window"""
        display_window = tk.Toplevel(self.root)
        display_window.title(f"Attendance - {subject}")
        display_window.configure(background='snow')

        # Create treeview for attendance display
        columns = ('Enrollment', 'Name', 'Date', 'Time')
        tree = ttk.Treeview(display_window, columns=columns, show='headings')

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)

        # Add data
        for row in attendance_data:
            tree.insert('', 'end', values=row)

        tree.pack(padx=20, pady=20)

        # Add export button
        def export_attendance():
            timestamp = datetime.datetime.now()
            date_str = timestamp.strftime('%Y-%m-%d')
            time_str = timestamp.strftime('%H-%M-%S')
            filename = f"Attendance/{subject}_{date_str}_{time_str}.csv"
            
            with open(filename, 'w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(['Enrollment', 'Name', 'Date', 'Time'])
                writer.writerows(attendance_data)
            
            messagebox.showinfo("Success", f"Attendance exported to {filename}")
    
    def admin_panel(self):
        """Admin panel for viewing student details"""
        login_window = tk.Toplevel(self.root)
        login_window.title("Admin Login")
        login_window.geometry('400x250')
        login_window.configure(background='snow')
        
        tk.Label(
            login_window, 
            text="Username", 
            width=15, 
            height=2, 
            fg="white", 
            bg="blue2", 
            font=('times', 15, 'bold')
        ).place(x=30, y=50)
        
        username_var = tk.StringVar()
        username_entry = tk.Entry(
            login_window, 
            textvariable=username_var,
            width=20, 
            bg="yellow", 
            fg="red", 
            font=('times', 23, 'bold')
        )
        username_entry.place(x=200, y=55)
        
        tk.Label(
            login_window, 
            text="Password", 
            width=15, 
            height=2, 
            fg="white", 
            bg="blue2", 
            font=('times', 15, 'bold')
        ).place(x=30, y=120)
        
        password_var = tk.StringVar()
        password_entry = tk.Entry(
            login_window, 
            textvariable=password_var,
            show="*",
            width=20, 
            bg="yellow", 
            fg="red", 
            font=('times', 23, 'bold')
        )
        password_entry.place(x=200, y=125)
        
        def login():
            username = username_var.get().strip()
            password = password_var.get().strip()
            
            if username == 'admin' and password == 'admin':
                login_window.destroy()
                self.show_student_details()
            else:
                messagebox.showerror("Error", "Invalid username or password!")
        
        tk.Button(
            login_window, 
            text="Login", 
            command=login,
            fg="black", 
            bg="lime green", 
            width=20, 
            height=2,
            activebackground="Red", 
            font=('times', 15, 'bold')
        ).place(x=100, y=180)
    
    def show_student_details(self):
        """Display student details in admin panel"""
        details_window = tk.Toplevel(self.root)
        details_window.title("Student Details")
        details_window.configure(background='snow')
        
        try:
            if not os.path.exists("StudentDetails/StudentDetails.csv"):
                messagebox.showerror("Error", "Student details file not found!")
                return
            
            # Create treeview for student details
            columns = ('Enrollment', 'Name', 'Date', 'Time')
            tree = ttk.Treeview(details_window, columns=columns, show='headings')
            
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=150)
            
            # Read and display student data
            with open("StudentDetails/StudentDetails.csv", 'r') as file:
                reader = csv.reader(file)
                next(reader)  # Skip header
                
                for row in reader:
                    if len(row) >= 4:
                        tree.insert('', 'end', values=row)
            
            tree.pack(padx=20, pady=20, fill='both', expand=True)
            
            # Add refresh button
            def refresh_details():
                tree.delete(*tree.get_children())
                
                with open("StudentDetails/StudentDetails.csv", 'r') as file:
                    reader = csv.reader(file)
                    next(reader)  # Skip header
                    
                    for row in reader:
                        if len(row) >= 4:
                            tree.insert('', 'end', values=row)
            
            tk.Button(
                details_window, 
                text="Refresh", 
                command=refresh_details,
                bg="lime green", 
                fg="black", 
                font=('times', 12, 'bold')
            ).pack(pady=10)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load student details: {str(e)}")
    
        
    def display_attendance(self, subject, attendance_data):
        """Display attendance in a new window"""
        display_window = tk.Toplevel(self.root)
        display_window.title(f"Attendance - {subject}")
        display_window.configure(background='snow')
        
        # Create treeview for attendance display
        columns = ('Enrollment', 'Name', 'Date', 'Time')
        tree = ttk.Treeview(display_window, columns=columns, show='headings')
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        # Add data
        for row in attendance_data:
            tree.insert('', 'end', values=row)
        
        tree.pack(padx=20, pady=20)
        
        # Add export button
        def export_attendance():
            timestamp = datetime.datetime.now()
            date_str = timestamp.strftime('%Y-%m-%d')
            time_str = timestamp.strftime('%H-%M-%S')
            filename = f"Attendance/{subject}_{date_str}_{time_str}.csv"
            
            with open(filename, 'w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(['Enrollment', 'Name', 'Date', 'Time'])
                writer.writerows(attendance_data)
            
            messagebox.showinfo("Success", f"Attendance exported to {filename}")
    
    def on_closing(self):
        """Handle window closing event"""
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            self.root.destroy()
    
    def run(self):
        """Run the application"""
        self.root.mainloop()


def main():
    """Main function to run the Face Recognition Attendance System"""
    try:
        app = FaceAttendanceSystem()
        app.run()
    except Exception as e:
        messagebox.showerror("Fatal Error", f"Application failed to start: {str(e)}")


if __name__ == "__main__":
    main()
