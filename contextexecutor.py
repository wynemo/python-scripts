import contextvars
from concurrent.futures import ThreadPoolExecutor


class ContextExecutor(ThreadPoolExecutor):
    """支持上下文变量传递的线程池执行器"""
    def __init__(self, *args, **kwargs):
        self.context = contextvars.copy_context()
        super().__init__(*args, initializer=self._set_child_context, **kwargs)

    def _set_child_context(self):
        for var, value in self.context.items():
            var.set(value)
