# XAI Radiology Dashboard

A comprehensive, explainable AI-powered radiology analysis platform featuring advanced visualization techniques, multi-model explanations, and natural language report generation.

## 🌟 Features

- **Advanced Classification**: Multi-class disease detection using Vision Transformers
- **Grad-CAM Visualization**: See exactly where the model focuses its attention
- **LIME Explanations**: Local interpretable model-agnostic explanations
- **Vision-Language Models**: Natural language report generation
- **Modern UI**: Beautiful, responsive interface with smooth animations
- **Real-time Analysis**: Fast processing with progress tracking

## 🛠️ Technology Stack

### Backend
- **FastAPI**: High-performance Python web framework
- **PyTorch**: Deep learning framework
- **Transformers**: State-of-the-art NLP and vision models
- **LIME**: Model explainability
- **OpenCV**: Image processing

### Frontend
- **React 18**: Modern UI library
- **Framer Motion**: Smooth animations
- **Recharts**: Data visualization
- **Vite**: Fast build tool

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose (recommended)
- OR Python 3.10+ and Node.js 18+

### Option 1: Docker (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd xai-radiology-dashboard

# Start the application
docker-compose up --build

# Access the application
# Frontend: http://localhost:5173
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs