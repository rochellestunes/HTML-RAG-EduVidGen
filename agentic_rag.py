from __future__ import annotations

import json
import os
from typing import Dict, Any, List

from dotenv import load_dotenv
from groq import Groq

from rag_utils import retrieve_context

load_dotenv()

DEFAULT_MODEL = "llama-3.3-70b-versatile"


class AgenticRAGScriptGenerator:
    def __init__(self, model: str = DEFAULT_MODEL):
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError(
                "GROQ_API_KEY is missing. Add it to your .env file."
            )

        self.client = Groq(api_key=api_key)
        self.model = model

    def call_groq_json(
        self,
        system_prompt: str,
        user_prompt: str,
    ) -> Dict[str, Any]:

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            temperature=0.2,
            response_format={"type": "json_object"},
        )

        content = response.choices[0].message.content

        try:
            return json.loads(content)

        except json.JSONDecodeError:
            raise ValueError(
                f"Groq did not return valid JSON:\n{content}"
            )

    def plan_retrieval_queries(
        self,
        topic: str,
        subtopic: str,
    ) -> List[str]:

        system_prompt = """
You are an educational planning agent.
Your job is to create search queries for a RAG retriever.

Return only valid JSON.

JSON format:
{
  "queries": [
    "query 1",
    "query 2",
    "query 3"
  ]
}
"""

        user_prompt = f"""
Topic: {topic}
Subtopic: {subtopic}

Generate 3 useful retrieval queries needed to create an educational video script.
The queries should cover definition, operations/working, examples, applications, and complexity if relevant.
"""

        result = self.call_groq_json(
            system_prompt,
            user_prompt,
        )

        queries = result.get("queries", [])

        if not isinstance(queries, list) or not queries:
            return [subtopic]

        return [
            str(q).strip()
            for q in queries
            if str(q).strip()
        ]

    def retrieve_agentic_context(
        self,
        topic: str,
        subtopic: str,
    ) -> str:

        queries = self.plan_retrieval_queries(
            topic,
            subtopic,
        )

        all_contexts = []

        for query in queries:
            context = retrieve_context(
                query=query,
                top_k=4,
            )

            if context.strip():
                all_contexts.append(
                    f"""
=== Retrieval Query ===
{query}

=== Retrieved Content ===
{context}
""".strip()
                )

        return "\n\n".join(all_contexts)

    def evaluate_context(
        self,
        topic: str,
        subtopic: str,
        context: str,
    ) -> Dict[str, Any]:

        system_prompt = """
You are an educational quality-checking agent.
Check whether the retrieved context is enough to generate a clear educational video script.

Return only valid JSON.

JSON format:
{
  "is_sufficient": true,
  "missing_points": ["point 1", "point 2"],
  "extra_query": "one extra query if needed"
}
"""

        user_prompt = f"""
Topic: {topic}
Subtopic: {subtopic}

Retrieved Context:
{context}

Check if this context is sufficient for generating a beginner-friendly educational video script.
"""

        return self.call_groq_json(
            system_prompt,
            user_prompt,
        )

    def generate_script_from_context(
        self,
        topic: str,
        subtopic: str,
        context: str,
    ) -> Dict[str, Any]:

        system_prompt = """
You are an educational script generation agent.

You must generate a structured JSON script for an educational video.

Return only valid JSON.
Do not include markdown.
Do not include explanation outside JSON.

Required JSON schema:
{
  "topic": "string",
  "subtopic": "string",
  "learning_objectives": ["string"],

  "scenes": [
    {
      "scene_id": 1,

      "slide_title": "string",

      "slide_text": [
        "bullet point 1",
        "bullet point 2",
        "bullet point 3"
      ],

      "narration": "Detailed spoken explanation",

      "diagram_type": "string",

      "duration_seconds": 30
    }
  ]
}

IMPORTANT RULES:

1. Generate 5 to 7 scenes.

2. Each scene should explain ONE concept only.

3. slide_text:
- Must contain short bullet points only
- Maximum 3 to 5 points
- No paragraphs
- No detailed explanation
- Keep slides concise and visual

4. narration:
- Must provide detailed explanation
- Must sound like a teacher teaching students
- Must NOT repeat slide_text word-for-word
- Use simple educational language
- Add examples where useful
- Explain concepts conversationally

5. narration should expand on:
- reasoning
- examples
- applications
- understanding

6. Use retrieved context but rewrite naturally.

7. Do not repeat information across scenes.

8. diagram_type must always be "none"

9. duration_seconds should usually be between 20 and 45.
"""

        user_prompt = f"""
Topic: {topic}
Subtopic: {subtopic}

Retrieved Educational Context:
{context}

Generate the final JSON script for my educational text-to-video pipeline.
"""

        return self.call_groq_json(
            system_prompt,
            user_prompt,
        )

    def generate_script(
        self,
        subtopic: str,
        topic: str = "Linear Data Structures",
    ) -> Dict[str, Any]:

        print("Agent step 1: Planning retrieval queries...")

        context = self.retrieve_agentic_context(
            topic,
            subtopic,
        )

        print("Agent step 2: Evaluating retrieved context...")

        evaluation = self.evaluate_context(
            topic,
            subtopic,
            context,
        )

        is_sufficient = evaluation.get(
            "is_sufficient",
            True,
        )

        if not is_sufficient:
            extra_query = evaluation.get(
                "extra_query",
                "",
            )

            if extra_query:
                print(
                    f"Agent step 3: Extra retrieval for: {extra_query}"
                )

                extra_context = retrieve_context(
                    extra_query,
                    top_k=4,
                )

                context = context + "\n\n" + extra_context

        print("Agent step 4: Generating final JSON script...")

        script = self.generate_script_from_context(
            topic,
            subtopic,
            context,
        )

        return script


def generate_agentic_script(
    subtopic: str,
    topic: str = "Linear Data Structures",
) -> Dict[str, Any]:

    generator = AgenticRAGScriptGenerator()

    return generator.generate_script(
        topic=topic,
        subtopic=subtopic,
    )


if __name__ == "__main__":
    subtopic = input("Enter subtopic: ").strip()

    script = generate_agentic_script(subtopic)

    print(json.dumps(script, indent=2))