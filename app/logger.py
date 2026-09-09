from functools import wraps
import datetime

LOG_LVL_LIST = ["INFO", "DEBUG", "WARNING", "ERROR"]

def logger(level="INFO"):
    if level not in LOG_LVL_LIST:
        level = "INFO"
    def wrapper(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            if level in ["DEBUG", "INFO"]:
                print(f"[{level}] [{current_time}] Вызов '{func.__name__}' с аргументами: args={args}, kwargs={kwargs}")
            start_time = datetime.datetime.now()
            try:
                result = func(*args, **kwargs)
                end_time = datetime.datetime.now()
                execution_time = end_time - start_time
                
                if level in ["DEBUG", "INFO"]:
                    print(f"[INFO] '{func.__name__}' sucsessed for {execution_time:.4f} sec. Result: {result}, {current_time}")
                return result
                
            except Exception as e:
                error_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                print(f"[ERROR] in func '{func.__name__}' at {error_time} \nError: {e} ")
                raise e 
                
        return wrapper
    return wrapper
