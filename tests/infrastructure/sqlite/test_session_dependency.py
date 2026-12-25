"""Check the request transaction boundary with the real todo routes."""

from unittest.mock import Mock

from fastapi import FastAPI, status
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from dddpy.infrastructure.di import injection
from dddpy.presentation.api.todo.handlers.todo_api_route_handler import (
    TodoApiRouteHandler,
)


def test_failed_commit_does_not_send_created(session: Session, monkeypatch):
    """Return a server error instead of acknowledging an uncommitted todo."""
    monkeypatch.setattr(injection, 'SessionLocal', lambda: session)
    commit = Mock(side_effect=SQLAlchemyError('Commit failed'))
    monkeypatch.setattr(session, 'commit', commit)
    app = FastAPI()
    TodoApiRouteHandler().register_routes(app)

    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.post('/todos', json={'title': 'Uncommitted todo'})

    commit.assert_called_once_with()
    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
