class DomainError(Exception):
    status_code = 400
    detail = "Помилка запиту"


class MediaNotFound(DomainError):
    status_code = 404
    detail = "Пост не знайдено"


class CommentNotFound(DomainError):
    status_code = 404
    detail = "Коментар не знайдено"


class PermissionDenied(DomainError):
    status_code = 403
    detail = "Немає прав на цю дію"


class UserNotFound(DomainError):
    status_code = 404
    detail = "Користувача не знайдено"


class CannotAddSelfToCircle(DomainError):
    detail = "Не можна додати себе до свого кола"