#!/usr/bin/env python3
"""Create a test user for development."""

import asyncio
from datetime import datetime, timezone
from app.db.session import get_session_factory
from app.db.models import User
from sqlalchemy import select


async def create_test_user():
    """Create a test user for development."""
    factory = get_session_factory()
    if factory is None:
        print("❌ Database not configured")
        return False
    
    try:
        async with factory() as session:
            # Check if user already exists
            phone = "+919876543210"
            result = await session.execute(
                select(User).where(User.phone_number == phone)
            )
            existing_user = result.scalar_one_or_none()
            
            if existing_user:
                print(f"✅ Test user already exists: {phone}")
                print(f"   User ID: {existing_user.id}")
                print(f"   Shop: {existing_user.shop_name}")
                print(f"   Owner: {existing_user.owner_name}")
                return True
            
            # Create user with shop details
            user = User(
                phone_number=phone,
                shop_name="Test Medical Store",
                owner_name="Test Shop Owner",
                address="123 Test Street, Mumbai",
                shop_category="medical",
                is_active=True,
                role="owner",
                created_at=datetime.now(timezone.utc),
                updated_at=datetime.now(timezone.utc),
            )
            session.add(user)
            await session.commit()
            
            print("✅ Test user created successfully!")
            print(f"   Phone: {phone}")
            print(f"   User ID: {user.id}")
            print(f"   Shop: {user.shop_name}")
            print(f"   Owner: {user.owner_name}")
            print(f"   Category: {user.shop_category}")
            print(f"\n📱 To login in Flutter app:")
            print(f"   1. Enter phone: {phone}")
            print(f"   2. Request OTP")
            print(f"   3. Enter OTP: 112233 (demo mode)")
            
            return True
            
    except Exception as e:
        print(f"❌ Failed to create test user: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = asyncio.run(create_test_user())
    exit(0 if success else 1)
