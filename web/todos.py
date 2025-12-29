from fastapi import APIRouter, HTTPException, Depends
from models.todos import Todo
#import fake.todos as service
import service.todos as service
from errors import Duplicate, Missing
from web.users import get_current_user_dep as get_user

router = APIRouter(prefix="/tasks")

@router.post('/')
def create_task(todo: Todo, current_user = Depends(get_user)) -> Todo:
    try:
        todo.user_id = current_user.id
        return service.create(todo)
    except Duplicate as exc:
        raise HTTPException(status_code=404, detail=exc.msg)

@router.get('/')
def fetch_all_tasks(current_user = Depends(get_user)) -> list[Todo] | Todo | None:
    try:
        return service.get_all(current_user.id)
    except Missing as exc:
        raise HTTPException(status_code=404, detail=exc.msg)

@router.get('/retrieve_task')
def fetch_task(title: str, id: int, current_user = Depends(get_user)) -> list[Todo] | Todo | None:
    try:
        return service.get_one(current_user.id, title, id)
    except Missing as exc:
        raise HTTPException(status_code=404, detail=exc.msg)

@router.patch('/')
def update_task(id: int, todo: Todo, current_user = Depends(get_user)) -> Todo:
    try:
        return service.update(todo, current_user.id, id)
    except Missing as exc:
        raise HTTPException(status_code=404, detail=exc.msg)


@router.delete('/')
def remove_task(id: int, title: str, current_user = Depends(get_user)) -> bool | None:
    try:
        return service.delete(current_user.id, id, title)
    except Missing as exc:
        raise HTTPException(status_code=404, detail=exc.msg)