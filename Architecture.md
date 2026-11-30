# Architecture Documentation - Vyamit Voice Stream

This document provides a comprehensive overview of Vyamit's system architecture, design decisions, and technical implementation details.

---

## 📋 Table of Contents

1. [System Overview](#system-overview)
2. [High-Level Architecture](#high-level-architecture)
3. [Backend Architecture](#backend-architecture)
4. [Mobile App Architecture](#mobile-app-architecture)
5. [Voice Agent Architecture](#voice-agent-architecture)
6. [Database Schema](#database-schema)
7. [Authentication & Security](#authentication--security)
8. [API Design](#api-design)
9. [Data Flow](#data-flow)
10. [Deployment Architecture](#deployment-architecture)

---

## System Overview

### Purpose

Vyamit is a voice-first shop management platform designed for Indian small businesses. It combines traditional inventory/billing software with an AI voice agent that understands natural language (Hindi + English).

### Core Components

```
┌──────────────────────────────────────────────────────────┐
│                     Vyamit Ecosystem                      │
├──────────────────────────────────────────────────────────┤
│  1. Mobile App (Flutter)      - Shop owner interface     │
│  2. Backend API (FastAPI)     - Business logic & data    │
│  3. Voice Agent (LiveKit)     - AI conversation engine   │
│  4. Database (PostgreSQL)     - Persistent storage       │
│  5. Website (React)           - Marketing & downloads    │
└──────────────────────────────────────────────────────────┘
```

### Key Technologies

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | Flutter 3.6+ | Cross-platform mobile UI |
| **Backend** | FastAPI + Python 3.11 | Async REST API |
| **Database** | PostgreSQL 15 + pgvector | Relational data + vector search |
| **Voice** | LiveKit + Google Gemini | Real-time voice AI |
| **AI/ML** | Vertex AI, Gemini 2.0 | Embeddings & LLM |
| **Infra** | Docker, Render, Vercel | Containerization & hosting |

---

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────────┐              ┌──────────────────┐         │
│  │   Flutter App    │              │  React Website   │         │
│  │  (Android/iOS)   │              │   (Marketing)    │         │
│  └────────┬─────────┘              └──────────────────┘         │
│           │                                                       │
└───────────┼───────────────────────────────────────────────────────┘
            │
            │ HTTPS (REST API)
            │ WSS (Voice WebRTC)
            │
┌───────────▼───────────────────────────────────────────────────────┐
│                       API GATEWAY LAYER                            │
├───────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌────────────────────────────────────────────────────────┐       │
│  │                   FastAPI Backend                       │       │
│  │  ┌──────────┬──────────┬──────────┬────────────────┐  │       │
│  │  │   API    │  Domain  │  Repos   │  Integrations  │  │       │
│  │  │  Routes  │  Logic   │  (Data)  │  (External)    │  │       │
│  │  └──────────┴──────────┴──────────┴────────────────┘  │       │
│  └────────────────────────────────────────────────────────┘       │
│                                                                     │
└──────────┬────────────────────────┬────────────────────────────────┘
           │                        │
           │                        │ WSS
           │ SQL                    │
           │                        │
┌──────────▼─────────┐    ┌────────▼──────────────────────────────┐
│   DATABASE LAYER   │    │        VOICE LAYER                     │
├────────────────────┤    ├───────────────────────────────────────┤
│                    │    │                                        │
│  ┌──────────────┐ │    │  ┌──────────────────────────────────┐ │
│  │ PostgreSQL   │ │    │  │      LiveKit Cloud/Server        │ │
│  │  + pgvector  │ │    │  │  ┌────────────────────────────┐  │ │
│  │              │ │    │  │  │  Voice Agent (FastAPI)     │  │ │
│  │  - Tenants   │ │    │  │  │  - Google Gemini LLM       │  │ │
│  │  - Users     │ │    │  │  │  - Tool Execution          │  │ │
│  │  - Inventory │ │    │  │  │  - Context Management      │  │ │
│  │  - Customers │ │    │  │  └────────────────────────────┘  │ │
│  │  - Bills     │ │    │  │                                    │ │
│  │  - Vectors   │ │    │  │  Audio ◄───► WebRTC ◄───► User   │ │
│  └──────────────┘ │    │  └──────────────────────────────────┘ │
│                    │    │                                        │
└────────────────────┘    └────────────────────────────────────────┘
           │                             │
           │                             │
┌──────────▼──────────────────┬──────────▼─────────────────────────┐
│    EXTERNAL SERVICES        │      AI/ML SERVICES                │
├─────────────────────────────┼────────────────────────────────────┤
│                             │                                     │
│  - MSG91 (SMS/OTP)          │  - Google Vertex AI (Embeddings)   │
│  - Render.com (Hosting)     │  - Google Gemini (LLM/Chat)        │
│  - Vercel (Website)         │  - pgvector (Similarity Search)    │
│                             │                                     │
└─────────────────────────────┴────────────────────────────────────┘
```

---

## Backend Architecture

### Layered Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    API Layer (app/api)                   │
│  - FastAPI routes (thin controllers)                    │
│  - Request validation (Pydantic)                        │
│  - Response formatting                                  │
│  - Dependency injection                                 │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│                 Domain Layer (app/domain)                │
│  - Business logic                                       │
│  - Service classes                                      │
│  - Complex operations                                   │
│  - Orchestration                                        │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│            Repository Layer (app/repositories)           │
│  - Database queries                                     │
│  - Tenant isolation enforcement                         │
│  - CRUD operations                                      │
│  - Data access patterns                                 │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│               Database Layer (app/db)                    │
│  - SQLAlchemy models                                    │
│  - Database session management                          │
│  - Connection pooling                                   │
└─────────────────────────────────────────────────────────┘
```

### Directory Structure

```
backend_app/app/
├── agent/              # Voice agent & AI tools
│   ├── instructions.py # System prompts for Gemini
│   ├── providers.py    # LLM provider abstraction
│   ├── runner.py       # LiveKit agent runner
│   └── tools.py        # Function calling tools
│
├── api/                # FastAPI routes
│   └── v1/
│       ├── auth.py     # Authentication endpoints
│       ├── inventory.py
│       ├── customers.py
│       ├── bills.py
│       ├── voice.py
│       └── analytics.py
│
├── core/               # Cross-cutting concerns
│   ├── security.py     # JWT, password hashing
│   ├── logging.py      # Structured logging
│   ├── rate_limit.py   # Rate limiting
│   └── categories.py   # Business categories
│
├── db/                 # Database layer
│   ├── base.py         # Base model class
│   ├── models.py       # SQLAlchemy models
│   ├── session.py      # Session factory
│   └── tenant.py       # Multi-tenancy helpers
│
├── domain/             # Business logic
│   ├── analytics.py
│   ├── billing_source.py
│   ├── customers.py
│   ├── inventory.py
│   ├── voice_sessions.py
│   └── workflows.py
│
├── integrations/       # External services
│   ├── sms.py          # MSG91 SMS provider
│   └── vertex_gemini.py # Google AI APIs
│
├── repositories/       # Data access
│   ├── inventory.py
│   ├── customers.py
│   ├── tenants.py
│   └── users.py
│
├── retrieval/          # Vector search
│   ├── embeddings.py   # Embedding generation
│   ├── inventory.py    # Product search
│   ├── customers.py    # Customer search
│   └── vertex.py       # Vertex AI client
│
├── schemas/            # Pydantic models
│   ├── auth.py
│   ├── inventory.py
│   ├── customers.py
│   ├── voice.py
│   └── analytics.py
│
└── workers/            # Background jobs
    ├── embeddings.py   # Nightly reindex
    └── reindex.py      # Manual reindex
```

### Request Flow

```
1. HTTP Request → FastAPI Route (api/v1/*.py)
                     │
                     ▼
2. Dependency Injection → get_current_user()
                     │     (validates JWT)
                     ▼
3. Schema Validation → Pydantic Model
                     │
                     ▼
4. Domain Service → business logic (domain/*.py)
                     │
                     ▼
5. Repository → database query (repositories/*.py)
                     │     (enforces tenant_id)
                     ▼
6. Database → SQLAlchemy ORM (db/models.py)
                     │
                     ▼
7. Response ← Pydantic Schema ← Domain Result
```

---

## Mobile App Architecture

### MVVM Pattern with Provider

```
┌─────────────────────────────────────────────────────────┐
│                      View Layer                          │
│  (screens/*.dart, widgets/*.dart)                       │
│  - UI components                                        │
│  - User interactions                                    │
│  - Rendering                                            │
└────────────────────┬────────────────────────────────────┘
                     │ Consumer<Provider>
                     ▼
┌─────────────────────────────────────────────────────────┐
│                   ViewModel Layer                        │
│  (providers/*.dart)                                     │
│  - State management                                     │
│  - Business logic                                       │
│  - Data transformation                                  │
└────────────────────┬────────────────────────────────────┘
                     │ calls services
                     ▼
┌─────────────────────────────────────────────────────────┐
│                   Service Layer                          │
│  (services/*.dart)                                      │
│  - API communication                                    │
│  - Local storage                                        │
│  - Bluetooth printing                                   │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│                    Model Layer                           │
│  (models/*.dart)                                        │
│  - Data classes                                         │
│  - JSON serialization                                   │
└─────────────────────────────────────────────────────────┘
```

### Directory Structure

```
frontend_mobileapp/lib/
├── screens/           # UI pages
│   ├── auth/
│   │   ├── login_screen.dart
│   │   └── register_screen.dart
│   ├── dashboard_screen.dart
│   ├── inventory/
│   ├── customers/
│   ├── billing/
│   └── voice/
│
├── widgets/           # Reusable components
│   ├── custom_button.dart
│   ├── loading_indicator.dart
│   └── error_dialog.dart
│
├── providers/         # State management
│   ├── auth_provider.dart
│   ├── inventory_provider.dart
│   ├── customer_provider.dart
│   └── billing_provider.dart
│
├── services/          # External communication
│   ├── api_service.dart
│   ├── storage_service.dart
│   ├── printer_service.dart
│   └── voice_service.dart
│
├── models/            # Data structures
│   ├── user.dart
│   ├── inventory_item.dart
│   ├── customer.dart
│   └── bill.dart
│
└── core/              # App configuration
    ├── config.dart    # API URLs, constants
    ├── theme.dart     # Material Design theme
    └── constants.dart # App-wide constants
```

### State Flow

```
1. User Action → Widget (e.g., Button tap)
                    │
                    ▼
2. Provider Method → AuthProvider.login()
                    │
                    ▼
3. Service Call → ApiService.post('/auth/login')
                    │
                    ▼
4. Network Request → Backend API
                    │
                    ▼
5. Update State → notifyListeners()
                    │
                    ▼
6. UI Rebuild → Consumer<AuthProvider>
```

---

## Voice Agent Architecture

### Component Diagram

```
┌─────────────────────────────────────────────────────────┐
│                   Mobile App (Flutter)                   │
│  - Microphone capture                                   │
│  - Audio playback                                       │
│  - UI state management                                  │
└────────────────────┬────────────────────────────────────┘
                     │ WebRTC (Audio Stream)
                     ▼
┌─────────────────────────────────────────────────────────┐
│                  LiveKit Server                          │
│  - WebRTC signaling                                     │
│  - Audio routing                                        │
│  - Session management                                   │
└────────────────────┬────────────────────────────────────┘
                     │ Plugin
                     ▼
┌─────────────────────────────────────────────────────────┐
│               LiveKit Agent (Python)                     │
│  ┌──────────────────────────────────────────────────┐  │
│  │  1. STT (Speech-to-Text)                         │  │
│  │     - Google STT via LiveKit plugin              │  │
│  │     - Real-time transcription                    │  │
│  └───────────────────┬──────────────────────────────┘  │
│                      │                                   │
│  ┌───────────────────▼──────────────────────────────┐  │
│  │  2. LLM Processing (Google Gemini)               │  │
│  │     - Intent recognition                         │  │
│  │     - Context management                         │  │
│  │     - Tool selection                             │  │
│  └───────────────────┬──────────────────────────────┘  │
│                      │                                   │
│  ┌───────────────────▼──────────────────────────────┐  │
│  │  3. Tool Execution                               │  │
│  │     - search_inventory()                         │  │
│  │     - add_to_bill()                              │  │
│  │     - create_customer()                          │  │
│  │     - Database operations via REST API           │  │
│  └───────────────────┬──────────────────────────────┘  │
│                      │                                   │
│  ┌───────────────────▼──────────────────────────────┐  │
│  │  4. TTS (Text-to-Speech)                         │  │
│  │     - Google TTS via LiveKit plugin              │  │
│  │     - Streaming audio response                   │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
                     │
                     ▼ Audio Stream
┌─────────────────────────────────────────────────────────┐
│                   Mobile App (Flutter)                   │
│  - Audio playback to speaker                            │
│  - UI updates (transcripts, state)                      │
└─────────────────────────────────────────────────────────┘
```

### Conversation Flow

```
User: "2 किलो आटा add करो"
  │
  ▼ (Audio)
STT → "do kilo atta add karo"
  │
  ▼ (Text)
Gemini LLM:
  - Intent: add_item_to_bill
  - Parameters: {item: "आटा", quantity: 2, unit: "किलो"}
  - Tool: add_item_to_bill
  │
  ▼ (Function Call)
Tool Execution:
  1. Search inventory for "आटा" (atta)
  2. Find match: "आटा (Atta) 1kg - ₹40"
  3. Add to current bill session
  4. Calculate: 2 × ₹40 = ₹80
  │
  ▼ (Tool Result)
Gemini LLM:
  - Format response: "मैंने 2 किलो आटा बिल में जोड़ दिया। ₹80 का है। और कुछ?"
  │
  ▼ (Text)
TTS → (Audio)
  │
  ▼
User hears response
```

### Tool Architecture

```python
# Tool definition
@tool(description="Add item to current billing session")
async def add_item_to_bill(
    item_name: str,
    quantity: float,
    unit: str = "piece"
) -> str:
    """Add an item to the active bill."""
    
    # 1. Get session context
    session = await get_active_session()
    
    # 2. Search inventory
    items = await search_inventory(
        query=item_name,
        tenant_id=session.tenant_id
    )
    
    if not items:
        return f"Sorry, {item_name} not found in inventory"
    
    # 3. Add to bill
    item = items[0]  # Best match
    await add_bill_line_item(
        session_id=session.id,
        item_id=item.id,
        quantity=quantity
    )
    
    # 4. Calculate total
    total = item.selling_price * quantity
    
    # 5. Return natural language response
    return f"मैंने {quantity} {unit} {item.name} बिल में जोड़ दिया। ₹{total} का है।"
```

---

## Database Schema

### Entity Relationship Diagram

```
┌──────────────┐
│   tenants    │ ◄──┐
├──────────────┤    │
│ id (PK)      │    │ 1:N
│ name         │    │
│ gstin        │    │
│ phone        │    │
│ created_at   │    │
└──────────────┘    │
                    │
┌──────────────┐    │
│    users     │ ◄──┤
├──────────────┤    │
│ id (PK)      │    │
│ tenant_id FK │────┘
│ name         │
│ phone        │
│ role         │
│ hashed_otp   │
└──────────────┘

┌──────────────────┐
│ inventory_items  │
├──────────────────┤
│ id (PK)          │
│ tenant_id FK     │────┐
│ name             │    │
│ category         │    │ 1:N
│ barcode          │    │
│ purchase_price   │    │
│ selling_price    │    │
│ mrp              │    │
│ stock_quantity   │    │
│ unit             │    │
│ gst_rate         │    │
│ hsn_code         │    │
│ embedding        │ [vector(768)]
│ created_at       │    │
└──────────────────┘    │
                        │
┌──────────────────┐    │
│   bill_items     │    │
├──────────────────┤    │
│ id (PK)          │    │
│ bill_id FK       │    │
│ inventory_id FK  │────┘
│ quantity         │
│ unit_price       │
│ discount         │
│ tax_amount       │
│ total_amount     │
└──────────────────┘
        ▲
        │ N:1
        │
┌──────────────────┐
│      bills       │
├──────────────────┤
│ id (PK)          │
│ tenant_id FK     │
│ customer_id FK   │───┐
│ bill_number      │   │
│ subtotal         │   │
│ tax_amount       │   │
│ total_amount     │   │
│ payment_method   │   │
│ is_credit        │   │
│ created_at       │   │
└──────────────────┘   │
                       │ N:1
┌──────────────────┐   │
│    customers     │ ◄─┘
├──────────────────┤
│ id (PK)          │
│ tenant_id FK     │
│ name             │
│ phone            │
│ email            │
│ village          │
│ address          │
│ total_outstanding│
│ embedding        │ [vector(768)]
│ created_at       │
└──────────────────┘
        │
        │ 1:N
        ▼
┌──────────────────┐
│ customer_ledger  │
├──────────────────┤
│ id (PK)          │
│ tenant_id FK     │
│ customer_id FK   │
│ type             │ (credit/payment)
│ amount           │
│ description      │
│ reference_id     │
│ created_at       │
└──────────────────┘

┌──────────────────┐
│ voice_sessions   │
├──────────────────┤
│ id (PK)          │
│ tenant_id FK     │
│ user_id FK       │
│ room_name        │
│ mode             │ (long_bill/token_saver)
│ status           │ (active/completed)
│ transcript       │
│ bill_id FK       │
│ created_at       │
│ ended_at         │
└──────────────────┘
```

### Key Design Decisions

**Multi-Tenancy**:
- Every table (except `tenants`, `users`) has `tenant_id`
- Application-level isolation (not database RLS)
- All queries MUST filter by `tenant_id`

**Vector Embeddings**:
- `inventory_items.embedding`: for semantic product search
- `customers.embedding`: for fuzzy customer matching
- Dimension: 768 (Vertex AI default)
- Index: IVFFlat (approximate nearest neighbor)

**Soft Deletes**:
- Use `deleted_at` timestamp (not implemented yet)
- Preserve data for audit trails
- Financial records never truly deleted

---

## Authentication & Security

### JWT Token Flow

```
1. User Request OTP
   POST /api/v1/auth/login/request
   Body: { "phone": "9876543210" }
                │
                ▼
2. Generate & Send OTP
   - Create 6-digit OTP
   - Hash with Argon2
   - Store in database
   - Send via SMS (MSG91)
   - Expire in 5 minutes
                │
                ▼
3. User Verify OTP
   POST /api/v1/auth/login/verify
   Body: { "phone": "9876543210", "otp": "123456" }
                │
                ▼
4. Verify & Generate JWT
   - Validate OTP hash
   - Check expiry
   - Create access token (1 hour)
   - Create refresh token (7 days)
                │
                ▼
5. Return Tokens
   Response: {
     "access_token": "eyJ...",
     "refresh_token": "eyJ...",
     "token_type": "bearer"
   }
                │
                ▼
6. Subsequent Requests
   Header: Authorization: Bearer eyJ...
                │
                ▼
7. Validate JWT
   - Verify signature
   - Check expiry
   - Extract user_id & tenant_id
   - Inject into request context
```

### JWT Payload

```json
{
  "sub": "user123",          // User ID
  "tenant_id": "tenant456",  // Tenant ID
  "role": "owner",           // User role
  "iat": 1704067200,         // Issued at
  "exp": 1704070800,         // Expires at
  "type": "access"           // Token type
}
```

### Security Layers

```
┌─────────────────────────────────────────────────────────┐
│  1. Network Layer                                        │
│     - HTTPS/TLS only                                    │
│     - CORS restrictions                                 │
│     - Rate limiting                                     │
└─────────────────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│  2. Authentication Layer                                 │
│     - JWT validation                                    │
│     - Token expiry check                                │
│     - Revocation list (future)                          │
└─────────────────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│  3. Authorization Layer                                  │
│     - Role-based access control                         │
│     - Tenant isolation                                  │
│     - Resource ownership                                │
└─────────────────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│  4. Data Layer                                           │
│     - SQL injection prevention (ORM)                    │
│     - Input validation (Pydantic)                       │
│     - Output sanitization                               │
└─────────────────────────────────────────────────────────┘
```

---

## API Design

### RESTful Conventions

```
Resource        GET (List)      GET (Detail)       POST (Create)   PUT (Update)    DELETE
─────────────────────────────────────────────────────────────────────────────────────────
/inventory      ✓ List items    ✓ Get item        ✓ Create item   ✓ Update item   ✓ Delete
/customers      ✓ List          ✓ Get             ✓ Create        ✓ Update        ✓ Delete
/bills          ✓ List          ✓ Get             ✓ Create        ✗               ✗ (cancel)
/auth           ✗               ✓ Get current     ✓ Login/Reg     ✗               ✗
/voice          ✗               ✓ Get session     ✓ Start session ✗               ✗
/analytics      ✓ Get stats     ✗                 ✗               ✗               ✗
```

### Response Format

**Success**:
```json
{
  "id": 123,
  "name": "Product Name",
  "created_at": "2025-01-01T00:00:00Z"
}
```

**Error**:
```json
{
  "detail": "Customer not found"
}
```

**List** (paginated):
```json
{
  "items": [...],
  "total": 100,
  "page": 1,
  "page_size": 20
}
```

### API Versioning

- URL-based: `/api/v1/...`
- Current version: v1
- Breaking changes = new version (v2, v3, etc.)
- Maintain v1 for backward compatibility

---

## Data Flow

### Billing Flow (Voice)

```
1. User: "Start long bill"
   │
   ▼
2. Voice Agent → POST /api/v1/voice/session
   - Create voice_session record
   - Generate room_name
   - Return LiveKit token
   │
   ▼
3. User: "2 किलो आटा"
   │
   ▼
4. Voice Agent → Tool: search_inventory("आटा")
   - Semantic search using embeddings
   - Find: { id: 123, name: "आटा 1kg", price: 40 }
   │
   ▼
5. Voice Agent → Tool: add_item_to_bill(item_id=123, qty=2)
   - Create temporary bill_item (in session context)
   - Calculate: 2 × 40 = ₹80
   │
   ▼
6. User: "Bas itna hi. Ram Kumar ke naam"
   │
   ▼
7. Voice Agent → Tool: search_customer("Ram Kumar")
   - Fuzzy search
   - Find: { id: 456, name: "Ram Kumar", phone: "9876..." }
   │
   ▼
8. User: "Udhar"
   │
   ▼
9. Voice Agent → Tool: complete_bill(customer_id=456, is_credit=true)
   - POST /api/v1/bills
   - Create bill record
   - Create bill_items
   - Update inventory stock
   - Create ledger entry (if credit)
   - Return bill_id
   │
   ▼
10. Response: "Bill created. Number: BILL-20250101-0042"
```

---

## Deployment Architecture

### Production Setup

```
┌───────────────────────────────────────────────────────────┐
│                        Internet                            │
└──────────────────┬────────────────────┬───────────────────┘
                   │                    │
                   │ HTTPS              │ HTTPS
                   │                    │
        ┌──────────▼──────────┐  ┌──────▼──────────┐
        │  Vercel CDN         │  │  Render.com     │
        │  (Website)          │  │  (Backend API)  │
        └─────────────────────┘  └────────┬────────┘
                                           │
                                           │ Internal
                                           ▼
                              ┌─────────────────────────┐
                              │  Render PostgreSQL      │
                              │  (Database + pgvector)  │
                              └─────────────────────────┘

┌───────────────────────────────────────────────────────────┐
│  External Services                                         │
├───────────────────────────────────────────────────────────┤
│  - LiveKit Cloud (Voice infrastructure)                   │
│  - Google Cloud (Vertex AI, Gemini)                       │
│  - MSG91 (SMS provider)                                   │
└───────────────────────────────────────────────────────────┘
```

### Scaling Strategy

**Horizontal Scaling**:
- Backend: Multiple uvicorn workers
- Database: Read replicas (future)
- Voice: LiveKit auto-scales

**Vertical Scaling**:
- Backend: Increase CPU/RAM per instance
- Database: Upgrade Render plan

**Caching** (future):
- Redis for session data
- API response caching
- Database query caching

---

**Last Updated**: January 2025  
**Version**: 1.0.0
