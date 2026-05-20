import os
import json
import re
from openai import OpenAI


class AIInterviewer:
    """AI-powered interview question generator and evaluator using NVIDIA NIM API."""

    NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"
    MODEL = "meta/llama-3.1-70b-instruct"

    TYPE_FOCUS = {
        "Technical": (
            "Focus on technical skills: algorithms, data structures, system design, "
            "coding practices, debugging, scalability, and tools/technologies mentioned in the resume."
        ),
        "HR": (
            "Focus on behavioral and soft skills: teamwork, leadership, conflict resolution, "
            "communication, career goals, cultural fit, and past experiences using the STAR method."
        ),
        "General": (
            "Focus on general interview topics: professional background, strengths and weaknesses, "
            "motivation, industry knowledge, problem-solving approach, and career aspirations."
        ),
        "Mixed": (
            "Mix of technical, behavioral, and general questions. Include coding/system design questions, "
            "behavioral questions using STAR method, and general career questions."
        ),
    }

    DIFFICULTY_DESC = {
        "Beginner": "simple, entry-level questions suitable for someone with 0-1 years of experience",
        "Intermediate": "moderately challenging questions for someone with 2-4 years of experience",
        "Advanced": "challenging questions for senior candidates with 5+ years of experience",
        "Expert": "highly complex questions for principal/staff level engineers or senior executives",
    }

    def __init__(self, resume_text: str, interview_type: str, difficulty: str,
                 num_questions: int = 5, follow_up: bool = True):
        self.resume_text = resume_text[:4000]  # Limit to avoid token overflow
        self.interview_type = interview_type
        self.difficulty = difficulty
        self.num_questions = num_questions
        self.follow_up = follow_up
        self.client = self._init_client()

    def _init_client(self) -> OpenAI:
        api_key = os.getenv("NVIDIA_KEY")
        if not api_key:
            raise EnvironmentError("NVIDIA_KEY environment variable not set.")
        return OpenAI(base_url=self.NVIDIA_BASE_URL, api_key=api_key)

    def _call_api(self, messages: list, max_tokens: int = 600) -> str:
        """Make an API call and return the response text."""
        try:
            response = self.client.chat.completions.create(
                model=self.MODEL,
                messages=messages,
                max_tokens=max_tokens,
                temperature=0.7,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise RuntimeError(f"AI API call failed: {str(e)}")

    def _system_prompt(self) -> str:
        focus = self.TYPE_FOCUS.get(self.interview_type, self.TYPE_FOCUS["General"])
        diff = self.DIFFICULTY_DESC.get(self.difficulty, self.DIFFICULTY_DESC["Intermediate"])

        return f"""You are an expert technical recruiter conducting a {self.interview_type} interview.

CANDIDATE RESUME:
{self.resume_text}

INTERVIEW GUIDELINES:
- Interview type: {self.interview_type}
- Difficulty: {self.difficulty} ({diff})
- Total questions: {self.num_questions}
- {focus}

IMPORTANT:
- Generate questions directly based on the candidate's actual resume content
- Reference specific technologies, projects, companies, or experiences from their resume when relevant
- Keep questions concise and clear
- Do not include numbering like "Question 1:" in your questions
- Ask one question at a time"""

    def start_interview(self) -> tuple[str, str]:
        """Generate intro message and first question."""
        messages = [
            {"role": "system", "content": self._system_prompt()},
            {
                "role": "user",
                "content": (
                    f"Start the interview. First, give a brief 1-2 sentence warm welcome as an interviewer "
                    f"(mention the interview type and candidate's background briefly). "
                    f"Then on a new line starting with 'QUESTION:', ask the first interview question "
                    f"tailored to the candidate's resume."
                )
            }
        ]

        response = self._call_api(messages, max_tokens=400)

        # Split intro from question
        if "QUESTION:" in response:
            parts = response.split("QUESTION:", 1)
            intro = parts[0].strip()
            question = parts[1].strip()
        else:
            # Fallback: treat whole response as intro, generate question separately
            intro = response
            question = self._get_standalone_question(1)

        return intro, question

    def _get_standalone_question(self, question_num: int) -> str:
        """Generate a standalone question."""
        messages = [
            {"role": "system", "content": self._system_prompt()},
            {
                "role": "user",
                "content": (
                    f"Ask question #{question_num} of {self.num_questions}. "
                    f"Output ONLY the question, no preamble, no numbering."
                )
            }
        ]
        return self._call_api(messages, max_tokens=200)

    def get_next_question(self, conversation_history: list, question_num: int) -> str:
        """Generate the next interview question based on conversation so far."""
        # Build conversation context
        messages = [{"role": "system", "content": self._system_prompt()}]

        for msg in conversation_history:
            role = msg["role"]
            content = msg["content"]
            msg_type = msg.get("type", "text")

            if msg_type in ("intro", "question"):
                messages.append({"role": "assistant", "content": content})
            elif msg_type == "feedback":
                messages.append({"role": "assistant", "content": f"[FEEDBACK PROVIDED]"})
            elif role == "user" and content != "[Skipped]":
                messages.append({"role": "user", "content": content})

        messages.append({
            "role": "user",
            "content": (
                f"Ask question #{question_num} of {self.num_questions}. "
                f"Make sure it's different from previous questions and still tailored to the resume. "
                f"Output ONLY the question, no preamble, no numbering."
            )
        })

        return self._call_api(messages, max_tokens=200)

    def evaluate_answer(self, question: str, answer: str) -> tuple[str, int]:
        """Evaluate the candidate's answer and return (feedback, score)."""
        messages = [
            {"role": "system", "content": self._system_prompt()},
            {
                "role": "user",
                "content": f"""Evaluate this interview answer.

QUESTION: {question}

CANDIDATE'S ANSWER: {answer}

Provide:
1. A score from 1-10 on the first line as: SCORE: X
2. Brief, specific feedback (3-5 sentences) covering:
   - What was good about the answer
   - What could be improved
   - A specific tip for a better answer
Keep feedback constructive and actionable."""
            }
        ]

        response = self._call_api(messages, max_tokens=400)

        # Extract score
        score = 5  # default
        score_match = re.search(r"SCORE:\s*(\d+)", response, re.IGNORECASE)
        if score_match:
            score = min(10, max(1, int(score_match.group(1))))
            # Remove score line from feedback
            feedback = re.sub(r"SCORE:\s*\d+\s*\n?", "", response).strip()
        else:
            feedback = response

        return feedback, score

    def get_hint(self, question: str) -> str:
        """Generate a hint for the current question."""
        messages = [
            {"role": "system", "content": self._system_prompt()},
            {
                "role": "user",
                "content": (
                    f"The candidate is struggling with this question: '{question}'. "
                    f"Provide a short, helpful hint (1-2 sentences) without giving away the answer."
                )
            }
        ]
        return self._call_api(messages, max_tokens=150)
