from .init import curs, conn, IntegrityError
from models.users import User
from errors import Missing, Duplicate

curs.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    email TEXT UNIQUE,
    password TEXT,
    username TEXT UNIQUE
)
""")

def row_to_model(row: tuple) -> User:
    return User(
        id=row[0],
        email=row[1],
        password=row[2],
        username=row[3]
    )

def model_to_dict(user: User) -> dict:
    return user.dict(exclude={"id"})

def get_by_id(user_id: int) -> User:
    query = "SELECT * FROM users WHERE id = :id"
    curs.execute(query, {"id": user_id})
    row = curs.fetchone()
    if row is None:
        raise Missing(msg=f"User with id {user_id} not found")
    return row_to_model(row)


def get_by_username(username: str) -> User:
    query = "SELECT * FROM users WHERE username = :username"
    curs.execute(query, {"username": username})
    row = curs.fetchone()
    if row is None:
        raise Missing(msg=f"User {username} not found")
    return row_to_model(row)


def create_user(user: User) -> User:
    if not user:
        return None

    query = """
    INSERT INTO users (email, password, username)
    VALUES (:email, :password, :username)
    """

    params = model_to_dict(user)

    try:
        curs.execute(query, params)
        conn.commit()
    except IntegrityError:
        raise Duplicate(msg=f"{user.username} already exists")

    return get_by_username(user.username)

def update_user(user: User, user_id: int) -> User:
    if not user or not user_id:
        return None

    # 🔍 Check if username exists for another user
    curs.execute(
        "SELECT id FROM users WHERE username = :username",
        {"username": user.username}
    )
    row = curs.fetchone()

    if row and row[0] != user_id:
        raise Duplicate(msg=f"Username {user.username} already exists")

    query = """
    UPDATE users
    SET email = :email,
        password = :password,
        username = :username
    WHERE id = :id
    """

    params = model_to_dict(user)
    params["id"] = user_id

    curs.execute(query, params)

    if curs.rowcount == 1:
        conn.commit()
        return get_by_username(user.username)
    else:
        raise Missing(msg=f"User with id {user_id} not found")
