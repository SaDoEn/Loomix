from app.models.visibility import Visibility

def can_view(owner_id: int, visibility: Visibility, viewer_id: int, owner_circle: set[int]) -> bool:
    if viewer_id == owner_id:
        return True
    if visibility == Visibility.PUBLIC:
        return True
    if visibility == Visibility.CIRCLE:
        return viewer_id in owner_circle
    return False