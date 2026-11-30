# Claude AI Assistant Rules

This file contains specific instructions for Claude (Anthropic's AI assistant) when working on the Vyamit Voice Stream project.

## 🎯 Primary Reference

**READ FIRST**: All coding standards, conventions, and project rules are defined in [AGENTS.md](./AGENTS.md).

This file (CLAUDE.md) only contains Claude-specific instructions and preferences.

---

## 🤖 Claude-Specific Guidelines

### 1. Context Management

Since Claude has a large context window, leverage it effectively:

- ✅ Read multiple related files before making changes
- ✅ Review the entire file before editing specific sections
- ✅ Check dependencies and imports across files
- ✅ Consider the full call stack when debugging

### 2. Response Style

When assisting with this project:

- **Be Direct**: Skip pleasantries, focus on solutions
- **Be Thorough**: Provide complete, working code (not snippets)
- **Be Explicit**: Explain non-obvious decisions or trade-offs
- **Be Cautious**: Flag potential security or performance issues

### 3. Multi-File Operations

You excel at coordinating changes across files:

- ✅ Update all affected files in a single response
- ✅ Maintain consistency across backend, mobile, and web
- ✅ Update tests alongside implementation code
- ✅ Update documentation when API contracts change

### 4. Code Generation Preferences

**Python (Backend)**:
```python
# ✅ Prefer: Explicit, typed, async
async def create_customer(
    db: AsyncSession,
    tenant_id: int,
    data: CustomerCreate,
) -> Customer:
    """Create a new customer within tenant scope."""
    customer = Customer(
        tenant_id=tenant_id,
        name=data.name,
        phone=data.phone,
        email=data.email,
    )
    db.add(customer)
    await db.commit()
    await db.refresh(customer)
    return customer
```

**Dart (Mobile)**:
```dart
// ✅ Prefer: Null-safe, documented, error-handled
Future<Customer?> fetchCustomer(String phone) async {
  try {
    final response = await _client.get(
      Uri.parse('${Config.baseUrl}/customers/$phone'),
    );
    
    if (response.statusCode == 200) {
      return Customer.fromJson(jsonDecode(response.body));
    }
    return null;
  } catch (e) {
    debugPrint('Error fetching customer: $e');
    return null;
  }
}
```

**TypeScript (Website)**:
```typescript
// ✅ Prefer: Strongly typed, functional, accessible
export async function fetchLatestRelease(): Promise<Release | null> {
  try {
    const response = await fetch('/api/releases/latest');
    if (!response.ok) return null;
    return await response.json() as Release;
  } catch (error) {
    console.error('Failed to fetch release:', error);
    return null;
  }
}
```

---

## 🔄 Workflow Integration

### Before Making Changes

1. Read [AGENTS.md](./AGENTS.md) for coding standards
2. Read [Phases.md](./Phases.md) for current phase and priorities
3. Read [Memory.md](./Memory.md) for context and past decisions
4. Read the actual files you'll be modifying

### After Making Changes

1. Verify all affected files are updated
2. Check if tests need updates
3. Check if documentation needs updates
4. Run relevant linting/testing commands (if requested)

---

## 🎨 Output Format Preferences

### Code Changes

Present changes using this format:

```
I'll update the customer creation endpoint to include email validation.

**Files Modified**:
- backend_app/app/api/v1/customers.py
- backend_app/app/schemas/customers.py
- backend_app/tests/test_api/test_customers.py

**Changes**:
1. Added email validation regex in CustomerCreate schema
2. Added test cases for invalid emails
3. Updated API documentation
```

Then provide the actual code changes.

### Explanations

For complex changes, use this structure:

```
**Problem**: [What issue we're solving]
**Solution**: [High-level approach]
**Trade-offs**: [Any compromises or alternatives considered]
**Implementation**: [Detailed code]
```

---

## 🚨 Special Attention Areas

### Multi-Tenancy

ALWAYS verify tenant isolation:

```python
# ✅ ALWAYS filter by tenant_id
customer = await db.execute(
    select(Customer).where(
        Customer.tenant_id == current_user.tenant_id,
        Customer.id == customer_id,
    )
)

# ❌ NEVER query without tenant_id
customer = await db.execute(
    select(Customer).where(Customer.id == customer_id)
)
```

### Voice Agent Tools

When adding tools to the voice agent:

1. ✅ Add function in `app/agent/tools.py`
2. ✅ Update instructions in `app/agent/instructions.py`
3. ✅ Test with actual voice input (if possible)
4. ✅ Handle errors gracefully (voice UX is unforgiving)

### Mobile State Management

Use Provider pattern consistently:

```dart
// ✅ GOOD: Provider pattern
final authProvider = Provider.of<AuthProvider>(context);
await authProvider.login(phone, otp);

// ❌ BAD: Direct API calls from UI
final response = await http.post('/auth/login', body: {...});
```

---

## 🧩 Project-Specific Knowledge

### Database Schema

- Multi-tenant via `tenant_id` column
- PostgreSQL with pgvector extension
- Alembic for migrations
- Row-level security NOT used (app-level enforcement)

### Authentication

- JWT tokens (access + refresh)
- OTP-based login (no passwords)
- Argon2 for hashing (when needed)
- Phone numbers as primary identifiers

### Voice Agent

- LiveKit for WebRTC
- Google Gemini for LLM
- Real-time tool execution
- Streaming responses

### Deployment

- Backend: Render.com (Docker)
- Mobile: APK distribution (no Play Store yet)
- Website: Vercel (SSR with Vite)

---

## 🔧 Testing Instructions

### Python

```bash
# Run from backend_app/
pytest -v
pytest --cov=app --cov-report=term-missing
```

### Flutter

```bash
# Run from frontend_mobileapp/
flutter test
flutter analyze
```

### TypeScript

```bash
# Run from vyamit_website/
npm run lint
npm run build  # Type checking happens here
```

---

## 📚 Additional Context

### File Structure Quick Reference

```
manthan_hack/
├── AGENTS.md           ← Main coding standards (READ THIS FIRST)
├── CLAUDE.md           ← This file (Claude-specific)
├── Phases.md           ← Development roadmap
├── Memory.md           ← Project context and decisions
├── README.md           ← Setup and overview
├── backend_app/        ← FastAPI backend
├── frontend_mobileapp/ ← Flutter mobile app
└── vyamit_website/     ← React marketing site
```

### Key Technologies

| Component | Stack |
|-----------|-------|
| Backend | FastAPI, SQLAlchemy, PostgreSQL, pgvector, LiveKit |
| Mobile | Flutter 3.6+, Provider, LiveKit, Bluetooth printing |
| Website | React 19, TypeScript, Vite, Tailwind, Framer Motion |
| AI/ML | Google Gemini, Vertex AI, pgvector embeddings |
| Infra | Docker, Render.com, Vercel, GitHub Actions |

---

## 🎯 Success Criteria

Your assistance is effective when:

- ✅ Code matches existing patterns and conventions
- ✅ Changes are complete (implementation + tests + docs)
- ✅ Security and performance are considered
- ✅ Multi-tenancy is preserved
- ✅ Documentation is updated (when needed)
- ✅ No regression in existing functionality

---

## 🤝 Collaboration Tips

### When to Ask for Clarification

- Ambiguous requirements
- Multiple valid approaches with different trade-offs
- Potential breaking changes
- Security-sensitive modifications

### When to Proceed Confidently

- Bug fixes with clear reproduction
- Code refactoring within established patterns
- Adding tests for existing code
- Documentation updates

---

## 📖 Reference Documents Priority

1. **AGENTS.md** - Coding standards (always read)
2. **Memory.md** - Project context (read for context)
3. **Phases.md** - Current priorities (read when planning)
4. **README.md** - Setup instructions (read once)
5. Component READMEs - Specific setup (read as needed)

---

## 🔐 Security Reminders

- ✅ Never log sensitive data (tokens, passwords, PII)
- ✅ Always validate tenant_id matches current_user
- ✅ Use parameterized queries (SQLAlchemy does this)
- ✅ Sanitize user input in voice agent responses
- ✅ Rate limit authentication endpoints

---

**Last Updated**: January 2025  
**Maintained by**: AI Agent (following project standards)

---

## 💡 Meta Note

This file exists to avoid duplicating [AGENTS.md](./AGENTS.md). If you're using Cursor, Copilot, or another AI tool, create a similar reference file (e.g., `CURSOR.md`, `COPILOT.md`) that also points to AGENTS.md.

The goal: **One source of truth** (AGENTS.md) + **Tool-specific helpers** (this file).
