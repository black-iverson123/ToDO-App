from .init import curs, conn, IntegrityError
from models.todos import Todo, Status, Priority
from datetime import datetime, date, time
from errors import Missing, Duplicate

curs.execute("""
                CREATE TABLE IF NOT EXISTS todo (
                    id INTEGER PRIMARY KEY,
                    title TEXT,
                    description TEXT,
                    status TEXT,
                    created_at TEXT,
                    updated_at TEXT,
                    priority TEXT,
                    due_date TEXT,
                    due_time TEXT,
                    reminder TEXT,
                    user_id INTEGER,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                        ON DELETE CASCADE
                        ON UPDATE CASCADE
                )
                """)

def row_to_model(row: tuple) -> Todo:
    if not row:
        return None

    return Todo(
        id=row[0],
        title=row[1],
        description=row[2],
        status=Status(row[3]),
        created_at=datetime.fromisoformat(row[4]),
        updated_at=datetime.fromisoformat(row[5]),
        priority=Priority(row[6]),
        due_date=date.fromisoformat(row[7]),
        due_time=time.fromisoformat(row[8]),
        reminder=datetime.fromisoformat(row[9]),
        user_id=row[10]
    )

def model_to_dict(todo: Todo) -> dict:
    return todo.dict(exclude={"id", "title"})

def get_one(user_id: int, id: int, title: str) -> Todo | None:
    query = "SELECT * FROM todo WHERE id = :id AND user_id = :user_id"
    curs.execute(query, {"id": id, "user_id": user_id})
    row = curs.fetchone()
    if row:
        return row_to_model(row)
    else:
        raise Missing(msg=f"No Todo with {title}")

def get_all(user_id: int) -> list[Todo]:
    query = "SELECT * FROM todo WHERE user_id = :user_id"
    curs.execute(query, {"user_id": user_id})
    rows = curs.fetchall()
    if rows:
        return [row_to_model(row) for row in rows]
    else:
        raise Missing(msg=f"No list found")

def create(todo: Todo) -> Todo:
    if not todo:
        return None
    
    query = """
    INSERT INTO todo (
        title, description, status, created_at, updated_at,
        priority, due_date, due_time, reminder, user_id
    ) VALUES (
        :title, :description, :status, :created_at, :updated_at,
        :priority, :due_date, :due_time, :reminder, :user_id
    )
    """
    params = {
        **model_to_dict(todo),
        "status": todo.status.value,
        "priority": todo.priority.value,
        "created_at": todo.created_at.isoformat(),
        "updated_at": todo.updated_at.isoformat(),
        "due_date": todo.due_date.isoformat(),
        "due_time": todo.due_time.isoformat(),
        "reminder": todo.reminder.isoformat(),
        "title": todo.title.strip().lower()
    }
    try:
        curs.execute(query, params)
    except IntegrityError:
        raise Duplicate(msg=f"This task {todo.title} already exists")
    conn.commit()
    return get_one(user_id=todo.user_id, id=todo.id, title=todo.title)


def update(todo: Todo, user_id: int, id: int) -> Todo:
    if not (user_id and id and todo):
        return None
    
    title = todo.title.strip().lower()

    query = """
    UPDATE todo
    SET title = :title,
        description = :description,
        status = :status,
        updated_at = :updated_at,
        priority = :priority,
        due_date = :due_date,
        due_time = :due_time,
        reminder = :reminder
    WHERE user_id = :user_id AND id = :id
    """
    params = {
        **model_to_dict(todo),
        "status": todo.status.value,
        "priority": todo.priority.value,
        "updated_at": todo.updated_at.isoformat(),
        "due_date": todo.due_date.isoformat(),
        "due_time": todo.due_time.isoformat(),
        "reminder": todo.reminder.isoformat(),
        "user_id": user_id,
        "id": id,
    }
    curs.execute(query, params)
    if curs.rowcount == 1:
        conn.commit()
        return get_one(user_id, id, title)
    else: 
        raise Missing(msg=f"{todo.title} not found")




def delete(user_id: int, id: int, title: str) -> bool:
    if not (user_id and id and title):
        return None
    
    title = title.strip().lower()
    query = "DELETE FROM todo WHERE id = :id AND title = :title AND user_id = :user_id"
    curs.execute(query, {"id": id, "title": title, "user_id": user_id})
    if curs.rowcount != 1:
        raise Missing(msg=f"{title} not found")
    conn.commit()
    #return result.rowcount > 0
