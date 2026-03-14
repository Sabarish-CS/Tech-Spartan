"""
Procedure Page - Shows exercise instructions before starting camera
BACK BUTTON ABOVE IMAGE AREA
White background design for ALL exercises
"""
import tkinter as tk
from PIL import Image, ImageTk
import config
import os

class ProcedurePage(tk.Frame):
    """Page showing exercise procedure before starting monitoring"""
    
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller
        self.configure(bg=config.COLORS["dark"])
        
        # Current exercise
        self.current_exercise = None
        
        # Image handling
        self.current_photo = None  # Keep reference to prevent garbage collection
        self.original_image = None
        
        # UI setup with back button above image
        self.create_ui_with_white_background()
        
        # Bind resize event to adjust image
        self.bind("<Configure>", self._on_window_resize)
        
    def create_ui_with_white_background(self):
        """Create layout with white background in image area for ALL exercises"""
        # MAIN CONTAINER
        main_container = tk.Frame(self, bg=config.COLORS["dark"])
        main_container.pack(fill="both", expand=True)
        
        # Configure 50/50 columns
        main_container.grid_columnconfigure(0, weight=1, uniform="half")  # Left - 50%
        main_container.grid_columnconfigure(1, weight=1, uniform="half")  # Right - 50%
        main_container.grid_rowconfigure(0, weight=1)
        
        # =========== LEFT SIDE: BACK BUTTON + IMAGE (50%) ===========
        left_frame = tk.Frame(main_container, bg="#000000")
        left_frame.grid(row=0, column=0, sticky="nsew")
        
        # Configure 3 rows for consistent layout across all exercises
        left_frame.grid_rowconfigure(0, weight=0)   # Top section - Back button area (black)
        left_frame.grid_rowconfigure(1, weight=0)   # Exercise title area (black)
        left_frame.grid_rowconfigure(2, weight=1)   # Middle section - Image area (WHITE for ALL exercises)
        left_frame.grid_rowconfigure(3, weight=0)   # Bottom section - "Exercise Image" label (black)
        left_frame.grid_columnconfigure(0, weight=1)
        
        # TOP SECTION: Back button area (BLACK BACKGROUND)
        top_frame = tk.Frame(left_frame, bg="#000000", height=60)
        top_frame.grid(row=0, column=0, sticky="ew")
        top_frame.grid_propagate(False)
        top_frame.grid_columnconfigure(0, weight=1)
        
        # BACK BUTTON - WHITE with BLACK TEXT for ALL exercises
        self.back_btn = tk.Button(
            top_frame,
            text="← BACK TO EXERCISES",
            font=("Arial", 20, "bold"),
            bg="white",
            fg="black",
            bd=0,
            cursor="hand2",
            padx=20,
            pady=10,
            command=lambda: self.controller.show_frame("GymLayoutPage")
        )
        self.back_btn.pack(side="left", padx=30)
        
        # EXERCISE TITLE SECTION (BLACK BACKGROUND)
        title_frame = tk.Frame(left_frame, bg="#000000", height=60)
        title_frame.grid(row=1, column=0, sticky="ew")
        title_frame.grid_propagate(False)
        title_frame.grid_columnconfigure(0, weight=1)
        
        # Exercise title label (white text on black background)
        self.exercise_title_label = tk.Label(
            title_frame,
            text="",
            font=("Arial", 26, "bold"),
            bg="#000000",
            fg="white",
            anchor="center"
        )
        self.exercise_title_label.grid(row=0, column=0, sticky="nsew", padx=20, pady=10)
        
        # MIDDLE SECTION: IMAGE AREA (WHITE BACKGROUND for ALL exercises)
        self.image_container = tk.Frame(
            left_frame,
            bg="white",  # WHITE for ALL exercises
            relief="flat",
            highlightthickness=0
        )
        self.image_container.grid(row=2, column=0, sticky="nsew")
        self.image_container.grid_rowconfigure(0, weight=1)
        self.image_container.grid_columnconfigure(0, weight=1)
        
        # Image label - CENTERED in white background
        self.image_label = tk.Label(
            self.image_container,
            bg="white",
            justify="center"
        )
        self.image_label.grid(row=0, column=0, sticky="nsew")
        
        # BOTTOM SECTION: "Exercise Image" label (BLACK BACKGROUND)
        bottom_frame = tk.Frame(left_frame, bg="#000000", height=50)
        bottom_frame.grid(row=3, column=0, sticky="ew")
        bottom_frame.grid_propagate(False)
        bottom_frame.grid_columnconfigure(0, weight=1)
        
        self.bottom_label = tk.Label(
            bottom_frame,
            text="Exercise Image",
            font=("Arial", 16),
            bg="#000000",
            fg="white",
            anchor="center"
        )
        self.bottom_label.grid(row=0, column=0, sticky="nsew")
        
        # =========== RIGHT SIDE: CONTENT (50%) ===========
        right_frame = tk.Frame(main_container, bg=config.COLORS["secondary"])
        right_frame.grid(row=0, column=1, sticky="nsew")
        
        # Configure grid for right side
        right_frame.grid_rowconfigure(0, weight=0)  # Exercise name
        right_frame.grid_rowconfigure(1, weight=0)  # Divider line
        right_frame.grid_rowconfigure(2, weight=0)  # Joints
        right_frame.grid_rowconfigure(3, weight=1)  # Steps
        right_frame.grid_rowconfigure(4, weight=0)  # Button
        right_frame.grid_columnconfigure(0, weight=1)
        
        # =========== EXERCISE NAME AT TOP ===========
        title_frame_right = tk.Frame(right_frame, bg=config.COLORS["secondary"])
        title_frame_right.grid(row=0, column=0, sticky="ew", padx=30, pady=(40, 20))
        
        self.exercise_title = tk.Label(
            title_frame_right,
            text="SELECT EXERCISE",
            font=("Arial", 33, "bold"),
            bg=config.COLORS["secondary"],
            fg=config.COLORS["accent"],
            anchor="w"
        )
        self.exercise_title.pack(anchor="w")
        
        # =========== DIVIDER LINE - EXTENDS FULL WIDTH ===========
        divider_frame = tk.Frame(right_frame, bg=config.COLORS["secondary"])
        divider_frame.grid(row=1, column=0, sticky="ew", padx=30, pady=(0, 20))
        tk.Frame(divider_frame, bg="#4CAF50", height=3).pack(fill="x")
        
        # =========== JOINTS ===========
        joints_frame = tk.Frame(right_frame, bg=config.COLORS["secondary"])
        joints_frame.grid(row=2, column=0, sticky="ew", padx=30, pady=(0, 20))
        
        joints_title = tk.Label(
            joints_frame,
            text="JOINTS INVOLVED",
            font=("Arial", 21, "bold"),
            bg=config.COLORS["secondary"],
            fg=config.COLORS["text_secondary"],
            anchor="w"
        )
        joints_title.pack(anchor="w", pady=(0, 10))
        
        self.joints_label = tk.Label(
            joints_frame,
            text="--",
            font=("Arial", 18),
            bg=config.COLORS["primary"],
            fg="white",
            anchor="w",
            justify="left",
            padx=20,
            pady=15
        )
        self.joints_label.pack(fill="x")
        
        # =========== PROCEDURE STEPS ===========
        steps_container = tk.Frame(right_frame, bg=config.COLORS["secondary"])
        steps_container.grid(row=3, column=0, sticky="nsew", padx=30, pady=(0, 20))
        steps_container.grid_rowconfigure(0, weight=1)
        steps_container.grid_columnconfigure(0, weight=1)
        
        # Steps frame
        steps_frame = tk.Frame(
            steps_container,
            bg=config.COLORS["primary"],
            relief="flat"
        )
        steps_frame.grid(row=0, column=0, sticky="nsew")
        steps_frame.grid_rowconfigure(1, weight=1)
        steps_frame.grid_columnconfigure(0, weight=1)
        
        # Steps title
        steps_title = tk.Label(
            steps_frame,
            text="PROCEDURE STEPS",
            font=("Arial", 22, "bold"),
            bg=config.COLORS["primary"],
            fg=config.COLORS["text_secondary"],
            anchor="w"
        )
        steps_title.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        
        # Steps text
        self.steps_text = tk.Text(
            steps_frame,
            font=("Arial", 18),
            bg=config.COLORS["primary"],
            fg="white",
            wrap="word",
            relief="flat",
            borderwidth=0,
            padx=20,
            pady=10,
            spacing1=8,
            spacing3=4,
            height=8
        )
        self.steps_text.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        
        # Default text
        self.steps_text.insert("1.0", "1. Select an exercise\n\n")
        self.steps_text.insert("end", "2. View procedure\n\n")
        self.steps_text.insert("end", "3. Start monitoring")
        self.steps_text.config(state="disabled")
        
        # =========== START BUTTON ===========
        button_frame = tk.Frame(right_frame, bg=config.COLORS["secondary"])
        button_frame.grid(row=4, column=0, sticky="ew", padx=30, pady=(0, 40))
        
        self.start_btn = tk.Button(
            button_frame,
            text="START MONITORING →",
            font=("Arial", 18, "bold"),
            bg="#4CAF50",
            fg="white",
            padx=40,
            pady=20,
            cursor="hand2",
            command=self.start_monitoring,
            state="disabled"
        )
        self.start_btn.pack(fill="x")
    
    def _get_image_path(self, exercise_name):
        """Get the path to the exercise image file"""
        # Convert exercise name to lowercase with underscores
        image_name = exercise_name.lower().replace(" ", "_")
        
        # Try multiple possible locations and extensions
        possible_paths = [
            f"assets/images/{image_name}.png",
            f"assets/images/{image_name}.jpg",
            f"assets/images/{image_name}.webp",
            f"assets/images/{image_name}.jpeg",
            f"../assets/images/{image_name}.png",
            f"../assets/images/{image_name}.webp",
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        
        return None
    
    def _load_and_display_image(self, exercise_name):
        """Load and display the exercise image with proper aspect ratio"""
        # ALWAYS use white background for image area (for ALL exercises)
        self.image_container.config(bg="white")
        self.image_label.config(bg="white")
        
        # Update exercise title on left side (white text on black background)
        self.exercise_title_label.config(
            text=exercise_name.upper(),
            bg="#000000",
            fg="white"
        )
        
        # Always show "Exercise Image" label at bottom
        self.bottom_label.config(
            text="Exercise Image",
            bg="#000000",
            fg="white"
        )
        
        # Back button is ALWAYS white with black text for ALL exercises
        self.back_btn.config(bg="white", fg="black")
        
        image_path = self._get_image_path(exercise_name)
        
        if not image_path or not os.path.exists(image_path):
            # Fallback to text if image not found
            fallback_text = f"{exercise_name.upper()}\n\n🖼️\nExercise Image"
            self.image_label.config(
                text=fallback_text,
                font=("Arial", 28, "bold"),
                fg="black",  # Black text on white background
                bg="white"
            )
            return
        
        try:
            # Load the image
            self.original_image = Image.open(image_path)
            self._resize_and_display_image()
        except Exception as e:
            print(f"Error loading image {image_path}: {e}")
            # Fallback to text
            self.image_label.config(
                text=f"{exercise_name.upper()}\n\n🖼️\nImage Not Available",
                font=("Arial", 24, "bold"),
                fg="black",  # Black text on white background
                bg="white"
            )
    
    def _resize_and_display_image(self):
        """Resize image to fit container while preserving aspect ratio"""
        if not self.original_image:
            return
        
        # Get container dimensions
        container_width = self.image_container.winfo_width()
        container_height = self.image_container.winfo_height()
        
        # If container hasn't been rendered yet, use default size
        if container_width < 10 or container_height < 10:
            container_width = 400  # Default width
            container_height = 300  # Default height
        
        # Calculate new dimensions preserving aspect ratio
        original_width, original_height = self.original_image.size
        width_ratio = container_width / original_width
        height_ratio = container_height / original_height
        
        # Use the smaller ratio to fit within container
        ratio = min(width_ratio, height_ratio)
        
        # Calculate new dimensions
        new_width = int(original_width * ratio)
        new_height = int(original_height * ratio)
        
        # Ensure minimum dimensions
        new_width = max(new_width, 100)
        new_height = max(new_height, 100)
        
        # Resize image with high-quality filter
        resized_image = self.original_image.resize(
            (new_width, new_height), 
            Image.Resampling.LANCZOS
        )
        
        # Convert to PhotoImage
        self.current_photo = ImageTk.PhotoImage(resized_image)
        
        # Update the label with white background
        self.image_label.config(
            image=self.current_photo,
            text="",  # Clear any text
            compound="center",
            bg="white"  # Always white background
        )
    
    def _on_window_resize(self, event=None):
        """Handle window resize event to adjust image size"""
        if self.original_image and self.current_exercise:
            self._resize_and_display_image()
    
    def set_exercise(self, exercise_name):
        """Set exercise and update UI"""
        self.current_exercise = exercise_name
        
        # Get exercise configuration
        exercise_config = self.get_exercise_config(exercise_name)
        
        # Update right side exercise title
        self.exercise_title.config(text=exercise_name.upper())
        
        # Update joints
        joints = exercise_config.get("joints", "Shoulders, Elbows")
        self.joints_label.config(text=joints)
        
        # Load and display exercise image (with white background)
        self._load_and_display_image(exercise_name)
        
        # Update steps
        steps = exercise_config.get("steps", [])
        self.steps_text.config(state="normal")
        self.steps_text.delete("1.0", "end")
        
        for i, step in enumerate(steps[:5], 1):
            self.steps_text.insert("end", f"{i}. {step}\n\n")
        
        self.steps_text.config(state="disabled")
        
        # Enable start button
        self.start_btn.config(
            state="normal", 
            text=f"START {exercise_name.upper()} →"
        )
        
        # Schedule image resize after UI is updated
        self.after(100, self._resize_and_display_image)
    
    def get_exercise_config(self, exercise_name):
        """Get configuration for specific exercise"""
        configs = {
            "Chest Press": {
                "joints": "Shoulders, Elbows",
                "steps": [
                    "Sit upright with back against pad",
                    "Grip handles at chest level",
                    "Push handles forward until arms extend",
                    "Keep elbows slightly bent at extension",
                    "Slowly return to starting position"
                ]
            },
            "Shoulder Press": {
                "joints": "Shoulders, Elbows",
                "steps": [
                    "Sit with back straight against pad",
                    "Adjust seat so handles at shoulder height",
                    "Grip handles with palms facing forward",
                    "Press upward in controlled motion",
                    "Extend arms fully without locking elbows"
                ]
            },
            "Lat Pulldown": {
                "joints": "Shoulders, Elbows",
                "steps": [
                    "Sit with thighs under knee pads",
                    "Grip bar wider than shoulder width",
                    "Lean back slightly (about 30 degrees)",
                    "Pull bar down to upper chest level",
                    "Squeeze shoulder blades together"
                ]
            },
            "Seated Row": {
                "joints": "Shoulders, Elbows",
                "steps": [
                    "Sit with feet braced against platform",
                    "Grip handles with neutral grip",
                    "Keep back straight, chest up",
                    "Pull handles toward torso",
                    "Squeeze shoulder blades together"
                ]
            },
            "Leg Press": {
                "joints": "Hips, Knees",
                "steps": [
                    "Sit with back firmly against seat",
                    "Place feet shoulder-width apart",
                    "Release safety handles or latches",
                    "Press through heels to extend legs",
                    "Do not lock knees at full extension"
                ]
            },
            "Leg Extension": {
                "joints": "Hips, Knees",
                "steps": [
                    "Sit with back against padded seat",
                    "Position ankles behind roller pads",
                    "Extend legs fully against resistance",
                    "Squeeze quadriceps at full extension",
                    "Lower weight slowly with control"
                ]
            },
            "Leg Curl": {
                "joints": "Hips, Knees",
                "steps": [
                    "Lie face down on the machine",
                    "Position heels under roller pads",
                    "Curl legs upward toward glutes",
                    "Squeeze hamstrings at peak",
                    "Lower weight slowly with control"
                ]
            },
            "Biceps Curl": {
                "joints": "Elbows, Wrists",
                "steps": [
                    "Sit with chest against the pad",
                    "Grip handles with underhand grip",
                    "Position elbows on the pad",
                    "Curl handles upward toward shoulders",
                    "Squeeze biceps at peak contraction"
                ]
            },
            "Triceps Pushdown": {
                "joints": "Elbows, Wrists",
                "steps": [
                    "Stand facing the cable machine",
                    "Grip bar with palms facing down",
                    "Keep elbows close to sides",
                    "Push bar down until arms extend",
                    "Squeeze triceps at bottom position"
                ]
            },
            "Pec Deck": {
                "joints": "Shoulders, Elbows",
                "steps": [
                    "Sit with back against pad",
                    "Place forearms on pads",
                    "Adjust height for elbow alignment",
                    "Bring arms together in front",
                    "Squeeze chest muscles at peak"
                ]
            },
            "Ab Crunch Machine": {
                "joints": "Hips, Shoulders",
                "steps": [
                    "Sit with back against pad",
                    "Position chest under pads",
                    "Place hands on handles",
                    "Crunch forward using abs",
                    "Exhale during contraction"
                ]
            },
            "Back Extension": {
                "joints": "Hips, Shoulders",
                "steps": [
                    "Position hips against pad",
                    "Place heels under roller",
                    "Cross arms over chest",
                    "Lower torso toward floor",
                    "Extend back to neutral position"
                ]
            }
        }
        
        default_config = {
            "joints": "Multiple Joints",
            "steps": [
                "Adjust machine to fit your body",
                "Maintain proper posture throughout",
                "Perform controlled movements",
                "Use appropriate weight",
                "Complete full range of motion"
            ]
        }
        
        return configs.get(exercise_name, default_config)
    
    def start_monitoring(self):
        """Navigate to camera page IMMEDIATELY - optimized for instant response"""
        if self.current_exercise:
            # CRITICAL CHANGE: First switch page immediately, THEN start camera
            # This ensures UI responds within 1 second
            self.controller.show_frame("CameraPage")
            
            # Pass exercise data to camera page if controller supports it
            if hasattr(self.controller, 'set_current_exercise'):
                self.controller.set_current_exercise(self.current_exercise)
            
            # Start camera AFTER page is visible (non-blocking)
            self.controller.start_camera()

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Procedure Page - White Background for ALL Exercises")
    root.state('zoomed')
    
    class TestController:
        def show_frame(self, frame_name):
            print(f"Would show: {frame_name}")
        def start_camera(self):
            print("Would start camera")
    
    app = ProcedurePage(root, TestController())
    app.pack(fill="both", expand=True)
    app.set_exercise("Chest Press")
    
    root.mainloop()