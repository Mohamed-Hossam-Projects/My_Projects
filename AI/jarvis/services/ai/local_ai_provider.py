# services/ai/local_ai_provider.py
"""
Local AI provider implementation - No API calls.
Uses pattern matching, context awareness, and rule-based intelligence.
"""

import re
import random
from typing import List, Optional, Dict
from datetime import datetime

from core.interfaces import AIProvider, Message
from core.exceptions import AIProviderError
from utils.logger import get_logger


class LocalAIProvider(AIProvider):
    """Local AI implementation using pattern matching and context awareness."""
    
    def __init__(self):
        self._logger = get_logger("jarvis.ai.local")
        self._knowledge_base = self._initialize_knowledge_base()
        self._conversation_context = []
        
    def _initialize_knowledge_base(self) -> Dict:
        """Initialize knowledge base with patterns and responses."""
        return {
            "greetings": {
                "patterns": [
                    r"\b(hi|hello|hey|greetings|good morning|good afternoon|good evening)\b",
                    r"\b(what's up|howdy|sup)\b"
                ],
                "responses": [
                    "Hello! How can I assist you today?",
                    "Hi there! What can I help you with?",
                    "Greetings! I'm here to help.",
                    "Hello! Ready to assist you."
                ]
            },
            "farewells": {
                "patterns": [
                    r"\b(bye|goodbye|see you|farewell|exit|quit)\b",
                    r"\b(thanks|thank you|thx)\s*(bye|goodbye)?\b"
                ],
                "responses": [
                    "Goodbye! Have a great day!",
                    "See you later! Take care.",
                    "Farewell! Until next time.",
                    "Goodbye! It was nice talking with you."
                ]
            },
            "questions": {
                "what": {
                    "patterns": [
                        r"\bwhat\s+(is|are|was|were|do|does|did|can|could|will|would)\b",
                        r"\bwhat\s+(time|date|day|weather|python|ai|jarvis|your name)\b",
                        r"\bwhat\s+(is|are)\s+(python|ai|artificial intelligence|machine learning)\b"
                    ],
                    "responses": {
                        "time": lambda: f"The current time is {datetime.now().strftime('%H:%M:%S')}",
                        "date": lambda: f"Today's date is {datetime.now().strftime('%B %d, %Y')}",
                        "day": lambda: f"Today is {datetime.now().strftime('%A')}",
                        "python": "Python is a high-level, interpreted programming language known for its simplicity and readability. It's widely used for web development, data science, AI, automation, and more.",
                        "ai": "Artificial Intelligence (AI) is the simulation of human intelligence by machines. It includes learning, reasoning, and self-correction. AI systems can perform tasks that typically require human intelligence.",
                        "artificial intelligence": "Artificial Intelligence (AI) is the simulation of human intelligence by machines. It includes learning, reasoning, and self-correction. AI systems can perform tasks that typically require human intelligence.",
                        "machine learning": "Machine Learning is a subset of AI that enables systems to learn and improve from experience without being explicitly programmed. It uses algorithms to analyze data and make predictions.",
                        "jarvis": "JARVIS stands for 'Just A Rather Very Intelligent System'. I'm an AI assistant designed to help you with various tasks, answer questions, and have conversations.",
                        "your name": "My name is JARVIS, which stands for 'Just A Rather Very Intelligent System'. I'm your AI assistant!",
                        "default": self._handle_what_question
                    }
                },
                "how": {
                    "patterns": [
                        r"\bhow\s+(are|do|does|did|can|could|will|would|should)\b",
                        r"\bhow\s+(to|do you|much|many|long|far|old|works|does it work)\b",
                        r"\bhow\s+(to\s+)?(learn|code|program|use|install|create|make|build)\b"
                    ],
                    "responses": {
                        "are you": "I'm doing well, thank you for asking! I'm functioning properly and ready to assist you. How can I help?",
                        "do you": "I work by processing your input, understanding context, and generating appropriate responses. I use pattern matching and context awareness to provide helpful answers.",
                        "works": "I work by analyzing your input, matching it against my knowledge base, and generating contextual responses. I also remember our conversation history to provide better answers.",
                        "does it work": "I work by analyzing your input, matching it against my knowledge base, and generating contextual responses. I also remember our conversation history to provide better answers.",
                        "to learn": "To learn effectively, start with the basics, practice regularly, work on projects, and don't be afraid to make mistakes. Consistency and hands-on experience are key!",
                        "to code": "To learn coding, choose a language (Python is great for beginners), start with tutorials, practice daily, build projects, and join coding communities for support.",
                        "to program": "To learn programming, start with fundamentals, choose a beginner-friendly language like Python, practice regularly, build projects, and learn from others' code.",
                        "default": self._handle_how_question
                    }
                },
                "why": {
                    "patterns": [
                        r"\bwhy\s+(is|are|do|does|did|can|could|will|would|should)\b",
                        r"\bwhy\s+(python|ai|programming|coding)\b"
                    ],
                    "responses": {
                        "python": "Python is popular because it's easy to learn, has a simple syntax, extensive libraries, strong community support, and is versatile for many applications from web development to AI.",
                        "ai": "AI is important because it can automate tasks, solve complex problems, analyze large amounts of data, improve efficiency, and enable new capabilities that weren't possible before.",
                        "programming": "Programming is important because it teaches problem-solving, logical thinking, enables automation, creates software solutions, and opens up many career opportunities in our digital world.",
                        "default": self._handle_why_question
                    }
                },
                "when": {
                    "patterns": [
                        r"\bwhen\s+(is|are|do|does|did|can|could|will|would|should)\b"
                    ],
                    "responses": [
                        "The timing depends on various factors. Could you be more specific?",
                        "I'd need more context to give you an accurate answer about timing.",
                        "That's a time-sensitive question. Let me help you figure that out."
                    ]
                },
                "where": {
                    "patterns": [
                        r"\bwhere\s+(is|are|do|does|did|can|could|will|would|should)\b"
                    ],
                    "responses": [
                        "I'd need more context to help you locate that.",
                        "Could you provide more details about what you're looking for?",
                        "Let me help you find that. What specifically are you trying to locate?"
                    ]
                }
            },
            "capabilities": {
                "patterns": [
                    r"\b(what\s+can\s+you\s+do|capabilities|features|help|commands)\b",
                    r"\b(what\s+are\s+you|who\s+are\s+you)\b"
                ],
                "responses": [
                    "I'm JARVIS, your AI assistant. I can help you with:\n"
                    "- Answering questions and having conversations\n"
                    "- Remembering information you tell me\n"
                    "- Assisting with various tasks\n"
                    "- Providing information and explanations\n"
                    "What would you like to know?",
                    "I'm JARVIS, an AI assistant designed to help you. "
                    "I can engage in conversations, remember information, "
                    "and assist with various tasks. How can I help you today?"
                ]
            },
            "math": {
                "patterns": [
                    r"\b(calculate|compute|what\s+is)\s+(\d+[\+\-\*\/]\d+|\d+\s*[\+\-\*\/]\s*\d+)",
                    r"\b(\d+)\s*([\+\-\*\/])\s*(\d+)"
                ],
                "handler": self._handle_math
            },
            "compliments": {
                "patterns": [
                    r"\b(you're|you are)\s+(great|awesome|amazing|good|smart|intelligent|helpful)\b",
                    r"\b(thanks|thank you|appreciate)\b"
                ],
                "responses": [
                    "Thank you! I'm glad I could help.",
                    "You're welcome! Happy to assist.",
                    "Thanks! I'm here whenever you need me.",
                    "I appreciate that! Let me know if you need anything else."
                ]
            },
            "apologies": {
                "patterns": [
                    r"\b(sorry|apologize|apology|my bad|oops)\b"
                ],
                "responses": [
                    "No worries at all! How can I help you?",
                    "That's perfectly fine. What can I assist you with?",
                    "No problem! Is there anything you'd like to ask?"
                ]
            }
        }
    
    def _handle_math(self, text: str) -> Optional[str]:
        """Handle mathematical calculations."""
        try:
            # Find math expressions
            patterns = [
                r"(\d+)\s*([\+\-\*\/])\s*(\d+)",
                r"calculate\s+(\d+)\s*([\+\-\*\/])\s*(\d+)",
                r"what\s+is\s+(\d+)\s*([\+\-\*\/])\s*(\d+)"
            ]
            
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    if len(match.groups()) == 3:
                        num1, op, num2 = match.groups()
                    else:
                        continue
                    
                    num1, num2 = float(num1), float(num2)
                    
                    if op == '+':
                        result = num1 + num2
                    elif op == '-':
                        result = num1 - num2
                    elif op == '*':
                        result = num1 * num2
                    elif op == '/':
                        if num2 == 0:
                            return "I can't divide by zero. Please provide a valid divisor."
                        result = num1 / num2
                    else:
                        continue
                    
                    return f"The result is {result}"
        except Exception as e:
            self._logger.error(f"Math calculation error: {e}")
        
        return None
    
    def _extract_context(self, messages: List[Message]) -> str:
        """Extract relevant context from conversation history."""
        if not messages:
            return ""
        
        # Get last few messages for context
        recent_messages = messages[-5:]
        context_parts = []
        
        for msg in recent_messages:
            if msg.role == "user":
                context_parts.append(f"User: {msg.content}")
            elif msg.role == "assistant":
                context_parts.append(f"Assistant: {msg.content}")
        
        return " ".join(context_parts)
    
    def _handle_what_question(self, text: str) -> str:
        """Handle 'what' questions with better context."""
        text_lower = text.lower()
        
        # Check for specific topics
        if "python" in text_lower:
            return "Python is a high-level, interpreted programming language known for its simplicity and readability. It's widely used for web development, data science, AI, automation, and more."
        elif "ai" in text_lower or "artificial intelligence" in text_lower:
            return "Artificial Intelligence (AI) is the simulation of human intelligence by machines. It includes learning, reasoning, and self-correction. AI systems can perform tasks that typically require human intelligence."
        elif "jarvis" in text_lower or "your name" in text_lower:
            return "My name is JARVIS, which stands for 'Just A Rather Very Intelligent System'. I'm your AI assistant designed to help you!"
        elif "time" in text_lower:
            return f"The current time is {datetime.now().strftime('%H:%M:%S')}"
        elif "date" in text_lower:
            return f"Today's date is {datetime.now().strftime('%B %d, %Y')}"
        elif "day" in text_lower:
            return f"Today is {datetime.now().strftime('%A')}"
        else:
            # Extract the subject of the question
            match = re.search(r"what\s+(is|are)\s+([^?]+)", text_lower)
            if match:
                subject = match.group(2).strip()
                return f"'{subject}' is an interesting topic. Could you provide more context about what specifically you'd like to know about it?"
            return "I'm processing your question. Could you provide more details so I can give you a better answer?"
    
    def _handle_how_question(self, text: str) -> str:
        """Handle 'how' questions with better context."""
        text_lower = text.lower()
        
        if "are you" in text_lower:
            return "I'm doing well, thank you for asking! I'm functioning properly and ready to assist you. How can I help?"
        elif "do you work" in text_lower or "does it work" in text_lower or "works" in text_lower:
            return "I work by analyzing your input, matching it against my knowledge base, and generating contextual responses. I also remember our conversation history to provide better answers."
        elif "to learn" in text_lower:
            return "To learn effectively, start with the basics, practice regularly, work on projects, and don't be afraid to make mistakes. Consistency and hands-on experience are key!"
        elif "to code" in text_lower or "to program" in text_lower:
            return "To learn coding, choose a language (Python is great for beginners), start with tutorials, practice daily, build projects, and join coding communities for support."
        else:
            match = re.search(r"how\s+(to|do|can)\s+([^?]+)", text_lower)
            if match:
                action = match.group(2).strip()
                return f"To {action}, I'd recommend starting with the basics, researching best practices, and practicing step by step. Would you like more specific guidance on '{action}'?"
            return "I'd be happy to help you with that. Could you provide more details about what you're trying to accomplish?"
    
    def _handle_why_question(self, text: str) -> str:
        """Handle 'why' questions with better context."""
        text_lower = text.lower()
        
        if "python" in text_lower:
            return "Python is popular because it's easy to learn, has a simple syntax, extensive libraries, strong community support, and is versatile for many applications from web development to AI."
        elif "ai" in text_lower or "artificial intelligence" in text_lower:
            return "AI is important because it can automate tasks, solve complex problems, analyze large amounts of data, improve efficiency, and enable new capabilities that weren't possible before."
        elif "programming" in text_lower or "coding" in text_lower:
            return "Programming is important because it teaches problem-solving, logical thinking, enables automation, creates software solutions, and opens up many career opportunities in our digital world."
        else:
            match = re.search(r"why\s+(is|are|do|does)\s+([^?]+)", text_lower)
            if match:
                subject = match.group(2).strip()
                return f"That's a great question about '{subject}'. There could be several reasons. Could you provide more context so I can give you a more specific answer?"
            return "That's an interesting question. Could you provide more context so I can give you a better explanation?"
    
    def _find_best_match(self, text: str, context: str = "") -> Optional[str]:
        """Find the best matching response pattern."""
        text_lower = text.lower()
        combined_text = f"{text_lower} {context.lower()}"
        
        # Check each knowledge category
        for category, data in self._knowledge_base.items():
            if "patterns" in data:
                for pattern in data["patterns"]:
                    if re.search(pattern, combined_text, re.IGNORECASE):
                        if "handler" in data:
                            result = data["handler"](text)
                            if result:
                                return result
                        elif "responses" in data:
                            if isinstance(data["responses"], list):
                                return random.choice(data["responses"])
                            elif isinstance(data["responses"], dict):
                                # Check for specific handlers
                                for key, handler in data["responses"].items():
                                    if key != "default" and key in text_lower:
                                        if callable(handler):
                                            # Check if it's a lambda (no args) or method (needs text arg)
                                            try:
                                                import inspect
                                                sig = inspect.signature(handler)
                                                if len(sig.parameters) == 0:
                                                    return handler()
                                                else:
                                                    return handler(text)
                                            except:
                                                # Fallback: try calling with text
                                                try:
                                                    return handler(text)
                                                except:
                                                    return handler()
                                # Check for default handler
                                if "default" in data["responses"]:
                                    default = data["responses"]["default"]
                                    if callable(default):
                                        try:
                                            import inspect
                                            sig = inspect.signature(default)
                                            if len(sig.parameters) == 0:
                                                return default()
                                            else:
                                                return default(text)
                                        except:
                                            return default(text)
                                    return default
                                return "I understand. How can I help?"
        
        return None
    
    def _generate_contextual_response(self, text: str, messages: List[Message]) -> str:
        """Generate a contextual response based on conversation history."""
        context = self._extract_context(messages)
        
        # Try to find a pattern match first
        match = self._find_best_match(text, context)
        if match:
            return match
        
        # Enhanced question detection
        text_lower = text.lower()
        
        # Check if it's a question
        is_question = text.strip().endswith('?') or any(word in text_lower for word in ['what', 'how', 'why', 'when', 'where', 'who', 'which'])
        
        if is_question:
            # Try to provide a helpful response even if no exact match
            if "explain" in text_lower or "tell me" in text_lower:
                # Extract the topic
                match = re.search(r"(explain|tell me about)\s+([^?]+)", text_lower)
                if match:
                    topic = match.group(2).strip()
                    return f"I'd be happy to explain '{topic}'. While I may not have all the details, I can tell you that it's an interesting topic. Could you ask a more specific question about it?"
            
            # Generic question response
            return "That's a good question. I'm processing it and trying to provide you with the best answer. Could you rephrase it or provide more context so I can help you better?"
        
        # If no pattern match, generate a contextual response
        if messages:
            # Reference previous conversation
            last_user_msg = None
            for msg in reversed(messages):
                if msg.role == "user":
                    last_user_msg = msg.content
                    break
            
            if last_user_msg and last_user_msg != text:
                # Check if user is continuing a topic
                if any(word in text_lower for word in ['yes', 'no', 'ok', 'okay', 'sure', 'alright']):
                    return "Great! How can I help you further?"
                
                responses = [
                    f"I understand you're asking about '{text}'. Let me help you with that.",
                    f"Regarding '{text}', I can provide some information. Could you be more specific?",
                    f"That's an interesting topic. What specifically would you like to know about '{text}'?",
                    f"I see you're interested in '{text}'. How can I assist you with that?"
                ]
                return random.choice(responses)
        
        # Default intelligent responses
        default_responses = [
            "I understand. Could you provide more details so I can help you better?",
            "That's interesting. Let me think about how I can assist you with that.",
            "I'm processing your request. Could you elaborate a bit more?",
            "I'd be happy to help. What specific information are you looking for?",
            "I see. How would you like me to assist you with that?",
            "That's a good point. Let me help you with that."
        ]
        
        return random.choice(default_responses)
    
    async def generate_response(
        self,
        messages: List[Message],
        system_prompt: str,
        **kwargs
    ) -> str:
        """Generate a response using local AI (no API calls)."""
        try:
            if not messages:
                return "Hello! How can I assist you today?"
            
            # Get the latest user message
            last_message = messages[-1]
            user_input = last_message.content
            
            # Generate response
            response = self._generate_contextual_response(user_input, messages)
            
            self._logger.info(f"Generated local AI response for: {user_input[:50]}...")
            return response
            
        except Exception as e:
            self._logger.error(f"Local AI error: {e}")
            raise AIProviderError(f"Failed to generate response: {e}")
    
    async def generate_code(
        self,
        prompt: str,
        language: str = "python"
    ) -> str:
        """Generate code based on prompt (simplified local version)."""
        # This is a simplified code generator
        # In a real implementation, you might use a local code model or templates
        
        code_templates = {
            "python": {
                "hello": "print('Hello, World!')",
                "function": f"def {prompt.split()[-1] if prompt.split() else 'my_function'}():\n    # Your code here\n    pass",
                "class": f"class {prompt.split()[-1] if prompt.split() else 'MyClass'}:\n    def __init__(self):\n        pass"
            }
        }
        
        # Simple pattern matching for code generation
        prompt_lower = prompt.lower()
        
        if "hello" in prompt_lower or "world" in prompt_lower:
            return code_templates[language]["hello"]
        elif "function" in prompt_lower:
            return code_templates[language]["function"]
        elif "class" in prompt_lower:
            return code_templates[language]["class"]
        else:
            return f"# {language} code for: {prompt}\n# Please provide more specific requirements for code generation.\n# I can help with basic structures, but detailed code needs more context."

