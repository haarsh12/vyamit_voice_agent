# Project Memory - Vyamit Voice Stream

This document captures project context, key decisions, known issues, and tribal knowledge that isn't obvious from code alone.

---

## 🎯 Project Overview

**Vyamit** is a voice-first shop management platform for Indian kirana stores, pharmacies, and small businesses. It combines traditional inventory/billing software with an AI voice agent that understands natural language (Hindi + English).

### Core Problem Being Solved
Small shop owners spend hours on manual billing and inventory tracking. Many are not tech-savvy and prefer voice over typing. Vyamit makes shop management as simple as talking to an assistant.

### Unique Value Proposition
1. **Voice-First**: Bill customers by just talking (no typing)
2. **Multilingual**: Works in Hindi and English (Hinglish)
3. **Context-Aware**: Understands "add 2 more" without repeating product name
4. **Offline-Capable**: Offline Bill uses device STT plus the last synced
   inventory cache to create a reviewable bill without sending audio or a
   transcript to the server. The user must connect once to sync inventory and
   prices before relying on this mode.
5. **Print-Ready**: Direct Bluetooth thermal printer support

---

## 👥 Team & Roles

**Project Type**: Hackathon submission + potential startup  
**Team Size**: Small team (details private)  
**Primary Users**: Indian small business owners  
**Target Market**: Tier 2/3 cities in India

### Key Stakeholders
- Shop owners (end users)
- Shop staff (secondary users)
- Accountants (consumers of GST reports)

---

## 🏛️ Architecture Decisions

### Why FastAPI?
- Async by default (critical for voice agent)
- Excellent OpenAPI docs (auto-generated)
- Modern Python (type hints, Pydantic)
- Fast development iteration
- Strong ecosystem

### Why Flutter?
- Single codebase (Android + iOS)
- Native performance (critical for Bluetooth)
- Rich UI components (Material Design 3)
- Large community and plugins
- Hot reload for rapid iteration

### Why PostgreSQL + pgvector?
- Mature, reliable RDBMS
- Vector search built-in (no separate vector DB)
- JSON support for flexible data
- Strong ACID guarantees
- Horizontal scaling possible

### Why LiveKit?
- WebRTC infrastructure as a service
- Low latency (<100ms)
- Scalable (millions of concurrent sessions)
- Python SDK with async support
- Voice agent framework included

### Why Google Gemini?
- Multimodal (audio + text)
- Strong Hindi support
- Fast inference (Gemini 2.0 Flash)
- Function calling (tool execution)
- Free tier for development

---

## 🔑 Key Technical Decisions

### 1. Multi-Tenancy Strategy

**Decision**: Application-level tenant isolation (not database-level RLS)

**Rationale**:
- Simpler to implement and reason about
- Better performance (no RLS overhead)
- Easier to debug and test
- PostgreSQL RLS has edge cases
- Can migrate to separate DBs later if needed

**Implementation**:
- Every table has `tenant_id` column
- Repository layer enforces filtering
- JWT contains `tenant_id` claim
- Middleware validates tenant access

**Trade-offs**:
- Requires discipline (must remember to filter)
- Potential for data leakage bugs
- Less "defense in depth"

### 2. Authentication: OTP vs Passwords

**Decision**: OTP-based authentication (no passwords)

**Rationale**:
- Target users prefer phone-based auth
- No password reset flows needed
- SMS is familiar in India
- Reduces security burden (no password storage)
- Faster onboarding

**Implementation**:
- 6-digit OTP via SMS (MSG91 provider)
- 5-minute expiry
- Rate limiting (3 attempts per hour)
- JWT tokens after successful verification

**Trade-offs**:
- SMS costs (₹0.15 per OTP)
- Dependency on SMS provider
- Phone number is PII
- SIM swap attacks (mitigated by device fingerprinting - planned)

### 3. Voice Processing: Server vs On-Device

**Decision**: Server-side voice processing

**Rationale**:
- Consistent accuracy across devices
- Access to better models (Gemini 2.0)
- Lower mobile battery usage
- Easier to update and improve
- Lower APK size

