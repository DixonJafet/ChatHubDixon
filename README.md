# 🤖 ChatHubDixon

**ChatHubDixon** is an AI-powered portfolio assistant that answers technical questions about GitHub projects using a **Retrieval-Augmented Generation (RAG)** pipeline. It turns repository content into searchable chunks, retrieves the most relevant sources with Azure AI Search, and generates grounded responses with Azure AI Foundry.

The application is available as an API-backed portfolio experience:

**[🚀 Try the API](https://dixon-gpt.vercel.app/)**

---

## 🧩 Overview

ChatHubDixon allows visitors to ask natural-language questions about Dixon Jafet's software projects. Instead of responding only from model knowledge, the system retrieves context from indexed repository files and uses that context to provide concise, technically relevant answers with source references.

---

## 💻 Tech Stack

| Area | Technology |
|------|------------|
| 🐍 Language | Python |
| 🔌 API | FastAPI |
| 🧠 AI Generation | Azure AI Foundry / OpenAI Responses API |
| 🔢 Embeddings | Azure OpenAI |
| 🔎 Vector Search | Azure AI Search |
| ☁️ Cloud Hosting | Azure Functions |
| 🌐 Frontend Integration | Vercel |
| 🏗️ Infrastructure as Code | Azure Bicep |
| 🔐 Authentication | Azure DefaultAzureCredential / Managed Identity |
| ⚙️ Configuration | python-dotenv |

---

## ☁️ Cloud Architecture

| Service | Purpose |
|---------|---------|
| Azure Functions | Hosts the FastAPI application through an ASGI adapter |
| Azure AI Foundry | Provides the deployed language model used to generate answers |
| Azure OpenAI | Generates embeddings for portfolio questions and repository chunks |
| Azure AI Search | Stores and retrieves vector-based repository context |
| Azure Storage | Supports deployed application resources |
| Azure Managed Identity | Provides secure Azure service-to-service authentication |
| Vercel | Hosts the portfolio/API interface |

The RAG workflow is:

1. Repository files are ingested and split into chunks.
2. Each chunk is converted into a vector embedding.
3. Embeddings are indexed in Azure AI Search.
4. The user's question is embedded and matched with relevant chunks.
5. Azure AI Foundry receives the question and retrieved context.
6. The API returns a grounded answer and source metadata.

---

## 🔌 API

The public interface is available at:

[https://dixon-gpt.vercel.app/](https://dixon-gpt.vercel.app/)

### 🌐 Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `GET` | `/health` | Check API availability |
| `POST` | `/api/v1/chat` | Ask a question about the portfolio repositories |


---

### 🔧 Configure environment variables

Create a `.env` file in the project root:

```text
AZURE_AI_PROJECT_ENDPOINT=https://<ai-project-resource>.services.ai.azure.com/api/projects/<project-name>
AZURE_AI_MODEL_DEPLOYMENT=<chat-model-deployment>
AZURE_OPENAI_ENDPOINT=https://<azure-openai-resource>.openai.azure.com
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=<embedding-deployment>
AZURE_SEARCH_ENDPOINT=https://<search-service>.search.windows.net
AZURE_SEARCH_INDEX=chathubdixon-index
GITHUB_TOKEN=<optional-github-token>
```
---

## 🚀 Azure Deployment

The infrastructure is described with Bicep under [`infra/`](./infra).

### API continuous deployment

The [API deployment workflow](./.github/workflows/deploy-api.yml) deploys changes to `main` that affect the API, RAG code, or runtime dependencies. It uses the Function App publish profile and remote builds for the Flex Consumption Function App.

Before the first run:

1. Download the Function App publish profile from the Azure portal.
2. In GitHub, open **Settings → Secrets and variables → Actions → Secrets**, create a repository secret named `AZURE_FUNCTIONAPP_PUBLISH_PROFILE`, and paste the complete publish profile contents.
3. Ensure SCM basic authentication is enabled for the Function App; publish-profile deployment requires it.

The workflow can also be started manually with `workflow_dispatch`. Treat the publish profile as a password: do not commit it or share it in chat. Azure recommends OIDC when available; the publish profile is used here as a simpler alternative.


---


## 🧠 Skills Demonstrated

- Building REST APIs with FastAPI
- Implementing RAG and vector retrieval systems
- Working with Azure AI Foundry, Azure OpenAI, and Azure AI Search
- Secure authentication with Managed Identity and `DefaultAzureCredential`
- Indexing and synchronizing external repository data
- Deploying Python applications on Azure Functions
- Provisioning cloud resources with Bicep
- Configuring CORS and integrating a Vercel frontend

---


