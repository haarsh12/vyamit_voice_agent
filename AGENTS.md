# AI Agent House Rules for Vyamit Voice Stream Project

This document defines the coding conventions, standards, and operational rules for all AI assistants (Claude, Cursor, GitHub Copilot, etc.) working on this project.

## 🎯 Core Principles

1. **Read Before Writing**: Always read existing code, documentation, and related files before making changes
2. **Consistency Over Cleverness**: Match existing patterns and conventions rather than introducing new ones
3. **Document As You Build**: Update relevant documentation when making significant changes
4. **Test Before Commit**: Ensure code works locally before suggesting commits

---

## 📚 Documentation Hierarchy

Before editing ANY file, read these documents in order:

1. **README.md** - Project overview and setup
2. **AGENTS.md** (this file) - Coding standards
3. **Phases.md** - Current development phase and priorities
4. **Memory.md** - Project context, decisions, and known issues
5. **Architecture.md** - System design and component relationships

---

## 🏗️ Project Structure

```
manthan_hack/
├── backend_app/          # FastAPI + PostgreSQL + pgvector
├── frontend_mobileapp/   # Flutter mobile app
├── vyamit_website/       # React marketing website
└── docs/                 # Additional documentation
```

### Component Responsibilities

- **Backend**: REST API, voice agent (LiveKit), embeddings, auth, multi-tenancy
- **Mobile App**: Shop management UI, voice commands, Bluetooth printing
- **Website**: Marketing, documentation, app downloads

---

## 🐍 Python Backend Standards

### Code Style

- **Formatter**: Black (line length: 100)
- **Linter**: Ruff with strict settings
- **Type Checking**: Enabled via Pydantic and type hints
- **Import Order**: stdlib → third-party → local (use `isort`)

### Conventions

```python
# ✅ GOOD: Type-hinted, async, explicit
async def get_customer_by_phone(
    db: AsyncSession,
    tenant_id: int,
    phone: str,
) -> Customer | None:
    """Fetch customer by phone number within tenant scope."""
    result = await db.execute(
        select(Customer).where(
            Customer.tenant_id == tenant_id,
            Customer.phone == phone,
        )
    )
    return result.scalar_one_or_none()

# ❌ BAD: No types, sync, unclear
def get_customer(db, tid, p):
    return db.query(Customer).filter(Customer.tenant_id==tid, Customer.phone==p).first()
```

### Forbidden Libraries

- **ORM**: NO raw SQL strings - use SQLAlchemy Core/ORM only
- **HTTP**: NO `requests` - use `httpx` (async)
- **Environment**: NO `os.getenv()` - use Pydantic Settings
- **Dates**: NO naive datetimes - always timezone-aware (UTC)

### File Organization

```
app/
├── api/           # FastAPI routes (thin controllers)
├── domain/        # Business logic (service layer)
├── repositories/  # Database access (data layer)
├── schemas/       # Pydantic models (validation)
├── db/            # SQLAlchemy models & session
├── agent/         # Voice agent & AI tools
├── integrations/  # External services (SMS, Gemini)
└── core/          # Auth, logging, rate limiting
```

### Testing Commands

```bash
cd backend_app

# Run tests
pytest -v

# Type checking
mypy app/

# Linting
ruff check app/
black --check app/

# Database migrations
alembic upgrade head
alembic revision --autogenerate -m "description"
```

### Security Rules

- ✅ Always use `get_current_user` dependency for protected routes
- ✅ Validate tenant_id matches authenticated user's tenant
- ✅ Use parameterized queries (SQLAlchemy handles this)
- ❌ NEVER expose internal IDs in error messages
- ❌ NEVER log sensitive data (passwords, tokens, PII)
- ❌ NEVER skip JWT validation

---

## 📱 Flutter Mobile App Standards

### Code Style

- **Formatter**: `dart format` (line length: 100)
- **Linter**: `flutter analyze` with strict rules
- **Naming**: `snake_case` for files, `camelCase` for variables, `PascalCase` for classes

### Conventions