**Implementation**:
- Mobile app streams audio to LiveKit
- Server handles STT, LLM, TTS
- WebRTC for low latency
- Session state on server

**Trade-offs**:
- Requires internet connection
- Higher server costs
- Privacy concerns (voice data leaves device)
- Latency depends on network

### 4. Embeddings: When to Reindex

**Decision**: Nightly reindex, on-demand for new items

**Rationale**:
- Product names rarely change
- Real-time embedding is slow
- Nightly batch is fast and cheap
- On-demand for immediate availability

**Implementation**:
- Background worker runs at 2 AM IST
- Reindexes items modified in last 24h
- New items get embedded on creation
- Uses Vertex AI embeddings (multilingual)

**Trade-offs**:
- Some items may have stale embeddings
- Increased database load during reindex
- Nightly job must be monitored

### 5. Bill Numbering: Sequential vs UUID

**Decision**: Sequential bill numbers per tenant

**Rationale**:
- User expectation (familiar format)
- GST compliance (sequential recommended)
- Easier to reference ("Bill 123")
- Audit-friendly

**Implementation**:
- Format: `BILL-YYYYMMDD-XXXX`
- PostgreSQL sequence per tenant
- Atomic increment with transaction
- No gaps on rollback (acceptable)

**Trade-offs**:
- More complex than UUIDs
- Potential for race conditions (handled)
- Reveals business volume (not sensitive)

---

## 🐛 Known Issues & Workarounds

### 1. Voice Agent Hindi Recognition

**Issue**: Gemini sometimes misrecognizes Hindi product names

**Examples**:
- "आटा" (atta/flour) → "aata" or "auto"
- "दाल" (dal/lentils) → "dal" or "daal"

**Workaround**:
- Store both Hindi and English names in inventory
- Fuzzy matching with low threshold
- Voice agent asks for confirmation on ambiguous items

**Status**: Acceptable, monitoring for improvements in Gemini 2.5

### 2. Bluetooth Printing on Some Devices

**Issue**: Some Android 11+ devices require location permission for Bluetooth

**Root Cause**: Android OS requirement (not our bug)

**Workaround**:
- Request location permission in app
- Show explanation dialog
- Fallback to PDF export if denied

**Status**: Documented in user guide

### 3. Database Connection Pool Exhaustion

**Issue**: Under load, asyncpg pool runs out of connections

**Symptoms**: `TimeoutError: could not acquire connection from pool`

**Root Cause**: Long-running transactions, slow queries

**Workaround**:
- Increased pool size to 20
- Added connection timeout
- Reviewing slow queries

**Status**: Mitigated, needs Phase 9 optimization

### 4. Mobile App Memory Leaks (iOS)

**Issue**: iOS app memory usage grows over time

**Suspected Cause**: LiveKit client not being disposed properly

**Workaround**:
- Added dispose() calls in state cleanup
- Monitoring memory usage

**Status**: Under investigation

---

## 💡 Important Code Patterns

### 1. Repository Pattern for Database Access

**Always use repositories, never direct SQLAlchemy queries in routes**

```python
# ✅ GOOD: Repository pattern
async def get_customer(customer_id: int, db: AsyncSession, user: User):
    return await customer_repo.get_by_id(
        db=db,
        tenant_id=user.tenant_id,
        customer_id=customer_id,
    )

# ❌ BAD: Direct query in route
async def get_customer(customer_id: int, db: AsyncSession, user: User):
    result = await db.execute(
        select(Customer).where(Customer.id == customer_id)
    )
    return result.scalar_one_or_none()
```

**Why**: Repositories enforce tenant isolation, provide reusable logic, and are easier to test.

### 2. Voice Agent Tool Responses

**Always return user-friendly strings, not technical data**

```python
# ✅ GOOD: Natural language response
@tool
async def add_item_to_bill(item_name: str, quantity: int) -> str:
    # ... business logic ...
    return f"मैंने {quantity} {item_name} बिल में जोड़ दिया। कुल राशि अब ₹{total} है।"

# ❌ BAD: Technical response
@tool
async def add_item_to_bill(item_name: str, quantity: int) -> dict:
    return {"status": "success", "item_id": 123, "total": 500}
```

