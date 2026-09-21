# Universal Deep Research (UDR)

This edition supports Nebius Token Factory models via their OpenAI-compatible API. The configured Nebius default is `moonshotai/Kimi-K2.6`.

A prototype research system that combines user-defined strategies, intelligent web search, content analysis, and automated report generation using large language models. This repository contains both the backend API service and frontend web interface.

As mentioned above, this is a research demonstration prototype and should not be used for production purposes. The software contains experimental features and research-grade implementations.

## Project Structure

```
/
├── backend/          # FastAPI backend service
│   ├── README.md     # Backend setup and configuration
│   ├── main.py       # FastAPI application
│   ├── scan_research.py  # Core research logic
│   ├── frame/        # Advanced reliability framework
│   └── ...
├── frontend/         # Next.js frontend application
│   ├── README.md     # Frontend setup and configuration
│   ├── src/          # React components and pages
│   └── ...
└── README.md         # This file
```

## Getting Started

For the **Nebius + Tavily Deep research** demo, follow [Local setup](LOCAL_SETUP.md).
It includes the environment settings, dependency installation, and `./start-demo.sh`
launcher for the UI at http://localhost:3004, with model selection and Tavily search controls.

To run the prototype, you need to start both the backend and frontend services:

### 1. Backend Setup

Navigate to the backend directory and follow the setup instructions:

```bash
cd backend
```

See [backend/README.md](backend/README.md) for detailed setup instructions, including:

- Python environment setup
- API key configuration
- Server startup commands

### 2. Frontend Setup (Nebius)

In a new terminal, navigate to the frontend directory:

```bash
cd frontend
```

Nebius quickstart (OpenAI-compatible):
- Backend: set `DEFAULT_MODEL=nebius-kimi-k2` and `NEBIUS_API_KEY` in `backend/.env`.
- Frontend: in `frontend/.env.local` use v1 and disable v2:
  - `NEXT_PUBLIC_API_VERSION=v1`
  - `NEXT_PUBLIC_ENABLE_V2_API=false`
  - set `NEXT_PUBLIC_DRY_RUN=true` for no-search testing or `false` with `tavily_api.txt`.

Then:
```bash
cd backend && ./launch_server.sh
cd ../frontend && npm run dev -- -p 3004
```

### 3. Running the Prototype

1. **Start the backend server** (typically on port 8000):

   ```bash
   cd backend
   launch_server.sh
   ```

2. **Start the frontend development server** (typically on port 3000):

   ```bash
   cd frontend
   npm run dev
   ```

3. **Access the application**:
   Open your browser and navigate to `http://localhost:3000` or similar as output by the terminal.

Notes:
- Nebius AI Studio is OpenAI‑compatible; provide your key as `NEBIUS_API_KEY` in `backend/.env`.
- Search uses Tavily; place your key in `backend/tavily_api.txt` for live runs.

## Features

- **Intelligent Research**: User-configurable research strategies
- **Real-time Progress**: Live updates during research and report generation
- **Interactive Interface**: Modern web UI for research queries and results
- **Multi-Model Support**: Configurable LLM backends

## Documentation

- [Backend Documentation](backend/README.md) - API setup, configuration, and endpoints
- [Frontend Documentation](frontend/README.md) - UI setup, configuration, and deployment

## Requirements

- Python 3.8+ (for backend)
- Node.js 18+ (for frontend)
- API keys for LLM providers (e.g., NVIDIA NGC, OpenAI, etc.)
- Tavily API key for web search functionality

## Development

This is a research prototype demonstrating AI-powered research automation concepts. The codebase is structured for experimentation and demonstration rather than production deployment.
