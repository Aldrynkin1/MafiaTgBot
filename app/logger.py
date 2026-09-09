from functools import wraps
import datetime

log_lvl_list = ["INFO", "DEBUG", "WARNING" ,"ERROR"]

def logger(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f'[DEBUG]: {func.__name__} at {datetime.datetime.now()}')
        func(*args, **kwargs)