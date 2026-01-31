from typing import Annotated
from fastapi import Depends, Form, FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlmodel import Field, Session, SQLModel, create_engine, select, insert


class Todos(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    is_done: bool


sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)


def create_db_and_table():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]


app = FastAPI()


@app.on_event("startup")
def on_startup():
    create_db_and_table()


@app.get("/", response_class=HTMLResponse)
async def root(
    session: SessionDep,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100,
) -> HTMLResponse:
    todos = session.exec(select(Todos).offset(offset).limit(limit)).all()
    items = "".join(f'<li id="todo-{t.id}">{t.title}</li>' for t in todos)
    return HTMLResponse(content=f"""
    <html>
        <head>
            <title>Todo</title>
        </head>
        <body>
            <h1>Look</h1>
            <form action="/add" method="post">
                <input type="text" name="title" placeholder="Add a new todo">
                <button type="submit">Add</button>
            </form>
            <ul>
                {items}
            </ul>
            </body>
        </html>
    """)

@app.post("/add")
async def add(session: SessionDep, title: Annotated[str, Form()]) -> RedirectResponse:
    todo = Todos(title=title, is_done=False)
    session.add(todo)
    session.commit()
    return RedirectResponse(url="/", status_code=303)