
import os

from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

from rag.search import search

load_dotenv()

PROJECT_ENDPOINT = os.getenv("AZURE_AI_PROJECT_ENDPOINT", "").strip()
MODEL_DEPLOYMENT = os.getenv("AZURE_AI_MODEL_DEPLOYMENT", "").strip()


def create_client():
    if not PROJECT_ENDPOINT or not MODEL_DEPLOYMENT:
        raise ValueError(
            "Configura AZURE_AI_PROJECT_ENDPOINT y "
            "AZURE_AI_MODEL_DEPLOYMENT en el archivo .env."
        )

    project = AIProjectClient(
        endpoint=PROJECT_ENDPOINT,
        credential=DefaultAzureCredential(),
    )

    return project.get_openai_client()


def answer_question(question: str, top_k: int = 3):
    if not question or not question.strip():
        raise ValueError("La pregunta no puede estar vacía.")

    # Gather RAG context before generating the response.
    # 1. Recuperar fragmentos relevantes con el buscador existente.
    results = search(question, top_k=top_k)

    # 2. Construir el contexto incluyendo referencias a los archivos.
    context_parts = []

    for i, result in enumerate(results, start=1):
        context_parts.append(
            f"[Fuente {i}]\n"
            f"Repositorio: {result.get('repository')}\n"
            f"Archivo: {result.get('file_path')}\n"
            f"Fragmento: {result.get('chunk_index')}\n"
            f"Similitud coseno: {result.get('score', 0):.4f}\n"
            f"Contenido:\n{result.get('text', '')}"
        )

    context = "\n\n".join(context_parts)

    # 3. Pedir a GPT-5 mini una respuesta fundamentada en el contexto.
    client = create_client()

    response = client.responses.create(
        model=MODEL_DEPLOYMENT,
        #max_output_tokens=500,
        instructions=(
            "You are the assistant for the project identified by ChatContext in the user's input. "
            "Answer questions about that project and any context or conversation the user provides. "
            "The user's current question is the text after 'Question:'. Reply entirely in the "
            "language of that question; do not use the language of ChatContext or retrieved sources "
            "to choose your response language. "
            "Use relevant RAG sources as supporting evidence. If a retrieved source is from a "
            "different repository than ChatContext, do not use it to describe this project or "
            "identify yourself. Do not invent details. "
            "When asked about yourself, describe the active project and API using relevant context "
            "and sources. For a greeting, reply only with a short greeting and invitation to ask "
            "something; do not add a project summary or sources. "
            "Be concise by default, expand when asked, and cite relevant sources when available."
        ),
        input=(
            f"USER REQUEST:\n{question}\n\n"
            f"RETRIEVED SOURCES:\n{context}\n\n"
            "Answer the question clearly and concretely. Cite relevant sources when used."
        ),
    )

    # 4. Devolver la respuesta y las fuentes para que la API
    # pueda mostrarlas por separado.
    return {
        "answer": response.output_text,
        "sources": [
            {
                "repository": result.get("repository"),
                "file_path": result.get("file_path"),
                "chunk_index": result.get("chunk_index"),
                "score": result.get("score"),
            }
            for result in results
        ],
    }


if __name__ == "__main__":
    question = input("Pregunta sobre tus repositorios: ")

    try:
        result = answer_question(question)

        print("\nRESPUESTA:\n")
        print(result["answer"])

        print("\nFUENTES RECUPERADAS:\n")
        for source in result["sources"]:
            print(
                f"- {source['repository']} / "
                f"{source['file_path']} "
                f"(chunk {source['chunk_index']}, "
                f"similitud {source['score']:.4f})"
            )

    except Exception as error:
        print(f"Error al generar la respuesta: {error}")
        raise SystemExit(1)
