from django.core.cache import cache


class FailedLoginAttempts():
    
    def delete(user_id):
        key = f'failed_login_{user_id}'
        cache.delete(key)
        
    def record_failed_login_cache(user_id):
        key = f'failed_login_{user_id}'
        attempts = cache.get(key, 0) + 1
        cache.set(key, attempts, timeout=900) # 15 minutes
        
    def is_too_many_attempts_cache(user_id, max_attempts=5):
        # Check Attempts Using Cache
        key = f'failed_login_{user_id}'
        attempts = cache.get(key, 0)
        return attempts >= max_attempts