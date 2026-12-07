"""Test application lifespan cleanup."""

import asyncio
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

import main


def test_dispose_engine_when_startup_fails(monkeypatch: pytest.MonkeyPatch):
    """Release database connections even when table creation fails."""
    create_tables = Mock(side_effect=RuntimeError('table creation failed'))
    dispose = Mock()
    monkeypatch.setattr(main, 'create_tables', create_tables)
    monkeypatch.setattr(main.engine, 'dispose', dispose)

    with (
        pytest.raises(RuntimeError, match='table creation failed'),
        TestClient(main.app),
    ):
        pytest.fail('The app should not start')

    dispose.assert_called_once_with()


def test_dispose_engine_when_lifespan_body_fails(monkeypatch: pytest.MonkeyPatch):
    """Release database connections before propagating a lifespan error."""
    monkeypatch.setattr(main, 'create_tables', Mock())
    dispose = Mock()
    monkeypatch.setattr(main.engine, 'dispose', dispose)
    error = RuntimeError('lifespan failed')

    async def fail_in_lifespan() -> None:
        async with main.lifespan(main.app):
            dispose.assert_not_called()
            raise error

    with pytest.raises(RuntimeError) as exc_info:
        asyncio.run(fail_in_lifespan())

    assert exc_info.value is error
    dispose.assert_called_once_with()
