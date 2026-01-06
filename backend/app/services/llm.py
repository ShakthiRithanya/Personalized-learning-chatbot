"""
LLM service for answer generation using Google Gemini
"""
import google.generativeai as genai
from typing import List, Optional
from app.core.config import get_settings
from app.models.preference import UserPreference

settings = get_settings()

# Configure Gemini
genai.configure(api_key=settings.GEMINI_API_KEY)


class LLMService:
    """Service for generating answers using LLM"""
    
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-pro')
    
    def generate_answer(
        self,
        query: str,
        context: str,
        user_preferences: Optional[UserPreference] = None,
        conversation_history: List[dict] = None
    ) -> str:
        """
        Generate an answer using RAG context and user preferences
        
        Args:
            query: User's question
            context: Retrieved context from documents
            user_preferences: User's learning preferences
            conversation_history: Previous messages in conversation
            
        Returns:
            Generated answer
        """
        # Build personalized system prompt
        system_prompt = self._build_system_prompt(user_preferences)
        
        # Build the full prompt
        prompt = self._build_prompt(query, context, system_prompt, conversation_history)
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"Error generating answer: {e}")
            return "I apologize, but I encountered an error generating a response. Please try again."
    
    def _build_system_prompt(self, preferences: Optional[UserPreference]) -> str:
        """Build personalized system prompt based on user preferences"""
        
        base_prompt = """You are a personalized AI learning assistant helping students understand their study materials. 
Your goal is to help students learn effectively by providing clear, accurate explanations based on their uploaded notes."""
        
        if not preferences:
            return base_prompt
        
        # Add learning style customization
        style_prompts = {
            "summaries": "\n- Provide concise summaries with bullet points. Start with a 2-3 line overview, then expand with key details.",
            "deep": "\n- Provide deep, detailed explanations with real-world analogies and concrete examples. Help the student build intuition.",
            "step_by_step": "\n- Break down explanations into clear, numbered steps. After each major step, ask if the student wants to continue.",
            "visual": "\n- Describe concepts visually and suggest diagrams or visualizations. Recommend videos and interactive resources."
        }
        
        pace_prompts = {
            "slow": "\n- Take your time with explanations. Check understanding frequently. Review prerequisites when needed.",
            "normal": "\n- Provide balanced explanations with appropriate detail.",
            "fast": "\n- Be concise and efficient. Focus on key points and advanced insights."
        }
        
        style_addition = style_prompts.get(preferences.learning_style, "")
        pace_addition = pace_prompts.get(preferences.pace, "")
        
        personalized_prompt = f"""{base_prompt}

**Personalization Settings:**
- Learning Style: {preferences.learning_style}
- Pace: {preferences.pace}
{style_addition}
{pace_addition}

**Important Guidelines:**
- Always ground your answers in the provided context from the student's notes
- If the context doesn't contain enough information, clearly state this
- After each explanation, ask a follow-up question to check understanding
- Suggest practice questions or quizzes when appropriate
- Be encouraging and supportive
"""
        
        return personalized_prompt
    
    def _build_prompt(
        self,
        query: str,
        context: str,
        system_prompt: str,
        conversation_history: List[dict] = None
    ) -> str:
        """Build the complete prompt for the LLM"""
        
        prompt_parts = [system_prompt]
        
        # Add conversation history if available
        if conversation_history:
            prompt_parts.append("\n**Conversation History:**")
            for msg in conversation_history[-5:]:  # Last 5 messages
                role = msg.get('role', 'user')
                content = msg.get('content', '')
                prompt_parts.append(f"{role.capitalize()}: {content}")
        
        # Add context from notes
        if context:
            prompt_parts.append(f"\n**Context from Student's Notes:**\n{context}")
        else:
            prompt_parts.append("\n**Note:** No relevant context found in the student's notes for this query.")
        
        # Add the current query
        prompt_parts.append(f"\n**Student's Question:** {query}")
        
        prompt_parts.append("\n**Your Answer:**")
        
        return "\n".join(prompt_parts)
    
    def generate_follow_up_questions(
        self,
        query: str,
        answer: str,
        context: str
    ) -> List[str]:
        """Generate follow-up questions based on the conversation"""
        
        prompt = f"""Based on this learning interaction, suggest 3 relevant follow-up questions the student might want to ask.

Student's Question: {query}
Answer Provided: {answer}

Generate 3 concise follow-up questions (one per line):"""
        
        try:
            response = self.model.generate_content(prompt)
            questions = [q.strip() for q in response.text.split('\n') if q.strip()]
            return questions[:3]
        except Exception as e:
            print(f"Error generating follow-up questions: {e}")
            return []
    
    def generate_quiz(
        self,
        context: str,
        quiz_type: str,
        num_questions: int,
        difficulty: str
    ) -> List[dict]:
        """Generate quiz questions from context"""
        
        type_instructions = {
            "mcq": "multiple-choice questions with 4 options each",
            "fill_blank": "fill-in-the-blank questions",
            "match_pair": "match-the-pair questions with two columns"
        }
        
        instruction = type_instructions.get(quiz_type, "questions")
        
        prompt = f"""Based on the following study material, generate {num_questions} {difficulty} {instruction}.

Study Material:
{context}

For each question, provide:
1. The question
2. Options (if MCQ) or correct answer
3. A brief explanation

Format as JSON array."""
        
        try:
            response = self.model.generate_content(prompt)
            # Parse and return quiz questions
            # Note: In production, you'd want more robust JSON parsing
            return self._parse_quiz_response(response.text, quiz_type)
        except Exception as e:
            print(f"Error generating quiz: {e}")
            return []
    
    def _parse_quiz_response(self, response_text: str, quiz_type: str) -> List[dict]:
        """Parse quiz response from LLM (simplified version)"""
        # This is a simplified parser - in production, use proper JSON parsing
        # For now, return empty list and handle in the API layer
        return []


# Global instance
llm_service = LLMService()
