# PaySentinel

## Problem
Payment platforms and other fintech companies today face a key challenge: understanding what users are truly struggling with. While formal feedback channels exist, the most honest and detailed pain points often appear on Reddit, where users share real experiences, frustrations and questions. However, this data is unstructured and scattered across multiple subreddits such as r/PayPal, r/CashApp, and r/Venmo, making it difficult for teams to extract meaningful insights.

## Solution Features
PaySentinel platform that:
- Extracts and analyzes posts from payment service subreddits using ETL pipeline
- Classifies posts as questions or complaints with detailed subcategories
- Performs sentiment analysis to track customer satisfaction
- Provides interactive dashboard comparing platforms
- Identifies trending issues and top complaint categories

## Links
- Deployed backend: [Health Check](https://paysentinel.onrender.com)
- Deployed frontend: [Open UI](https://591662b6.paysentinel.pages.dev/)
- Demo video: [Demo](https://youtu.be/A5hNc38TlZ4)

## Tech Stack
- ETL Pipeline: Python, PRAW (Reddit API), Prefect
- ML/Analysis:
  - Sentiment: RoBERTa model (HuggingFace)
  - Classification: Sentence transformers for embeddings
  - Clustering: Scikit-learn
- Backend: FastAPI, Uvicorn
- Database: PostgreSQL + pgvector on Supabase
- Frontend: React, Vite, TailwindCSS, Recharts
- DevOps: GitHub Actions, Docker

## Project Structure
```
/
├── backend/          # FastAPI dashboard backend
├── dashboard/        # React frontend UI
├── db_helpers/       # Database utilities
├── enrichment/       # ML analysis pipeline
├── etl/             # Data extraction pipeline
└── flows/           # Prefect workflow definitions
```
