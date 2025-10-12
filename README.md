# PaySentinel

## Problem
Financial services teams lack visibility into customer issues and sentiment across payment platforms (PayPal, CashApp, Venmo). Manual monitoring of social media is time-consuming and makes it difficult to identify emerging trends and systemic problems. While traditional news sources provide high-level coverage, Reddit communities contain invaluable first-hand user experiences, real pain points and unfiltered opinions that offer deeper insights into actual customer challenges and emerging issues.

## Solution Features
Reddit analysis platform that:
- Extracts and analyzes posts from payment service subreddits
- Classifies posts as questions or complaints with detailed subcategories 
- Performs sentiment analysis to track customer satisfaction
- Provides interactive dashboard comparing platforms
- Identifies trending issues and top complaint categories

## Links
- Deployed backend: [Health Check](https://paysentinel.onrender.com)
- Deployed frontend: [Open UI](https://591662b6.paysentinel.pages.dev/)
- Demo video: [Demo]()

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
