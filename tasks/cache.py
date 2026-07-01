from django.core.cache import cache


TASK_VERSION_KEY = "tasks_version_user_{user_id}"


def get_task_cache_version(user_id):
    version = cache.get(
        TASK_VERSION_KEY.format(user_id=user_id)
    )

    if version is None:
        version = 1
        cache.set(
            TASK_VERSION_KEY.format(user_id=user_id),
            version,
            timeout=None
        )

    return version


def get_task_cache_key(user_id):
    version = get_task_cache_version(user_id)

    return (
        f"tasks:user:{user_id}:v:{version}"
    )


def invalidate_task_cache(user_id):
    version_key = TASK_VERSION_KEY.format(
        user_id=user_id
    )

    current_version = cache.get(
        version_key,
        1
    )

    cache.set(
        version_key,
        current_version + 1,
        timeout=None
    )