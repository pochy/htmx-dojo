from contextlib import asynccontextmanager
from typing import Annotated
from fastapi import Depends, Form, FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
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


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_table()
    yield


app = FastAPI(lifespan=lifespan)

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="app/templates")


@app.get("/", response_class=HTMLResponse)
async def root(
    request: Request,
    session: SessionDep,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100,
) -> HTMLResponse:
    todos = session.exec(select(Todos).offset(offset).limit(limit)).all()
    return templates.TemplateResponse(
        request=request, name="index.html", context={"todos": todos}
    )


@app.get("/", response_class=HTMLResponse)
async def add(
    request: Request,
    session: SessionDep,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100,
) -> HTMLResponse:
    """通常送信（JS 無効時などのフォールバック）"""
    todos = session.exec(select(Todos).offset(offset).limit(limit)).all()
    return templates.TemplateResponse(
        request=request, name="index.html", context={"todos": todos}
    )


@app.post("/todos", response_class=HTMLResponse)
async def add_todo_htmx(
    session: SessionDep,
    title: Annotated[str, Form()],
) -> HTMLResponse:
    """HTMX 用: 追加して新しい 1 行（部分 HTML）だけ返す"""
    todo = Todos(title=title, is_done=False)
    session.add(todo)
    session.commit()
    return HTMLResponse(content=f'<li><a href="/{todo.id}">{todo.title}</a></li>')
