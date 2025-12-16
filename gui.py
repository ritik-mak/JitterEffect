#!/usr/bin/env python3
"""
GUI Application for Effect-01 Video Renderer

Provides a user-friendly graphical interface for:
- Browsing and selecting input/output video files
- Configuring all rendering parameters
- Running the video effect renderer
- Viewing progress and status messages
"""

from __future__ import annotations

import logging
import threading
from pathlib import Path
from tkinter import Tk, Frame, Label, Entry, Button, Scale, Spinbox, Checkbutton, IntVar, BooleanVar
from tkinter import filedialog, messagebox, scrolledtext
import tkinter as tk

from src.main_logic import render_tracked_effect


# Setup logging to display in GUI
class GUIHandler(logging.Handler):
    """Custom logging handler that writes to a tkinter Text widget."""
    
    def __init__(self, text_widget):
        super().__init__()
        self.text_widget = text_widget
    
    def emit(self, record):
        """Emit a log record by appending to the text widget."""
        log_entry = self.format(record)
        self.text_widget.insert(tk.END, log_entry + "\n")
        self.text_widget.see(tk.END)  # Auto-scroll to bottom
        self.text_widget.update()


class EffectRendererGUI:
    """Main GUI Application for the Effect-01 video renderer."""
    
    def __init__(self, root):
        """Initialize the GUI application."""
        self.root = root
        self.root.title("Effect-01 Video Renderer")
        self.root.geometry("900x1000")
        self.root.resizable(True, True)
        
        # Variables to store parameter values
        self.input_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.fps_value = tk.DoubleVar(value=0.0)
        self.life_frames = tk.IntVar(value=10)
        self.pts_per_beat = tk.IntVar(value=20)
        self.ambient_rate = tk.DoubleVar(value=5.0)
        self.jitter_px = tk.DoubleVar(value=0.5)
        self.min_size = tk.IntVar(value=10)
        self.max_size = tk.IntVar(value=30)
        self.neighbor_links = tk.IntVar(value=3)
        self.orb_fast_threshold = tk.IntVar(value=20)
        self.bell_width = tk.DoubleVar(value=4.0)
        self.seed_value = tk.StringVar(value="")
        self.use_fps = BooleanVar(value=False)
        
        # Status flag
        self.is_running = False
        
        # Build the GUI
        self._build_gui()
    
    def _build_gui(self):
        """Build all GUI components."""
        # Main container with scrollbar
        main_frame = Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = Label(main_frame, text="Effect-01 Video Renderer", font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # === FILE SELECTION SECTION ===
        file_frame = Frame(main_frame, relief=tk.SUNKEN, borderwidth=2)
        file_frame.pack(fill=tk.X, pady=10)
        
        Label(file_frame, text="FILE SELECTION", font=("Arial", 12, "bold")).pack(anchor="w", padx=10, pady=5)
        
        # Input file
        input_frame = Frame(file_frame)
        input_frame.pack(fill=tk.X, padx=10, pady=5)
        Label(input_frame, text="Input Video:", width=15).pack(side=tk.LEFT)
        Entry(input_frame, textvariable=self.input_path, width=50).pack(side=tk.LEFT, padx=5)
        Button(input_frame, text="Browse", command=self._browse_input).pack(side=tk.LEFT)
        
        # Output file
        output_frame = Frame(file_frame)
        output_frame.pack(fill=tk.X, padx=10, pady=5)
        Label(output_frame, text="Output Folder:", width=15).pack(side=tk.LEFT)
        Entry(output_frame, textvariable=self.output_path, width=50).pack(side=tk.LEFT, padx=5)
        Button(output_frame, text="Browse", command=self._browse_output).pack(side=tk.LEFT)
        
        # === RENDERING PARAMETERS SECTION ===
        params_frame = Frame(main_frame, relief=tk.SUNKEN, borderwidth=2)
        params_frame.pack(fill=tk.X, pady=10)
        
        Label(params_frame, text="RENDERING PARAMETERS", font=("Arial", 12, "bold")).pack(anchor="w", padx=10, pady=5)
        
        # FPS settings
        fps_frame = Frame(params_frame)
        fps_frame.pack(fill=tk.X, padx=10, pady=5)
        Checkbutton(fps_frame, text="Use Custom FPS:", variable=self.use_fps).pack(side=tk.LEFT)
        Label(fps_frame, text="FPS:").pack(side=tk.LEFT, padx=5)
        Spinbox(fps_frame, from_=1, to=60, textvariable=self.fps_value, width=10).pack(side=tk.LEFT)
        
        # Life frames
        life_frame = Frame(params_frame)
        life_frame.pack(fill=tk.X, padx=10, pady=5)
        Label(life_frame, text="Life Frames:", width=20).pack(side=tk.LEFT)
        Spinbox(life_frame, from_=1, to=100, textvariable=self.life_frames, width=10).pack(side=tk.LEFT)
        
        # Points per beat
        pts_frame = Frame(params_frame)
        pts_frame.pack(fill=tk.X, padx=10, pady=5)
        Label(pts_frame, text="Points per Beat:", width=20).pack(side=tk.LEFT)
        Spinbox(pts_frame, from_=1, to=100, textvariable=self.pts_per_beat, width=10).pack(side=tk.LEFT)
        
        # Ambient rate
        ambient_frame = Frame(params_frame)
        ambient_frame.pack(fill=tk.X, padx=10, pady=5)
        Label(ambient_frame, text="Ambient Rate:", width=20).pack(side=tk.LEFT)
        Spinbox(ambient_frame, from_=0.0, to=50.0, increment=0.5, textvariable=self.ambient_rate, width=10).pack(side=tk.LEFT)
        
        # Jitter
        jitter_frame = Frame(params_frame)
        jitter_frame.pack(fill=tk.X, padx=10, pady=5)
        Label(jitter_frame, text="Jitter (px):", width=20).pack(side=tk.LEFT)
        Spinbox(jitter_frame, from_=0.0, to=10.0, increment=0.1, textvariable=self.jitter_px, width=10).pack(side=tk.LEFT)
        
        # === SIZE PARAMETERS SECTION ===
        size_frame = Frame(main_frame, relief=tk.SUNKEN, borderwidth=2)
        size_frame.pack(fill=tk.X, pady=10)
        
        Label(size_frame, text="SIZE PARAMETERS", font=("Arial", 12, "bold")).pack(anchor="w", padx=10, pady=5)
        
        # Min/Max size
        size_range_frame = Frame(size_frame)
        size_range_frame.pack(fill=tk.X, padx=10, pady=5)
        Label(size_range_frame, text="Min Size:", width=20).pack(side=tk.LEFT)
        Spinbox(size_range_frame, from_=5, to=100, textvariable=self.min_size, width=10).pack(side=tk.LEFT, padx=5)
        Label(size_range_frame, text="Max Size:").pack(side=tk.LEFT)
        Spinbox(size_range_frame, from_=5, to=200, textvariable=self.max_size, width=10).pack(side=tk.LEFT)
        
        # Bell width
        bell_frame = Frame(size_frame)
        bell_frame.pack(fill=tk.X, padx=10, pady=5)
        Label(bell_frame, text="Bell Width:", width=20).pack(side=tk.LEFT)
        Spinbox(bell_frame, from_=1.0, to=20.0, increment=0.5, textvariable=self.bell_width, width=10).pack(side=tk.LEFT)
        
        # === ADVANCED PARAMETERS SECTION ===
        advanced_frame = Frame(main_frame, relief=tk.SUNKEN, borderwidth=2)
        advanced_frame.pack(fill=tk.X, pady=10)
        
        Label(advanced_frame, text="ADVANCED PARAMETERS", font=("Arial", 12, "bold")).pack(anchor="w", padx=10, pady=5)
        
        # Neighbor links
        neighbor_frame = Frame(advanced_frame)
        neighbor_frame.pack(fill=tk.X, padx=10, pady=5)
        Label(neighbor_frame, text="Neighbor Links:", width=20).pack(side=tk.LEFT)
        Spinbox(neighbor_frame, from_=0, to=20, textvariable=self.neighbor_links, width=10).pack(side=tk.LEFT)
        
        # ORB fast threshold
        orb_frame = Frame(advanced_frame)
        orb_frame.pack(fill=tk.X, padx=10, pady=5)
        Label(orb_frame, text="ORB Fast Threshold:", width=20).pack(side=tk.LEFT)
        Spinbox(orb_frame, from_=1, to=100, textvariable=self.orb_fast_threshold, width=10).pack(side=tk.LEFT)
        
        # Seed
        seed_frame = Frame(advanced_frame)
        seed_frame.pack(fill=tk.X, padx=10, pady=5)
        Label(seed_frame, text="Random Seed:", width=20).pack(side=tk.LEFT)
        Entry(seed_frame, textvariable=self.seed_value, width=10).pack(side=tk.LEFT)
        Label(seed_frame, text="(Leave empty for random)").pack(side=tk.LEFT, padx=5)
        
        # === ACTION BUTTONS ===
        button_frame = Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        Button(button_frame, text="Run Effect Renderer", command=self._run_effect, bg="green", fg="white", font=("Arial", 12, "bold"), padx=10, pady=5).pack(side=tk.LEFT, padx=5)
        Button(button_frame, text="Reset to Defaults", command=self._reset_defaults, padx=10, pady=5).pack(side=tk.LEFT, padx=5)
        Button(button_frame, text="Exit", command=self.root.quit, padx=10, pady=5).pack(side=tk.RIGHT, padx=5)
        
        # === STATUS/OUTPUT SECTION ===
        status_frame = Frame(main_frame, relief=tk.SUNKEN, borderwidth=2)
        status_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        Label(status_frame, text="STATUS & OUTPUT", font=("Arial", 12, "bold")).pack(anchor="w", padx=10, pady=5)
        
        self.status_text = scrolledtext.ScrolledText(status_frame, height=15, width=80, wrap=tk.WORD)
        self.status_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Setup logging to display in the text widget
        self.gui_handler = GUIHandler(self.status_text)
        self.gui_handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
        logging.getLogger().addHandler(self.gui_handler)
        logging.getLogger().setLevel(logging.INFO)
        
        # Initial status message
        self.status_text.insert(tk.END, "Ready. Select input video and configure parameters, then click 'Run Effect Renderer'.\n")
    
    def _browse_input(self):
        """Open file dialog to select input video."""
        filename = filedialog.askopenfilename(
            title="Select Input Video",
            filetypes=[("Video files", "*.mp4 *.avi *.mov *.mkv"), ("All files", "*.*")]
        )
        if filename:
            self.input_path.set(filename)
            self.status_text.insert(tk.END, f"✓ Selected input: {filename}\n")
            self.status_text.see(tk.END)
    
    def _browse_output(self):
        """Open folder dialog to select output directory."""
        directory = filedialog.askdirectory(
            title="Select Output Folder"
        )
        if directory:
            self.output_path.set(directory)
            self.status_text.insert(tk.END, f"✓ Selected output folder: {directory}\n")
            self.status_text.see(tk.END)
    
    def _reset_defaults(self):
        """Reset all parameters to default values."""
        self.input_path.set("")
        self.output_path.set("")
        self.fps_value.set(0.0)
        self.life_frames.set(10)
        self.pts_per_beat.set(20)
        self.ambient_rate.set(5.0)
        self.jitter_px.set(0.5)
        self.min_size.set(10)
        self.max_size.set(30)
        self.neighbor_links.set(3)
        self.orb_fast_threshold.set(20)
        self.bell_width.set(4.0)
        self.seed_value.set("")
        self.use_fps.set(False)
        self.status_text.insert(tk.END, "✓ All parameters reset to defaults.\n")
        self.status_text.see(tk.END)
    
    def _validate_inputs(self) -> bool:
        """Validate that all required inputs are provided."""
        if not self.input_path.get():
            messagebox.showerror("Error", "Please select an input video file.")
            return False
        
        if not self.output_path.get():
            messagebox.showerror("Error", "Please select an output folder.")
            return False
        
        input_file = Path(self.input_path.get())
        if not input_file.exists():
            messagebox.showerror("Error", f"Input file not found: {input_file}")
            return False

        output_dir = Path(self.output_path.get())
        if not output_dir.exists() or not output_dir.is_dir():
            messagebox.showerror("Error", f"Output folder not found or not a directory: {output_dir}")
            return False
        
        if self.min_size.get() > self.max_size.get():
            messagebox.showerror("Error", "Min size cannot be greater than max size.")
            return False
        
        return True
    
    def _run_effect(self):
        """Run the effect renderer in a separate thread."""
        if self.is_running:
            messagebox.showwarning("Warning", "A rendering process is already running.")
            return
        
        if not self._validate_inputs():
            return
        
        # Disable the run button
        self.is_running = True
        
        # Run in a separate thread to avoid freezing the GUI
        thread = threading.Thread(target=self._render_effect_thread, daemon=True)
        thread.start()
    
    def _render_effect_thread(self):
        """Run the effect renderer (called from thread)."""
        try:
            self.status_text.insert(tk.END, "\n" + "="*80 + "\n")
            self.status_text.insert(tk.END, "STARTING EFFECT RENDERER\n")
            self.status_text.insert(tk.END, "="*80 + "\n")
            self.status_text.see(tk.END)
            
            # Get parameters
            input_video = Path(self.input_path.get())
            output_dir = Path(self.output_path.get())
            # Construct output file path inside chosen folder
            output_video = output_dir / f"{input_video.stem}_effect.mp4"
            fps = self.fps_value.get() if self.use_fps.get() else None
            
            seed = None
            if self.seed_value.get().strip():
                try:
                    seed = int(self.seed_value.get())
                except ValueError:
                    self.status_text.insert(tk.END, "ERROR: Seed must be an integer.\n")
                    return
            
            # Log parameters
            self.status_text.insert(tk.END, f"\nInput: {input_video}\n")
            self.status_text.insert(tk.END, f"Output folder: {output_dir}\n")
            self.status_text.insert(tk.END, f"Output file: {output_video}\n")
            self.status_text.insert(tk.END, f"FPS: {fps if fps else 'Auto (from source)'}\n")
            self.status_text.insert(tk.END, f"Life frames: {self.life_frames.get()}\n")
            self.status_text.insert(tk.END, f"Points per beat: {self.pts_per_beat.get()}\n")
            self.status_text.insert(tk.END, f"Ambient rate: {self.ambient_rate.get()}\n")
            self.status_text.insert(tk.END, f"Jitter: {self.jitter_px.get()}\n")
            self.status_text.insert(tk.END, f"Size range: {self.min_size.get()} - {self.max_size.get()}\n")
            self.status_text.insert(tk.END, f"Neighbor links: {self.neighbor_links.get()}\n")
            self.status_text.insert(tk.END, f"ORB threshold: {self.orb_fast_threshold.get()}\n")
            self.status_text.insert(tk.END, f"Bell width: {self.bell_width.get()}\n")
            self.status_text.insert(tk.END, f"Seed: {seed if seed else 'Random'}\n")
            self.status_text.insert(tk.END, "\nProcessing video...\n")
            self.status_text.see(tk.END)
            
            # Run the effect renderer
            render_tracked_effect(
                video_in=input_video,
                video_out=output_video,
                fps=fps,
                pts_per_beat=self.pts_per_beat.get(),
                ambient_rate=self.ambient_rate.get(),
                jitter_px=self.jitter_px.get(),
                life_frames=self.life_frames.get(),
                min_size=self.min_size.get(),
                max_size=self.max_size.get(),
                neighbor_links=self.neighbor_links.get(),
                orb_fast_threshold=self.orb_fast_threshold.get(),
                bell_width=self.bell_width.get(),
                seed=seed,
            )
            
            self.status_text.insert(tk.END, "\n" + "="*80 + "\n")
            self.status_text.insert(tk.END, "✓ RENDERING COMPLETE!\n")
            self.status_text.insert(tk.END, f"Output saved to: {output_video}\n")
            self.status_text.insert(tk.END, "="*80 + "\n")
            self.status_text.see(tk.END)
            
            messagebox.showinfo("Success", f"Video rendering completed!\nOutput saved to:\n{output_video}")
            
        except Exception as e:
            error_msg = f"ERROR: {str(e)}"
            self.status_text.insert(tk.END, f"\n{error_msg}\n")
            self.status_text.see(tk.END)
            messagebox.showerror("Error", error_msg)
        
        finally:
            self.is_running = False


def main():
    """Main entry point for the GUI application."""
    root = Tk()
    app = EffectRendererGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
