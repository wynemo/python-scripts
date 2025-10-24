各种python代码片段

## ContextExecutor

支持上下文变量传递的线程池执行器，基于 `ThreadPoolExecutor` 扩展，可以将主线程的 `contextvars` 自动传递到工作线程中。适用于需要在多线程环境中保持上下文状态的场景。
