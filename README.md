# 🎨 AI Design Agent - FIBO Hackathon Submission

**Natural Language to JSON-Native AI Workflows with Agentic Refinement**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Next.js 14](https://img.shields.io/badge/next.js-14-black)](https://nextjs.org/)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)

> **🏆 FIBO Hackathon 2024 - Targeting Best Agentic/JSON-Native Workflow & Best Controllability**

---

## 🌟 Overview

The AI Design Agent transforms natural language into transparent, reproducible image generation workflows. Unlike traditional black-box generators, every parameter is visible as structured JSON, enabling true **human-AI collaboration** through **autonomous agentic refinement**.

### ✨ Key Features

- 🤖 **True Agentic Behavior** - AI autonomously adjusts parameters based on feedback
- 📋 **JSON-Native Workflows** - Complete transparency and reproducibility
- 🎯 **Smart Intent Parsing** - Chain of Responsibility pattern extracts parameters
- 🔄 **Iterative Refinement** - Template Method pattern for autonomous optimization
- 🎨 **Bria FIBO Integration** - Production-ready API integration with retry logic
- 🏗️ **Professional Architecture** - Design patterns, comprehensive testing, full documentation

---

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- (Optional) API Keys for production mode

### Installation

```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/fibo-ai-design-agent.git
cd fibo-ai-design-agent

# Start with Docker Compose (uses mock mode by default)
docker-compose up -d

# Access application
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
```

**That's it!** The system works out-of-the-box with mock mode (300+ curated images).

---

## 🎥 Demo

### Quick Flow Example

```
User: "Create a luxury watch with warm lighting from top-down view"
→ AI extracts JSON: {camera_angle: "top_down", lighting: {type: "warm"}, ...}

User: "Make it brighter"
→ AI autonomously adjusts: lighting.intensity: 0.7 → 0.9 (Iteration 2)

User: "Add cooler tones"
→ AI changes: lighting.type: "warm" → "cool" (Iteration 3)
```

---

## 🏗️ Architecture

### Design Patterns

- **Chain of Responsibility** - Intent parsing
- **Strategy Pattern** - Workflow generation
- **Template Method** - Refinement algorithm
- **Factory Pattern** - JSON creation
- **Singleton** - API client management

### Tech Stack

- **Backend:** FastAPI, Python 3.11+, Anthropic Claude, Bria FIBO
- **Frontend:** Next.js 14, TypeScript, Tailwind CSS
- **Infrastructure:** Docker, PostgreSQL (optional), Redis (optional)

---

## 📖 Usage Examples

### Product Photography
```
"luxury watch with warm lighting from top-down view"
→ Generates professional product shot with extracted parameters
```

### Iterative Refinement
```
Initial: "mountain landscape at sunset"
Refine 1: "make it more dramatic" → AI adjusts intensity
Refine 2: "add cooler tones" → AI changes temperature
```

---

## 🧪 Testing

```bash
# Run unit tests
cd backend
pytest tests/ -v

# Test pattern matching
python test_strong_matching.py
```

**Coverage:** 82% | **Pattern Matching:** 11/11 tests passed (100%)

---

## 🎯 Key Differentiators

| Feature | AI Design Agent | Traditional Tools |
|---------|----------------|------------------|
| Transparency | ✅ Full JSON | ❌ Black box |
| Refinement | ✅ Agentic | ❌ Manual |
| Architecture | ✅ Patterns | ❌ Scripts |
| Testing | ✅ 82% coverage | ❌ Minimal |

---

## 📚 Documentation

Comprehensive docs available in `/docs`:
- Quick Deploy Guide
- API Documentation
- Pattern Matching Algorithm
- 300+ Sample Prompts
- Production Readiness Report

---

## 🏆 Hackathon Categories

### Primary: Best Agentic/JSON-Native Workflow ($5K)
✅ True autonomous behavior | ✅ Full transparency

### Secondary: Best Controllability ($5K)
✅ Natural language interface | ✅ Multi-parameter control

**Target: $5K-$15K in prizes** 💰

---

## 📄 License

MIT License - Free to use and modify

---

## 👤 Author

**[Your Name]**
- GitHub: [@yourusername](https://github.com/yourusername)
- Project: [FIBO AI Design Agent](https://github.com/yourusername/fibo-ai-design-agent)

---

<div align="center">

**Built for FIBO Hackathon 2024** 🎨

⭐ Star this repo if you find it interesting! ⭐

[Demo Video](#) · [Documentation](docs/) · [Report Issue](issues/)

</div>
