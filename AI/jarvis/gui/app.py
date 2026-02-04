# gui/app.py
"""
JARVIS GUI Application using tkinter with animated circular status indicator.
"""

import asyncio
import threading
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from typing import Optional
from datetime import datetime
import math

from core.jarvis import Jarvis
from utils.logger import get_logger


class CircularStatusIndicator:
    """Animated circular status indicator."""
    
    def __init__(self, canvas, x, y, radius=80):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.radius = radius
        self.circle_id = None
        self.pulse_id = None
        self.animation_running = False
        self.current_color = "#4a4a4a"  # Gray (idle)
        self.pulse_alpha = 0.3
        
    def draw(self, color="#4a4a4a", pulse=False):
        """Draw the circle with optional pulse animation."""
        if self.circle_id:
            self.canvas.delete(self.circle_id)
        if self.pulse_id:
            self.canvas.delete(self.pulse_id)
            
        self.current_color = color
        
        # Main circle
        self.circle_id = self.canvas.create_oval(
            self.x - self.radius,
            self.y - self.radius,
            self.x + self.radius,
            self.y + self.radius,
            fill=color,
            outline=color,
            width=2
        )
        
        # Pulse effect
        if pulse and not self.animation_running:
            self._start_pulse()
        elif not pulse and self.animation_running:
            self._stop_pulse()
    
    def _start_pulse(self):
        """Start pulse animation."""
        self.animation_running = True
        self._animate_pulse()
    
    def _stop_pulse(self):
        """Stop pulse animation."""
        self.animation_running = False
        if self.pulse_id:
            self.canvas.delete(self.pulse_id)
            self.pulse_id = None
    
    def _animate_pulse(self):
        """Animate pulse effect."""
        if not self.animation_running:
            return
            
        # Create pulsing outer circle
        pulse_radius = self.radius + 10 + int(15 * math.sin(self.pulse_alpha * math.pi * 2))
        pulse_alpha = 0.3 - (self.pulse_alpha * 0.2)
        
        if self.pulse_id:
            self.canvas.delete(self.pulse_id)
        
        # Convert color to RGB and apply alpha
        color_rgb = self._hex_to_rgb(self.current_color)
        pulse_color = self._rgb_to_hex(
            int(color_rgb[0] * (1 - pulse_alpha)),
            int(color_rgb[1] * (1 - pulse_alpha)),
            int(color_rgb[2] * (1 - pulse_alpha))
        )
        
        self.pulse_id = self.canvas.create_oval(
            self.x - pulse_radius,
            self.y - pulse_radius,
            self.x + pulse_radius,
            self.y + pulse_radius,
            outline=pulse_color,
            width=3,
            fill=""
        )
        
        self.pulse_alpha += 0.1
        if self.pulse_alpha >= 1.0:
            self.pulse_alpha = 0.0
        
        # Schedule next frame
        self.canvas.after(50, self._animate_pulse)
    
    def _hex_to_rgb(self, hex_color):
        """Convert hex color to RGB."""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def _rgb_to_hex(self, r, g, b):
        """Convert RGB to hex color."""
        return f"#{r:02x}{g:02x}{b:02x}"


