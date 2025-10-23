import asyncio
import asyncpg
import os

async def test_connection():
    try:
        # Connect to database
        conn = await asyncpg.connect(
            host="localhost",
            port=5432,
            database="course_builder",
            user="admin",
            password="password123"
        )
        
        print("✅ Database connection successful!")
        
        # Test query
        result = await conn.fetchval("SELECT version()")
        print(f"PostgreSQL version: {result}")
        
        # Check if tables exist
        tables = await conn.fetch("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
        """)
        
        print(f"Tables in database: {[row['table_name'] for row in tables]}")
        
        await conn.close()
        
    except Exception as e:
        print(f"❌ Database connection failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_connection())