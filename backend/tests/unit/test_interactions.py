"""Unit tests for interaction filtering logic."""

from app.models.interaction import InteractionLog
from app.routers.interactions import _filter_by_item_id


def _make_log(id: int, learner_id: int, item_id: int) -> InteractionLog:
    return InteractionLog(id=id, learner_id=learner_id, item_id=item_id, kind="attempt")


def test_filter_returns_all_when_item_id_is_none() -> None:
    interactions = [_make_log(1, 1, 1), _make_log(2, 2, 2)]
    result = _filter_by_item_id(interactions, None)
    assert result == interactions


def test_filter_returns_empty_for_empty_input() -> None:
    result = _filter_by_item_id([], 1)
    assert result == []


def test_filter_returns_interaction_with_matching_ids():
    interactions = [_make_log(1, 1, 1), _make_log(2, 2, 2)]
    result = _filter_by_item_id(interactions, 1)
    assert len(result) == 1
    assert result[0].id == 1



# # def test_filter_excludes_interaction_with_different_learner_id():
# #     from app.models.interaction import InteractionModel
# #     from app.routers.interactions import _filter_by_item_id

#     # Создаём одно взаимодействие, где item_id=1, learner_id=2
#     interaction = InteractionModel(
#         id=1,
#         learner_id=2,
#         item_id=1,
#         kind='attempt',
#         timestamp='2025-01-01T00:00:00'
#     )
#     interactions = [interaction]

#     # Фильтруем по item_id=1
#     filtered = _filter_by_item_id(interactions, item_id=1)

#     # Ожидаем, что взаимодействие будет найдено (длина списка = 1)
#     assert len(filtered) == 1
#     assert filtered[0].learner_id == 2