```dart
// ✅ GOOD: Stateless when possible, clear naming
class CustomerListScreen extends StatelessWidget {
  final List<Customer> customers;
  
  const CustomerListScreen({
    super.key,
    required this.customers,
  });

  @override
  Widget build(BuildContext context) {
    return ListView.builder(
      itemCount: customers.length,
      itemBuilder: (context, index) => CustomerTile(customer: customers[index]),
    );
  }
}

// ❌ BAD: Stateful without reason, unclear naming
class CLS extends StatefulWidget { ... }
```

### Forbidden Practices

- ❌ NO `setState` in business logic - use Provider/Riverpod
- ❌ NO hardcoded API URLs - use `Config.baseUrl`
- ❌ NO unhandled exceptions - wrap async calls in try-catch
- ❌ NO platform-specific code without guards (`Platform.isAndroid`)

### File Organization

```
lib/
├── screens/       # UI pages (one screen = one file)
├── widgets/       # Reusable UI components
├── providers/     # State management (Provider)
├── services/      # API clients, storage, printers
├── models/        # Data classes
└── core/          # Config, theme, constants
```

### Testing Commands

```bash
cd frontend_mobileapp

# Run tests
flutter test

# Analyze code
flutter analyze

# Format code
dart format lib/

# Build APK
flutter build apk --release
```

---

## ⚛️ React Website Standards

### Code Style

- **Formatter**: Prettier (via `npm run format`)
- **Linter**: ESLint with TypeScript rules
- **TypeScript**: Strict mode enabled

### Conventions

```typescript
// ✅ GOOD: TypeScript, named exports, clear props
interface HeroSectionProps {
  title: string;
  subtitle: string;
  ctaText?: string;
}

export function HeroSection({ title, subtitle, ctaText = 'Get Started' }: HeroSectionProps) {
  return (
    <section className="hero">
      <h1>{title}</h1>
      <p>{subtitle}</p>
      <button>{ctaText}</button>
    </section>
  );
}

// ❌ BAD: No types, default export, inline styles
export default function Hero({ title, subtitle }) {
  return <div style={{ color: 'blue' }}>...</div>;
}
```

### Forbidden Practices

- ❌ NO inline styles - use Tailwind classes or CSS modules
- ❌ NO `any` type - use proper TypeScript types
- ❌ NO unkeyed lists - always provide `key` prop
- ❌ NO direct DOM manipulation - use React refs

### Testing Commands

```bash
cd vyamit_website

# Run dev server
npm run dev

# Type check
npx tsc --noEmit

# Lint
npm run lint

# Build production
npm run build
```

---

## 🗄️ Database Rules

### Schema Changes

- ✅ All changes via Alembic migrations
- ✅ Use `alembic revision --autogenerate` for schema changes
- ✅ Review generated migration before applying
- ❌ NEVER use `create_all()` in production code
- ❌ NEVER modify database directly (use migrations)

### Multi-Tenancy

- ✅ Every table (except `tenants`, `users`) must have `tenant_id`
- ✅ Every query must filter by `tenant_id`
- ✅ Use repository pattern to enforce tenant isolation

### Naming Conventions

- Tables: `snake_case` plural (e.g., `customer_transactions`)
- Columns: `snake_case` (e.g., `created_at`, `customer_phone`)
- Indexes: `idx_{table}_{columns}` (e.g., `idx_customers_phone_tenant`)
- Foreign Keys: `fk_{table}_{ref_table}` (e.g., `fk_orders_customers`)

---

## 🤖 Voice Agent Rules

### LiveKit Integration

- ✅ Use `livekit-agents` framework for voice sessions
- ✅ Implement tools in `app/agent/tools.py`
- ✅ Stream responses using `generate_stream()`
- ❌ NEVER block the event loop (use `asyncio.create_task`)

### AI Instructions

- ✅ Keep instructions in `app/agent/instructions.py`
- ✅ Use Markdown formatting for readability
- ✅ Include examples of tool usage
- ✅ Update instructions when adding new tools

### Tool Design

