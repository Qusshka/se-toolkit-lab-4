import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException
from app.models.interaction import InteractionLog, InteractionLogCreate
from app.routers.interactions import post_interaction, get_interactions


@pytest.mark.asyncio
async def test_post_interaction_success():
    """Успешное создание взаимодействия – проверка полей и вызовов БД."""
    mock_session = AsyncMock()
    mock_session.add = MagicMock()
    mock_session.commit = AsyncMock()
    mock_session.refresh = AsyncMock()

    # Имитируем заполнение id и created_at после refresh
    async def refresh_side_effect(obj):
        obj.id = 1
        obj.created_at = "2023-01-01T00:00:00"
    mock_session.refresh.side_effect = refresh_side_effect

    result = await post_interaction(
        InteractionLogCreate(learner_id=1, item_id=2, kind="attempt"),
        mock_session
    )

    assert result.id == 1
    assert result.learner_id == 1
    assert result.item_id == 2
    assert result.kind == "attempt"
    assert result.created_at == "2023-01-01T00:00:00"
    mock_session.add.assert_called_once()
    mock_session.commit.assert_awaited_once()
    mock_session.refresh.assert_awaited_once()


@pytest.mark.asyncio
async def test_post_interaction_integrity_error_learner():
    """Ошибка при несуществующем learner_id – должен вернуться 422."""
    mock_session = AsyncMock()
    mock_session.commit.side_effect = IntegrityError("mock", "mock", "mock")

    with pytest.raises(HTTPException) as exc_info:
        await post_interaction(
            InteractionLogCreate(learner_id=999, item_id=2, kind="attempt"),
            mock_session
        )

    assert exc_info.value.status_code == 422
    assert exc_info.value.detail == "learner_id or item_id does not reference an existing record"


@pytest.mark.asyncio
async def test_post_interaction_integrity_error_item():
    """Ошибка при несуществующем item_id – должен вернуться 422."""
    mock_session = AsyncMock()
    mock_session.commit.side_effect = IntegrityError("mock", "mock", "mock")

    with pytest.raises(HTTPException) as exc_info:
        await post_interaction(
            InteractionLogCreate(learner_id=1, item_id=999, kind="attempt"),
            mock_session
        )

    assert exc_info.value.status_code == 422
    assert exc_info.value.detail == "learner_id or item_id does not reference an existing record"


@pytest.mark.asyncio
async def test_get_interactions_no_filter():
    """GET /interactions без фильтра возвращает все записи."""
    mock_session = AsyncMock()
    mock_interactions = [
        InteractionLog(id=1, learner_id=1, item_id=1, kind="attempt", created_at="2023-01-01"),
        InteractionLog(id=2, learner_id=1, item_id=2, kind="viewed", created_at="2023-01-02"),
    ]

    with patch("app.routers.interactions.read_interactions", new=AsyncMock(return_value=mock_interactions)):
        result = await get_interactions(item_id=None, session=mock_session)

    assert len(result) == 2
    assert result[0].id == 1
    assert result[1].id == 2


@pytest.mark.asyncio
async def test_get_interactions_filter_empty():
    """Фильтр по item_id, которому нет соответствий, возвращает пустой список."""
    mock_session = AsyncMock()
    mock_interactions = [
        InteractionLog(id=1, learner_id=1, item_id=1, kind="attempt", created_at="2023-01-01"),
        InteractionLog(id=2, learner_id=1, item_id=2, kind="viewed", created_at="2023-01-02"),
    ]

    with patch("app.routers.interactions.read_interactions", new=AsyncMock(return_value=mock_interactions)):
        result = await get_interactions(item_id=99, session=mock_session)

    assert len(result) == 0