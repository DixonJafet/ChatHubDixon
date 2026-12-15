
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

    # 2. Construir contexto para la respuesta.
    context_parts = []

    for result in results:
        context_parts.append(
            f"Repositorio: {result.get('repository')}\n"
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
            "Use relevant retrieved context as supporting evidence. If context is from a "
            "different repository than ChatContext, do not use it to describe this project or "
            "identify yourself. Do not invent details. "
            "Never cite or list sources, repository names as attribution, file paths, chunk "
            "numbers, or similarity scores in your response. Answer directly using the retrieved "
            "information without source references. "
            "When asked about yourself, describe the active project and API using relevant context. "
            "For a greeting, reply only with a short greeting and invitation to ask "
            "something; do not add a project summary or sources. "
            "Be concise by default and expand when asked."
        ),
        input=(
            f"USER REQUEST:\n{question}\n\n"
            f"RETRIEVED CONTEXT:\n{context}\n\n"
            "Answer clearly and concretely. Do not include citations or source details."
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
