from config import DBSettings
from models import Role

with DBSettings.get_session() as conn:
    for name in ("student", "admin", "assistant"):
        if not conn.query(Role).filter(Role.name == name).first():
            conn.add(Role(name=name))
    conn.commit()
    print("Роли добавлены")