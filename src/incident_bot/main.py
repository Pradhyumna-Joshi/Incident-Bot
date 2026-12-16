from contextlib import asynccontextmanager

from fastapi import FastAPI
from langgraph.checkpoint.postgres import PostgresSaver

from incident_bot.agent.graph import build_graph
from incident_bot.core.config import settings
from incident_bot.db.base import Base
from incident_bot.db.session import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)

    checkpoint_url = settings.database_url.replace(
        "postgresql+psycopg://",
        "postgresql://",
        1,
    )

    with PostgresSaver.from_conn_string(checkpoint_url) as checkpointer:
        checkpointer.setup()

        app.state.graph = build_graph(checkpointer)

        yield


app = FastAPI(
    title="Incidentbot",
    description="AI-powered incident investigation platform",
    version="0.1.0",
    lifespan=lifespan,
)
