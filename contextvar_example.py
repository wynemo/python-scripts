"""
ContextVar 示例 - 演示如何存入和获取上下文变量

ContextVar 用于在异步代码中存储上下文相关的数据，
它在不同的执行上下文中保持独立的值。
"""

import asyncio
import time
from contextvars import ContextVar
from contextexecutor import ContextExecutor

# 创建 ContextVar 实例
# 第一个参数是变量名（用于调试），第二个参数是可选的默认值
user_id: ContextVar[str] = ContextVar('user_id', default='anonymous')
request_id: ContextVar[str] = ContextVar('request_id')
counter: ContextVar[int] = ContextVar('counter', default=0)


async def process_request(user: str, req_id: str):
    """模拟处理请求的函数"""

    # 存入变量 - 使用 set() 方法
    user_id.set(user)
    request_id.set(req_id)
    counter.set(1)

    print(f"[{req_id}] 开始处理请求")

    # 获取变量 - 使用 get() 方法
    current_user = user_id.get()
    current_req_id = request_id.get()
    current_counter = counter.get()

    print(f"[{current_req_id}] 当前用户: {current_user}")
    print(f"[{current_req_id}] 计数器: {current_counter}")

    # 模拟异步操作
    await asyncio.sleep(0.5)

    # 更新计数器
    counter.set(counter.get() + 1)

    # 调用其他函数，它们会自动继承当前的上下文
    await do_some_work()

    print(f"[{request_id.get()}] 请求处理完成\n")


async def do_some_work():
    """这个函数会自动继承调用者的上下文"""
    # 直接获取变量，不需要传参
    current_user = user_id.get()
    current_req_id = request_id.get()
    current_counter = counter.get()

    print(f"[{current_req_id}] do_some_work 中的用户: {current_user}")
    print(f"[{current_req_id}] do_some_work 中的计数器: {current_counter}")

    # 再次更新计数器
    counter.set(counter.get() + 1)


async def main():
    """主函数 - 并发处理多个请求"""
    print("=== ContextVar 使用示例 ===\n")

    # 演示默认值
    print(f"初始 user_id 默认值: {user_id.get()}")

    # 获取没有默认值的变量会抛出 LookupError
    try:
        request_id.get()
    except LookupError:
        print("request_id 没有设置值，也没有默认值，抛出 LookupError\n")

    # 使用 get(default) 提供临时默认值
    print(f"使用临时默认值: {request_id.get('temp-default')}\n")

    print("=== 并发处理多个请求 ===\n")

    # 并发处理多个请求，每个请求有自己独立的上下文
    await asyncio.gather(
        process_request("Alice", "REQ-001"),
        process_request("Bob", "REQ-002"),
        process_request("Charlie", "REQ-003"),
    )

    # 主函数的上下文不受影响
    print(f"主函数中的 user_id: {user_id.get()}")


def synchronous_example():
    """同步代码中使用 ContextVar 的示例"""
    print("\n=== 同步代码示例 ===\n")

    # 存入变量
    user_id.set("SyncUser")
    counter.set(100)

    # 获取变量
    print(f"同步代码中的 user_id: {user_id.get()}")
    print(f"同步代码中的 counter: {counter.get()}")

    # 使用 token 来保存和恢复旧值
    token = user_id.set("TemporaryUser")
    print(f"临时修改后的 user_id: {user_id.get()}")

    # 使用 token 恢复旧值
    user_id.reset(token)
    print(f"恢复后的 user_id: {user_id.get()}")


def thread_worker(task_id: int):
    """在线程中执行的工作函数"""
    # 尝试获取上下文变量
    current_user = user_id.get()
    current_counter = counter.get()

    print(f"[线程-{task_id}] 用户: {current_user}, 计数器: {current_counter}")

    # 模拟一些工作
    time.sleep(0.2)

    # 更新计数器
    counter.set(current_counter + task_id)
    print(f"[线程-{task_id}] 更新后的计数器: {counter.get()}")

    return f"任务 {task_id} 完成"


def multithread_example():
    """多线程示例 - 使用 ContextExecutor 传递上下文"""
    print("\n=== 多线程 ContextExecutor 示例 ===\n")

    # 设置主线程的上下文变量
    user_id.set("ThreadUser")
    counter.set(1000)

    print(f"主线程设置 - 用户: {user_id.get()}, 计数器: {counter.get()}\n")

    # 使用 ContextExecutor，上下文会自动传递到工作线程
    print("使用 ContextExecutor (会传递上下文):")
    with ContextExecutor(max_workers=3) as executor:
        futures = [executor.submit(thread_worker, i) for i in range(1, 4)]
        for future in futures:
            result = future.result()
            print(f"  返回结果: {result}")

    print(f"\n主线程的上下文未受影响 - 用户: {user_id.get()}, 计数器: {counter.get()}")

    # 对比：使用普通 ThreadPoolExecutor (上下文不会传递)
    print("\n\n对比：使用普通 ThreadPoolExecutor (不会传递上下文):")
    user_id.set("NormalThreadUser")
    counter.set(2000)
    print(f"主线程设置 - 用户: {user_id.get()}, 计数器: {counter.get()}\n")

    from concurrent.futures import ThreadPoolExecutor as NormalExecutor
    try:
        with NormalExecutor(max_workers=3) as executor:
            futures = [executor.submit(thread_worker, i) for i in range(1, 4)]
            for future in futures:
                result = future.result()
                print(f"  返回结果: {result}")
    except LookupError as e:
        print(f"  错误: 线程中无法获取上下文变量 - {e}")


if __name__ == "__main__":
    # 运行异步示例
    asyncio.run(main())

    # 运行同步示例
    synchronous_example()

    # 运行多线程示例
    multithread_example()
