# HarvestFlow AI

**HarvestFlow AI** is a next-generation AgTech platform designed for the 2026 agricultural landscape. It creates a "Predictive, Autonomous, and Interconnected Farming" ecosystem by fusing Generative AI, IoT data, and autonomous action execution.

## Architecture

The project is structured as a **Monorepo** containing:

### Apps
*   **mobile-app**: React Native / Expo offline-first mobile application for farmers.
*   **web-dashboard**: React admin panel for enterprise fleet management and analytics.
*   **docs**: Documentation site.

### Services
*   **core-api**: The brain of the operation. Python FastAPI + GraphQL (Ariadne).
*   **ai-agronomist**: RAG service using Google Vertex AI / Gemini.
*   **iot-ingest**: High-throughput ingestion service (Go/Rust) for MQTT/LoRaWAN.
*   **action-engine**: Generates ISOXML/ADAPT instructions for autonomous machinery.

### Packages
*   **common**: Shared utilities and Pydantic models.
*   **db-schema**: Prisma ORM schema and migrations.
*   **ui-kit**: Shared design system components.

## Getting Started

### Prerequisites
*   Docker & Docker Compose
*   Node.js (v22+)
*   Python (v3.12+)
*   pnpm (Package Manager)

### Running Locally
```bash
docker-compose up -d
```
