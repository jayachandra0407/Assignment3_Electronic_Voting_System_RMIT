from app.database import Base, engine
from app.models import voter  # import all models

# Drop & recreate tables
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

print("All tables recreated successfully!")
