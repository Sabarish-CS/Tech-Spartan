"""
Camera Page - ALL 6 Exercises with INDEPENDENT LEFT/RIGHT SIDE tracking
Shoulder Press, Chest Press, Lat Pulldown, Leg Press, Biceps Curl, Back Extension
"""
import tkinter as tk
import cv2
import numpy as np
import threading
import time
import config
from PIL import Image, ImageTk

try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False

class CameraPage(tk.Frame):
    """Camera monitoring page - ALL 6 Exercises with INDEPENDENT LEFT/RIGHT tracking"""
    
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller
        self.configure(bg="#1a1a1a")
        
        # Camera
        self.cap = None
        self.running = False
        
        # Exercise tracking
        self.current_exercise = None
        
        # MediaPipe
        if MEDIAPIPE_AVAILABLE:
            self.initialize_mediapipe()
        else:
            self.create_mock_pose()
        
        # Angle tracking for BOTH SIDES INDEPENDENTLY
        self.angle_buffer_left = []
        self.angle_buffer_right = []
        self.angle_buffer_size = 5
        self.current_angle_left = 0
        self.current_angle_right = 0
        
        # Exercise Configurations for ALL 6 EXERCISES (BOTH SIDES INDEPENDENT)
        self.exercise_configs = {
            "Shoulder Press": {
                "joint": "elbow",
                "min_angle": 80,
                "max_angle": 170,
                "start_threshold": 79,
                "end_threshold": 170,
                "valid_angles": (80, 170),
                "landmarks_left": [11, 13, 15],  # LEFT side landmarks
                "landmarks_right": [12, 14, 16],  # RIGHT side landmarks
                "status_names": {
                    "waiting": "waiting_for_lift",
                    "adjust": "adjust_position",
                    "correct": "correct_position"
                },
                "display_name": "SHOULDER PRESS",
                "direction": "upward",
                "mock_start": 60
            },
            "Chest Press": {
                "joint": "elbow",
                "min_angle": 70,
                "max_angle": 160,
                "start_threshold": 69,
                "end_threshold": 160,
                "valid_angles": (70, 160),
                "landmarks_left": [11, 13, 15],  # LEFT side landmarks
                "landmarks_right": [12, 14, 16],  # RIGHT side landmarks
                "status_names": {
                    "waiting": "waiting_for_press",
                    "adjust": "adjust_position",
                    "correct": "correct_position"
                },
                "display_name": "CHEST PRESS",
                "direction": "forward",
                "mock_start": 50
            },
            "Lat Pulldown": {
                "joint": "elbow",
                "min_angle": 60,
                "max_angle": 150,
                "start_threshold": 151,
                "end_threshold": 59,
                "valid_angles": (60, 150),
                "landmarks_left": [11, 13, 15],  # LEFT side landmarks
                "landmarks_right": [12, 14, 16],  # RIGHT side landmarks
                "status_names": {
                    "waiting": "waiting_for_pull",
                    "adjust": "adjust_position",
                    "correct": "correct_position"
                },
                "display_name": "LAT PULLDOWN",
                "direction": "downward",
                "mock_start": 160
            },
            "Leg Press": {
                "joint": "knee",
                "min_angle": 90,
                "max_angle": 170,
                "start_threshold": 89,
                "end_threshold": 171,
                "valid_angles": (90, 170),
                "landmarks_left": [23, 25, 27],  # LEFT side landmarks
                "landmarks_right": [24, 26, 28],  # RIGHT side landmarks
                "status_names": {
                    "waiting": "waiting_for_press",
                    "adjust": "adjust_position",
                    "correct": "correct_position"
                },
                "display_name": "LEG PRESS",
                "direction": "forward",
                "mock_start": 70
            },
            "Biceps Curl": {
                "joint": "elbow",
                "min_angle": 40,
                "max_angle": 140,
                "start_threshold": 141,
                "end_threshold": 39,
                "valid_angles": (40, 140),
                "landmarks_left": [11, 13, 15],  # LEFT side landmarks
                "landmarks_right": [12, 14, 16],  # RIGHT side landmarks
                "status_names": {
                    "waiting": "waiting_for_curl",
                    "adjust": "adjust_position",
                    "correct": "correct_position"
                },
                "display_name": "BICEPS CURL",
                "direction": "upward",
                "mock_start": 150
            },
            "Back Extension": {
                "joint": "hip",
                "min_angle": 110,
                "max_angle": 180,
                "start_threshold": 109,
                "end_threshold": 181,
                "valid_angles": (110, 180),
                "landmarks_left": [11, 23, 25],  # LEFT side landmarks
                "landmarks_right": [12, 24, 26],  # RIGHT side landmarks
                "status_names": {
                    "waiting": "waiting_for_extension",
                    "adjust": "adjust_position",
                    "correct": "correct_position"
                },
                "display_name": "BACK EXTENSION",
                "direction": "backward",
                "mock_start": 90
            }
        }
        
        # Rep Counting - Unified (not split by side)
        self.rep_count = 0
        self.rep_state = "waiting"
        self.hold_start_time = None
        self.hold_duration = 0.5
        self.last_cycle_time = 0
        self.rep_debounce = 1.0
        
        # Border animation
        self.blink_state = False
        
        # Mock data for BOTH SIDES
        self.mock_angle_left = 0
        self.mock_angle_right = 0
        
        # Display side selection removed - always show right side
        self.display_side = "right"
        
        self.create_ui()
    
    def initialize_mediapipe(self):
        """Initialize MediaPipe"""
        try:
            self.mp_pose = mp.solutions.pose
            self.pose = self.mp_pose.Pose(
                static_image_mode=False,
                model_complexity=0,
                smooth_landmarks=False,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
        except:
            self.create_mock_pose()
    
    def create_mock_pose(self):
        """Mock pose for testing"""
        class MockPose:
            def process(self, image): return type('obj', (object,), {'pose_landmarks': None})()
            def close(self): pass
        self.pose = MockPose()
    
    def calculate_angle(self, a, b, c):
        """Calculate angle between 3 points"""
        a = np.array([a.x, a.y])
        b = np.array([b.x, b.y])
        c = np.array([c.x, c.y])
        
        radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - np.arctan2(a[1]-b[1], a[0]-b[0])
        angle = np.abs(radians * 180.0 / np.pi)
        
        return angle if angle <= 180 else 360 - angle
    
    def get_exercise_config(self):
        """Get current exercise configuration"""
        if self.current_exercise in self.exercise_configs:
            return self.exercise_configs[self.current_exercise]
        else:
            return self.exercise_configs["Shoulder Press"]
    
    def validate_exercise_side(self, landmarks, side="right"):
        """Validate exercise for a specific side"""
        config = self.get_exercise_config()
        
        # Get the three landmarks for this exercise for the specified side
        if side == "left":
            idx1, idx2, idx3 = config["landmarks_left"]
        else:  # right
            idx1, idx2, idx3 = config["landmarks_right"]
        
        # Check if landmarks exist
        if len(landmarks) <= max(idx1, idx2, idx3):
            return "adjust_position", 0, False
            
        point1 = landmarks[idx1]
        point2 = landmarks[idx2]
        point3 = landmarks[idx3]
        
        # Calculate the angle
        angle = self.calculate_angle(point1, point2, point3)
        
        min_angle = config["min_angle"]
        max_angle = config["max_angle"]
        start_threshold = config["start_threshold"]
        
        # Check if in valid range
        is_in_range = min_angle <= angle <= max_angle
        
        # Determine if we're in start position
        is_start_position = False
        if config["direction"] in ["upward", "forward"]:
            is_start_position = angle < start_threshold
        else:
            is_start_position = angle > start_threshold
        
        # Check for invalid positions
        is_invalid = False
        if "end_threshold" in config:
            if config["direction"] in ["upward", "forward"]:
                is_invalid = angle > config["end_threshold"]
            else:
                is_invalid = angle < config["end_threshold"]
        
        # Determine status
        if is_invalid:
            return "adjust_position", angle, False
        elif is_in_range:
            return "correct_position", angle, True
        elif is_start_position:
            waiting_status = config["status_names"]["waiting"]
            return waiting_status, angle, False
        else:
            return "adjust_position", angle, False
    
    def create_ui(self):
        """Create UI layout - 65% camera, 35% stats with 4 clean columns"""
        main_container = tk.Frame(self, bg="#1a1a1a")
        main_container.pack(fill="both", expand=True)
        
        # Header - spans full width
        header = tk.Frame(main_container, bg="#2d2d2d", height=60)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)
        
        tk.Button(
            header,
            text="← BACK",
            font=("Arial", 12, "bold"),
            bg="#2d2d2d",
            fg="white",
            bd=0,
            cursor="hand2",
            padx=20,
            pady=10,
            command=self.stop_and_go_back
        ).pack(side="left", padx=20)
        
        self.exercise_title = tk.Label(
            header,
            text="SELECT EXERCISE – LIVE",
            font=("Arial", 18, "bold"),
            bg="#2d2d2d",
            fg="#4CAF50"
        )
        self.exercise_title.pack(side="left", expand=True)
        
        # Split screen - 65% camera, 35% stats
        content_frame = tk.Frame(main_container, bg="#1a1a1a")
        content_frame.pack(fill="both", expand=True, side="top")
        
        # LEFT 65%: Camera feed
        self.camera_frame = tk.Frame(content_frame, bg="#000000")
        self.camera_frame.pack(side="left", fill="both", expand=True)
        self.camera_frame.pack_propagate(False)
        self.camera_frame.configure(width=520)  # 65% of 800
        
        # Camera label - fills entire camera frame
        self.camera_label = tk.Label(
            self.camera_frame,
            text="CAMERA",
            font=("Arial", 16),
            bg="#000000",
            fg="white"
        )
        self.camera_label.pack(fill="both", expand=True)
        
        # RIGHT 35%: Stats panels - 4 clean columns
        stats_container = tk.Frame(content_frame, bg="#1a1a1a")
        stats_container.pack(side="right", fill="both", expand=True)
        stats_container.configure(width=280)  # 35% of 800
        
        # Make stats scrollable for smaller screens
        canvas = tk.Canvas(stats_container, bg="#1a1a1a", highlightthickness=0)
        scrollbar = tk.Scrollbar(stats_container, orient="vertical", command=canvas.yview)
        stats_panel = tk.Frame(canvas, bg="#1a1a1a")
        
        stats_panel.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=stats_panel, anchor="nw", width=260)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=(10, 0))
        scrollbar.pack(side="right", fill="y")
        
        # Bind mouse wheel for scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        canvas.bind_all("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
        canvas.bind_all("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))
        
        # Exercise Title at top
        title_frame = tk.Frame(stats_panel, bg="#2d2d2d")
        title_frame.pack(fill="x", pady=(20, 15), padx=10)
        
        self.exercise_stats_title = tk.Label(
            title_frame,
            text="CHEST PRESS",
            font=("Arial", 25, "bold"),
            bg="#2d2d2d",
            fg="#4CAF50"
        )
        self.exercise_stats_title.pack(pady=5)
        
        # Remove side indicator - always show "RIGHT SIDE"
        self.side_indicator = tk.Label(
            title_frame,
            text="Fitpose",
            font=("Arial", 20),
            bg="#2d2d2d",
            fg="#FF9800"
        )
        self.side_indicator.pack(pady=(0, 10))
        
        # COLUMN 1: ELBOW ANGLE (or other joint)
        angle_frame = tk.Frame(stats_panel, bg="#2d2d2d", relief="flat", bd=2)
        angle_frame.pack(fill="x", pady=10, padx=10)
        
        tk.Label(
            angle_frame,
            text="ELBOW ANGLE",
            font=("Arial", 20, "bold"),
            bg="#2d2d2d",
            fg="white"
        ).pack(anchor="center", pady=(15, 10))
        
        self.angle_display = tk.Label(
            angle_frame,
            text="--°",
            font=("Arial", 38, "bold"),
            bg="#2d2d2d",
            fg="#FF9800"
        )
        self.angle_display.pack(anchor="center", pady=(0, 15))
        
        # COLUMN 2: TARGET RANGE
        target_frame = tk.Frame(stats_panel, bg="#2d2d2d", relief="flat", bd=2)
        target_frame.pack(fill="x", pady=10, padx=10)
        
        tk.Label(
            target_frame,
            text="TARGET RANGE",
            font=("Arial", 20, "bold"),
            bg="#2d2d2d",
            fg="white"
        ).pack(anchor="center", pady=(15, 10))
        
        self.target_label = tk.Label(
            target_frame,
            text="[ 70° – 160° ]",
            font=("Arial", 28, "bold"),
            bg="#2d2d2d",
            fg="#4CAF50"
        )
        self.target_label.pack(anchor="center", pady=(0, 15))
        
        # COLUMN 3: STATUS
        status_frame = tk.Frame(stats_panel, bg="#2d2d2d", relief="flat", bd=2)
        status_frame.pack(fill="x", pady=10, padx=10)
        
        tk.Label(
            status_frame,
            text="STATUS",
            font=("Arial", 20, "bold"),
            bg="#2d2d2d",
            fg="white"
        ).pack(anchor="center", pady=(15, 10))
        
        self.status_label = tk.Label(
            status_frame,
            text="Adjust position",
            font=("Arial", 20, "bold"),
            bg="#2d2d2d",
            fg="#F44336",
            wraplength=230,
            justify="center"
        )
        self.status_label.pack(anchor="center", pady=(0, 15))
        
        # COLUMN 4: REPS (Unified, not split by side)
        reps_frame = tk.Frame(stats_panel, bg="#2d2d2d", relief="flat", bd=2)
        reps_frame.pack(fill="x", pady=10, padx=10)
        
        tk.Label(
            reps_frame,
            text="REPS",
            font=("Arial", 20, "bold"),
            bg="#2d2d2d",
            fg="white"
        ).pack(anchor="center", pady=(15, 10))
        
        self.rep_label = tk.Label(
            reps_frame,
            text="0",
            font=("Arial", 51, "bold"),
            bg="#2d2d2d",
            fg="#4CAF50"
        )
        self.rep_label.pack(anchor="center", pady=(0, 10))
        
        # Reset Reps Button
        tk.Button(
            reps_frame,
            text="Reset Reps",
            font=("Arial", 16, "bold"),
            bg="#FF9800",
            fg="white",
            padx=20,
            pady=8,
            cursor="hand2",
            command=self.reset_reps
        ).pack(anchor="center", pady=(0, 15))
        
        # Visual Only note at bottom - simplified
        visual_frame = tk.Frame(stats_panel, bg="#2d2d2d")
        visual_frame.pack(fill="x", pady=(0, 20), padx=10)
        
        # Make stats panel responsive
        def configure_scroll_region(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(canvas.find_all()[0], width=canvas.winfo_width())
        
        canvas.bind("<Configure>", configure_scroll_region)
        
        # Bind window resize to adjust camera/stats proportions
        self.bind("<Configure>", self.on_window_resize)
    
    def update_display_side(self):
        """Update display - always shows right side data"""
        # Always show right side
        self.angle_display.config(text=f"{self.current_angle_right:.0f}°")
        self.rep_label.config(text=str(self.rep_count))
    
    def on_window_resize(self, event=None):
        """Adjust camera and stats frames on window resize"""
        if event and event.widget == self:
            total_width = self.winfo_width()
            if total_width > 100:  # Minimum reasonable width
                # Calculate 65%/35% split
                camera_width = int(total_width * 0.65)
                stats_width = total_width - camera_width
                
                # Update frame widths
                self.camera_frame.configure(width=camera_width)
                self.camera_frame.pack_info()  # Keep it packed
                
                # Find stats container and update its width
                for child in self.camera_frame.master.winfo_children():
                    if child != self.camera_frame:
                        child.configure(width=stats_width)
                        break
    
    def set_exercise(self, exercise_name):
        """Set exercise and start camera"""
        self.current_exercise = exercise_name
        self.exercise_title.config(text=f"{exercise_name.upper()} – LIVE")
        self.exercise_stats_title.config(text=exercise_name.upper())
        
        # Reset rep counting for new exercise
        self.reset_reps()
        
        # Get exercise configuration
        config = self.get_exercise_config()
        
        # Update UI with exercise-specific settings
        self.target_label.config(text=f"[ {config['min_angle']}° – {config['max_angle']}° ]")
        
        # Update angle title
        joint_display = config["joint"].upper()
        
        # Find and update the angle title label
        for widget in self.winfo_children():
            if isinstance(widget, tk.Frame):
                for child in widget.winfo_children():
                    if isinstance(child, tk.Canvas):
                        inner_frame = child.winfo_children()[0]
                        for w in inner_frame.winfo_children():
                            if isinstance(w, tk.Frame):
                                # Check if this is the angle frame
                                for label in w.winfo_children():
                                    if "ANGLE" in str(label.cget("text")):
                                        label.config(text=f"{joint_display} ANGLE")
                                        break
        
        # Set mock angles to starting position
        self.mock_angle_left = config.get("mock_start", 90)
        self.mock_angle_right = config.get("mock_start", 90)
        
        # Set initial status
        waiting_status = config["status_names"]["waiting"]
        self.status_label.config(text=waiting_status, fg="#FF9800")
        self.angle_display.config(text=f"{self.mock_angle_right}°")
        
        if not self.running:
            self.start_camera()
    
    def start_camera(self):
        """Start camera thread"""
        try:
            self.cap = cv2.VideoCapture(0)
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

            if self.cap.isOpened():
                self.running = True
                self.thread = threading.Thread(target=self.update_camera, daemon=True)
                self.thread.start()
        except:
            self.camera_label.config(text="Camera Error")
    
    def update_camera(self):
        """Camera update loop (optimized for Pi)"""
        self.frame_skip = 0  # initialize

        while self.running and self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                continue

            self.frame_skip += 1

            # Skip every other frame (huge speed boost)
            if self.frame_skip % 2 != 0:
                continue

            frame = cv2.flip(frame, 1)  # Mirror for user
            frame = self.process_frame(frame)

            # Convert to ImageTk
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(rgb)
            
            # Resize to fit camera frame (65% of screen)
            camera_width = self.camera_frame.winfo_width()
            camera_height = self.camera_frame.winfo_height()
            
            if camera_width > 1 and camera_height > 1:
                img = img.resize((camera_width, camera_height), Image.Resampling.LANCZOS)
            
            imgtk = ImageTk.PhotoImage(image=img)

            # Update label
            self.camera_label.config(image=imgtk)
            self.camera_label.image = imgtk

            time.sleep(0.01)

    def process_frame(self, frame):
        """Process frame with INDEPENDENT LEFT/RIGHT skeleton tracking"""
        h, w = frame.shape[:2]
        
        # Draw exercise name
        if self.current_exercise:
            config = self.get_exercise_config()
            cv2.putText(frame, f"{config['display_name']} - STARTED TRACKING", (20, 40),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        else:
            cv2.putText(frame, "SELECT EXERCISE", (20, 40),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        if MEDIAPIPE_AVAILABLE:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.pose.process(rgb)
            
            if results.pose_landmarks:
                # Draw INDEPENDENT skeletons (left and right separately)
                self.draw_independent_skeletons(frame, results.pose_landmarks)
                
                # Validate LEFT side
                feedback_left, angle_left, is_correct_left = self.validate_exercise_side(
                    results.pose_landmarks.landmark, side="left"
                )
                
                # Validate RIGHT side
                feedback_right, angle_right, is_correct_right = self.validate_exercise_side(
                    results.pose_landmarks.landmark, side="right"
                )
                
                # Update left side tracking
                self.after(0, self.update_left_side, angle_left, feedback_left, is_correct_left)
                
                # Update right side tracking
                self.after(0, self.update_right_side, angle_right, feedback_right, is_correct_right)
                
                # Update rep counting based on right side only
                self.after(0, self.update_rep_counting, angle_right, is_correct_right, feedback_right)
                
                # Update display with right side data
                self.after(0, self.update_display, angle_right, feedback_right, is_correct_right)

            else:
                self.after(0, lambda: self.status_label.config(
                    text="No person detected", fg="#FF9800"
                ))
        else:
            # Mock mode for both sides
            config = self.get_exercise_config()
            current_time = time.time()
            
            # Simulate a rep every 5 seconds for BOTH SIDES
            cycle = current_time % 5
            if cycle < 1.0:
                # Start position (1 second)
                self.mock_angle_left = config["mock_start"]
                self.mock_angle_right = config["mock_start"]
                mock_feedback = config["status_names"]["waiting"]
                mock_correct = False
            elif cycle < 2.5:
                # Movement into range (1.5 seconds)
                progress = (cycle - 1.0) / 1.5
                if config["direction"] in ["upward", "forward"]:
                    self.mock_angle_left = config["mock_start"] + progress * (config["max_angle"] - config["mock_start"])
                    self.mock_angle_right = config["mock_start"] + progress * (config["max_angle"] - config["mock_start"])
                else:
                    self.mock_angle_left = config["mock_start"] - progress * (config["mock_start"] - config["min_angle"])
                    self.mock_angle_right = config["mock_start"] - progress * (config["mock_start"] - config["min_angle"])
                
                mock_feedback = "adjust_position" if not (
                    config["min_angle"] <= self.mock_angle_left <= config["max_angle"]
                ) else "correct_position"
                mock_correct = config["min_angle"] <= self.mock_angle_left <= config["max_angle"]
            elif cycle < 3.5:
                # Hold in range (1 second)
                self.mock_angle_left = (config["min_angle"] + config["max_angle"]) / 2
                self.mock_angle_right = (config["min_angle"] + config["max_angle"]) / 2
                mock_feedback = "correct_position"
                mock_correct = True
            else:
                # Return to start (1.5 seconds)
                progress = (cycle - 3.5) / 1.5
                if config["direction"] in ["upward", "forward"]:
                    self.mock_angle_left = config["max_angle"] - progress * (config["max_angle"] - config["mock_start"])
                    self.mock_angle_right = config["max_angle"] - progress * (config["max_angle"] - config["mock_start"])
                else:
                    self.mock_angle_left = config["min_angle"] + progress * (config["mock_start"] - config["min_angle"])
                    self.mock_angle_right = config["min_angle"] + progress * (config["mock_start"] - config["min_angle"])
                
                mock_feedback = "adjust_position" if not (
                    (config["direction"] in ["upward", "forward"] and self.mock_angle_left < config["min_angle"]) or
                    (config["direction"] not in ["upward", "forward"] and self.mock_angle_left > config["max_angle"])
                ) else config["status_names"]["waiting"]
                mock_correct = False
            
            # Update both sides with mock data
            self.after(0, self.update_left_side, self.mock_angle_left, mock_feedback, mock_correct)
            self.after(0, self.update_right_side, self.mock_angle_right, mock_feedback, mock_correct)
            
            # Update rep counting based on right side only
            self.after(0, self.update_rep_counting, self.mock_angle_right, mock_correct, mock_feedback)
            
            # Update display with right side data
            self.after(0, self.update_display, self.mock_angle_right, mock_feedback, mock_correct)
            
            cv2.putText(frame, f"MOCK L: {self.mock_angle_left:.0f}° R: {self.mock_angle_right:.0f}°", 
                       (w-250, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        
        # Display unified rep info (not split by side)
        cv2.putText(frame, f"Reps: {self.rep_count}", (20, h-30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        cv2.putText(frame, f"", (20, h-60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 200, 0), 2)
        
        return frame
    
    def draw_independent_skeletons(self, frame, landmarks):
        """Draw INDEPENDENT left and right skeletons - NO MIRRORING"""
        if not self.current_exercise:
            return
            
        config = self.get_exercise_config()
        h, w = frame.shape[:2]
        
        # Different colors for left and right sides
        left_color = (0, 200, 255)  # Cyan for left
        right_color = (0, 255, 0)   # Green for right
        
        # ====== DRAW LEFT SIDE ======
        if "landmarks_left" in config:
            idx1, idx2, idx3 = config["landmarks_left"]
            
            # Check if left landmarks exist
            if len(landmarks.landmark) > max(idx1, idx2, idx3):
                # Get left side points
                x1 = int(landmarks.landmark[idx1].x * w)
                y1 = int(landmarks.landmark[idx1].y * h)
                x2 = int(landmarks.landmark[idx2].x * w)
                y2 = int(landmarks.landmark[idx2].y * h)
                x3 = int(landmarks.landmark[idx3].x * w)
                y3 = int(landmarks.landmark[idx3].y * h)
                
                # Calculate left side angle
                angle_left = self.calculate_angle(
                    landmarks.landmark[idx1],
                    landmarks.landmark[idx2],
                    landmarks.landmark[idx3]
                )
                
                # Draw left skeleton
                cv2.line(frame, (x1, y1), (x2, y2), left_color, 3)
                cv2.line(frame, (x2, y2), (x3, y3), left_color, 3)
                
                # Draw left joints
                cv2.circle(frame, (x1, y1), 8, (255, 0, 0), -1)   # Blue
                cv2.circle(frame, (x2, y2), 8, (0, 255, 0), -1)   # Green
                cv2.circle(frame, (x3, y3), 8, (0, 0, 255), -1)   # Red
                
                # Draw left angle arc
                self.draw_angle_arc(frame, (x1, y1), (x2, y2), (x3, y3), left_color)
                
                # Display left angle value
                cv2.putText(frame, f"L: {int(angle_left)}°", (x2 - 40, y2 - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        
        # ====== DRAW RIGHT SIDE ======
        if "landmarks_right" in config:
            idx1, idx2, idx3 = config["landmarks_right"]
            
            # Check if right landmarks exist
            if len(landmarks.landmark) > max(idx1, idx2, idx3):
                # Get right side points
                x1 = int(landmarks.landmark[idx1].x * w)
                y1 = int(landmarks.landmark[idx1].y * h)
                x2 = int(landmarks.landmark[idx2].x * w)
                y2 = int(landmarks.landmark[idx2].y * h)
                x3 = int(landmarks.landmark[idx3].x * w)
                y3 = int(landmarks.landmark[idx3].y * h)
                
                # Calculate right side angle
                angle_right = self.calculate_angle(
                    landmarks.landmark[idx1],
                    landmarks.landmark[idx2],
                    landmarks.landmark[idx3]
                )
                
                # Draw right skeleton
                cv2.line(frame, (x1, y1), (x2, y2), right_color, 3)
                cv2.line(frame, (x2, y2), (x3, y3), right_color, 3)
                
                # Draw right joints
                cv2.circle(frame, (x1, y1), 8, (255, 0, 0), -1)   # Blue
                cv2.circle(frame, (x2, y2), 8, (0, 255, 0), -1)   # Green
                cv2.circle(frame, (x3, y3), 8, (0, 0, 255), -1)   # Red
                
                # Draw right angle arc
                self.draw_angle_arc(frame, (x1, y1), (x2, y2), (x3, y3), right_color)
                
                # Display right angle value
                cv2.putText(frame, f"R: {int(angle_right)}°", (x2 + 15, y2 - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
    
    def draw_angle_arc(self, frame, a, b, c, color=(0, 255, 0)):
        """Draw angle arc between three points"""
        # Calculate vectors
        ba = np.array([a[0] - b[0], a[1] - b[1]])
        bc = np.array([c[0] - b[0], c[1] - b[1]])
        
        # Calculate angle in radians
        cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
        cosine_angle = np.clip(cosine_angle, -1.0, 1.0)
        angle_rad = np.arccos(cosine_angle)
        
        # Calculate start and end angles
        start_angle = np.degrees(np.arctan2(ba[1], ba[0]))
        end_angle = np.degrees(np.arctan2(bc[1], bc[0]))
        
        # Draw the arc
        radius = 30
        cv2.ellipse(frame, b, (radius, radius), 0, start_angle, end_angle, 
                   (255, 255, 0), 2)  # Yellow for angle arc
    
    def update_left_side(self, angle, feedback, is_correct):
        """Update left side data"""
        self.current_angle_left = angle
        
        # Store left side status
        self.left_feedback = feedback
        self.left_is_correct = is_correct
    
    def update_right_side(self, angle, feedback, is_correct):
        """Update right side data"""
        self.current_angle_right = angle
        
        # Store right side status
        self.right_feedback = feedback
        self.right_is_correct = is_correct
    
    def update_display(self, angle, feedback, is_correct):
        """Update display with right side data"""
        # Update angle display
        self.angle_display.config(text=f"{angle:.0f}°")
        
        # Update rep count display
        self.rep_label.config(text=str(self.rep_count))
        
        # Status colors and texts
        status_colors = {
            "waiting_for_lift": "#FF9800",
            "waiting_for_press": "#FF9800",
            "waiting_for_pull": "#FF9800",
            "waiting_for_curl": "#FF9800",
            "waiting_for_extension": "#FF9800",
            "adjust_position": "#F44336",
            "correct_position": "#4CAF50"
        }
        
        status_texts = {
            "waiting_for_lift": "Arms down - Ready to lift",
            "waiting_for_press": "Ready to press",
            "waiting_for_pull": "Arms up - Ready to pull",
            "waiting_for_curl": "Arms extended - Ready to curl",
            "waiting_for_extension": "Bent forward - Ready to extend",
            "adjust_position": "Adjust position",
            "correct_position": "Good form - Hold steady"
        }
        
        if feedback in status_colors:
            color = status_colors[feedback]
            text = status_texts.get(feedback, feedback)
        else:
            color = "#4CAF50" if is_correct else "#F44336"
            text = feedback
            
        self.status_label.config(text=text, fg=color)
    
    def update_rep_counting(self, angle, is_correct, feedback):
        """Unified rep counting logic based on right side only"""
        if not self.current_exercise:
            return
            
        config = self.get_exercise_config()
        min_angle = config["min_angle"]
        max_angle = config["max_angle"]
        start_threshold = config["start_threshold"]
        current_time = time.time()
        
        # Check if we're in start position based on exercise direction
        is_start_position = False
        if config["direction"] in ["upward", "forward"]:
            is_start_position = angle < start_threshold
        else:
            is_start_position = angle > start_threshold
        
        # Check if we're in valid range
        is_in_range = min_angle <= angle <= max_angle
        
        # STATE MACHINE LOGIC
        if self.rep_state == "waiting":
            if is_start_position:
                pass
            elif is_in_range and is_correct:
                self.rep_state = "moving"
                self.hold_start_time = None
        
        elif self.rep_state == "moving":
            if is_in_range and is_correct:
                if self.hold_start_time is None:
                    self.hold_start_time = current_time
                
                if current_time - self.hold_start_time >= self.hold_duration:
                    self.rep_state = "in_range"
            elif is_start_position:
                self.rep_state = "waiting"
                self.hold_start_time = None
        
        elif self.rep_state == "in_range":
            if is_in_range and is_correct:
                pass
            elif is_start_position:
                self.rep_state = "returning"
            else:
                self.rep_state = "waiting"
                self.hold_start_time = None
        
        elif self.rep_state == "returning":
            if is_start_position:
                if current_time - self.last_cycle_time > self.rep_debounce:
                    self.rep_count += 1
                    self.last_cycle_time = current_time
                    
                    # Visual feedback
                    self.flash_rep_count()
                    
                    self.rep_state = "completed"
                    
                    self.after(800, self.reset_to_waiting)
            elif is_in_range and is_correct:
                self.rep_state = "in_range"
            else:
                self.rep_state = "waiting"
                self.hold_start_time = None
        
        elif self.rep_state == "completed":
            pass
    
    def reset_to_waiting(self):
        """Reset state to waiting for next rep"""
        self.rep_state = "waiting"
        self.hold_start_time = None
        
        # Update status to waiting
        if self.current_exercise:
            config = self.get_exercise_config()
            waiting_status = config["status_names"]["waiting"]
            self.status_label.config(text=waiting_status, fg="#FF9800")
    
    def flash_rep_count(self):
        """Flash the rep count to indicate successful rep"""
        original_color = self.rep_label.cget("fg")
        original_bg = self.rep_label.cget("bg")
        
        # Flash yellow 3 times
        for i in range(3):
            self.after(i * 200, lambda: self.rep_label.config(fg="#FFFF00", bg="#2d2d2d"))
            self.after(i * 200 + 100, lambda: self.rep_label.config(fg=original_color, bg="#2d2d2d"))
    
    def reset_reps(self):
        """Reset rep counter to 0"""
        self.rep_count = 0
        self.rep_state = "waiting"
        self.hold_start_time = None
        self.last_cycle_time = 0
        self.rep_label.config(text="0")
        
        if self.current_exercise:
            config = self.get_exercise_config()
            waiting_status = config["status_names"]["waiting"]
            self.status_label.config(text=waiting_status, fg="#FF9800")
    
    def stop_and_go_back(self):
        """Stop camera and return"""
        self.running = False
        if self.cap:
            self.cap.release()
        self.controller.show_frame("ProcedurePage")