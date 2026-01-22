"""Small admin script to promote user 'kee' to premium.

Run from the `backend/` folder:

```bash
python scripts/create_premium_for_kee.py
```
"""

from core.database import SessionLocal
from services.payment_service import promote_user_to_premium
import sys

# Ensure model classes are imported so SQLAlchemy relationships resolve
import models.resume_model  # noqa: F401
import models.user_model  # noqa: F401
import models.subscription  # noqa: F401
import models.payment_model  # noqa: F401
import models.analysis_model  # noqa: F401
import models.job_model  # noqa: F401


def main():
    # Accept identifier (email or full name) as first CLI arg. Default to kee@gmail.com
    identifier = sys.argv[1] if len(sys.argv) > 1 else "kee@gmail.com"
    with SessionLocal() as db:
        try:
            result = promote_user_to_premium(db, identifier)
            print("Promotion result:", result)
        except Exception as exc:
            print("Failed to promote user:", exc)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback

        traceback.print_exc()
