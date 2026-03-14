"""
Gym Layout Selection Page - 6 Exercises Only (2×3 Grid)
"""
import tkinter as tk
import config

class GymLayoutPage(tk.Frame):
    """Exercise selection interface with 2×3 grid layout"""
    
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller
        self.configure(bg=config.COLORS["dark"])
        
        # 6 EXERCISES ONLY
        self.exercises = [
            {
                "name": "Chest Press",
                "icon": "💪",
                "joints": "Shoulders, Elbows",
                "description": "Push handles forward",
                "color": "#4CAF50"
            },
            {
                "name": "Shoulder Press",
                "icon": "🏋️",
                "joints": "Shoulders, Elbows",
                "description": "Press upward",
                "color": "#2196F3"
            },
            {
                "name": "Lat Pulldown",
                "icon": "⬇️",
                "joints": "Shoulders, Elbows",
                "description": "Pull bar down",
                "color": "#FF9800"
            },
            {
                "name": "Leg Press",
                "icon": "🦵",
                "joints": "Hips, Knees",
                "description": "Press platform",
                "color": "#9C27B0"
            },
            {
                "name": "Biceps Curl",
                "icon": "💪",
                "joints": "Elbows, Wrists",
                "description": "Curl handles up",
                "color": "#4CAF50"
            },
            {
                "name": "Back Extension",
                "icon": "🙆",
                "joints": "Hips, Shoulders",
                "description": "Extend back",
                "color": "#2196F3"
            }
        ]
        
        self.create_header()
        self.create_exercise_grid()
    
    def create_header(self):
        """Create header with title"""
        header_frame = tk.Frame(self, bg=config.COLORS["primary"], height=100)
        header_frame.pack(fill="x", side="top")
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="🏋️‍♂️ SELECT EXERCISE",
            font=("Arial", 33, "bold"),
            fg=config.COLORS["accent"],
            bg=config.COLORS["primary"]
        )
        title_label.pack(pady=(20, 5))
        
        subtitle_label = tk.Label(
            header_frame,
            text="Click to view procedure",
            font=("Arial", 20),
            fg=config.COLORS["text_secondary"],
            bg=config.COLORS["primary"]
        )
        subtitle_label.pack(pady=(0, 10))
    
    def create_exercise_grid(self):
        """Create 2×3 grid (2 rows, 3 columns)"""
        main_container = tk.Frame(self, bg=config.COLORS["dark"])
        main_container.pack(fill="both", expand=True, padx=20, pady=10)
        
        rows = 2
        cols = 3
        
        for i in range(rows):
            main_container.grid_rowconfigure(i, weight=1)
        for j in range(cols):
            main_container.grid_columnconfigure(j, weight=1)
        
        for row in range(rows):
            for col in range(cols):
                index = row * cols + col
                if index < len(self.exercises):
                    exercise = self.exercises[index]
                    self.create_exercise_card(main_container, exercise, row, col)
        
        footer_frame = tk.Frame(self, bg=config.COLORS["dark"], height=40)
        footer_frame.pack(side="bottom", fill="x")
        
        footer_label = tk.Label(
            footer_frame,
            text="Total: 6 Exercises • Click any card to continue →",
            font=("Arial", 16, "italic"),
            fg=config.COLORS["text_secondary"],
            bg=config.COLORS["dark"]
        )
        footer_label.pack(pady=10)
    
    def create_exercise_card(self, parent, exercise, row, col):
        """Create individual exercise card with enhanced clickable area"""
        # Create an outer frame for the entire card area
        card_outer = tk.Frame(
            parent,
            bg=config.COLORS["dark"],  # Same as background
            cursor="hand2"
        )
        card_outer.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        
        # Create the visible card frame inside the outer frame
        card_frame = tk.Frame(
            card_outer,
            bg=config.COLORS["primary"],
            relief="raised",
            borderwidth=2,
            cursor="hand2"
        )
        card_frame.pack(fill="both", expand=True)
        
        # Make the entire outer frame clickable (including padding area)
        card_outer.bind("<Button-1>", 
                       lambda e, ex=exercise["name"]: self.select_exercise(ex))
        
        # Also make the card frame clickable
        card_frame.bind("<Button-1>", 
                       lambda e, ex=exercise["name"]: self.select_exercise(ex))
        
        # Content
        content_frame = tk.Frame(card_frame, bg=config.COLORS["primary"])
        content_frame.pack(fill="both", expand=True, padx=20, pady=15)
        
        # Make content frame clickable
        content_frame.bind("<Button-1>", 
                          lambda e, ex=exercise["name"]: self.select_exercise(ex))
        
        # Icon
        icon_label = tk.Label(
            content_frame,
            text=exercise["icon"],
            font=("Arial", 40),
            bg=config.COLORS["primary"],
            fg="white",
            cursor="hand2"
        )
        icon_label.pack(pady=(0, 15))
        icon_label.bind("<Button-1>", 
                       lambda e, ex=exercise["name"]: self.select_exercise(ex))
        
        # Name
        name_label = tk.Label(
            content_frame,
            text=exercise["name"],
            font=("Arial", 20, "bold"),
            bg=config.COLORS["primary"],
            fg="white",
            cursor="hand2"
        )
        name_label.pack(pady=(0, 5))
        name_label.bind("<Button-1>", 
                       lambda e, ex=exercise["name"]: self.select_exercise(ex))
        
        # Joints
        joints_label = tk.Label(
            content_frame,
            text=f"Joints: {exercise['joints']}",
            font=("Arial", 16),
            bg=config.COLORS["primary"],
            fg=config.COLORS["text_secondary"],
            cursor="hand2"
        )
        joints_label.pack(pady=(0, 10))
        joints_label.bind("<Button-1>", 
                         lambda e, ex=exercise["name"]: self.select_exercise(ex))
        
        # Divider
        divider = tk.Frame(content_frame, bg="#37474F", height=1, cursor="hand2")
        divider.pack(fill="x", pady=(0, 10))
        divider.bind("<Button-1>", 
                    lambda e, ex=exercise["name"]: self.select_exercise(ex))
        
        # Description
        desc_label = tk.Label(
            content_frame,
            text=exercise["description"],
            font=("Arial", 16),
            bg=config.COLORS["primary"],
            fg="#E0E0E0",
            cursor="hand2"
        )
        desc_label.pack(pady=(0, 15))
        desc_label.bind("<Button-1>", 
                       lambda e, ex=exercise["name"]: self.select_exercise(ex))
        
        # Click indicator
        click_label = tk.Label(
            content_frame,
            text="CLICK TO VIEW →",
            font=("Arial", 15, "bold"),
            bg=config.COLORS["primary"],
            fg=exercise["color"],
            cursor="hand2"
        )
        click_label.pack()
        click_label.bind("<Button-1>", 
                        lambda e, ex=exercise["name"]: self.select_exercise(ex))
        
        # Hover effect - applied to all frames and labels
        def apply_hover_enter(widgets):
            for widget in widgets:
                if isinstance(widget, tk.Frame):
                    widget.config(bg=exercise["color"])
                else:
                    widget.config(bg=exercise["color"])
        
        def apply_hover_leave(widgets):
            for widget in widgets:
                if isinstance(widget, tk.Frame):
                    widget.config(bg=config.COLORS["primary"])
                else:
                    if widget == click_label:
                        widget.config(bg=config.COLORS["primary"], fg=exercise["color"])
                    else:
                        widget.config(bg=config.COLORS["primary"])
        
        # Collect all widgets for hover effect
        all_widgets = [card_frame, content_frame, icon_label, name_label, 
                      joints_label, divider, desc_label, click_label]
        
        # Apply hover effect to all widgets
        for widget in all_widgets:
            widget.bind("<Enter>", 
                       lambda e, w=all_widgets: apply_hover_enter(w))
            widget.bind("<Leave>", 
                       lambda e, w=all_widgets: apply_hover_leave(w))
        
        # Make sure the outer frame also gets hover effect
        card_outer.bind("<Enter>", 
                       lambda e, w=all_widgets: apply_hover_enter(w))
        card_outer.bind("<Leave>", 
                       lambda e, w=all_widgets: apply_hover_leave(w))
    
    def select_exercise(self, exercise_name):
        """Navigate to procedure page"""
        print(f"✓ Selected: {exercise_name}")
        self.controller.set_exercise(exercise_name)