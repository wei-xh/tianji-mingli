"""数据库连接配置"""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# 本地开发使用 SQLite，线上部署时设置 DATABASE_URL 环境变量切换 PostgreSQL
DATABASE_URL = os.getenv("DATABASE_URL", "")
if not DATABASE_URL or DATABASE_URL.startswith("postgres"):
    # 默认使用 SQLite
    DATABASE_URL = "sqlite:///./tianji.db"

# SQLite 需要 check_same_thread=False
connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """FastAPI 依赖注入: 获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """初始化数据库表"""
    from .models import user, credit_log  # noqa: F401
    Base.metadata.create_all(bind=engine)
    # 创建默认管理员账户
    _seed_admin()


def _seed_admin():
    """确保默认管理员账户存在"""
    from passlib.context import CryptContext
    from .models.user import User
    pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
    db = SessionLocal()
    try:
        if not db.query(User).filter(User.username == "admin").first():
            admin = User(
                username="admin",
                email="admin@tianji.com",
                password_hash=pwd.hash("123456"),
                credits=999,
            )
            db.add(admin)
            db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()
