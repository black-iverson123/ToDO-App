from fastapi import FastAPI
import uvicorn
from web import todos,users


app = FastAPI()

# connecting main app to the subrouter
app.include_router(todos.router)
app.include_router(users.router)


if __name__ == "__main__":
    uvicorn.run("app:app", reload=True)