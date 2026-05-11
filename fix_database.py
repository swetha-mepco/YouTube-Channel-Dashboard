"""
Fix Database Column Names
=========================
This script renames the old column names in the videos table to match the new schema.
Run this to fix the column mismatch issue.
"""

import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.db import get_session
from sqlalchemy import text


def fix_database_columns():
    """Fix the column names in the videos table."""

    print("🔧 Fixing database columns...")

    session = get_session()

    try:
        # First, check current column names
        result = session.execute(text("DESCRIBE videos"))
        columns = [row[0] for row in result.fetchall()]

        print(f"📋 Current columns: {columns}")

        # Rename columns if they exist with old names
        if "views" in columns:
            print("✏️  Renaming 'views' to 'view_count'...")
            session.execute(
                text(
                    "ALTER TABLE videos CHANGE COLUMN views view_count BIGINT DEFAULT 0"
                )
            )
            print("✅ Done!")

        if "likes" in columns:
            print("✏️  Renaming 'likes' to 'like_count'...")
            session.execute(
                text(
                    "ALTER TABLE videos CHANGE COLUMN likes like_count BIGINT DEFAULT 0"
                )
            )
            print("✅ Done!")

        if "comments" in columns:
            print("✏️  Renaming 'comments' to 'comment_count'...")
            session.execute(
                text(
                    "ALTER TABLE videos CHANGE COLUMN comments comment_count BIGINT DEFAULT 0"
                )
            )
            print("✅ Done!")

        session.commit()

        # Verify the changes
        result = session.execute(text("DESCRIBE videos"))
        columns = [row[0] for row in result.fetchall()]

        print(f"\n📋 Updated columns: {columns}")
        print("\n🎉 Database fix completed successfully!")

    except Exception as e:
        session.rollback()
        print(f"❌ Error: {str(e)}")
        print("\n💡 Try dropping and recreating tables instead.")

    finally:
        session.close()


if __name__ == "__main__":
    fix_database_columns()
