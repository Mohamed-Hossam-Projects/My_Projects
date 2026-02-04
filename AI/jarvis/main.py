# main.py
"""
JARVIS AI Assistant - Main Entry Point
"""

import asyncio
import signal
from typing import Optional

from config.settings import get_settings
from core.jarvis import Jarvis
from memory.storage.json_storage import JsonStorage
from services.ai.local_ai_provider import LocalAIProvider
from services.speech.speech_service import SpeechService
from utils.logger import setup_logging, get_logger
from gui.app import JarvisGUI


class JarvisApplication:
    """Application wrapper for JARVIS."""
    
    def __init__(self, use_gui: bool = True):
        self._jarvis: Optional[Jarvis] = None
        self._running = False
        self._logger = get_logger("jarvis.app")
        self._use_gui = use_gui
    
    async def start(self) -> None:
        """Start the JARVIS application."""
        setup_logging()
        self._logger.info("Starting JARVIS...")
        
        settings = get_settings()
        
        # Initialize components
        storage = JsonStorage()
        # Use local AI provider (no API calls)
        ai_provider = LocalAIProvider()
        # Initialize speech service (GUI will control TTS)
        speech_service = SpeechService() if settings.voice_enabled else None
        # Disable auto-speak in GUI mode (GUI controls it)
        if self._use_gui and speech_service:
            settings.voice_enabled = False  # GUI will handle TTS
        
        # Create JARVIS instance
        self._jarvis = Jarvis(
            ai_provider=ai_provider,
            storage=storage,
            speech=speech_service,
            settings=settings,
        )
        
        await self._jarvis.initialize()
        self._running = True
        
        self._logger.info("JARVIS initialized successfully")
        
        if not self._use_gui:
            # Greet user in console mode
            greeting = f"Hello! I am {settings.assistant_name}. How may I assist you today?"
            print(f"\n{settings.assistant_name}: {greeting}\n")
            if speech_service:
                speech_service.speak(greeting)
    
    async def run_interactive(self) -> None:
        """Run interactive conversation loop (console mode)."""
        if not self._jarvis:
            await self.start()
        
        print("Type 'quit' or 'exit' to end the session.\n")
        
        while self._running:
            try:
                user_input = await asyncio.to_thread(
                    input, "You: "
                )
                
                if not user_input.strip():
                    continue
                
                if user_input.lower() in ("quit", "exit", "goodbye"):
                    print("\nJARVIS: Goodbye! Have a productive day.\n")
                    break
                
                response = await self._jarvis.process_input(user_input)
                print(f"\nJARVIS: {response}\n")
                
            except KeyboardInterrupt:
                print("\n")
                break
            except Exception as e:
                self._logger.error(f"Error: {e}")
                print(f"\nJARVIS: I encountered an error: {e}\n")
        
        await self.stop()
    
    def run_gui(self) -> None:
        """Run GUI application."""
        if not self._jarvis:
            # Initialize in a new event loop for GUI
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self.start())
            loop.close()
        
        # Create and run GUI
        gui = JarvisGUI(self._jarvis)
        gui.run()
        
        # Shutdown when GUI closes
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(self.stop())
        loop.close()
    
    async def stop(self) -> None:
        """Stop the JARVIS application."""
        self._running = False
        if self._jarvis:
            await self._jarvis.shutdown()
        self._logger.info("JARVIS stopped")


def main():
    """Main entry point."""
    import sys
    
    # Check if GUI mode is requested (default)
    use_gui = True
    if len(sys.argv) > 1 and sys.argv[1] == "--console":
        use_gui = False
    
    app = JarvisApplication(use_gui=use_gui)
    
    if use_gui:
        # Run GUI mode
        app.run_gui()
    else:
        # Run console mode
        # Handle signals
        def signal_handler(sig, frame):
            print("\nShutting down...")
            try:
                # Schedule shutdown on the running event loop in a thread-safe way
                loop = asyncio.get_running_loop()
                loop.call_soon_threadsafe(lambda: asyncio.create_task(app.stop()))
            except RuntimeError:
                # No running loop, run shutdown synchronously
                asyncio.run(app.stop())
        
        signal.signal(signal.SIGINT, signal_handler)
        
        # Run the application
        asyncio.run(app.run_interactive())


if __name__ == "__main__":
    main()