```python
# ✅ GOOD: Clear name, typed params, error handling
@tool(description="Add item to current bill")
async def add_item_to_bill(
    item_name: str,
    quantity: int,
    price: float,
) -> str:
    """Add an item to the active billing session."""
    try:
        # Implementation
        return f"Added {quantity}x {item_name} at ₹{price}"
    except Exception as e:
        logger.error(f"Failed to add item: {e}")
        return "Sorry, I couldn't add that item. Please try again."
```

---

## 🔐 Environment Variables

### Required Variables

**Backend (.env)**:
```bash
DATABASE_URL=postgresql+asyncpg://user:pass@localhost/dbname
JWT_SECRET_KEY=<256-bit-secret>
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
LIVEKIT_URL=wss://your-livekit-server.com
LIVEKIT_API_KEY=your-api-key
LIVEKIT_API_SECRET=your-api-secret
```

**Mobile App (lib/core/config.dart)**:
```dart
static const String baseUrl = 'https://api.vyamit.com';
static const String livekitUrl = 'wss://livekit.vyamit.com';
```

### Security

- ✅ Use `.env.example` for templates (no secrets)
- ✅ Store secrets in `.env` (gitignored)
- ❌ NEVER commit `.env` files
- ❌ NEVER hardcode credentials

---

## 🧪 Testing Standards

### Coverage Requirements

- **Backend**: 80% minimum (critical: auth, billing, inventory)
- **Mobile**: UI tests for critical flows (login, billing, voice)
- **Website**: E2E tests for lead capture and downloads

### Test Organization

```python
# Backend: tests/ mirrors app/ structure
tests/
├── test_api/
├── test_domain/
├── test_repositories/
└── test_agent/

# Mobile: test/ next to lib/
test/
├── screens/
├── services/
└── providers/
```

---

## 📦 Dependency Management

### Adding Dependencies

**Backend**:
```bash
# Add to requirements.txt
pip install <package>
pip freeze | grep <package> >> requirements.txt
```

**Mobile**:
```bash
flutter pub add <package>
# Review pubspec.yaml changes
```

**Website**:
```bash
npm install <package>
# Review package.json changes
```

### Version Pinning

- ✅ Pin major versions: `fastapi>=0.115,<1`
- ✅ Document why dependencies exist
- ❌ NO wildcard versions (`*`)

---

## 🚀 Deployment Rules

### Pre-Deployment Checklist

- [ ] All tests passing
- [ ] No linting errors
- [ ] Environment variables documented
- [ ] Database migrations tested
- [ ] Secrets rotated (if needed)

### CI/CD

- Backend: Render.com (auto-deploy from main)
- Mobile: APK build via GitHub Actions
- Website: Vercel (auto-deploy from main)

---

## 🐛 Debugging Guidelines

### Logging

```python
# ✅ GOOD: Structured logging
logger.info("Customer created", extra={
    "customer_id": customer.id,
    "tenant_id": customer.tenant_id,
})

# ❌ BAD: Print statements
print(f"Customer: {customer}")
```

### Error Messages

```python
# ✅ GOOD: User-friendly, actionable
raise HTTPException(
    status_code=404,
    detail="Customer not found. Please check the phone number and try again."
)

# ❌ BAD: Technical, internal details
raise HTTPException(status_code=404, detail=f"No row in customers table for ID {id}")
```

---

## 📋 Code Review Checklist

Before suggesting code changes, verify:

- [ ] Read related files and existing patterns
- [ ] Followed naming conventions
- [ ] Added type hints (Python) or types (TypeScript)
- [ ] Handled errors gracefully
- [ ] Updated tests
- [ ] Updated documentation (if API/behavior changed)
- [ ] No security issues (SQL injection, XSS, etc.)
- [ ] No performance issues (N+1 queries, blocking calls)

---

## 🆘 When in Doubt

1. Check **Memory.md** for past decisions
2. Check **Phases.md** for current priorities
3. Search existing codebase for similar patterns
4. Ask user for clarification

---

## 📞 Contact & References

- **Project Lead**: See Memory.md
- **API Docs**: `http://localhost:8000/docs` (when running locally)
- **Architecture**: See Architecture.md
- **Deployment**: See individual component READMEs

---

**Last Updated**: January 2025  
**Version**: 1.0.0
