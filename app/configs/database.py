from sqlmodel import SQLModel, create_engine, Session
from app.configs.settings import settings
import logging
from sqlalchemy import text

logger = logging.getLogger(__name__)

DATABASE_URL = f"postgresql://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"

engine = create_engine(DATABASE_URL, echo=True)

def init_db():
    try:
        # Kiểm tra kết nối thực tế bằng lệnh PING
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
            # Dùng print để đảm bảo hiện ra terminal kể cả khi cấu hình logger bị lỗi
            print(f"DEBUG: Kết nối PostgreSQL thành công [{settings.DB_HOST}]")
            logger.info(f"PostgreSQL connection successful [{settings.DB_HOST}]")
        
        from app.models.logs import Log
        SQLModel.metadata.create_all(engine)
        print("DEBUG: SQLModel tables initialized.")
    except Exception as e:
        print(f"DEBUG ERROR: {e}")
        logger.error(f"Error initializing SQLModel tables: {e}")
        
        
def get_session():
    with Session(engine) as session:
        yield session