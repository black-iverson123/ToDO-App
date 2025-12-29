from models.todos import Todo
import data.todos as data


def get_all(user_id: int) -> list[Todo] | Todo | None:
    return data.get_all(user_id)

def get_one(user_id: int, title: str, id: int) -> list[Todo] | Todo | None:
    return data.get_one(user_id, id, title)

def create(todo: Todo) -> Todo:
    return data.create(todo)

def update(todo: Todo, user_id: int, id: int) -> Todo:
    return data.update(todo, user_id, id)

def delete(user_id: int, id:int, title: str) -> bool | None:
    return data.delete(user_id, id, title)