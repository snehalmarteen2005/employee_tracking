import os
import sys

# Ensure backend and root are in path
sys.path.insert(0, os.path.abspath("c:\\projects\\employee-tracking-system\\attendance-tracking\\backend"))
sys.path.insert(0, os.path.abspath("c:\\projects\\employee-tracking-system\\attendance-tracking"))

from ai_pipeline.recognition.matcher import FaceMatcher
from ai_pipeline.recognition.postgres_face_db import PostgresFaceDB

print("Instantiating PostgresFaceDB...")
try:
    db = PostgresFaceDB()
    print("PostgresFaceDB instantiated successfully.")
except Exception as e:
    import traceback
    traceback.print_exc()

print("Instantiating FaceMatcher...")
try:
    matcher = FaceMatcher()
    print("FaceMatcher instantiated successfully.")
    print("Face DB Type:", type(matcher.face_db))
except Exception as e:
    import traceback
    traceback.print_exc()
