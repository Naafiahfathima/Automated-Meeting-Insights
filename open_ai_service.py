from langchain_openai import ChatOpenAI
import os

class ChatOpenAIService:
    def __init__(self):
        """Initialize the OpenAI API and language model."""
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY is missing. Set it in the environment variables.")
        self.llm = None
        self._initialize_llm()

    def _initialize_llm(self):
        """Initialize the language model with GPT-4."""
        self.llm = ChatOpenAI(model="gpt-4", openai_api_key=self.api_key)

    def generate_todo_list(self, transcription: str) -> list:
        """
        Extracts actionable to-do items from the transcription.
        Cleans up the response to avoid garbled outputs.
        """
        prompt = (
            "Extract only the actionable to-do items from the transcription. "
            "If there are none, return nothing (do not include 'No to-do items'). "
            "Each item should be clear, concise, and actionable."
            "Each item should be on a new line:\n\n"
            f"{transcription}"
        )

        try:
            response = self.llm.invoke(prompt)
            result = getattr(response, "content", "").strip()  # Safe access to content
            print(f"Raw To-Do Response: {result}")

            # Ensure the response is split into a list of to-do items
            todos = result.split("\n")
            return [todo.strip() for todo in todos if todo.strip()]
        except Exception as e:
            print(f"Error generating to-do list: {e}")
            return []

    def summarize_transcription(self, transcription: str) -> str:
        """
        Summarizes the transcription concisely using OpenAI's GPT-4.
        """
        prompt = (
            "Extract the key points from the following transcription. Do not include introductory phrases like "
            "'The transcript discusses' or 'The speaker said'. Keep it direct and concise:\n\n"
            f"{transcription}"
        )

        try:
            response = self.llm.invoke(prompt)
            return getattr(response, "content", "Summary unavailable.").strip()
        except Exception as e:
            print(f"Error summarizing transcription: {e}")
            return "Summary unavailable."
