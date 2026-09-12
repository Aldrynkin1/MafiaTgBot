from functools import wraps
from typing import Literal
import datetime
import os
import inspect

LOG_LVL_LIST = ["INFO", "DEBUG", "ERROR"]

def log_system(level: Literal["INFO", "DEBUG", "ERROR"]):
    if level not in LOG_LVL_LIST:
        level = "INFO"
    def first_wrapper(func):
        @wraps(func)
        def second_wrapper(*args, **kwargs):
            def_file = os.path.basename(inspect.getfile(func))
            
            caller_frame = inspect.stack()[1]
            call_file = os.path.basename(caller_frame.filename)

            print(f'[DEBUG]: func {func.__name__} in {def_file} was called in {call_file} at {datetime.datetime.now()}')
            if level in ["DEBUG", "INFO"]:
                print(f'[{level}]: call "{func.__name__}" with args: {args}, kwargs: {kwargs}')
            try:
                res = func(*args, **kwargs)
                if level in ["DEBUG", "INFO"]:
                    print(f"[INFO] '{func.__name__}' was successful")
                return res
            except Exception as error:
                print(
                    f"[ERROR]: function '{func.__name__}' defined in {def_file} "
                    f"failed when called in {call_file}. Error: {error}"
                )
                raise error

        return second_wrapper
    return first_wrapper