class JarvisGUI:
    """Main GUI application for JARVIS."""
    
    def __init__(self, jarvis: Jarvis):
        self.jarvis = jarvis
        self.logger = get_logger("jarvis.gui")
        self.root = None
        self.chat_display = None
        self.input_entry = None
        self.send_button = None
        self.status_canvas = None
        self.status_indicator = None
        self.status_text = None
        self.mic_button = None
        self.tts_enabled = True
        self.listening = False
        self.running = False
        self.auto_send_timer = None
        self.auto_send_delay = 2000  # 2 seconds after typing stops
        
    def _setup_ui(self):
        """Set up the user interface."""
        self.root = tk.Tk()
        self.root.title("JARVIS AI Assistant")
        self.root.geometry("1200x800")
        self.root.configure(bg="#0d1117")
        
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TFrame', background='#0d1117')
        style.configure('TLabel', background='#0d1117', foreground='#ffffff')
        
        # Main container with two columns
        main_container = ttk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left side - Status Circle
        left_frame = ttk.Frame(main_container, width=300)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left_frame.pack_propagate(False)
        
        # Title
        title_label = tk.Label(
            left_frame,
            text="JARVIS",
            font=("Arial", 32, "bold"),
            bg="#0d1117",
            fg="#00ff88"
        )
        title_label.pack(pady=(20, 10))
        
        # Status canvas for circular indicator
        self.status_canvas = tk.Canvas(
            left_frame,
            width=200,
            height=200,
            bg="#0d1117",
            highlightthickness=0
        )
        self.status_canvas.pack(pady=20)
        
        # Create circular indicator
        self.status_indicator = CircularStatusIndicator(
            self.status_canvas,
            x=100,
            y=100,
            radius=80
        )
        self.status_indicator.draw("#4a4a4a", pulse=False)
        
        # Status text
        self.status_text = tk.Label(
            left_frame,
            text="Ready",
            font=("Arial", 14),
            bg="#0d1117",
            fg="#ffffff"
        )
        self.status_text.pack(pady=10)
        
        # Voice controls frame
        voice_frame = ttk.Frame(left_frame)
        voice_frame.pack(pady=20)
        
        # Microphone button for voice input
        self.mic_button = tk.Button(
            voice_frame,
            text="🎤 Voice",
            font=("Segoe UI", 11, "bold"),
            bg="#58a6ff",
            fg="#ffffff",
            activebackground="#4493f8",
            activeforeground="#ffffff",
            relief=tk.FLAT,
            padx=20,
            pady=10,
            cursor="hand2",
            command=self._toggle_voice_input
        )
        self.mic_button.pack(pady=5)
        
        # TTS toggle button
        self.tts_button = tk.Button(
            voice_frame,
            text="🔊 TTS: ON",
            font=("Segoe UI", 10),
            bg="#21262d",
            fg="#c9d1d9",
            activebackground="#30363d",
            activeforeground="#ffffff",
            relief=tk.FLAT,
            padx=15,
            pady=8,
            cursor="hand2",
            command=self._toggle_tts
        )
        self.tts_button.pack(pady=5)

        # TTS quick-speak frame (type text and have JARVIS speak it)
        tts_quick_frame = ttk.Frame(voice_frame)
        tts_quick_frame.pack(pady=(10, 0), fill=tk.X)

        self.tts_quick_entry = tk.Entry(
            tts_quick_frame,
            font=("Segoe UI", 10),
            bg="#161b22",
            fg="#c9d1d9",
            insertbackground="#ffffff",
            relief=tk.FLAT
        )
        self.tts_quick_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        tts_speak_btn = tk.Button(
            tts_quick_frame,
            text="🔊 Speak",
            font=("Segoe UI", 10),
            bg="#0b5cff",
            fg="#ffffff",
            relief=tk.FLAT,
            padx=10,
            command=self._speak_quick_text
        )
        tts_speak_btn.pack(side=tk.RIGHT)
        
        # Send & Speak button (send typed text as user input and speak)
        tts_send_btn = tk.Button(
            tts_quick_frame,
            text="➡️ Send",
            font=("Segoe UI", 10),
            bg="#238636",
            fg="#ffffff",
            relief=tk.FLAT,
            padx=8,
            command=self._send_quick_text
        )
        tts_send_btn.pack(side=tk.RIGHT, padx=(0,5))
        
        # Right side - Chat area
        right_frame = ttk.Frame(main_container)
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Chat display frame
        chat_frame = ttk.Frame(right_frame)
        chat_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Chat display with scrollbar
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            width=70,
            height=35,
            font=("Segoe UI", 11),
            bg="#161b22",
            fg="#c9d1d9",
            insertbackground="#ffffff",
            selectbackground="#264f78",
            relief=tk.FLAT,
            borderwidth=0,
            padx=15,
            pady=15
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        self.chat_display.config(state=tk.DISABLED)
        
        # Input frame with label
        input_container = ttk.Frame(right_frame)
        input_container.pack(fill=tk.X, pady=(10, 5))
        
        # Input label with auto-send indicator
        label_frame = ttk.Frame(input_container)
        label_frame.pack(fill=tk.X, padx=5, pady=(0, 5))
        
        input_label = tk.Label(
            label_frame,
            text="💬 Type your message here (Auto-sends after 2 seconds):",
            font=("Segoe UI", 11, "bold"),
            bg="#0d1117",
            fg="#00ff88"
        )
        input_label.pack(side=tk.LEFT)
        
        # Auto-send indicator
        self.auto_send_indicator = tk.Label(
            label_frame,
            text="⚡ Auto",
            font=("Segoe UI", 9),
            bg="#0d1117",
            fg="#58a6ff"
        )
        self.auto_send_indicator.pack(side=tk.RIGHT)
        
        # Input frame
        input_frame = ttk.Frame(input_container, padding="5")
        input_frame.pack(fill=tk.X)
        
        # Input entry with placeholder
        self.input_entry = tk.Entry(
            input_frame,
            font=("Segoe UI", 13),
            bg="#21262d",
            fg="#c9d1d9",
            insertbackground="#ffffff",
            relief=tk.FLAT,
            borderwidth=2,
            highlightthickness=2,
            highlightbackground="#30363d",
            highlightcolor="#00ff88"
        )
        self.input_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5), ipady=10)
        
        # Add placeholder text
        self.placeholder_text = "Start typing your message... (Auto-sends when you pause)"
        self.input_entry.insert(0, self.placeholder_text)
        self.input_entry.config(fg="#6e7681")
        
        # Bind events for auto-send and placeholder
        self.input_entry.bind("<FocusIn>", self._on_entry_focus_in)
        self.input_entry.bind("<FocusOut>", self._on_entry_focus_out)
        self.input_entry.bind("<KeyRelease>", self._on_key_release)
        self.input_entry.bind("<Return>", lambda e: self._send_message())
        self.input_entry.focus()
        
        # Send button
        self.send_button = tk.Button(
            input_frame,
            text="Send",
            font=("Segoe UI", 11, "bold"),
            bg="#238636",
            fg="#ffffff",
            activebackground="#2ea043",
            activeforeground="#ffffff",
            relief=tk.FLAT,
            padx=25,
            pady=8,
            cursor="hand2",
            command=self._send_message
        )
        self.send_button.pack(side=tk.RIGHT)
        
        # Clear button
        clear_button = tk.Button(
            input_frame,
            text="Clear",
            font=("Segoe UI", 10),
            bg="#21262d",
            fg="#c9d1d9",
            activebackground="#30363d",
            activeforeground="#ffffff",
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor="hand2",
            command=self._clear_chat
        )
        clear_button.pack(side=tk.RIGHT, padx=(0, 5))
        
        # Welcome message
        self._add_message("JARVIS", "Hello! I am JARVIS, your AI assistant. How may I assist you today?", "assistant")
        self._update_status("ready", "Ready")
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
        
    def _update_status(self, state: str, text: str):
        """Update the status indicator and text."""
        colors = {
            "ready": "#4a4a4a",      # Gray - idle
            "listening": "#58a6ff",  # Blue - listening
            "processing": "#f85149",  # Red/Orange - processing
            "speaking": "#00ff88",    # Green - active/speaking
            "error": "#f85149"        # Red - error
        }
        
        color = colors.get(state, "#4a4a4a")
        pulse = state in ["listening", "processing", "speaking"]
        
        if self.status_indicator:
            self.status_indicator.draw(color, pulse=pulse)
        
        if self.status_text:
            self.status_text.config(text=text, fg=color)
        
    def _add_message(self, sender: str, message: str, role: str = "user"):
        """Add a message to the chat display."""
        self.chat_display.config(state=tk.NORMAL)
        
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Color coding
        if role == "assistant":
            tag = "assistant"
            prefix = f"[{timestamp}] JARVIS: "
            color = "#00ff88"
        else:
            tag = "user"
            prefix = f"[{timestamp}] You: "
            color = "#58a6ff"
        
        # Insert message
        self.chat_display.insert(tk.END, prefix, tag)
        self.chat_display.insert(tk.END, f"{message}\n\n")
        
        # Configure tags
        self.chat_display.tag_config(tag, foreground=color, font=("Segoe UI", 11, "bold"))
        
        # Auto-scroll to bottom
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
        
    def _on_entry_focus_in(self, event):
        """Handle focus in event - remove placeholder."""
        if self.input_entry.get() == self.placeholder_text:
            self.input_entry.delete(0, tk.END)
            self.input_entry.config(fg="#c9d1d9")
    
    def _on_entry_focus_out(self, event):
        """Handle focus out event - add placeholder if empty."""
        if not self.input_entry.get().strip():
            self.input_entry.insert(0, self.placeholder_text)
            self.input_entry.config(fg="#6e7681")
    
    def _on_key_release(self, event):
        """Handle key release - auto-send after delay."""
        # Cancel previous timer
        if self.auto_send_timer:
            self.root.after_cancel(self.auto_send_timer)
        
        # Get current text
        current_text = self.input_entry.get().strip()
        
        # Don't auto-send if it's placeholder or empty
        if current_text == self.placeholder_text or not current_text:
            if self.auto_send_indicator:
                self.auto_send_indicator.config(text="⚡ Auto", fg="#58a6ff")
            return
        
        # Update indicator to show typing
        if self.auto_send_indicator:
            self.auto_send_indicator.config(text="⌨️ Typing...", fg="#ffaa00")
        
        # Don't auto-send if user is still typing (wait for pause)
        # Schedule auto-send after delay
        self.auto_send_timer = self.root.after(
            self.auto_send_delay,
            lambda: self._auto_send_if_ready()
        )
    
    def _auto_send_if_ready(self):
        """Auto-send message if input is ready."""
        text = self.input_entry.get().strip()
        
        # Don't send if it's placeholder, empty, or input is disabled
        if (text == self.placeholder_text or 
            not text or 
            self.input_entry.cget("state") == tk.DISABLED):
            if self.auto_send_indicator:
                self.auto_send_indicator.config(text="⚡ Auto", fg="#58a6ff")
            return
        
        # Update indicator to show sending
        if self.auto_send_indicator:
            self.auto_send_indicator.config(text="📤 Sending...", fg="#00ff88")
        
        # Auto-send the message
        self._send_message()
    
    def _clear_chat(self):
        """Clear the chat display."""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.delete(1.0, tk.END)
        self.chat_display.config(state=tk.DISABLED)
        self._add_message("JARVIS", "Chat cleared. How can I help you?", "assistant")
    
    def _toggle_tts(self):
        """Toggle text-to-speech on/off."""
        self.tts_enabled = not self.tts_enabled
        if self.tts_enabled:
            self.tts_button.config(text="🔊 TTS: ON", bg="#238636", fg="#ffffff")
        else:
            self.tts_button.config(text="🔇 TTS: OFF", bg="#21262d", fg="#c9d1d9")
    
    def _toggle_voice_input(self):
        """Start/stop voice input."""
        if self.listening:
            self._stop_listening()
        else:
            self._start_listening()
    
    def _start_listening(self):
        """Start listening for voice input."""
        if not self.jarvis._speech or not getattr(self.jarvis._speech, 'is_stt_available', lambda: False)():
            messagebox.showwarning(
                "Voice Not Available",
                "Speech recognition (microphone) is not available. Check PyAudio installation or microphone settings."
            )
            return
        
        self.listening = True
        self.mic_button.config(text="⏹ Stop", bg="#f85149", activebackground="#d73a49")
        self._update_status("listening", "Listening...")
        
        # Disable input while listening
        self.input_entry.config(state=tk.DISABLED)
        self.send_button.config(state=tk.DISABLED)
        
        # Start listening in background thread
        threading.Thread(target=self._listen_for_voice, daemon=True).start()
    
    def _stop_listening(self):
        """Stop listening for voice input."""
        self.listening = False
        self.mic_button.config(text="🎤 Voice", bg="#58a6ff", activebackground="#4493f8")
        self._update_status("ready", "Ready")
        
        # Re-enable input
        self.input_entry.config(state=tk.NORMAL)
        self.send_button.config(state=tk.NORMAL)
        self.input_entry.focus()
    
    def _listen_for_voice(self):
        """Listen for voice input and convert to text."""
        try:
            if not self.jarvis._speech:
                self.root.after(0, lambda: messagebox.showerror("Error", "Speech service not available"))
                self.root.after(0, self._stop_listening)
                return
            
            # Listen for speech
            voice_text = self.jarvis._speech.listen(timeout=10)
            
            if voice_text and self.listening:
                # Update UI in main thread
                self.root.after(0, self._process_voice_input, voice_text)
            else:
                # Timeout or stopped
                self.root.after(0, self._stop_listening)
                if not voice_text:
                    self.root.after(0, lambda: self._add_message("System", "No speech detected or listening stopped.", "user"))
        except Exception as e:
            self.logger.error(f"Error listening for voice: {e}")
            self.root.after(0, lambda: messagebox.showerror("Error", f"Voice recognition failed: {str(e)}"))
            self.root.after(0, self._stop_listening)
    
    def _process_voice_input(self, voice_text: str):
        """Process voice input as text - automatically."""
        # Stop listening
        self._stop_listening()
        
        if not voice_text or not voice_text.strip():
            return
        
        # Show what was heard
        self._add_message("You", f"[Voice] {voice_text}", "user")
        
        # Disable input while processing
        self.input_entry.config(state=tk.DISABLED)
        self.send_button.config(state=tk.DISABLED)
        
        # Update status to processing
        self._update_status("processing", "Processing...")
        
        # Automatically process the voice input
        threading.Thread(target=self._process_message, args=(voice_text,), daemon=True).start()
        
    def _send_message(self):
        """Send a message to JARVIS."""
        # Cancel auto-send timer
        if self.auto_send_timer:
            self.root.after_cancel(self.auto_send_timer)
            self.auto_send_timer = None
        
        user_input = self.input_entry.get().strip()
        
        # Remove placeholder if present
        if user_input == self.placeholder_text:
            return
        
        if not user_input:
            return
        
        # Add user message to display
        self._add_message("You", user_input, "user")
        
        # Clear input and restore placeholder
        self.input_entry.delete(0, tk.END)
        self.input_entry.insert(0, self.placeholder_text)
        self.input_entry.config(fg="#6e7681")
        
        # Disable input while processing
        self.input_entry.config(state=tk.DISABLED)
        self.send_button.config(state=tk.DISABLED)
        
        # Update status to processing
        self._update_status("processing", "Processing...")
        
        # Process message in background
        threading.Thread(target=self._process_message, args=(user_input,), daemon=True).start()
        
    def _process_message(self, user_input: str):
        """Process message asynchronously."""
        try:
            # Update to listening state
            self.root.after(0, lambda: self._update_status("listening", "Listening..."))
            
            # Create new event loop for this thread
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            # Update to speaking state (AI is generating response)
            self.root.after(100, lambda: self._update_status("speaking", "AI Responding..."))
            
            # Process input
            response = loop.run_until_complete(self.jarvis.process_input(user_input))
            
            # Update UI in main thread
            self.root.after(0, self._display_response, response)
            
        except Exception as e:
            self.logger.error(f"Error processing message: {e}")
            error_msg = f"I encountered an error: {str(e)}"
            self.root.after(0, self._display_response, error_msg, True)
        finally:
            loop.close()
            
    def _display_response(self, response: str, is_error: bool = False):
        """Display JARVIS response in the chat."""
        self._add_message("JARVIS", response, "assistant")
        
        # Speak response if TTS is enabled
        if self.tts_enabled and self.jarvis._speech and getattr(self.jarvis._speech, 'is_tts_available', lambda: False)():
            # Speak in background thread to avoid blocking UI
            threading.Thread(target=self._speak_response, args=(response,), daemon=True).start()
        
        # Keep speaking state for a moment, then return to ready
        if is_error:
            self._update_status("error", "Error")
            self.root.after(1000, lambda: self._update_status("ready", "Ready"))
        else:
            # Keep speaking animation for a bit longer
            self.root.after(500, lambda: self._update_status("ready", "Ready"))
        
        # Re-enable input
        self.input_entry.config(state=tk.NORMAL)
        self.send_button.config(state=tk.NORMAL)
        
        # Restore placeholder if empty
        current_text = self.input_entry.get().strip()
        if not current_text or current_text == self.placeholder_text:
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, self.placeholder_text)
            self.input_entry.config(fg="#6e7681")
        else:
            self.input_entry.config(fg="#c9d1d9")
        
        self.input_entry.focus()
    
    def _speak_response(self, text: str):
        """Speak the response using TTS."""
        try:
            if self.jarvis._speech:
                self.jarvis._speech.speak(text)
        except Exception as e:
            self.logger.error(f"Error speaking response: {e}")

    def _speak_quick_text(self):
        """Speak text entered in the quick TTS entry."""
        text = (self.tts_quick_entry.get() or "").strip()
        if not text:
            messagebox.showinfo("Speak Text", "Please enter some text to speak.")
            return

        if not self.jarvis._speech or not getattr(self.jarvis._speech, 'is_tts_available', lambda: False)():
            messagebox.showwarning("TTS Not Available", "Text-to-speech is not available. Check pyttsx3 installation.")
            return

        # Speak in background thread
        threading.Thread(target=self._speak_response, args=(text,), daemon=True).start()

    def _send_quick_text(self):
        """Send the quick TTS entry text as user input to JARVIS and speak the response."""
        text = (self.tts_quick_entry.get() or "").strip()
        if not text:
            messagebox.showinfo("Send Text", "Please enter some text to send.")
            return

        # Add user message to display
        self._add_message("You", text, "user")

        # Clear quick entry
        self.tts_quick_entry.delete(0, tk.END)

        # Disable UI while processing
        self.input_entry.config(state=tk.DISABLED)
        self.send_button.config(state=tk.DISABLED)

        # Update status
        self._update_status("processing", "Processing...")

        # Process message in background thread
        threading.Thread(target=self._process_message, args=(text,), daemon=True).start()
        
    def _on_closing(self):
        """Handle window closing."""
        if messagebox.askokcancel("Quit", "Do you want to quit JARVIS?"):
            self.running = False
            # Shutdown JARVIS
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(self.jarvis.shutdown())
                loop.close()
            except Exception as e:
                self.logger.error(f"Error shutting down: {e}")
            self.root.destroy()
            
    def run(self):
        """Run the GUI application."""
        self.running = True
        self._setup_ui()
        self.root.mainloop()
