# 🛒 Vyamit - Voice-First Shop Management Platform

> Making shop management as simple as having a conversation

Vyamit is an AI-powered shop management system designed for Indian kirana stores, pharmacies, medical stores, dairy shops, and small businesses. It combines traditional inventory and billing software with a voice-first interface that understands Hindi and English.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Flutter 3.6+](https://img.shields.io/badge/flutter-3.6+-blue.svg)](https://flutter.dev/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-green.svg)](https://fastapi.tiangolo.com/)

---

## 📑 Documentation Index

**Start Here**:
- **README.md** (this file) - Project overview and setup
- **[AGENTS.md](./AGENTS.md)** - Coding standards for AI assistants
- **[CLAUDE.md](./CLAUDE.md)** - Claude-specific instructions
- **[Phases.md](./Phases.md)** - Development roadmap and phases
- **[Memory.md](./Memory.md)** - Project context and decisions

**Component-Specific**:
- **[backend_app/README.md](./backend_app/README.md)** - Backend setup
- **[frontend_mobileapp/README.md](./frontend_mobileapp/README.md)** - Mobile app setup
- **[vyamit_website/README.md](./vyamit_website/README.md)** - Website setup

---

## ✨ Key Features

### 🎤 Voice-First Interface
- **Long Bill Mode**: Complete billing by voice, item-by-item
- **Token Saver Mode**: Rapid token generation for quick pickups
- **Multilingual**: Works in Hindi, English, and Hinglish
- **Context-Aware**: Understands "add 2 more" without repeating

### 📦 Inventory Management
- Full CRUD operations for products
- Category-based organization (Kirana, Pharmacy, Dairy, etc.)
- Semantic search with vector embeddings
- Low stock alerts and batch tracking
- Excel/CSV bulk import

### 👥 Customer Management
- Customer database with search
- Credit ledger tracking
- Payment history
- WhatsApp ledger statement sharing
- Outstanding balance monitoring

### 🧾 Smart Billing
- Quick billing with GST calculation
- Support for credit sales
- PDF bill generation
- Bluetooth thermal printer support
- Bill history and search

### 📊 Analytics Dashboard
- Sales trends and revenue reports
- Top-selling items analysis
- Customer purchase patterns
- Inventory health monitoring
- GST-ready reports

---

## 🏗️ Architecture

```
┌─────────────────┐
│  Mobile App     │  Flutter (Android/iOS)
│  (Flutter)      │  - Material Design 3
└────────┬────────┘  - Provider state management
         │           - Bluetooth printing
         │
    ┌────▼────────────────────────────┐
    │     FastAPI Backend             │
    │  ┌──────────┬────────┬────────┐│
    │  │   API    │ Voice  │ Workers││
    │  │ Endpoints│ Agent  │        ││
    │  └──────────┴────────┴────────┘│
    └────────┬────────────────────────┘
             │
    ┌────────▼────────────────────────┐
    │  PostgreSQL + pgvector          │
    │  - Multi-tenant isolation       │
    │  - Vector embeddings            │
    └─────────────────────────────────┘
             │
    ┌────────▼────────────────────────┐
    │  External Services              │
    │  - LiveKit (voice infrastructure)│
    │  - Google Gemini (AI/LLM)       │
    │  - Vertex AI (embeddings)       │
    │  - MSG91 (SMS/OTP)              │
    └─────────────────────────────────┘
```

### Technology Stack

| Component | Technologies |
|-----------|-------------|
| **Backend** | FastAPI, SQLAlchemy, PostgreSQL, pgvector, Alembic |
| **Mobile App** | Flutter 3.6+, Provider, Dart 3.6+ |
| **Website** | React 19, TypeScript, Vite, Tailwind CSS |
| **Voice Agent** | LiveKit, Google Gemini 2.0, WebRTC |
| **AI/ML** | Vertex AI Embeddings, Gemini Flash |
| **Infrastructure** | Docker, Render.com, Vercel |

---

## 🚀 Quick Start

### Prerequisites

**Backend**:
- Python 3.11 or higher
- PostgreSQL 15+ with pgvector extension
- Google Cloud Platform account (for Vertex AI & Gemini)
- LiveKit account (for voice infrastructure)

**Mobile App**:
- Flutter 3.6 or higher
- Dart 3.6 or higher
- Android Studio / Xcode

**Website**:
- Node.js 20 or higher
- npm or yarn

### 1. Clone the Repository

```bash
git clone <repository-url>
cd manthan_hack
```

### 2. Backend Setup

```bash
cd backend_app

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
copy .env.example .env  # Windows
# cp .env.example .env  # Linux/Mac

# Edit .env with your credentials
# See backend_app/README.md for details

# Run database migrations
alembic upgrade head

# Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`  
API documentation: `http://localhost:8000/docs`

### 3. Mobile App Setup

```bash
cd frontend_mobileapp

# Install dependencies
flutter pub get

# Configure API endpoint
# Edit lib/core/config.dart and set baseUrl

# Run on connected device/emulator
flutter run

# Or build APK
flutter build apk --release
```

### 4. Website Setup

```bash
cd vyamit_website

# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build
```

### 5. Docker Setup (Recommended for Production)

```bash
# From project root

# Build and start all services
docker-compose up -d

# Check logs
docker-compose logs -f

# Stop services
docker-compose down
```

---

## 🗂️ Project Structure

```
manthan_hack/
├── backend_app/              # FastAPI backend
│   ├── app/
│   │   ├── agent/           # Voice agent & AI tools
│   │   ├── api/             # FastAPI routes
│   │   ├── core/            # Auth, security, logging
│   │   ├── db/              # Database models & session
│   │   ├── domain/          # Business logic
│   │   ├── integrations/    # External services
│   │   ├── repositories/    # Data access layer
│   │   ├── retrieval/       # Vector search
│   │   ├── schemas/         # Pydantic models
│   │   └── workers/         # Background jobs
│   ├── alembic/             # Database migrations
│   ├── tests/               # Test suite
│   ├── .env.example         # Environment template
│   ├── requirements.txt     # Python dependencies
│   └── Dockerfile           # Backend container
│
├── frontend_mobileapp/       # Flutter mobile app
│   ├── lib/
│   │   ├── screens/         # UI pages
│   │   ├── widgets/         # Reusable components
│   │   ├── providers/       # State management
│   │   ├── services/        # API clients
│   │   ├── models/          # Data classes
│   │   └── core/            # Config, theme
│   ├── assets/              # Images, fonts
│   ├── test/                # Widget & integration tests
│   └── pubspec.yaml         # Flutter dependencies
│
├── vyamit_website/           # React marketing website
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/           # Page components
│   │   ├── styles/          # CSS/Tailwind
│   │   └── utils/           # Utilities
│   ├── public/              # Static assets
│   └── package.json         # npm dependencies
│
├── AGENTS.md                 # AI coding standards
├── CLAUDE.md                 # Claude-specific rules
├── Phases.md                 # Development roadmap
├── Memory.md                 # Project context
├── docker-compose.yml        # Multi-container setup
├── .gitignore               # Git ignore rules
└── README.md                 # This file
```

---

## 🔐 Environment Variables

### Backend (.env)

```bash
# Application
APP_NAME=Vyamit
ENVIRONMENT=development
LOG_LEVEL=INFO

# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/vyamit

# Security
JWT_SECRET_KEY=your-256-bit-secret-key-here
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7

# Google Cloud (AI/ML)
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
GOOGLE_CLOUD_PROJECT=your-project-id

# LiveKit (Voice)
LIVEKIT_URL=wss://your-livekit-server.com
LIVEKIT_API_KEY=your-api-key
LIVEKIT_API_SECRET=your-api-secret

# SMS Provider
SMS_API_KEY=your-msg91-api-key
SMS_SENDER_ID=VYAMIT

# CORS
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173
```

### Mobile App (lib/core/config.dart)

```dart
class Config {
  static const String baseUrl = 'http://localhost:8000';
  static const String livekitUrl = 'ws://localhost:7880';
  static const String appName = 'Vyamit';
}
```

**See `.env.example` files in each component for complete templates.**

---

## 🧪 Testing

### Backend Tests

```bash
cd backend_app

# Run all tests
pytest -v

# Run with coverage
pytest --cov=app --cov-report=term-missing

# Run specific test file
pytest tests/test_api/test_auth.py -v

# Run specific test
pytest tests/test_api/test_auth.py::test_register_user -v
```

### Mobile App Tests

```bash
cd frontend_mobileapp

# Run all tests
flutter test

# Run with coverage
flutter test --coverage

# Run specific test file
flutter test test/services/api_service_test.dart
```

### Manual Testing

**Voice Agent**:
1. Start backend server
2. Open mobile app
3. Navigate to Voice Session
4. Grant microphone permission
5. Start voice session
6. Test commands (see Voice Commands section)

---

## 🎤 Voice Commands Examples

### Long Bill Mode

```
User: "Long bill शुरू करो"
Agent: "जी, long bill शुरू कर दी। बताइए क्या चाहिए?"

User: "2 किलो आटा"
Agent: "2 किलो आटा, ₹80 का। बिल में जोड़ दिया। और क्या?"

User: "1 लीटर तेल"
Agent: "1 लीटर तेल, ₹120 का। कुल ₹200 हो गया। और?"

User: "बस इतना ही। राम कुमार के नाम से"
Agent: "ठीक है। राम कुमार के लिए ₹200 का बिल तैयार है। पेमेंट कैसे?"

User: "उधार"
Agent: "राम कुमार के खाते में ₹200 जोड़ दिया। बिल नंबर BILL-20250101-0042"
```

### Token Saver Mode

```
User: "Token saver mode"
Agent: "Token saver mode active. Items बताइए, comma से separate करके"

User: "आटा, तेल, चावल, शक्कर"
Agent: "Token बन गया। आटा, तेल, चावल, शक्कर। Token number 15"
```

---

## 📱 Mobile App Features

### Screens

1. **Dashboard** - Quick actions and stats
2. **Inventory** - Product management
3. **Customers** - Customer database
4. **Billing** - Manual billing interface
5. **Voice** - Voice agent session
6. **Analytics** - Reports and insights
7. **Settings** - App configuration

### Bluetooth Printing

Supported printers:
- Any ESC/POS compatible thermal printer
- 58mm and 80mm paper widths
- Bluetooth 2.0+ connection

Setup:
1. Pair printer in device Bluetooth settings
2. Open Vyamit app > Settings > Printer
3. Select paired printer
4. Test print

---

## 🌐 API Documentation

### Interactive API Docs

When backend is running, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Key Endpoints

**Authentication**:
```
POST /api/v1/auth/register
POST /api/v1/auth/login/request
POST /api/v1/auth/login/verify
POST /api/v1/auth/refresh
GET  /api/v1/auth/me
```

**Inventory**:
```
GET    /api/v1/inventory
POST   /api/v1/inventory
GET    /api/v1/inventory/{id}
PUT    /api/v1/inventory/{id}
DELETE /api/v1/inventory/{id}
POST   /api/v1/inventory/search
```

**Customers**:
```
GET  /api/v1/customers
POST /api/v1/customers
GET  /api/v1/customers/{id}
GET  /api/v1/customers/{id}/ledger
POST /api/v1/customers/{id}/credit
POST /api/v1/customers/{id}/payment
```

**Billing**:
```
POST /api/v1/bills
GET  /api/v1/bills/{id}
GET  /api/v1/bills/{id}/pdf
GET  /api/v1/bills
```

**Voice**:
```
POST /api/v1/voice/session
GET  /api/v1/voice/session/{id}
POST /api/v1/voice/token
```

**Analytics**:
```
GET /api/v1/analytics/sales
GET /api/v1/analytics/revenue
GET /api/v1/analytics/top-items
```

---

## 🚢 Deployment

### Backend (Render.com)

1. Create new Web Service
2. Connect GitHub repository
3. Set environment variables (see .env.example)
4. Deploy branch: `main`
5. Build command: `pip install -r requirements.txt`
6. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

### Website (Vercel)

1. Import GitHub repository
2. Framework: Vite
3. Build command: `npm run build`
4. Output directory: `dist`
5. Auto-deploy on push to `main`

### Mobile App

```bash
# Build release APK
cd frontend_mobileapp
flutter build apk --release

# APK location
# build/app/outputs/flutter-apk/app-release.apk

# Distribute via website or WhatsApp
```

### Docker Deployment

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f backend

# Stop services
docker-compose down
```

---

## 🤝 Contributing

### For AI Assistants

1. Read **[AGENTS.md](./AGENTS.md)** for coding standards
2. Read **[CLAUDE.md](./CLAUDE.md)** if you're Claude
3. Read **[Phases.md](./Phases.md)** for current priorities
4. Read **[Memory.md](./Memory.md)** for project context
5. Follow the code review checklist in AGENTS.md

### For Human Developers

1. Read all documentation above
2. Set up local development environment
3. Create feature branch: `git checkout -b feature/your-feature`
4. Write tests for new features
5. Run tests: `pytest` (backend) or `flutter test` (mobile)
6. Commit with clear messages
7. Push and create Pull Request

### Code Style

**Backend**: Black formatter (line length 100)
```bash
black app/
ruff check app/
```

**Mobile**: Dart formatter
```bash
dart format lib/
flutter analyze
```

**Website**: Prettier + ESLint
```bash
npm run lint
npx prettier --write src/
```

---

## 📊 Performance Benchmarks

| Metric | Current | Target |
|--------|---------|--------|
| API Response (p95) | ~300ms | <200ms |
| Voice Agent First Response | ~1.5s | <1s |
| Mobile App Startup | ~3s | <2s |
| Database Query Avg | ~50ms | <30ms |
| Vector Search | ~100ms | <50ms |
| Bill PDF Generation | ~500ms | <300ms |

---

## 🐛 Known Issues

See **[Memory.md](./Memory.md)** for detailed known issues and workarounds.

**Quick Summary**:
1. Voice agent occasionally misrecognizes Hindi words
2. Some Android 11+ devices require location permission for Bluetooth
3. Database connection pool can exhaust under high load
4. iOS app has minor memory leak in voice sessions

---

## 📞 Support

### Documentation
- [API Documentation](http://localhost:8000/docs)
- [Architecture Guide](./Architecture.md) (coming soon)
- [Troubleshooting Guide](./TROUBLESHOOTING.md) (coming soon)

### Community
- GitHub Issues: For bug reports and feature requests
- Discussions: For questions and community support

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

### Technologies
- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [Flutter](https://flutter.dev/) - Cross-platform mobile framework
- [LiveKit](https://livekit.io/) - Real-time voice infrastructure
- [Google Gemini](https://deepmind.google/technologies/gemini/) - AI language model
- [pgvector](https://github.com/pgvector/pgvector) - Vector similarity search

### Inspiration
Built for the thousands of small business owners in India who deserve modern, accessible technology.

---

## 🗺️ Roadmap

### Current Phase: Phase 7 - Analytics & Reporting (85% complete)

### Upcoming Phases:
- **Phase 8**: Advanced features (doctor prescriptions, supplier management)
- **Phase 9**: Performance optimization and scale

See **[Phases.md](./Phases.md)** for detailed roadmap.

---

## 📈 Project Stats

- **Lines of Code**: ~25,000+
- **API Endpoints**: 50+
- **Mobile Screens**: 15+
- **Voice Tools**: 12+
- **Database Tables**: 20+
- **Test Coverage**: 70%+ (target: 80%)

---

## 🎯 Target Users

1. **Kirana Stores** - General grocery shops
2. **Pharmacies** - Medicine retailers with prescription management
3. **Medical Stores** - Healthcare product retailers
4. **Dairy Shops** - Milk and dairy product vendors
5. **Hardware Stores** - Construction material retailers
6. **Fast Food** - Quick service restaurants

**Primary Geography**: India (Tier 2/3 cities)  
**Languages**: Hindi, English, and Hinglish

---

**Made with ❤️ for Indian Small Businesses**

---

**Last Updated**: January 2025  
**Version**: 0.5.0 (Beta)  
**Status**: Active Development