**Why**: Voice agent speaks responses to users. Dict/JSON is not natural.

### 3. Mobile App API Error Handling

**Always show user-friendly errors, never raw API responses**

```dart
// ✅ GOOD: User-friendly error
try {
  await apiService.createBill(billData);
  ScaffoldMessenger.of(context).showSnackBar(
    SnackBar(content: Text('बिल सफलतापूर्वक बनाया गया')),
  );
} catch (e) {
  ScaffoldMessenger.of(context).showSnackBar(
    SnackBar(content: Text('बिल बनाने में त्रुटि। कृपया पुनः प्रयास करें।')),
  );
}

// ❌ BAD: Technical error
catch (e) {
  ScaffoldMessenger.of(context).showSnackBar(
    SnackBar(content: Text('Error: ${e.toString()}')),
  );
}
```

**Why**: Users don't understand HTTP 422 or JSON errors.

---

## 🔐 Security Considerations

### Sensitive Data Locations

**DO NOT LOG**:
- JWT tokens (access or refresh)
- OTPs (even hashed)
- Customer phone numbers (use `phone=***1234`)
- Passwords (we don't store them, but future integrations might)

### Environment Variables Security

**Production secrets** (DO NOT commit):
```
JWT_SECRET_KEY
DATABASE_URL (contains password)
LIVEKIT_API_SECRET
GOOGLE_APPLICATION_CREDENTIALS (service account JSON)
SMS_API_KEY
```

**Non-secret configs** (OK to commit in .env.example):
```
APP_NAME
ALLOWED_ORIGINS
LIVEKIT_URL (not secret)
LOG_LEVEL
```

### Multi-Tenancy Security Checklist

Before deploying any new endpoint:
- [ ] Requires authentication (`Depends(get_current_user)`)
- [ ] Filters by `tenant_id` from JWT
- [ ] Does not expose other tenant's data in errors
- [ ] Rate limited (if public-facing)
- [ ] Input validated (Pydantic schema)

---

## 📊 Performance Baselines

As of December 2024:

| Metric | Current | Target |
|--------|---------|--------|
| API p95 latency | ~300ms | <200ms |
| Voice agent first response | ~1.5s | <1s |
| Mobile app startup | ~3s | <2s |
| Database query avg | ~50ms | <30ms |
| Embedding search | ~100ms | <50ms |
| Bill PDF generation | ~500ms | <300ms |

---

## 🎨 Design Decisions

### Color Palette

**Primary**: #C6E377 (Light green, represents freshness)  
**Accent**: #4A90E2 (Blue, trust and technology)  
**Background**: #FFFFFF (Clean, minimal)  
**Text**: #333333 (High contrast, readable)

**Rationale**: Green evokes fresh produce (kirana stores), blue adds tech credibility.

### Typography

**English**: Roboto (Material Design standard)  
**Hindi**: Noto Sans Devanagari (excellent readability)

### Voice Agent Personality

**Tone**: Helpful, respectful, conversational  
**Language Mix**: Hinglish (code-switching common in India)  
**Formality**: Informal but respectful (uses "aap" not "tum")

**Example**:
```
User: "2 किलो आटा add करो"
Agent: "जी, मैंने 2 किलो आटा बिल में जोड़ दिया। ₹80 का है। और कुछ?"
```

---

## 🗂️ Data Migration Notes

### From Manual Registers to Vyamit

Most shops currently use:
1. Physical ledger books
2. Excel sheets
3. WhatsApp for orders
4. No digital inventory

**Migration strategy**:
1. Start with inventory (Excel import)
2. Add customers gradually (as they transact)
3. Don't force migration of old data
4. Parallel run for 1 month

### Excel Import Format

**Inventory**:
```csv
Name,Category,Purchase Price,Selling Price,MRP,Stock,Unit,Barcode
Atta (1kg),Kirana,35,40,42,100,kg,8901234567890
```

**Customers**:
```csv
Name,Phone,Village,Opening Balance
राम कुमार,9876543210,नरसिंगपुर,500
```

---

## 🌍 Localization Notes

### Language Support

**Currently**: Hindi + English (Hinglish)  
**Planned**: Marathi, Punjabi, Bengali, Tamil

### Regional Variations

**Units**: kg, litre, dozen, piece (not lbs, gallons)  
**Currency**: ₹ (Rupees) only  
**Date Format**: DD/MM/YYYY (Indian standard)  
**Number Format**: 1,00,000 (Indian lakh notation - not implemented yet)

### Cultural Considerations

- **Credit is common**: Many rural customers buy on credit, pay monthly
- **Cash is king**: Digital payments less common in Tier 3 cities
- **Joint families**: One bill, multiple family members may pick up items
- **Handwritten notes**: Many suppliers still provide handwritten bills

---

## 🧪 Testing Strategy

### What We Test

**Backend**:
- Unit: Domain logic, calculations (GST, totals)
- Integration: API endpoints with test database
- E2E: Critical flows (auth, billing, inventory)

**Mobile**:
- Widget tests: Individual UI components
- Integration: Screen flows
- E2E: (Planned) Critical user journeys

**Voice Agent**:
- Unit: Individual tools
- Integration: (Planned) Full conversation flows
- Manual: Real voice testing with users

### What We Don't Test (Yet)

- Voice recognition accuracy (manual testing)
- Bluetooth printing (device-specific)
- SMS delivery (3rd party dependency)
- Embedding quality (qualitative evaluation)

---

## 🚀 Deployment Notes

### Render.com Configuration

**Backend**:
- Service Type: Web Service
- Region: Singapore (closest to India)
- Instance Type: Starter ($7/month)
- Auto-deploy: Enabled on `main` branch
- Health check: `/health`

**Database**:
- PostgreSQL 15 with pgvector
- Region: Singapore
- Instance: Starter ($7/month)
- Backups: Daily (retained 7 days)

### Environment Variables on Render

Set these in Render dashboard:
```
DATABASE_URL (auto-generated by Render)
JWT_SECRET_KEY
GOOGLE_APPLICATION_CREDENTIALS (paste JSON as string)
LIVEKIT_URL
LIVEKIT_API_KEY
LIVEKIT_API_SECRET
SMS_API_KEY
ALLOWED_ORIGINS=https://vyamit.com,https://www.vyamit.com
```

### Vercel Configuration

**Website**:
- Framework: Vite
- Build Command: `npm run build`
- Output Directory: `dist`
- Node Version: 20.x
- Auto-deploy: Enabled on `main` branch

---

## 📱 Mobile App Distribution

### Current Strategy: Direct APK

**Why not Play Store?**:
- Faster iteration (no review delays)
- Lower costs (no $25 fee initially)
- Target users install APKs comfortably

**Distribution**:
1. Website download link
2. WhatsApp sharing (most common)
3. Direct device-to-device transfer

**Future**: Play Store after MVP validation

### APK Signing

- Using debug keystore for beta
- Production keystore in secure location (not in Git)
- Keystore password in team password manager

---

## 🐘 PostgreSQL Specific Notes

### pgvector Extension

**Installation** (on Render, auto-installed):
```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

**Vector Dimensions**: 768 (Vertex AI embeddings)

**Index Type**: IVFFlat (approximate nearest neighbor)
```sql
CREATE INDEX idx_inventory_embedding ON inventory_items 
USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);
```

### Database Maintenance

**Weekly tasks** (automated):
- `VACUUM ANALYZE` (reclaim space, update statistics)
- Reindex (if performance degrades)

**Monthly tasks** (manual):
- Review slow query log
- Check index usage
- Verify backup restoration

---

## 📞 Third-Party Services

### MSG91 (SMS Provider)

**Purpose**: OTP delivery  
**Cost**: ₹0.15 per SMS (Indian numbers)  
**Rate Limit**: 100 SMS/minute (default)  
**Template**: Pre-registered with TRAI (required in India)

### Google Cloud Platform

**Services Used**:
- Vertex AI (embeddings + Gemini)
- Cloud Storage (future: backup storage)

**Cost** (monthly estimate):
- Vertex AI embeddings: ~$5
- Gemini API calls: ~$10 (free tier covers dev)

### LiveKit Cloud

**Purpose**: Voice agent infrastructure  
**Cost**: $0.004 per minute (participant-minute)  
**Estimate**: ~$50/month for 10,000 minutes

---

## 🏆 Success Stories & User Feedback

### Early Adopter Quotes

> "पहले बिल बनाने में 5 मिनट लगते थे, अब 1 मिनट में हो जाता है।"  
> *— किराना दुकान मालिक, नरसिंगपुर*

> "Voice billing is game-changer. No need to touch phone with wet hands."  
> *— Pharmacy owner, Jabalpur*

### Common Feature Requests

1. **Supplier management** (Phase 8)
2. **UPI payment links** (Phase 8)
3. **Expense tracking** (Phase 8)
4. **Multi-user support** (Phase 8)
5. **WhatsApp bot integration** (Backlog)

---

## 🎓 Lessons Learned

### Technical Lessons

1. **Async is crucial**: Blocking calls kill voice agent performance
2. **Vector search is fast**: Even with 50k items, search is <100ms
3. **Mobile BT printing is hard**: Every printer has quirks
4. **Hindi NLP is improving**: Gemini 2.0 is significantly better than 1.5

### Product Lessons

1. **Voice UI is different**: Can't show errors, must speak them
2. **Context matters**: Users expect agent to remember previous items
3. **Simple > Feature-rich**: Shop owners prefer 5 simple features over 50 complex ones
4. **WhatsApp is critical**: Users share everything via WhatsApp

### Business Lessons

1. **Pricing is tricky**: Users expect free, need to prove value first
2. **Internet is not guaranteed**: Offline mode is not optional (planned)
3. **Training is essential**: Even "simple" software needs hand-holding
4. **Trust takes time**: Financial data is sensitive, need to earn trust

---

## 🔮 Future Vision

### Short-term (3 months)
- 100 active shops
- 2 voice modes stable
- Analytics dashboard complete
- Positive word-of-mouth

### Medium-term (6 months)
- 1,000 active shops
- Supplier management
- UPI integration
- Multi-user support
- Offline mode (basic)

### Long-term (12 months)
- 10,000 active shops
- Franchise management
- Accounting integrations (Tally, Zoho)
- Hardware partnerships (POS devices)
- WhatsApp bot (order taking)

---

## 📚 References & Resources

### Documentation
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Flutter Docs](https://docs.flutter.dev/)
- [LiveKit Docs](https://docs.livekit.io/)
- [pgvector Docs](https://github.com/pgvector/pgvector)

### Competitor Analysis
- Dukaan (e-commerce focus)
- Khatabook (ledger only)
- Vyapar (desktop-first)
- BillBook (web-first)

**Our Differentiator**: Voice-first, offline-capable, multilingual

---

## 🤝 Contributing Notes

### For New AI Assistants

When you start working on this project:
1. Read AGENTS.md first (coding standards)
2. Read this file (Memory.md) for context
3. Read Phases.md for current priorities
4. Read Architecture.md for system design
5. Then start coding

### For Human Developers

Same as above, but also:
- Set up local environment (see README.md)
- Run tests before committing
- Follow branch naming: `feature/`, `bugfix/`, `hotfix/`
- Create PR with description referencing issue

---

## 📝 Change Log

**January 2025**:
- Created comprehensive documentation (AGENTS.md, CLAUDE.md, Phases.md, Memory.md)
- Added Docker configurations
- Updated deployment strategies

**December 2024**:
- Completed Phase 6 (Mobile app core)
- Started Phase 7 (Analytics)
- Fixed voice agent Hindi recognition issues

**November 2024**:
- Completed Phase 5 (Voice agent integration)
- Launched beta testing with 10 shops

---

**Last Updated**: January 2025  
**Primary Maintainer**: Project Team  
**Review Frequency**: Monthly (or when major decisions made)
