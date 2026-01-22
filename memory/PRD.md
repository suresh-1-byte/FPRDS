# Fake Product Review Detection System - PRD

## Original Problem Statement
Design and develop a Fake Product Review Detection System that classifies reviews as Fake or Genuine using Natural Language Processing (NLP) and Machine Learning.

## User Personas
1. **E-commerce Business Owners** - Need to identify fake reviews on their product listings
2. **Review Platform Moderators** - Need automated tools to flag suspicious reviews
3. **Researchers** - Analyzing review authenticity patterns

## Core Requirements
- Accept user input reviews (text format)
- Text preprocessing: Lowercasing, Tokenization, Stop-word removal, Lemmatization
- Feature extraction using TF-IDF Vectorization with N-grams
- Train multiple ML models: Logistic Regression, Naive Bayes, SVM
- Auto-select best model based on F1-score
- Predict Fake/Genuine with confidence score
- Store predictions in MongoDB
- Display prediction history and dashboard metrics

## User Choices
- Dataset: Amazon Reviews (Synthetic training data)
- ML Models: All 3 models trained and evaluated
- Storage: MongoDB for predictions
- Theme: Light theme (Swiss design aesthetic)
- BERT/LSTM: Included as bonus (future enhancement)

## What's Been Implemented (January 22, 2026)

### Backend (FastAPI + Python)
- [x] Text preprocessing pipeline (lowercasing, tokenization, stop-word removal, lemmatization)
- [x] TF-IDF Vectorizer with n-grams (1-3)
- [x] ML model training (Logistic Regression, Naive Bayes, SVM)
- [x] Auto model selection based on F1-score
- [x] Fake review indicators analysis (excessive punctuation, caps, superlatives, urgency)
- [x] REST API endpoints:
  - POST /api/analyze - Analyze review text
  - GET /api/predictions - Get prediction history
  - GET /api/metrics - Get model performance metrics
  - GET /api/dashboard/stats - Get dashboard statistics
  - POST /api/retrain - Retrain ML models
  - DELETE /api/predictions/{id} - Delete prediction

### Frontend (React + Tailwind)
- [x] Home page with review input and analysis
- [x] Result card with prediction badge, confidence meter, probability bars
- [x] Detection indicators display (severity levels)
- [x] Sample reviews for testing
- [x] History page with prediction table
- [x] Dashboard with stats cards and charts (Pie chart, Bar chart)
- [x] Model performance metrics display
- [x] Retrain models functionality

### Design
- [x] Swiss/High-Contrast design aesthetic
- [x] Chivo + IBM Plex Sans typography
- [x] Brand colors: Blue (#002FA7), Genuine (#059669), Fake (#DC2626)
- [x] Sharp edges, no shadows, grid borders
- [x] Responsive layout

## Prioritized Backlog

### P0 - Critical (Done)
- [x] Core ML pipeline
- [x] Review analysis API
- [x] Basic UI

### P1 - Important (Future)
- [ ] Deep learning model (BERT/LSTM) integration
- [ ] Bulk review analysis (CSV upload)
- [ ] Export predictions to CSV

### P2 - Nice to Have
- [ ] Multilingual support
- [ ] Explainable AI (SHAP/LIME for feature importance)
- [ ] API rate limiting
- [ ] User authentication
- [ ] Real dataset integration (Amazon/Yelp API)

## Architecture
```
Frontend (React) → FastAPI Backend → ML Models → MongoDB
     |                    |                |
     v                    v                v
  Shadcn UI       Text Preprocessing   TF-IDF
  Recharts          Prediction         Model Selection
  Tailwind          Storage            Confidence Scores
```

## Next Tasks
1. Integrate BERT model for improved accuracy
2. Add bulk analysis feature
3. Implement export functionality
4. Add user authentication for enterprise use
